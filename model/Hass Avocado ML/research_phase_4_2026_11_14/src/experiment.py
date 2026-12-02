"""Run a finite, predeclared group-held-out campaign using actual weighted synthetic fits."""

import json
from time import perf_counter
from pathlib import Path
from phase4_common import HERE,TARGET,load_data,split,group_names,read_rows,write_json,write_rows,sha256,check_sources,timestamp
from methods import MODEL_MAP,options,fit,LearnedModel,initialized_prediction,fingerprint
from metrics import calculate
from run_phase3 import folds
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def run(name):
    if Path(name).name!=name or name in (".",".."):raise ValueError("Use a new local run name")
    check_sources();gate=json.loads((HERE/"audits/cycle_2.json").read_bytes())
    assert gate["passed"] and gate["protocol_sha256"]==sha256(HERE/"audits/protocol.json")
    assert all(sha256(path)==expected for path,expected in gate["method_hashes"].items())
    if name=="final":
        third=json.loads((HERE/"audits/cycle_3.json").read_bytes())
        assert third["passed"] and third["current_experiment_source_sha256"]==sha256(Path(__file__))
    output=HERE/"results"/name;output.mkdir()
    model_folder=HERE/"models"/name;model_folder.mkdir()
    primary=load_data()[0];predictions=[];logs=[];manifests=[];training=[];prefixes=[]
    started=perf_counter();source_hashes={str(p):sha256(p) for p in HERE.joinpath("src").glob("*.py")}
    with threadpool_limits(limits=1):
        for scope,fold,held in folds(primary):
            real,test=split(primary,held);blind=[{k:v for k,v in r.items() if k!=TARGET} for r in test]
            for task in ("protocol","replay"):
                cases=[(m,dict(name="S0",method="Real only",share=0.)) for m in ("M0","M1")]
                cases += [(m,arm) for arm in options(task) for m in ("M2","M3","M4")]
                for model_name,arm in cases:
                    fitted,evidence,copies,weights,inner=fit(real,task,model_name,arm)
                    path=model_folder/f"{scope}_{fold}_{task}_{model_name}_{arm['name']}.joblib"
                    joblib.dump(fitted,path);values=fitted.predict(blind)
                    np.testing.assert_array_equal(values,joblib.load(path).predict(blind))
                    assert np.isfinite(values).all() and np.all(values>=0)
                    def score(rows,values,task_label,details=None):
                        details=details or {};components=(None,None)
                        if isinstance(fitted,LearnedModel):components=fitted.fitted.components(rows)
                        return [dict(scope=scope,fold=fold,task=task_label,model=model_name,arm=arm["name"],barrel=r["barrel"],
                            observation_id=r["observation_id"],day=r["storage_day"],temperature_C=r["temperature_C"],unit="nmol/kg/s",
                            observed=r[TARGET],prediction=float(value),target_is_real=True,
                            predicted_shape=float(components[0][i]) if components[0] is not None else None,
                            predicted_scale=float(components[1][i])*details.get("gain",1.) if components[1] is not None else None,
                            initialization_gain=details.get("gain"),training_barrels=",".join(group_names(real)))
                            for i,(r,value) in enumerate(zip(rows,values,strict=True))]
                    predictions.extend(score(test,values,task))
                    if task=="protocol":
                        for barrel in group_names(test):
                            own=[r for r in test if r["barrel"]==barrel]
                            for window in (2.,4.):
                                suffix,initialized,record=initialized_prediction(fitted,own,window)
                                prefixes.append(dict(record,scope=scope,fold=fold,model=model_name,arm=arm["name"],barrel=barrel,window=window))
                                if record["eligible"]:
                                    predictions.extend(score(suffix,fitted.predict(suffix),f"protocol_after_{window:g}d"))
                                    predictions.extend(score(suffix,initialized,f"initialized_{window:g}d",record))
                    context=dict(scope=scope,fold=fold,task=task,model=model_name,arm=arm["name"])
                    for manifest in inner:manifests.append(dict(context,**manifest))
                    for row,weight in zip(real+copies,weights,strict=True):
                        exported=dict(row)
                        if "synthetic_id" in row:
                            exported["synthetic_id"]=f"{name}/{scope}/{fold}/{task}/{model_name}/{arm['name']}/{row['synthetic_id']}"
                        training.append(dict(exported,**context,run_id=name,sample_weight=float(weight),
                            training_status="synthetic" if "synthetic_id" in row else "measured",
                            generator_run_id=f"{name}/{scope}/{fold}/{task}/{arm['name']}",
                            fit_role="emission estimator" if model_name in ("M2","M3","M4") else "mechanism fixed/calibrated on real only"))
                    logs.append(dict(context,path=str(path),sha256=sha256(path),training_ids=[r["observation_id"] for r in real],
                        training_groups=group_names(real),held_groups=list(held),fit=evidence))
            write_json(output/"checkpoint.json",dict(completed_through=[scope,fold],models=len(logs),unfinished=True))
            print(scope,fold,"complete",len(logs),flush=True)
    macro,per_barrel=calculate(predictions)
    write_rows(output/"predictions.csv",predictions);write_rows(output/"metrics.csv",macro)
    write_rows(output/"per_barrel.csv",per_barrel);write_rows(output/"training_rows.csv",training)
    write_json(output/"models.json",logs);write_json(output/"inner_training_manifests.json",manifests)
    write_json(output/"initialization.json",prefixes)
    assert all(sha256(path)==expected for path,expected in source_hashes.items())
    write_json(output/"execution.json",dict(completed=True,finished_utc=timestamp(),elapsed_seconds=perf_counter()-started,
        model_configurations=len(logs),scored_rows=len(predictions),training_row_occurrences=len(training),
        synthetic_training_row_occurrences=sum(r["training_status"]=="synthetic" for r in training),
        source_hashes=source_hashes,protocol_sha256=sha256(HERE/"audits/protocol.json"),source_integrity=check_sources(),
        numeric_failures=0,note="Counts repeat across models and folds; synthetic copies do not add independent barrels or harvests."))
    print(output)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--run",required=True)
    run(parser.parse_args().run)
