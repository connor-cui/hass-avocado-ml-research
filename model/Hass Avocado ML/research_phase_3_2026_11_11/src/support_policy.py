"""Keep the original mechanism when a correction lacks temperature support."""

import argparse
from dataclasses import dataclass
from datetime import datetime
import json

from phase3_common import HERE, TARGET, check_preservation, group_names, load_data, sha256, split, summarize, write_json, write_table
from phase3_methods import MechanisticModel, initialized_prediction
import joblib
import numpy as np


@dataclass
class SupportedCorrection:
    correction: object
    task: str
    training_temperatures: tuple

    def predict(self, rows):
        values = self.correction.predict(rows)
        outside = [i for i,r in enumerate(rows) if not min(self.training_temperatures) <= r["temperature_C"] <= max(self.training_temperatures)]
        if outside:
            # Keeping V0 avoids extrapolating a learned correction. It does not validate V0 beyond 5–20 C.
            fallback = MechanisticModel(self.task).predict([rows[i] for i in outside])
            values[np.array(outside)] = fallback
        return values


def run(source_name, destination_name):
    primary = load_data()[0]
    source = HERE / "results" / source_name
    execution = json.loads((source / "execution.json").read_bytes())
    logs = json.loads((source / "models.json").read_bytes())
    destination = HERE / "results" / destination_name
    destination.mkdir()
    models = HERE / "models" / destination_name
    models.mkdir()
    rows,records = [],[]
    for log in logs:
        if log["model"] not in ("M2","M3"): continue
        training = [r for r in primary if r["observation_id"] in log["training_ids"]]
        test = [r for r in primary if (r["barrel"] == log["fold"] if log["scope"] == "barrel_holdout" else r["temperature_C"] == float(log["fold"].split("_")[-1]))]
        assert set(group_names(training)).isdisjoint(group_names(test))
        base = joblib.load(log["path"])
        assert sha256(log["path"]) == log["sha256"]
        temperatures = tuple(sorted({r["temperature_C"] for r in training}))
        model = SupportedCorrection(base,log["task"],temperatures)
        name = log["model"] + "_supported"
        path = models / (name+"_"+__import__("hashlib").sha256(log["path"].encode()).hexdigest()[:14]+".joblib")
        joblib.dump(model,path)
        def score(source_rows,predictions,task,details=None):
            details = details or {}
            return [{"scope":log["scope"],"fold":log["fold"],"task":task,"model":name,"synthetic_method":log["synthetic_method"],
                     "barrel":r["barrel"],"observation_id":r["observation_id"],"temperature_C":r["temperature_C"],"day":r["storage_day"],
                     "observed":r[TARGET],"prediction":float(v),"unit":"nmol/kg/s","target_is_real":True,
                     "outside_correction_temperature_support":not min(temperatures) <= r["temperature_C"] <= max(temperatures),
                     "initialization_gain":details.get("gain"),"initialization_status":details.get("status")}
                    for r,v in zip(source_rows,predictions,strict=True)]
        blind = [{k:v for k,v in r.items() if k != TARGET} for r in test]
        first = model.predict(test)
        np.testing.assert_array_equal(first,joblib.load(path).predict(blind))
        reference = MechanisticModel(log["task"]).predict(test)
        corrected = base.predict(test)
        for i,row in enumerate(test):
            outside = not min(temperatures) <= row["temperature_C"] <= max(temperatures)
            assert first[i] == (reference[i] if outside else corrected[i])
        rows.extend(score(test,first,log["task"]))
        if log["task"] == "protocol":
            altered = [dict(r,outlet_last_uL_L=1e9,chamber_days=[0,30],chamber_ethylene_uL_L=[1e9,1e9]) for r in test]
            np.testing.assert_array_equal(first,model.predict(altered))
            for barrel in group_names(test):
                own = [r for r in test if r["barrel"] == barrel]
                for window in (2.,4.):
                    suffix,prediction,record = initialized_prediction(model,own,window)
                    if record["eligible"]:
                        rows.extend(score(suffix,model.predict(suffix),f"protocol_after_{window:g}d"))
                        rows.extend(score(suffix,prediction,f"initialized_{window:g}d",record))
                        changed = [dict(r,**{TARGET:1e12}) if r["storage_day"] > window else r for r in own]
                        np.testing.assert_array_equal(prediction,initialized_prediction(model,changed,window)[1])
        records.append({**log,"base_path":log["path"],"base_sha256":log["sha256"],"model":name,"path":str(path),"sha256":sha256(path),
                        "training_temperatures":temperatures,"policy":"Use M0 outside the correction's training-temperature interval"})
    macro,by_barrel = summarize(rows)
    write_table(destination / "predictions.csv",rows)
    write_table(destination / "macro.csv",macro)
    write_table(destination / "per_barrel.csv",by_barrel)
    write_json(destination / "models.json",records)
    write_json(destination / "verification.json",{"passed":True,"model_wrappers_reopened":len(records),"base_models_refitted":0,
        "source_run":source_name,"source_execution_sha256":sha256(source / "execution.json"),"policy_sha256":sha256(__file__),
        "amendment_sha256":sha256(HERE / "audits/amendment_1.json"),"protected_files_unchanged":check_preservation(),
        "timestamp_local":datetime.now().astimezone().isoformat(),
        "limit":"This policy preserves the anchor outside correction support. It is not evidence of new-temperature or new-harvest validity."})
    print(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",required=True)
    parser.add_argument("--run",required=True)
    args = parser.parse_args()
    run(args.source,args.run)
