"""Independently reopen models, regenerate training descendants and recompute all scores."""

from collections import defaultdict
import ast
import json
from phase4_common import HERE,TARGET,load_data,split,group_names,read_rows,write_rows,write_json,sha256,check_sources,timestamp
from methods import generate,LearnedModel,initialized_prediction
from metrics import calculate
import joblib
import numpy as np


def typed(rows):
    for row in rows:
        for key in ("observed","prediction","day","temperature_C","predicted_shape","predicted_scale","initialization_gain"):
            if key in row:row[key]=float(row[key]) if row[key]!="" else None
    return rows


def run(name,gate3=False):
    output=HERE/"results"/name;execution=json.loads((output/"execution.json").read_bytes())
    assert execution["completed"]
    predictions=typed(read_rows(output/"predictions.csv"));stored=read_rows(output/"metrics.csv")
    macro,bars=calculate(predictions)
    assert len(stored)==len(macro)
    for first,second in zip(stored,macro,strict=True):
        for key,value in second.items():
            if isinstance(value,(int,float)):np.testing.assert_allclose(float(first[key]),value,rtol=1e-12,atol=1e-12)
            elif value is None:assert first[key]==""
            else:assert first[key]==value
    primary=load_data()[0];models=json.loads((output/"models.json").read_bytes())
    score_node=next(n for n in ast.walk(ast.parse((HERE/"src/experiment.py").read_text())) if isinstance(n,ast.FunctionDef) and n.name=="score")
    current_metadata_matches=execution["source_hashes"][str(HERE/"src/experiment.py")]==sha256(HERE/"src/experiment.py")
    metadata_checks=0
    training=read_rows(output/"training_rows.csv");grouped=defaultdict(list)
    for row in training:grouped[tuple(row[k] for k in ("scope","fold","task","model","arm"))].append(row)
    model_ids=set();normalized=[];copy_controls={};baseline_matches=[];actual_fit_rows=0
    for log in models:
        assert sha256(log["path"])==log["sha256"]
        fitted=joblib.load(log["path"])
        real,test=split(primary,log["held_groups"])
        assert [r["observation_id"] for r in real]==log["training_ids"]
        blind=[{k:v for k,v in r.items() if k!=TARGET} for r in test]
        values=fitted.predict(blind)
        poisoned=[dict(r,**{TARGET:1000}) for r in test]
        np.testing.assert_array_equal(values,fitted.predict(poisoned))
        key=tuple(log[k] for k in ("scope","fold","task","model","arm"))
        own=[r for r in predictions if tuple(r[k] for k in ("scope","fold","task","model","arm"))==key]
        assert [r["observation_id"] for r in own]==[r["observation_id"] for r in test]
        np.testing.assert_array_equal([r["observed"] for r in own],[r[TARGET] for r in test])
        np.testing.assert_array_equal(values,[r["prediction"] for r in own])
        source=grouped[key];fit=log["fit"]
        if log["model"] in ("M0","M1"):
            copies=[];weights=__import__("methods").group_weights(real)
            if log["model"]=="M0":
                baseline_matches.append(key)
        else:
            copies,weights,ancestors=generate(real,log["task"],fit["method"],fit["share"])
            assert set(ancestors)<=set(log["training_ids"])
            assert fit["actual_estimator_fit_calls"][-1]["rows"]==len(real)+len(copies)
            assert fit["actual_estimator_fit_calls"][-1]["sample_weight_supplied"]
            actual_fit_rows+=len(real)+len(copies)
        assert len(source)==len(real)+len(copies)
        assert all(r["observation_id"] in log["training_ids"] for r in source)
        np.testing.assert_array_equal([float(r[TARGET]) for r in source],[r[TARGET] for r in real+copies])
        np.testing.assert_array_equal([float(r["sample_weight"]) for r in source],weights)
        forbidden={r["observation_id"] for r in test}
        assert not forbidden & {r["parent_observation_id"] for r in copies}
        for row in source:
            if row["training_status"]=="synthetic":
                assert row["synthetic_id"] not in model_ids
                model_ids.add(row["synthetic_id"])
                assert row["run_id"]==name and row["generator_run_id"] and row["harvest"]
        if log["model"] in ("M2","M3"):
            copy_controls[key]=values
        if log["model"]=="M4":
            for barrel in group_names(test):
                selected=[r for r in own if r["barrel"]==barrel]
                actual=np.array([r["observed"] for r in selected]);maximum=float(actual.max())
                shape=np.array([r["predicted_shape"] for r in selected]);scale=np.array([r["predicted_scale"] for r in selected])
                np.testing.assert_allclose(np.maximum(0,shape)*scale,[r["prediction"] for r in selected],rtol=1e-12,atol=1e-12)
                normalized.append(dict(scope=log["scope"],fold=log["fold"],task=log["task"],arm=log["arm"],barrel=barrel,
                    predicted_scale=float(scale[0]),observed_window_maximum=maximum,amplitude_error=float(scale[0]-maximum),
                    retrospective_shape_mae=float(np.mean(abs(np.maximum(0,shape)-actual/maximum))),
                    role="Post-prediction diagnostic only; observed maximum never enters prediction or selection"))
        if log["task"]=="protocol":
            for barrel in group_names(test):
                group=[r for r in test if r["barrel"]==barrel]
                for window in (2.,4.):
                    suffix,initialized,record=initialized_prediction(fitted,group,window)
                    if not record["eligible"]:continue
                    for task,expected in ((f"protocol_after_{window:g}d",fitted.predict(suffix)),(f"initialized_{window:g}d",initialized)):
                        saved=[r for r in predictions if (r["scope"],r["fold"],r["task"],r["model"],r["arm"],r["barrel"])==
                               (log["scope"],log["fold"],task,log["model"],log["arm"],barrel)]
                        assert [r["observation_id"] for r in saved]==[r["observation_id"] for r in suffix]
                        np.testing.assert_array_equal([r["prediction"] for r in saved],expected)
                        # Exercise the actual current scoring function without rerunning model fits.
                        namespace=dict(np=np,LearnedModel=LearnedModel,fitted=fitted,scope=log["scope"],fold=log["fold"],
                            task=log["task"],model_name=log["model"],arm={"name":log["arm"]},real=real,TARGET=TARGET,group_names=group_names)
                        exec(compile(ast.fix_missing_locations(ast.Module(body=[score_node],type_ignores=[])),"current score metadata","exec"),namespace)
                        current=namespace["score"](suffix,expected,task,record if task.startswith("initialized") else None)
                        if isinstance(fitted,LearnedModel):
                            np.testing.assert_allclose([max(0,r["predicted_shape"])*r["predicted_scale"] for r in current],expected,rtol=1e-12,atol=1e-12)
                            if current_metadata_matches:np.testing.assert_array_equal([r["predicted_scale"] for r in current],[r["predicted_scale"] for r in saved])
                            metadata_checks+=1
    for key,values in copy_controls.items():
        scope,fold,task,model,arm=key
        if arm.startswith("S1_"):
            np.testing.assert_allclose(values,copy_controls[scope,fold,task,model,"S0"],rtol=1e-11,atol=1e-11)
        if model=="M3":np.testing.assert_allclose(values,copy_controls[scope,fold,task,"M2",arm],rtol=1e-11,atol=1e-11)
    inner=json.loads((output/"inner_training_manifests.json").read_bytes())
    for record in inner:
        outer=next(r for r in models if all(r[k]==record[k] for k in ("scope","fold","task","model","arm")))
        allowed={r["observation_id"] for r in primary if r["barrel"] not in set(outer["held_groups"]+[record["inner_held"]])}
        assert set(record["training_ids"])==allowed and set(record["generator_calibration_ids"])<=allowed
        assert record["actual_estimator_fit_calls"][-1]["rows"]==record["real_rows"]+record["synthetic_rows"]
    write_rows(output/"shape_amplitude_diagnostics.csv",normalized)
    result=dict(passed=True,finished_utc=timestamp(),run=name,models_reopened=len(models),metric_rows_recomputed=len(macro),
        synthetic_training_rows_regenerated=len(model_ids),actual_emission_estimator_row_occurrences=actual_fit_rows,
        inner_manifests_checked=len(inner),hidden_targets_removed_or_poisoned_for_every_saved_model=True,
        unchanged_copy_and_global_scaling_controls_passed=True,all_coverage_complete=all(r["missing"]==0 for r in macro),
        current_initialization_scale_metadata_checks=metadata_checks,saved_scale_metadata_current=current_metadata_matches,
        current_experiment_source_sha256=sha256(HERE/"src/experiment.py"),
        protocol_sha256=sha256(HERE/"audits/protocol.json"),source_integrity=check_sources(),
        critique="Published calibration is same-harvest informed. Paired outer results are exploratory comparisons, not an outer-tuning loop or independent confirmation. No row-level confidence intervals are inferred.")
    write_json(output/"verification.json",result)
    if gate3:write_json(HERE/"audits/cycle_3.json",result)
    return result


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--run",required=True);parser.add_argument("--gate3",action="store_true")
    args=parser.parse_args();print(json.dumps(run(args.run,args.gate3),indent=2))
