"""Accept only documented source edits and preserve all historical fingerprints."""

import ast
import difflib
import json
from phase4_common import HERE,HASS,ROOT,PHASE3,sha256,write_json,timestamp,check_sources


def main():
    path=HERE / "audits/accepted_sources_v1.json"
    if path.exists():raise FileExistsError("The accepted source record is immutable.")
    historical=json.loads((PHASE3 / "audits/protected_files.json").read_bytes())
    wt=ROOT / "WT_synthetic_data/Gaussian_Noise_WT.ipynb"
    audit=ROOT / "results/synthetic_data/wt_main_simplification_20261112"
    evidence=json.loads((audit / "verification.json").read_bytes())
    change=next(r for r in evidence["notebooks"] if r["notebook"]==str(wt))
    assert historical[str(wt)]==change["before_sha256"] and sha256(wt)==change["after_sha256"]
    assert evidence["passed"] and change["exact_result_match"] and change["unchanged_markdown"]
    before=json.loads((audit / "before/Gaussian_Noise_WT.ipynb").read_bytes())
    after=json.loads(wt.read_bytes())
    assert [c for c in before["cells"] if c["cell_type"]!="code"]==[c for c in after["cells"] if c["cell_type"]!="code"]
    old_code="\n\n".join("".join(c["source"]) for c in before["cells"] if c["cell_type"]=="code")
    new_code="\n\n".join("".join(c["source"]) for c in after["cells"] if c["cell_type"]=="code")
    (HERE / "audits/wt_authorized_change.diff").write_text("".join(difflib.unified_diff(old_code.splitlines(True),new_code.splitlines(True),fromfile="historical",tofile="authorized main notebook")),encoding="utf-8")
    records=[dict(path=str(wt),historical_sha256=historical[str(wt)],current_sha256=sha256(wt),
        authorization="User explicitly requested applying equivalent simplifications to the main WT notebook, 12 Nov 2026",
        evidence=str(audit/"verification.json"),evidence_sha256=sha256(audit/"verification.json"))]
    for filename in ("Hass_Avocado_ML.py","START_HERE_Hass_Avocado_ML.md"):
        current=HASS / filename; backup=HERE / "audits/before" / filename
        assert sha256(backup)==historical[str(current)]
        if filename.endswith(".py"):
            old=ast.parse(backup.read_text());new=ast.parse(current.read_text())
            assert ast.dump(next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=="main"))==ast.dump(next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=="main"))
        records.append(dict(path=str(current),historical_sha256=historical[str(current)],current_sha256=sha256(current),
            authorization="Current Phase 4 request explicitly requires the main launcher and navigation to expose the latest workflow",evidence="Phase 4 user request"))
    protected={}
    for source in [ROOT/"WT_synthetic_data/Gaussian_Process_WT.ipynb",ROOT/"WT_synthetic_data/Mechanistic_Monte_Carlo_WT.ipynb",*PHASE3.rglob("*")]:
        if source.is_file() and "__pycache__" not in source.parts:protected[str(source)]=sha256(source)
    for p in HASS.rglob("*"):
        if p.is_file() and not p.is_relative_to(HERE) and not any(part in (".deps","__pycache__") for part in p.parts):
            if str(p) not in historical:protected[str(p)]=sha256(p)
    write_json(path,dict(version=1,created_utc=timestamp(),accepted_changes=records,
        historical_registry_sha256=sha256(PHASE3/"audits/protected_files.json"),additional_protected_sources=protected,
        rule="Accept exactly these current hashes; every unexplained subsequent difference fails. Historical ledgers remain unchanged."))
    print(json.dumps(check_sources()))


if __name__=="__main__":main()
