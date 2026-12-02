"""Classify every audited Hass source and reconcile historical synthetic lineage."""

from collections import Counter
import csv
import json
from pathlib import Path
from phase4_common import HERE,ROOT,HASS,PHASE3,TARGET,load_data,read_rows,write_rows,write_json,sha256,check_sources,timestamp
from external_contract_v3 import native_to_nmol


def run():
    source_check=check_sources()
    primary,extra,_,_,inputs,_=load_data()
    current=primary+extra; by_id={r["observation_id"]:r for r in current}
    primary_ids={r["observation_id"] for r in primary}
    ledger=read_rows(HERE/"data/audited_hass_source_records.csv")
    known={r["id"]:r for r in ledger}; classifications=[]
    for row in ledger:
        identifier=row["id"]; native=float(row["original_value"])
        if identifier in primary_ids:
            category="A";tasks="A protocol proxy; B measured replay; C only when prefix exists";reason="Verified original primary barrel and measured history"
        elif identifier in by_id:
            category="B";tasks="Qualified protocol-only development; conditional gas sensitivity if documented";reason="Not in replay-ready primary set; missing/assumed forcing or censored inlet must remain explicit"
        elif "Gwanpua" in row["reference"]:
            category="B";tasks="Previously viewed Figure 8B exploratory replay/protocol analysis only";reason="Same harvest; different flow and qualified exposure; not untouched confirmation"
        elif "Eaks" in row["reference"]:
            category="C";tasks="Separate native-unit descriptive/cross-study review";reason="Pooled years, cold histories and flow-through assay differ; volume reference pressure not established; no canonical pooling"
        else:
            category="D";tasks="Endpoint/maturity summaries, not this trajectory task";reason="Sparse harvest/endpoints and incompletely matched histories; retain native source, exclude primary trajectory fitting"
        classifications.append(dict(observation_id=identifier,source=row["reference"],source_url=row["source_url"],
            original_series=row["series"],harvest=row["batch"],classification=category,eligible_tasks=tasks,reason=reason,
            native_value=native,native_unit=row["original_unit"],canonical_value_nmol_kg_s=native if row["original_unit"]=="nmol/kg/s" else "not converted: reference conditions unverified",
            storage_temperature_C=row["live_storage_temp_C"],assay_temperature_C=row["assay_temp_C"],
            time_origin=row["live_time_origin"],treatment=row["experiment"],n_description=row["n"],uncertainty=row["uncertainty_kind"],
            maturity_dry_matter="See experiment/source; no inferred per-fruit initial state",humidity_transport_detection_limit="Not established in this numerical handoff; do not invent",
            target_role="real physical-experiment mean/summary; previously inspected development source"))
    write_rows(HERE/"data/compatibility.csv",classifications)
    files=read_rows(HERE/"data/dataset_inventory.csv"); reconciliation=[]; identities=set(); value_identities=set()
    row_totals=Counter();first_by_digest={}
    for file in files:
        if file["format"]!=".csv" or file["artifact_role"]!="synthetic/simulation/copy":continue
        path=Path(file["path"]); counts=Counter();unique=0;value_unique=0;required=Counter()
        with path.open(encoding="utf-8-sig",newline="") as stream:
            for row in csv.DictReader(stream):
                parent=next((row.get(k) for k in ("parent_observation_id","parent_id","source_observation_id") if row.get(k)),None)
                if not parent:counts["no_explicit_parent"]+=1;continue
                if parent in primary_ids:
                    parent_row=by_id[parent]
                    if row.get("unit") not in (None,"","nmol/kg/s"):counts["primary_id_wrong_unit"]+=1;continue
                    if row.get("parent_barrel",row.get("barrel")) not in (None,"",parent_row["barrel"]):counts["primary_id_wrong_group"]+=1;continue
                    if row.get("temperature_C") and float(row["temperature_C"])!=parent_row["temperature_C"]:counts["primary_id_wrong_temperature"]+=1;continue
                    counts["matched_primary_parent"]+=1
                elif parent in known:counts["other_audited_hass_parent"]+=1
                else:counts["outside_hass_audit_parent"]+=1
                for label,choices in {"synthetic_identifier":("synthetic_id",),"harvest":("harvest","harvest_id"),
                    "generator":("augmentation_method","synthetic_method","method"),"seed_or_deterministic_parameters":("seed","vmax","generator_parameters"),
                    "weight":("weight","sample_weight"),"partition":("outer_test_barrel","fold","training_partition")}.items():
                    if any(row.get(k) not in (None,"") for k in choices):required[label]+=1
                target=row.get(TARGET,row.get("ethylene_uL_kg_h",row.get("predicted_ethylene_uL_kg_h","")))
                day=row.get("storage_day",row.get("time_days",""))
                value_key=(parent,day,target,row.get("unit",""))
                identity=(*value_key,row.get("synthetic_id",""),row.get("replicate_id",row.get("replicate","")),row.get("seed",""),row.get("vmax",""),row.get("kclim_ref",""))
                if identity not in identities:identities.add(identity);unique+=1
                if value_key not in value_identities:value_identities.add(value_key);value_unique+=1
        row_totals.update(counts)
        reconciliation.append(dict(path=str(path),file_rows=file["rows"],**counts,**{"rows_with_"+k:v for k,v in required.items()},
            new_lineage_value_identity_rows=unique,new_parent_day_value_rows=value_unique,
            exact_duplicate_of=first_by_digest.get(file["sha256"],""),
            directly_eligible_for_new_training=0,
            decision="Historical evidence only. Regenerate inside each training partition; do not concatenate saved fold/run exports.",
            quarantine_reason="Missing or incompatible parent metadata" if counts["no_explicit_parent"] or counts["outside_hass_audit_parent"] else "Not quarantined as historical evidence; not a new partition-ready training set"))
        first_by_digest.setdefault(file["sha256"],str(path))
    write_rows(HERE/"data/synthetic_lineage_reconciliation.csv",reconciliation)
    # A volume-rate conversion is tested with declared fixture conditions, not assigned to Eaks.
    converted=native_to_nmol(1,"uL/kg/h",volume_reference_temperature_C=20,volume_reference_pressure_Pa=101325)
    assert abs(converted*8.314462618*293.15*3600/101325-1)<1e-12
    try:native_to_nmol(1,"uL/kg/h")
    except ValueError:pass
    else:raise AssertionError("Unknown volume conditions were silently assumed")
    assert len(known)==len(ledger)==140 and len(by_id)==55
    result=dict(passed=True,finished_utc=timestamp(),real_source_rows=140,source_classes=dict(Counter(r["classification"] for r in classifications)),
        matched_primary_means=30,primary_barrels=5,primary_harvests=1,qualified_additional_protocol_means=25,
        source_series_count=len({r["series"] for r in ledger}),
        independent_group_limit="Source series outside the nine Gwanpua barrels include pooled condition curves and endpoints, not verified independent fruit or harvest replicates.",
        historical_synthetic_file_rows_by_lineage=dict(row_totals),lineage_value_unique_rows=len(identities),parent_day_value_unique_rows=len(value_identities),
        historical_rows_directly_admitted_to_new_training=0,fold_local_regeneration_required=True,
        unit_round_trip_passed=True,unknown_pressure_rejected=True,source_integrity=source_check,
        corrections=["Repaired missing group_names import in inventory summary; reused the completed scan",
                     "Read three source workbooks through standard ZIP/XML after detecting absent openpyxl; no package installation",
                     "Do not interpret pooled Eaks native-unit records as matched canonical Hass data"])
    write_json(HERE/"audits/cycle_1.json",result)
    return result


if __name__=="__main__":print(json.dumps(run(),indent=2))
