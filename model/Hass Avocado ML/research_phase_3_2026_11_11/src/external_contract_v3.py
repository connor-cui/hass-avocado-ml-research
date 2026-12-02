"""Review a numerical handoff; source-inventory rows are never training records."""

import argparse
import csv
from datetime import datetime
import json
import math
from pathlib import Path

VIEWED = {"Gwanpua2018","Eaks1978","Eaks1983","MenaChacon2025"}
REQUIRED = ("observation_id","study_id","harvest_id","group_id","cultivar","source_url","source_kind",
            "time_origin","day","storage_temperature_C","assay_temperature_C","assay_method","target","unit")


def native_to_nmol(value, unit, *, volume_reference_temperature_C=None, volume_reference_pressure_Pa=None):
    if unit == "nmol/kg/s": return float(value)
    if unit not in ("uL/kg/h","µL/kg/h"): raise ValueError("A concentration or respiration unit is not an ethylene flux.")
    if volume_reference_temperature_C is None or volume_reference_pressure_Pa is None:
        raise ValueError("The reported gas-volume convention must supply reference temperature and pressure.")
    kelvin,pressure = float(volume_reference_temperature_C)+273.15,float(volume_reference_pressure_Pa)
    if not math.isfinite(kelvin+pressure) or kelvin <= 0 or pressure <= 0: raise ValueError("Invalid volume convention.")
    return float(value)*pressure/(8.314462618*kelvin*3600)


def review(rows, manifest):
    issues = []
    if not rows: issues.append("No accepted numerical observations supplied.")
    for field in ("numerical_source_verified","assay_compatibility_reviewed","clock_mapping_reviewed","no_target_based_exclusions"):
        if manifest.get(field) is not True: issues.append("Unverified attestation: "+field)
    role = manifest.get("role")
    if role not in ("training","exploratory_external","untouched_confirmation"): issues.append("An explicit approved data role is required.")
    if manifest.get("normalization") not in ("none","training_only"): issues.append("Target-derived external scaling is forbidden.")
    if role != "training":
        for key in ("training_observation_ids","training_group_ids","training_harvest_ids","training_study_ids"):
            if not isinstance(manifest.get(key),list) or not manifest[key]: issues.append("Missing frozen training lineage: "+key)
        for key in ("frozen_model_sha256","frozen_training_sha256"):
            if not isinstance(manifest.get(key),str) or len(manifest[key]) != 64: issues.append("Missing exact freeze hash: "+key)
    seen = set()
    for number,row in enumerate(rows,2):
        prefix = f"Row {number}: "
        if any(row.get(k) in (None,"") for k in REQUIRED):
            issues.append(prefix+"Missing numerical/provenance fields; an inventory lead is not an accepted observation.")
            continue
        if row["observation_id"] in seen: issues.append(prefix+"Duplicate observation ID.")
        seen.add(row["observation_id"])
        if row["cultivar"].strip().lower() != "hass": issues.append(prefix+"Cultivar is not Hass.")
        if row["source_kind"] not in ("measured_raw","double_traced_measured"): issues.append(prefix+"Unverified or synthetic target.")
        try:
            numeric = [float(row[k]) for k in ("day","storage_temperature_C","assay_temperature_C","target")]
            if not all(map(math.isfinite,numeric)) or numeric[0] < 0 or numeric[-1] < 0 or min(numeric[1:3]) <= -273.15:
                raise ValueError("Nonphysical value")
            native_to_nmol(row["target"],row["unit"],
                volume_reference_temperature_C=row.get("volume_reference_temperature_C") or None,
                volume_reference_pressure_Pa=row.get("volume_reference_pressure_Pa") or None)
        except (ValueError,TypeError) as error: issues.append(prefix+str(error))
        if role != "training":
            for field,column in (("training_observation_ids","observation_id"),("training_group_ids","group_id"),
                                 ("training_harvest_ids","harvest_id"),("generator_observation_ids","observation_id")):
                if row[column] in manifest.get(field,[]): issues.append(prefix+"Training/generator lineage overlap: "+column)
        if role == "untouched_confirmation":
            known = row["study_id"] in VIEWED or any(token in row["source_url"].lower() for token in ("1978_103_pg_576","1983_18_pg_235","2017.10.002"))
            if known or manifest.get("outcomes_previously_viewed") is not False: issues.append(prefix+"Previously viewed or unverified outcome-access history.")
            if manifest.get("independent_harvest_verified") is not True: issues.append(prefix+"Independent harvest not verified.")
            try:
                if datetime.fromisoformat(manifest["first_target_access_utc"]) <= datetime.fromisoformat(manifest["model_freeze_utc"]):
                    issues.append(prefix+"Outcomes were accessed before the exact model freeze.")
            except (KeyError,ValueError,TypeError): issues.append(prefix+"Missing verified freeze/access timestamps.")
    return {"eligible_for_manual_adapter_review":not issues,"rows":len(rows),"issues":issues,"external_score_produced":False,
            "limit":"Passing validates structure and supplied attestations, not their scientific truth. Candidate metadata cannot authorize ingestion."}


def self_test():
    # Boundary fixtures are software tests, never exported as experimental observations.
    row = dict(observation_id="fixture",study_id="fixture",harvest_id="fixture",group_id="fixture",cultivar="Hass",
               source_url="fixture-only",source_kind="measured_raw",time_origin="fixture",day=1,storage_temperature_C=20,
               assay_temperature_C=20,assay_method="fixture",target=.1,unit="nmol/kg/s")
    manifest = dict(numerical_source_verified=True,assay_compatibility_reviewed=True,clock_mapping_reviewed=True,
                    no_target_based_exclusions=True,role="exploratory_external",normalization="none",
                    training_observation_ids=["train"],training_group_ids=["train"],training_harvest_ids=["train"],training_study_ids=["train"],
                    frozen_model_sha256="0"*64,frozen_training_sha256="1"*64)
    assert review([row],manifest)["eligible_for_manual_adapter_review"]
    cases = [([],manifest),([row],dict(manifest,normalization="test_peak")),
             ([dict(row,source_kind="synthetic")],manifest),([row,row],manifest),
             ([row],dict(manifest,training_harvest_ids=["fixture"])),([dict(row,unit="ppm")],manifest),
             ([dict(row,unit="uL/kg/h")],manifest),([dict(row,study_id="Eaks1978")],dict(manifest,role="untouched_confirmation"))]
    assert all(not review(r,m)["eligible_for_manual_adapter_review"] for r,m in cases)
    q = native_to_nmol(12.3,"uL/kg/h",volume_reference_temperature_C=20,volume_reference_pressure_Pa=101325)
    assert abs(q*8.314462618*293.15*3600/101325-12.3) < 1e-12
    return {"passed":True,"rejection_boundaries":len(cases),"unit_round_trip":True,"fixture_only":True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows",type=Path)
    parser.add_argument("--manifest",type=Path)
    parser.add_argument("--self-test",action="store_true")
    args = parser.parse_args()
    if args.self_test: result = self_test()
    else:
        if not args.rows or not args.manifest: parser.error("Provide the numerical CSV and provenance manifest.")
        with args.rows.open(encoding="utf-8-sig",newline="") as stream: data = list(csv.DictReader(stream))
        result = review(data,json.loads(args.manifest.read_bytes()))
    print(json.dumps(result,indent=2))
