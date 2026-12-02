"""Run the frozen models on untouched real groups, then save every comparison."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from time import perf_counter

from phase3_common import (HERE, PREVIOUS, TARGET, check_preservation, generate, group_names, load_data,
                           sha256, split, summarize, write_json, write_table)
from phase3_methods import FIT_CACHE, fit_model, initialized_prediction
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

NAMES = ("M0","M1","M2","M3","N0","N1","N2")
METHODS = ("Real only","Repeat x8","Gaussian 5% x8")


def model_hashes():
    files = [Path(__file__), HERE / "src/phase3_common.py", HERE / "src/phase3_methods.py",
             PREVIOUS / "src/fit_models.py", PREVIOUS / "src/common.py",
             PREVIOUS.parent / "src/learners.py", PREVIOUS.parent / "synthetic_augmentation/refinement_20261111/adapter.py",
             PREVIOUS.parent / "synthetic_augmentation/refinement_20261111/gaussian_kernel.py"]
    return {str(p):sha256(p) for p in files}


def folds(primary):
    result = [("barrel_holdout",name,(name,)) for name in group_names(primary)]
    result += [("temperature_holdout",f"temperature_{t:g}",tuple(group_names([r for r in primary if r["temperature_C"] == t]))) for t in (5.,10.,20.)]
    return result


def generation_manifest(real,task,method,scope,fold,inner=""):
    copies,weights = generate(real,task,method)
    return {"scope":scope,"fold":fold,"task":task,"method":method,"inner_validation_barrel":inner,
            "training_barrels":group_names(real),"training_ids":[r["observation_id"] for r in real],
            "real_rows":len(real),"synthetic_rows":len(copies),"weight_sum":float(weights.sum()),
            "parent_ids":sorted({r["parent_observation_id"] for r in copies}),
            "generated_sha256":__import__("hashlib").sha256(json.dumps(copies,sort_keys=True).encode()).hexdigest()}


def run(name, *, final=False):
    destination = (HERE / "results" / name).resolve()
    if destination.parent != (HERE / "results").resolve(): raise ValueError("Choose a fresh local run name.")
    destination.mkdir()
    models = HERE / "models" / name
    models.mkdir()
    primary,_,_,_,inputs,_ = load_data()
    protocol_hash = sha256(HERE / "audits/protocol.json")
    gate = json.loads((HERE / "audits/gate_2.json").read_bytes())
    assert gate["passed"] and gate["protocol_sha256"] == protocol_hash
    for file in (HERE / "src/phase3_common.py",HERE / "src/phase3_methods.py"):
        assert gate["source_hashes"][str(file)] == sha256(file)
    if final:
        third = json.loads((HERE / "audits/gate_3.json").read_bytes())
        assert third["passed"] and third["method_hashes"] == model_hashes()
    protected = check_preservation()
    started,stamp = perf_counter(),datetime.now().astimezone().isoformat()
    locks = model_hashes()
    rows,logs,manifests,exports,initialization = [],[],[],[],[]
    with threadpool_limits(limits=1):
        # Finish the unchanged-copy control before the perturbed copies are examined.
        for method_index,method in enumerate(METHODS):
            for scope,fold,held in folds(primary):
                real,test = split(primary,held)
                for task in ("protocol","replay"):
                    copies,weights = generate(real,task,method)
                    manifests.append(generation_manifest(real,task,method,scope,fold))
                    manifests.extend(generation_manifest(split(real,(h,))[0],task,method,scope,fold,h) for h in group_names(real))
                    exports.extend(dict(r,scope=scope,fold=fold,task=task,weight=float(w))
                                   for r,w in zip(copies,weights[len(real):],strict=True))
                    for model_name in NAMES:
                        model,fit_log = fit_model(real,task,model_name,method)
                        code = ("S0","S1","S2")[method_index]
                        path = models / f"{scope}_{fold}_{task}_{model_name}_{code}.joblib"
                        joblib.dump(model,path)
                        values = model.predict(test)
                        blind = [{k:v for k,v in r.items() if k != TARGET} for r in test]
                        np.testing.assert_array_equal(values,joblib.load(path).predict(blind))
                        assert np.isfinite(values).all() and np.all(values >= 0)
                        def scored(source,predictions,task_label,details=None):
                            extra = details or {}
                            return [{"scope":scope,"fold":fold,"task":task_label,"model":model_name,"synthetic_method":method,
                                     "barrel":r["barrel"],"observation_id":r["observation_id"],"temperature_C":r["temperature_C"],
                                     "day":r["storage_day"],"unit":"nmol/kg/s","observed":r[TARGET],"prediction":float(v),
                                     "training_barrels":",".join(group_names(real)),"target_is_real":True,
                                     "initialization_gain":extra.get("gain"),"initialization_status":extra.get("status")}
                                    for r,v in zip(source,predictions,strict=True)]
                        rows.extend(scored(test,values,task))
                        if task == "protocol":
                            for barrel in group_names(test):
                                own = [r for r in test if r["barrel"] == barrel]
                                for window in (2.,4.):
                                    suffix,prediction,record = initialized_prediction(model,own,window)
                                    initialization.append(dict(record,scope=scope,fold=fold,barrel=barrel,model=model_name,synthetic_method=method,window_days=window))
                                    if record["eligible"]:
                                        rows.extend(scored(suffix,model.predict(suffix),f"protocol_after_{window:g}d"))
                                        rows.extend(scored(suffix,prediction,f"initialized_{window:g}d",record))
                        logs.append({"scope":scope,"fold":fold,"task":task,"model":model_name,"synthetic_method":method,
                                     "training_barrels":group_names(real),"training_ids":[r["observation_id"] for r in real],
                                     "path":str(path),"sha256":sha256(path),"fit":fit_log})
                write_json(destination / "checkpoint.json", {"current_method":method,"completed_through":[scope,fold],
                    "models_saved":len(logs),"source_hashes":locks,"protocol_sha256":protocol_hash,"unfinished":True})
                print(f"{method}: {scope} {fold} complete",flush=True)
            if method == "Repeat x8":
                before = {(r["scope"],r["fold"],r["task"],r["model"],r["observation_id"]):r["prediction"] for r in rows if r["synthetic_method"] == "Real only"}
                for row in rows:
                    if row["synthetic_method"] == method:
                        np.testing.assert_allclose(row["prediction"],before[row["scope"],row["fold"],row["task"],row["model"],row["observation_id"]],atol=1e-10,rtol=1e-10)
    macro,per_barrel = summarize(rows)
    for filename,table in (("predictions.csv",rows),("macro.csv",macro),("per_barrel.csv",per_barrel),("synthetic_training_rows.csv",exports)):
        write_table(destination / filename,table)
    write_json(destination / "models.json",logs)
    write_json(destination / "generation_manifests.json",manifests)
    write_json(destination / "initialization.json",initialization)
    write_json(destination / "calibration_cache.json",FIT_CACHE)
    assert locks == model_hashes()
    write_json(destination / "execution.json", {"completed":True,"final_after_gate3":final,"started_local":stamp,
        "finished_local":datetime.now().astimezone().isoformat(),"elapsed_seconds":perf_counter()-started,
        "command":[sys.executable,*sys.argv],"method_hashes":locks,"input_hashes":inputs,"protocol_sha256":protocol_hash,
        "outer_fit_objects":len(logs),"synthetic_outer_training_rows":len(exports),"generation_manifests":len(manifests),
        "numerical_failures":0,"protected_files_unchanged":check_preservation(),
        "initialization_note":"Eligibility follows the fixed clock window; missing prefixes are recorded, and paired protocol comparisons use the same suffix IDs."})
    print(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",required=True)
    parser.add_argument("--final",action="store_true")
    args = parser.parse_args()
    run(args.run,final=args.final)
