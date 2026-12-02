"""Predict through a hashed research interface; early outcomes have a separate input channel."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import numpy as np

from phase3_common import HERE, TARGET, sha256
from phase3_methods import initialized_prediction
import joblib


def checked_rows(rows, task, allow_extrapolation):
    if not rows: raise ValueError("Supply prediction rows.")
    result = []
    forbidden = {TARGET,"target","observed","emission_nmol_kg_s","peak","observed_maximum"}
    for index,row in enumerate(rows):
        if forbidden.intersection(row): raise ValueError("Future targets belong outside prediction inputs.")
        for key in ("barrel","storage_day","temperature_C","assay_temperature_C","inlet_numeric_uL_L","time_origin"):
            if key not in row: raise ValueError("Missing predictor/assay field: "+key)
        numeric = [float(row[k]) for k in ("storage_day","temperature_C","assay_temperature_C","inlet_numeric_uL_L")]
        if not np.isfinite(numeric).all() or numeric[0] < 0 or numeric[3] < 0 or min(numeric[1:3]) <= -273.15: raise ValueError("Nonfinite or nonphysical predictor.")
        if row["time_origin"] != "Days in storage": raise ValueError("Verify and map the barrel-assignment storage clock before prediction.")
        if numeric[1] != numeric[2]: raise ValueError("The frozen adapter requires assay temperature to equal storage temperature.")
        if not 5 <= numeric[1] <= 20 and not allow_extrapolation: raise ValueError("Outside the anchor's 5–20 C domain; exploratory extrapolation must be explicit.")
        if row.get("temperature_schedule") and any(float(p[1]) != numeric[1] for p in row["temperature_schedule"]):
            raise ValueError("A variable-temperature schedule needs a separately verified state-continuous adapter.")
        if task == "replay":
            if "chamber_days" not in row or "chamber_ethylene_uL_L" not in row: raise ValueError("Provide the measured replay history explicitly.")
            if row.get("chamber_unit") != "uL/L": raise ValueError("Declare chamber concentration in uL/L.")
        maximum_day = {5.:25.,10.:14.,20.:8.}.get(numeric[1],25.)
        if numeric[0] > maximum_day and not allow_extrapolation: raise ValueError("Time exceeds the declared development protocol window.")
        checked = dict(row,barrel=str(row["barrel"]),observation_id=row.get("observation_id") or f"query-{index+1}")
        for key,value in zip(("storage_day","temperature_C","assay_temperature_C","inlet_numeric_uL_L"),numeric,strict=True):
            checked[key] = value
        if task == "replay":
            days,gas = np.asarray(row["chamber_days"],float),np.asarray(row["chamber_ethylene_uL_L"],float)
            if (days.ndim != 1 or gas.ndim != 1 or not len(days) or len(days) != len(gas) or days[0] != 0
                or not np.isfinite(days).all() or not np.isfinite(gas).all() or np.any(np.diff(days) <= 0)
                or np.any(gas < 0) or days[-1] < numeric[0]): raise ValueError("Unsupported measured chamber history.")
            # The compact learner gets the last available marker, not a hidden emission value.
            checked["outlet_last_uL_L"] = float(gas[np.searchsorted(days,numeric[0],side="right")-1])
        result.append(checked)
    if len({r["observation_id"] for r in result}) != len(result): raise ValueError("Prediction query IDs must be unique.")
    for barrel in {r["barrel"] for r in result}:
        group = [r for r in result if r["barrel"] == barrel]
        if len({(r["temperature_C"],r["inlet_numeric_uL_L"]) for r in group}) != 1: raise ValueError("One group must have one constant temperature and inlet.")
        if task == "replay" and len({json.dumps([r["chamber_days"],r["chamber_ethylene_uL_L"]]) for r in group}) != 1:
            raise ValueError("Conflicting measured histories within a group.")
    return result


def predict(payload, freeze="frozen", *, allow_extrapolation=False):
    folder = (HERE / freeze).resolve()
    if folder.parent != HERE.resolve(): raise ValueError("Select a frozen model folder inside this experiment.")
    manifest = json.loads((folder / "manifest.json").read_bytes())
    assert all(sha256(Path(p)) == digest for p,digest in manifest["source_hashes"].items())
    assert manifest["protocol_sha256"] == sha256(HERE / "audits/protocol.json")
    assert manifest["amendment_sha256"] == sha256(HERE / "audits/amendment_1.json")
    assert all(version(package) == expected for package,expected in manifest["package_versions"].items())
    task = payload["task"]
    if task not in ("protocol","replay","initialized"): raise ValueError("Unknown task.")
    base_task = "protocol" if task == "initialized" else task
    model_id = base_task+"_"+payload.get("model","M0")
    entry = manifest["models"][model_id]
    assert sha256(entry["path"]) == entry["sha256"]
    model = joblib.load(entry["path"])
    rows = checked_rows(payload["rows"],base_task,allow_extrapolation)
    records = []
    if task == "initialized":
        window = float(payload.get("window_days",2.))
        if window not in (2.,4.): raise ValueError("Use one of the two frozen initialization windows.")
        if any(r["storage_day"] <= window for r in rows): raise ValueError("Only post-window rows can be predicted by the initialized task.")
        prefix = []
        for item in payload.get("prefix",[]):
            if "emission_nmol_kg_s" not in item or not item.get("observation_id"): raise ValueError("Prefix measurements require original IDs and native-unit emissions.")
            clean = {k:v for k,v in item.items() if k != "emission_nmol_kg_s"}
            checked = checked_rows([clean],"protocol",allow_extrapolation)[0]
            value = float(item["emission_nmol_kg_s"])
            if checked["storage_day"] > window or value < 0 or not np.isfinite(value): raise ValueError("Invalid or future initialization measurement.")
            prefix.append(dict(checked,**{TARGET:value}))
        for barrel in sorted({r["barrel"] for r in rows}):
            future = [r for r in rows if r["barrel"] == barrel]
            observed = [r for r in prefix if r["barrel"] == barrel]
            if not observed: raise ValueError("No eligible prefix for group "+barrel)
            if any((r["temperature_C"],r["inlet_numeric_uL_L"]) != (future[0]["temperature_C"],future[0]["inlet_numeric_uL_L"]) for r in observed):
                raise ValueError("Prefix and prediction conditions differ.")
            suffix,values,record = initialized_prediction(model,observed+future,window)
            records.extend({"observation_id":r["observation_id"],"prediction":float(value),"initialization":record} for r,value in zip(suffix,values,strict=True))
    else:
        values = model.predict(rows)
        records = [{"observation_id":r["observation_id"],"prediction":float(value)} for r,value in zip(rows,values,strict=True)]
    indexed = {r["observation_id"]:r for r in records}
    records = [indexed[r["observation_id"]] for r in rows]
    return {"task":task,"model":model_id,"unit":"nmol/kg/s","predictions":records,
            "outside_anchor_domain":any(not 5 <= r["temperature_C"] <= 20 for r in rows),
            "status":"Frozen research prediction; no independent confirmation has been completed."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--freeze",default="frozen")
    parser.add_argument("--allow-exploratory-extrapolation",action="store_true")
    args = parser.parse_args()
    result = predict(json.loads(args.input.read_bytes()),args.freeze,allow_extrapolation=args.allow_exploratory_extrapolation)
    with args.output.open("x",encoding="utf-8") as stream: json.dump(result,stream,indent=2)
