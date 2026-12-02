"""Separate accepted-feature prediction from real-target scoring, with immutable receipts."""

from datetime import datetime
from importlib.metadata import version
import json
from pathlib import Path
from phase4_common import HERE,PHASE3,write_json,write_rows,read_rows,sha256,timestamp,check_sources
from predict_frozen import checked_rows
from external_contract_v3 import native_to_nmol
from metrics import calculate
from methods import initialized_prediction
import joblib
import numpy as np

VIEWED_URLS=("2017.10.002","1978_103_pg_576","1983_18_pg_235","2025000100012","WAC1_p132","470077","plants13111455")
PROVENANCE=("observation_id","study_id","harvest_id","group_id","cultivar","source_url")
ALLOWED=set(PROVENANCE)|{"barrel","storage_day","temperature_C","assay_temperature_C","inlet_numeric_uL_L","time_origin",
    "chamber_days","chamber_ethylene_uL_L","chamber_unit","temperature_schedule"}


def new_output(value):
    path=Path(value)
    if not path.is_absolute():path=HERE/path
    path=path.resolve()
    if not path.is_relative_to(HERE.resolve()) or path==HERE.resolve():raise ValueError("Write new outputs inside Phase 4")
    if path.exists():raise FileExistsError("Preserve existing prediction/scoring output")
    return path


def open_freeze(name):
    folder=(HERE/name).resolve()
    if folder.parent!=HERE.resolve():raise ValueError("Choose a local frozen model folder")
    path=folder/"manifest.json";manifest=json.loads(path.read_bytes())
    assert all(sha256(p)==h for p,h in manifest["source_hashes"].items()),"Frozen model source changed"
    assert all(version(p)==v for p,v in manifest["package_versions"].items()),"Frozen package versions changed"
    assert sha256(HERE/"audits/protocol.json")==manifest["protocol_sha256"]
    assert sha256(HERE/"audits/accepted_sources_v1.json")==manifest["accepted_sources_sha256"]
    check_sources()
    return path,manifest


def review_features(rows,review,freeze):
    if not rows:raise ValueError("No accepted feature rows")
    for key in ("numerical_source_verified","assay_compatibility_reviewed","clock_mapping_reviewed","no_target_based_exclusions"):
        if review.get(key) is not True:raise ValueError("Unverified source review: "+key)
    if review.get("status") not in ("Accepted for development","Exploratory external transfer","Reserved for untouched confirmation"):
        raise ValueError("Candidate inventory metadata are not accepted numerical features")
    role=review.get("role")
    if role not in ("development_fixture","exploratory_external","untouched_confirmation"):raise ValueError("Specify the reviewed evaluation role")
    if not review.get("reviewer_decision") or not review.get("source_kind") in ("measured_raw","double_traced_measured","verified_audited_means"):
        raise ValueError("Supply an explicit scientific review and measured-source provenance")
    if role=="development_fixture" and review.get("fixture_not_confirmation") is not True:raise ValueError("Label the development fixture explicitly")
    for row in rows:
        if set(row)-ALLOWED:raise ValueError("Unexpected or target-bearing feature fields: "+repr(set(row)-ALLOWED))
        if any(not row.get(k) for k in PROVENANCE):raise ValueError("Missing source lineage")
        if row["cultivar"].lower()!="hass" or row["group_id"]!=row["barrel"]:raise ValueError("Incorrect cultivar or group mapping")
        if role=="development_fixture":
            if row["observation_id"] not in freeze["training_ids"]:raise ValueError("A development fixture must use the known development IDs")
        else:
            if row["observation_id"] in freeze["training_ids"] or row["harvest_id"] in freeze["training_harvests"]:
                raise ValueError("External target overlaps development or generator harvest lineage")
    if role=="untouched_confirmation":
        if review.get("outcomes_previously_viewed") is not False or review.get("independent_harvest_verified") is not True:
            raise ValueError("Untouched independent harvest not verified")
        if review["status"]!="Reserved for untouched confirmation":raise ValueError("Incorrect confirmation status")
        if any(any(token.lower() in r["source_url"].lower() for token in VIEWED_URLS) for r in rows):raise ValueError("Previously inspected study cannot become untouched confirmation")
        if datetime.fromisoformat(review["first_target_access_utc"])<=datetime.fromisoformat(freeze["created_utc"]):raise ValueError("Targets were opened before this exact freeze")
    return role


def predict_external(features_path,manifest_path,output,freeze_name="frozen",model_name="M0"):
    # Only the feature file and review manifest are opened here. There is no target-file argument.
    features_path=Path(features_path);manifest_path=Path(manifest_path)
    payload=json.loads(features_path.read_bytes());review=json.loads(manifest_path.read_bytes())
    if isinstance(payload,dict):
        if set(payload)-{"rows","prefix","window_days"}:raise ValueError("Unexpected fields in initialized feature envelope")
        rows=payload["rows"]
    else:rows=payload
    if sha256(features_path)!=review.get("features_sha256"):raise ValueError("Accepted features changed")
    freeze_path,freeze=open_freeze(freeze_name)
    role=review_features(rows,review,freeze)
    task=review.get("task")
    if task not in ("protocol","replay","initialized"):raise ValueError("Use a declared protocol, replay or initialized task")
    base_task="protocol" if task=="initialized" else task
    checked=checked_rows(rows,base_task,False)
    # Restrict this matched-domain interface to the actually evaluated temperatures.
    if any(r["temperature_C"] not in (5.,10.,20.) for r in checked):raise ValueError("Declare an independently reviewed interpolation/transfer protocol first")
    identifier=base_task+"_"+model_name
    entry=freeze["models"][identifier]
    if sha256(entry["path"])!=entry["sha256"]:raise ValueError("Frozen model file changed")
    fitted=joblib.load(entry["path"])
    initialization=[]
    if task=="initialized":
        if not isinstance(payload,dict):raise ValueError("Initialization requires the separate prefix envelope")
        window=float(payload.get("window_days",2))
        if window not in (2.,4.) or any(r["storage_day"]<=window for r in checked):raise ValueError("Use the frozen prefix window and only later query times")
        prefix=[];seen={r["observation_id"] for r in checked}
        for row in payload.get("prefix",[]):
            if "emission_nmol_kg_s" not in row:raise ValueError("Missing measured early emission")
            clean={k:v for k,v in row.items() if k!="emission_nmol_kg_s"}
            review_features([clean],review,freeze)
            point=checked_rows([clean],"protocol",False)[0];value=float(row["emission_nmol_kg_s"])
            if point["observation_id"] in seen or point["storage_day"]>window or not np.isfinite(value) or value<0:
                raise ValueError("Duplicate, future or invalid prefix observation")
            seen.add(point["observation_id"]);point["target_nmol_kg_s"]=value;prefix.append(point)
        values_by_id={}
        for group in sorted({r["barrel"] for r in checked}):
            future=[r for r in checked if r["barrel"]==group];early=[r for r in prefix if r["barrel"]==group]
            if not early:raise ValueError("No accepted early observation for group "+group)
            if any((r["temperature_C"],r["inlet_numeric_uL_L"],r["harvest_id"])!=(future[0]["temperature_C"],future[0]["inlet_numeric_uL_L"],future[0]["harvest_id"]) for r in early):
                raise ValueError("Prefix/future experimental conditions differ")
            suffix,estimated,record=initialized_prediction(fitted,early+future,window)
            initialization.append(dict(group=group,window_days=window,**record))
            values_by_id.update({r["observation_id"]:float(value) for r,value in zip(suffix,estimated,strict=True)})
        if any(r["barrel"] not in {p["barrel"] for p in checked} for r in prefix):raise ValueError("Unmatched prefix group")
        values=np.array([values_by_id[r["observation_id"]] for r in checked])
    else:
        if isinstance(payload,dict):raise ValueError("Prefix envelope is permitted only for initialized prediction")
        values=fitted.predict(checked)
    if not np.isfinite(values).all() or np.any(values<0):raise ValueError("Nonphysical frozen prediction; no selective subset is scored")
    predictions=[dict(observation_id=r["observation_id"],study_id=r["study_id"],harvest_id=r["harvest_id"],group_id=r["group_id"],
        day=r["storage_day"],temperature_C=r["temperature_C"],prediction=float(value),unit="nmol/kg/s") for r,value in zip(checked,values,strict=True)]
    destination=new_output(output);destination.mkdir(parents=True)
    receipt=dict(created_utc=timestamp(),role=role,task=task,model=identifier,unit="nmol/kg/s",predictions=predictions,initialization=initialization,
        features_path=str(features_path.resolve()),features_sha256=sha256(features_path),review_manifest_sha256=sha256(manifest_path),
        review_manifest_path=str(manifest_path.resolve()),freeze_manifest_path=str(freeze_path),freeze_manifest_sha256=sha256(freeze_path),
        model_sha256=entry["sha256"],targets_opened_by_prediction=False,
        interpretation="Development interface demonstration; not independent validation" if role=="development_fixture" else "Frozen evaluation under the supplied reviewed eligibility; attestations require scientific verification")
    write_json(destination/"predictions.json",receipt)
    write_json(destination/"prediction_manifest.json",dict(predictions_sha256=sha256(destination/"predictions.json"),
        features_sha256=receipt["features_sha256"],freeze_manifest_sha256=receipt["freeze_manifest_sha256"],
        role=role,created_utc=receipt["created_utc"]))
    print(destination/"predictions.json")
    return receipt


def score_external(predictions_path,targets_path,manifest_path,output):
    prediction_record=json.loads((Path(predictions_path).parent/"prediction_manifest.json").read_bytes())
    if sha256(predictions_path)!=prediction_record["predictions_sha256"]:raise ValueError("Saved predictions changed after freezing the prediction receipt")
    receipt=json.loads(Path(predictions_path).read_bytes());review=json.loads(Path(manifest_path).read_bytes())
    if sha256(manifest_path)!=receipt["review_manifest_sha256"]:raise ValueError("Review changed after prediction")
    if sha256(receipt["freeze_manifest_path"])!=receipt["freeze_manifest_sha256"]:raise ValueError("Freeze changed after prediction")
    if sha256(receipt["features_path"])!=receipt["features_sha256"]:raise ValueError("Features changed after prediction")
    if sha256(targets_path)!=review.get("targets_sha256"):raise ValueError("Reviewed target file changed")
    freeze=json.loads(Path(receipt["freeze_manifest_path"]).read_bytes())
    features=json.loads(Path(receipt["features_path"]).read_bytes())
    if isinstance(features,dict):features=features["rows"]
    review_features(features,review,freeze)
    targets=read_rows(targets_path);lookup={r["observation_id"]:r for r in targets}
    ids=[r["observation_id"] for r in receipt["predictions"]]
    if len(lookup)!=len(targets) or set(ids)!=set(lookup) or len(ids)!=len(set(ids)):
        raise ValueError("Require a complete one-to-one match between reviewed targets and predictions")
    scored=[]
    for prediction in receipt["predictions"]:
        row=lookup[prediction["observation_id"]]
        if row.get("data_origin")!="measured_real":raise ValueError("Synthetic records cannot be validation targets")
        if any(row.get(k)!=prediction[k] for k in ("study_id","harvest_id","group_id")):raise ValueError("Target provenance does not match prediction")
        if float(row["storage_day"])!=prediction["day"]:raise ValueError("Target time does not match prediction")
        native=float(row["target"])
        if not np.isfinite(native) or native<0:raise ValueError("Invalid measured target")
        value=native_to_nmol(native,row["unit"],volume_reference_temperature_C=row.get("volume_reference_temperature_C") or None,
                            volume_reference_pressure_Pa=row.get("volume_reference_pressure_Pa") or None)
        conversion=native_to_nmol(1.,row["unit"],volume_reference_temperature_C=row.get("volume_reference_temperature_C") or None,
                                 volume_reference_pressure_Pa=row.get("volume_reference_pressure_Pa") or None)
        scored.append(dict(scope="external",task=receipt["task"],model=receipt["model"],arm=receipt["role"],barrel=prediction["group_id"],
            observation_id=prediction["observation_id"],day=prediction["day"],temperature_C=prediction["temperature_C"],
            observed=value,prediction=prediction["prediction"],native_observed=native,native_prediction=prediction["prediction"]/conversion,native_unit=row["unit"],unit="nmol/kg/s"))
    metrics,groups=calculate(scored);destination=new_output(output);destination.mkdir(parents=True)
    write_rows(destination/"scored_predictions.csv",scored);write_rows(destination/"metrics.csv",metrics);write_rows(destination/"per_group.csv",groups)
    native_metrics=[]
    for unit in sorted({r["native_unit"] for r in scored}):
        subset=[dict(r,observed=r["native_observed"],prediction=r["native_prediction"]) for r in scored if r["native_unit"]==unit]
        native_summary,_=calculate(subset)
        native_metrics.extend(dict(r,native_unit=unit) for r in native_summary)
    write_rows(destination/"native_unit_metrics.csv",native_metrics)
    write_json(destination/"score_receipt.json",dict(created_utc=timestamp(),prediction_file_sha256=sha256(predictions_path),targets_sha256=sha256(targets_path),
        role=receipt["role"],models_refitted=0,normalization_refitted=False,complete_id_match=True,
        independent_confirmation=receipt["role"]=="untouched_confirmation",metrics=metrics))
    print(destination/"metrics.csv")
    return metrics
