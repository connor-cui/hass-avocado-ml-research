"""Count local tables and distinguish repeated artifacts from biological evidence."""

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from phase4_common import HERE,HASS,ROOT,PHASE3,OLD,load_data,group_names,sha256,write_json,write_rows,read_rows,timestamp

CONTEXT = {
    "cultivar":("cultivar","Cultivar","Fruit"),
    "study":("study_id","source","reference","study_tag","Source","primary_publication_url"),
    "harvest":("harvest","harvest_id","batch"),
    "group":("barrel","barrel_id","series_id","group_id","series"),
    "temperature":("temperature_C","storage_temperature_C","storage_temp_C","Temp (°C)"),
    "assay":("assay_temperature_C","assay_temp_C","assay_method"),
    "unit":("unit","original_unit","units"),
    "method":("augmentation_method","synthetic_method","generation_method","method","data_origin"),
}
PARENT = ("parent_observation_id","parent_id","source_observation_id")


def classify(path, columns):
    name = path.name.lower(); parts = str(path).lower()
    if any(k in name for k in ("prediction","posterior_mean")) or {"observed","prediction"} <= set(columns):
        return "predictions","not training ground truth"
    if any(k in name for k in ("metrics","macro","per_barrel","score","summary","diagnostic","attempt","tuning","split","manifest","inventory","review","comparison","parameter")):
        return "derived/intermediate","not independent biological observations"
    if any(k in name for k in ("synthetic","trajector","training_copies","low_weight_training")):
        return "synthetic/simulation/copy","requires verified lineage and partition-local regeneration"
    if any(k in name for k in ("observation","primary_real","real_data","training_real","source_check","row_metadata","snapshot","eaks")):
        return "real-source or derived view","review study, assay and duplicate IDs"
    return "unverified table","quarantine until role/provenance reviewed"


def scan_csv(path):
    context = {key:set() for key in CONTEXT}; parents=set(); identifiers=set(); types=Counter()
    parent_rows=0; row_count=0; nonempty=Counter(); header=[]
    with path.open(encoding="utf-8-sig",newline="") as stream:
        reader = csv.DictReader(stream); header=reader.fieldnames or []
        for row in reader:
            row_count += 1
            for key, choices in CONTEXT.items():
                for field in choices:
                    value = row.get(field)
                    if value not in (None,""):
                        nonempty[key]+=1
                        if len(context[key]) < 45: context[key].add(str(value))
                        break
            parent=next((row.get(key) for key in PARENT if row.get(key)),None)
            if parent: parents.add(parent); parent_rows+=1
            if row.get("observation_id"): identifiers.add(row["observation_id"])
            origin=row.get("data_origin") or row.get("augmentation_method") or row.get("synthetic_method")
            if origin: types[origin]+=1
    role,rule=classify(path,header)
    return dict(rows=row_count,columns=len(header),column_names=json.dumps(header,ensure_ascii=False),
        **{key:json.dumps(sorted(values),ensure_ascii=False) for key,values in context.items()},
        explicit_parent_rows=parent_rows,unique_explicit_parents=len(parents),unique_observation_ids=len(identifiers),
        row_origin_counts=json.dumps(types),artifact_role=role,eligibility=rule,
        lineage_status="explicit row parent IDs; still requires source and partition check" if parent_rows else "no explicit row parent; manifest needed or not synthetic",
        independent_harvests="not inferable from row count",independent_group_count=len(context["group"]) if len(context["group"]) < 45 else "45 or more")


def scan_json(path):
    obj=json.loads(path.read_bytes()); arrays=[]
    def visit(value,prefix="",depth=0):
        if depth>2:return
        if isinstance(value,list) and value:
            if isinstance(value[0],dict): arrays.append((prefix,len(value),len(set().union(*(r.keys() for r in value if isinstance(r,dict))))))
            elif isinstance(value[0],list): arrays.append((prefix,max(0,len(value)-1),len(value[0])))
        elif isinstance(value,dict):
            for key,item in value.items():visit(item,prefix+"/"+key,depth+1)
    visit(obj)
    role,rule=classify(path,[])
    return dict(rows=sum(x[1] for x in arrays),columns=max((x[2] for x in arrays),default=0),
        nested_table_shapes=json.dumps(arrays),artifact_role=role if arrays else "metadata/configuration",
        eligibility=rule if arrays else "not a measurement table",lineage_status="inspect table fields and source manifest")


def workbook_shapes(path):
    # Count populated spreadsheet rows directly; no package installation is needed.
    ns={"s":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with ZipFile(path) as archive:
        book=ET.fromstring(archive.read("xl/workbook.xml"))
        relationships={r.attrib["Id"]:r.attrib["Target"] for r in ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))}
        result=[]
        for sheet in book.findall("s:sheets/s:sheet",ns):
            key=sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target=relationships[key]
            target=target.lstrip("/") if target.startswith("/") else "xl/"+target
            page=ET.fromstring(archive.read(target)); populated=[]; maximum=0
            for row in page.findall("s:sheetData/s:row",ns):
                used=[c for c in row if c.find("s:v",ns) is not None or c.find("s:is",ns) is not None]
                if used:populated.append(row)
                for cell in used:
                    letters="".join(c for c in cell.attrib["r"] if c.isalpha()); number=0
                    for letter in letters:number=number*26+ord(letter)-64
                    maximum=max(maximum,number)
            result.append((sheet.attrib["name"],max(0,len(populated)-1),maximum))
        return result


def main(repair=False):
    summary_path=HERE / ("data/inventory_summary_v2.json" if repair else "data/inventory_summary.json")
    if summary_path.exists():raise FileExistsError("Preserve the initial inventory; use a new version for later changes.")
    primary,extra,conditional,baseline,inputs,_=load_data()
    scan_roots=[ROOT / name for name in ("model","WT_synthetic_data","synthetic_data","data","results","archive")]
    audit=Path.home()/".codex/.chatgpt-projects/g-p-69ca83933b508191876a75033a876a49/hass_audit_2026-11-08"
    scan_roots.append(audit)
    paths=set()
    for folder in scan_roots:
        for path in folder.rglob("*"):
            if not path.is_file() or path.is_relative_to(HERE) or any(p in (".deps","__pycache__",".ipynb_checkpoints") for p in path.parts):continue
            if path.suffix.lower() in (".csv",".tsv",".json",".xlsx",".xls",".npz",".npy",".ipynb",".pkl"):paths.add(path)
    rows=[]; hashes={}; errors=[]
    cached = HERE / "data/dataset_inventory.csv"
    if cached.exists():
        rows=read_rows(cached)
        for row in rows:
            for key in ("rows","columns","bytes","explicit_parent_rows","unique_explicit_parents","unique_observation_ids"):
                if row.get(key,"").isdigit():row[key]=int(row[key])
            if row.get("issue") and repair and row["format"]==".xlsx":
                shapes=workbook_shapes(Path(row["path"]))
                row.update(rows=sum(s[1] for s in shapes),columns=max(s[2] for s in shapes),sheet_shapes=json.dumps(shapes),
                    artifact_role="real-source or derived view",eligibility="historical source workbook; use pinned current audit instead",issue="")
            if row.get("issue"):errors.append(dict(path=row["path"],issue=row["issue"]))
        print(f"Resuming the completed {len(rows)}-file inventory at summary generation.",flush=True)
    for index,path in enumerate(sorted(paths) if not rows else [],1):
        digest=sha256(path); suffix=path.suffix.lower()
        record=dict(path=str(path),format=suffix,bytes=path.stat().st_size,sha256=digest,
                    exact_duplicate_of=hashes.get(digest,""))
        hashes.setdefault(digest,str(path))
        try:
            if suffix==".csv":record.update(scan_csv(path))
            elif suffix==".json":record.update(scan_json(path))
            elif suffix==".tsv":record.update(rows=max(0,sum(1 for _ in path.open(encoding="utf-8-sig"))-1),columns="unreviewed",artifact_role="unverified table",eligibility="quarantine")
            elif suffix==".xlsx":
                import openpyxl
                book=openpyxl.load_workbook(path,read_only=True,data_only=False)
                shapes=[(s.title,max(0,s.max_row-1),s.max_column) for s in book.worksheets]
                book.close()
                record.update(rows=sum(s[1] for s in shapes),columns=max(s[2] for s in shapes),sheet_shapes=json.dumps(shapes),
                              artifact_role="source workbook or derived edition",eligibility="review exact source edition; never pool workbook copies")
            elif suffix in (".npy",".npz"):
                import numpy as np
                value=np.load(path,allow_pickle=False)
                shapes={key:list(value[key].shape) for key in value.files} if suffix==".npz" else {"array":list(value.shape)}
                if suffix==".npz":value.close()
                record.update(rows=sum(s[0] if s else 1 for s in shapes.values()),columns="see array_shapes",array_shapes=json.dumps(shapes),
                              artifact_role="unverified array export",eligibility="quarantine without reviewed metadata/lineage")
            else:
                record.update(rows="not a standalone row table",columns="not applicable",artifact_role="notebook or opaque checkpoint",
                              eligibility="not counted as additional biological evidence; numerical exports inventoried separately")
        except Exception as error:
            record.update(rows="unverified",columns="unverified",artifact_role="unverified/unreadable",eligibility="quarantine",issue=str(error))
            errors.append(dict(path=str(path),issue=str(error)))
        rows.append(record)
        if index%150==0:print(f"Inventoried {index}/{len(paths)} files",flush=True)
    write_rows(HERE / "data/dataset_inventory.csv",rows)
    write_rows(HERE / "data/primary_real.csv",primary)
    write_rows(HERE / "data/extra_protocol_real.csv",extra)
    ledger=json.loads((audit/"source_check_results.json").read_bytes())["rows"]
    categories=Counter()
    for row in ledger:
        reference=row.get("reference","")
        if "Gwanpua" in reference:categories["Gwanpua Figure "+str(row["figure"])]+=1
        elif "Eaks" in reference:categories["Eaks 1983 native source"]+=1
        else:categories[reference]+=1
    write_rows(HERE / "data/audited_hass_source_records.csv",ledger)
    numeric=[r for r in rows if isinstance(r.get("rows"),int)]
    synthetic=[r for r in numeric if r["artifact_role"]=="synthetic/simulation/copy"]
    unique_synthetic={r["sha256"]:r for r in synthetic}
    local_hass=[r for r in synthetic if str(HASS) in r["path"] and "Eaks" not in r.get("study","") and 'Eaks1983' not in r.get("study","")]
    wt=[r for r in synthetic if str(ROOT/"WT_synthetic_data") in r["path"]]
    write_json(summary_path,dict(created_utc=timestamp(),files=len(rows),rows_by_artifact_role=dict(Counter({role:sum(r["rows"] for r in numeric if r["artifact_role"]==role) for role in sorted({r["artifact_role"] for r in numeric})})),
        audited_hass_source_rows=len(ledger),audited_source_categories=dict(categories),primary_real_rows=len(primary),primary_groups=group_names(primary),
        all_figure3_protocol_rows=len(primary+extra),all_figure3_groups=group_names(primary+extra),
        qualified_conditional_replay={k:len(v) for k,v in conditional.items()},
        original_primary_harvests=sorted({r["harvest"] for r in primary}),
        synthetic_labeled_file_rows=sum(r["rows"] for r in synthetic),synthetic_labeled_content_unique_file_rows=sum(r["rows"] for r in unique_synthetic.values()),
        synthetic_labeled_exact_duplicate_file_rows=sum(r["rows"] for r in synthetic if r["exact_duplicate_of"]),
        synthetic_explicit_parent_rows=sum(r.get("explicit_parent_rows",0) for r in synthetic),
        hass_directory_synthetic_labeled_file_rows=sum(r["rows"] for r in local_hass),wt_directory_synthetic_labeled_file_rows=sum(r["rows"] for r in wt),
        inventory_errors=errors,verified_inputs=inputs,
        counting_limit="File-row sums include repeated folds, repeated runs, source copies and intermediate tables. They are not independent biological or deduplicated synthetic observations. Only freshly generated fold-local Hass descendants are eligible for new fitting.",
        external_confirmation_rows_accepted=0))
    write_json(HERE / "audits/checkpoint.json",dict(started_utc=timestamp(),phase="Dataset inventory complete",next="Compatibility, source-change audit, then baseline reproduction"))
    print(json.dumps({"files":len(rows),"audited_real_source_rows":len(ledger),"source_categories":categories,"inventory_issues":len(errors)}))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repair-workbooks",action="store_true")
    main(parser.parse_args().repair_workbooks)
