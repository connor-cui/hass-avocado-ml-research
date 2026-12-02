"""Reopen fits, rebuild scores and challenge the saved experimental lineage."""

import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path

from phase3_common import (HERE, TARGET, check_preservation, generate, group_names, group_weights, load_data,
                           read_table, sha256, split, write_json)
from phase3_methods import choose_guarded, initialized_prediction, capacity_parameters, mechanism_values
from run_phase3 import generation_manifest, model_hashes
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify(name, *, gate3=False):
    folder = HERE / "results" / name
    primary = load_data()[0]
    by_id = {r["observation_id"]:r for r in primary}
    rows,metrics = read_table(folder / "predictions.csv"),read_table(folder / "macro.csv")
    logs = json.loads((folder / "models.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert execution["completed"] and execution["method_hashes"] == model_hashes()
    assert execution["protocol_sha256"] == sha256(HERE / "audits/protocol.json")
    assert all(sha256(Path(p)) == v for p,v in execution["input_hashes"].items())
    grouped = defaultdict(lambda:defaultdict(list))
    predicted = {}
    for r in rows:
        original = by_id[r["observation_id"]]
        assert float(r["observed"]) == original[TARGET] and float(r["day"]) == original["storage_day"]
        assert r["barrel"] == original["barrel"] and float(r["temperature_C"]) == original["assay_temperature_C"]
        assert r["unit"] == "nmol/kg/s" and r["target_is_real"] == "True"
        key = r["scope"],r["task"],r["model"],r["synthetic_method"]
        grouped[key][r["barrel"]].append(float(r["prediction"])-float(r["observed"]))
        token = (*key,r["fold"],r["observation_id"])
        assert token not in predicted
        predicted[token] = float(r["prediction"])
    for score in metrics:
        key = tuple(score[k] for k in ("scope","task","model","synthetic_method"))
        groups = grouped[key]
        count,barrels = (10,2) if key[1].endswith("2d") else ((21,5) if key[1].endswith("4d") else (30,5))
        assert sum(map(len,groups.values())) == count and len(groups) == barrels
        assert int(score["missing"]) == 0
        for field,calculate in (("mae",lambda v:np.mean(np.abs(v))),
                                ("rmse",lambda v:np.sqrt(np.mean(np.square(v)))),("bias",lambda v:np.mean(v))):
            np.testing.assert_allclose(float(score["macro_"+field]),np.mean([calculate(v) for v in groups.values()]),atol=1e-12)
        np.testing.assert_allclose(float(score["worst_barrel_mae"]),max(np.mean(np.abs(v)) for v in groups.values()),atol=1e-12)
    initialization_checks = 0
    with threadpool_limits(limits=1):
        for log in logs:
            test = [r for r in primary if (r["barrel"] == log["fold"] if log["scope"] == "barrel_holdout"
                    else r["temperature_C"] == float(log["fold"].split("_")[-1]))]
            real = [r for r in primary if r["observation_id"] not in {v["observation_id"] for v in test}]
            assert group_names(real) == log["training_barrels"] and [r["observation_id"] for r in real] == log["training_ids"]
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            blind = [{k:v for k,v in r.items() if k != TARGET} for r in test]
            values = model.predict(blind)
            prefix = log["scope"],log["task"],log["model"],log["synthetic_method"],log["fold"]
            np.testing.assert_array_equal(values,[predicted[(*prefix,r["observation_id"])] for r in test])
            if log["model"] == "M1":
                calibration = log["fit"]["calibration"]
                assert calibration["training_ids"] == log["training_ids"]
                training_values = mechanism_values(real,capacity_parameters(model.multiplier),log["task"])
                error = np.mean([np.mean([abs(v-r[TARGET]) for r,v in zip(real,training_values,strict=True) if r["barrel"] == b]) for b in group_names(real)])
                np.testing.assert_allclose(error,calibration["best"]["macro_mae"],atol=1e-12)
            if log["model"] in ("M2","M3"):
                assert choose_guarded(log["fit"]["inner_trials"])["setting"] == log["fit"]["selected"]
            if log["model"] == "N2":
                assert set(model.fitted.training_scales) == set(group_names(real))
                assert model.fitted.training_scales == {b:max(r[TARGET] for r in real if r["barrel"] == b) for b in group_names(real)}
            if log["task"] == "protocol":
                for b in group_names(test):
                    own = [r for r in test if r["barrel"] == b]
                    for window in (2.,4.):
                        suffix,values,record = initialized_prediction(model,own,window)
                        if not record["eligible"]: continue
                        key = log["scope"],f"initialized_{window:g}d",log["model"],log["synthetic_method"],log["fold"]
                        np.testing.assert_array_equal(values,[predicted[(*key,r["observation_id"])] for r in suffix])
                        altered = [dict(r,**{TARGET:1e8}) if r["storage_day"] > window else r for r in own]
                        _,second,another = initialized_prediction(model,altered,window)
                        np.testing.assert_array_equal(values,second)
                        assert record == another
                        matched = log["scope"],f"protocol_after_{window:g}d",log["model"],log["synthetic_method"],log["fold"]
                        assert {r["observation_id"] for r in suffix} == {r["observation_id"] for r in rows
                            if (r["scope"],r["task"],r["model"],r["synthetic_method"],r["fold"],r["barrel"]) == (*matched,b)}
                        initialization_checks += 1
    for token,value in predicted.items():
        scope,task,model,method,fold,ident = token
        if method == "Repeat x8": np.testing.assert_allclose(value,predicted[scope,task,model,"Real only",fold,ident],atol=1e-10)
        if model == "N1": np.testing.assert_allclose(value,predicted[scope,task,"N0",method,fold,ident],atol=1e-10)
    manifests = json.loads((folder / "generation_manifests.json").read_bytes())
    for saved in manifests:
        training = [r for r in primary if r["observation_id"] in saved["training_ids"]]
        assert generation_manifest(training,saved["task"],saved["method"],saved["scope"],saved["fold"],saved["inner_validation_barrel"]) == saved
        copies,weights = generate(training,saved["task"],saved["method"])
        mass = defaultdict(float)
        for row,w in zip(training+copies,weights,strict=True): mass[row["observation_id"]] += w
        for row,w in zip(training,group_weights(training),strict=True): np.testing.assert_allclose(mass[row["observation_id"]],w,rtol=1e-12)
    result = {"passed":True,"run":name,"finished_local":datetime.now().astimezone().isoformat(),
              "models_reopened":len(logs),"metric_rows_recomputed":len(metrics),"generation_manifests_regenerated":len(manifests),
              "initialized_suffix_hidden_target_checks":initialization_checks,"numerical_failures":0,
              "method_hashes":model_hashes(),"protocol_sha256":sha256(HERE / "audits/protocol.json"),
              "protected_files_unchanged":check_preservation()}
    write_json(folder / "verification.json",result)
    if gate3:
        review = json.loads((HERE / "audits/review_findings.json").read_bytes())
        assert review["passed"]
        policy = json.loads((HERE / "results/policies_preliminary/verification.json").read_bytes())
        assert policy["passed"] and policy["policy_sha256"] == sha256(HERE / "src/support_policy.py")
        assert policy["amendment_sha256"] == sha256(HERE / "audits/amendment_1.json")
        write_json(HERE / "audits/gate_3.json",dict(result,review_sha256=sha256(HERE / "audits/review_findings.json"),
            support_policy_sha256=policy["policy_sha256"],amendment_1_sha256=policy["amendment_sha256"],
            critique="A training-group guard does not guarantee protection at an unseen temperature. Report every outer deterioration and preserve M0 as a separate reference."))
    print(json.dumps({k:v for k,v in result.items() if k != "method_hashes"},indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",required=True)
    parser.add_argument("--gate3",action="store_true")
    args = parser.parse_args()
    verify(args.run,gate3=args.gate3)
