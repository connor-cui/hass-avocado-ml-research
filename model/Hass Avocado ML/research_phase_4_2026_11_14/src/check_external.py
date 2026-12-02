"""Exercise frozen external prediction/scoring on known development measurements only."""

import copy
import json
from pathlib import Path
from unittest.mock import patch
from phase4_common import HERE,ROOT,TARGET,load_data,write_json,write_rows,sha256,read_rows,timestamp,check_sources
import external
from build_data import verified_histories
from external_contract_v3 import native_to_nmol
import numpy as np


def feature(row,replay=False):
    result=dict(observation_id=row["observation_id"],study_id="Gwanpua2018",harvest_id=row["harvest"],group_id=row["barrel"],
        cultivar="Hass",source_url=row["source"],barrel=row["barrel"],storage_day=row["storage_day"],temperature_C=row["temperature_C"],
        assay_temperature_C=row["assay_temperature_C"],inlet_numeric_uL_L=row["inlet_numeric_uL_L"],time_origin=row["time_origin"])
    if replay:
        days,gas=verified_histories()[row["barrel_id"],row["gas_scenario"]]
        result.update(chamber_days=days.tolist(),chamber_ethylene_uL_L=gas.tolist(),chamber_unit="uL/L")
    return result


def fixtures():
    real=load_data()[0];folder=HERE/"data/external_fixture";folder.mkdir(exist_ok=True)
    for task in ("protocol","replay","initialized"):
        if task=="initialized":
            selected=[r for r in real if r["barrel"] in ("T02","T03") and r["storage_day"]>2]
            prefix=[dict(feature(r),emission_nmol_kg_s=r[TARGET]) for r in real if r["barrel"] in ("T02","T03") and r["storage_day"]<=2]
            payload=dict(rows=[feature(r) for r in selected],prefix=prefix,window_days=2)
        else:selected=real;payload=[feature(r,task=="replay") for r in selected]
        features=folder/(task+"_features.json");targets=folder/(task+"_targets.csv")
        write_json(features,payload)
        write_rows(targets,[dict(observation_id=r["observation_id"],study_id="Gwanpua2018",harvest_id=r["harvest"],group_id=r["barrel"],
            storage_day=r["storage_day"],target=r[TARGET],unit="nmol/kg/s",data_origin="measured_real") for r in selected])
        review=dict(role="development_fixture",status="Accepted for development",fixture_not_confirmation=True,task=task,
            numerical_source_verified=True,assay_compatibility_reviewed=True,clock_mapping_reviewed=True,no_target_based_exclusions=True,
            reviewer_decision="Known original audited means and verified chamber histories; interface demonstration only, no independent confirmation",
            source_kind="verified_audited_means",features_sha256=sha256(features),targets_sha256=sha256(targets),
            outcomes_previously_viewed=True,independent_harvest_verified=False)
        write_json(folder/(task+"_review.json"),review)
    return folder


def run(freeze_name="frozen",run_name="external_fixture"):
    folder=fixtures();manifest=json.loads((HERE/freeze_name/"manifest.json").read_bytes());checks=[]
    if Path(run_name).name!=run_name or run_name in (".",".."):raise ValueError("Use a new local fixture run name")
    destination=HERE/"results"/run_name;destination.mkdir()
    for task in ("protocol","replay","initialized"):
        base="protocol" if task=="initialized" else task
        for identifier in sorted(k for k in manifest["models"] if k.startswith(base+"_")):
            name=identifier[len(base)+1:];features=folder/(task+"_features.json");review=folder/(task+"_review.json");targets=folder/(task+"_targets.csv")
            original_open=Path.open
            def forbid_future_targets(path,*args,**kwargs):
                if path.resolve()==targets.resolve():raise AssertionError("Prediction attempted to read external future targets")
                return original_open(path,*args,**kwargs)
            with patch.object(Path,"open",forbid_future_targets):
                receipt=external.predict_external(features,review,destination/(task+"_"+name+"_predict"),freeze_name,name)
            prediction=destination/(task+"_"+name+"_predict/predictions.json")
            metrics=external.score_external(prediction,targets,review,destination/(task+"_"+name+"_score"))
            assert receipt["role"]=="development_fixture" and not receipt["targets_opened_by_prediction"]
            assert metrics[0]["coverage"]==1 and metrics[0]["missing"]==0
            checks.append(dict(task=task,model=name,rows=len(receipt["predictions"]),target_file_access_blocked=True,scoring_passed=True))
    # Future target values and their declared hash must have no effect on prediction.
    review=json.loads((folder/"protocol_review.json").read_bytes())
    altered=read_rows(folder/"protocol_targets.csv")
    for row in altered:row["target"]=9999.
    write_rows(folder/"poisoned_future_targets.csv",altered)
    changed_review=dict(review,targets_sha256=sha256(folder/"poisoned_future_targets.csv"))
    write_json(folder/"poisoned_review.json",changed_review)
    first=json.loads((destination/"protocol_M2_predict/predictions.json").read_bytes())
    second=external.predict_external(folder/"protocol_features.json",folder/"poisoned_review.json",destination/"poisoned_targets_predict",freeze_name,"M2")
    assert first["predictions"]==second["predictions"]
    rows=json.loads((folder/"protocol_features.json").read_bytes());rejections=[]
    cases=[]
    cases.append((rows,dict(review,status="Candidate")))
    cases.append((rows,dict(review,assay_compatibility_reviewed=False)))
    cases.append(([dict(rows[0],cultivar="tomato")],review))
    cases.append(([dict(rows[0],observed=123.)],review))
    cases.append((rows,dict(review,role="exploratory_external",fixture_not_confirmation=False,status="Exploratory external transfer")))
    for index,(candidate,decision) in enumerate(cases):
        try:external.review_features(candidate,decision,manifest)
        except ValueError:rejections.append(index)
        else:raise AssertionError("Invalid external intake accepted")
    # Malformed clocks, future prefix values and unsupported conditions reach actual interface checks.
    for index,modified in enumerate((dict(rows[0],time_origin="Days after harvest"),dict(rows[0],temperature_C=30.,assay_temperature_C=30.))):
        path=folder/f"bad_features_{index}.json";review_path=folder/f"bad_review_{index}.json"
        write_json(path,[modified]);write_json(review_path,dict(review,features_sha256=sha256(path)))
        try:external.predict_external(path,review_path,destination/f"should_not_exist_{index}",freeze_name,"M0")
        except ValueError:rejections.append("conditions_"+str(index))
        else:raise AssertionError("Unsupported external conditions passed")
    bad_prefix=json.loads((folder/"initialized_features.json").read_bytes());bad_prefix["prefix"][0]["storage_day"]=9.
    path=folder/"bad_prefix.json";rp=folder/"bad_prefix_review.json"
    write_json(path,bad_prefix);write_json(rp,dict(json.loads((folder/"initialized_review.json").read_bytes()),features_sha256=sha256(path)))
    try:external.predict_external(path,rp,destination/"should_not_exist_prefix",freeze_name,"M0")
    except ValueError:rejections.append("future_prefix")
    else:raise AssertionError("Future initialization value passed")
    # A saved prediction edit fails its separate immutable prediction receipt.
    damaged=destination/"tampered_prediction_fixture";damaged.mkdir()
    receipt=json.loads((destination/"protocol_M0_predict/predictions.json").read_bytes());receipt["predictions"][0]["prediction"]+=1.
    write_json(damaged/"predictions.json",receipt)
    (damaged/"prediction_manifest.json").write_bytes((destination/"protocol_M0_predict/prediction_manifest.json").read_bytes())
    try:external.score_external(damaged/"predictions.json",folder/"protocol_targets.csv",folder/"protocol_review.json",destination/"should_not_score_tampered")
    except ValueError:rejections.append("tampered_prediction")
    else:raise AssertionError("Changed prediction file was scored")
    try:native_to_nmol(1.,"uL/kg/h")
    except ValueError:rejections.append("unknown_volume_convention")
    else:raise AssertionError("Unknown native gas convention passed")
    result=dict(passed=True,finished_utc=timestamp(),frozen_interfaces_and_tasks_checked=len(checks),checks=checks,
        hidden_future_target_poisoning_passed=True,invalid_boundaries_rejected=rejections,
        all_scored_targets_are_existing_development_means=True,new_external_measurements=0,independent_confirmation=False,
        freeze_manifest_sha256=sha256(HERE/freeze_name/"manifest.json"),source_integrity=check_sources())
    write_json(HERE/"audits/external_interface_verification.json",result)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--freeze",default="frozen");parser.add_argument("--run",default="external_fixture")
    args=parser.parse_args();run(args.freeze,args.run)
