"""Small weighted learners and partition-local Hass augmentation; no new ODE equations."""

from dataclasses import dataclass
import hashlib
import json
from unittest.mock import patch
from phase4_common import HERE,TARGET,load_data,group_names,group_weights,split,PUBLISHED
from phase3_methods import (calibrate_capacity,MechanisticModel,capacity_parameters,mechanism_values,initialized_prediction)
from common import generate as shared_generate
from fit_models import fit_approach
import joblib
import numpy as np
from sklearn.linear_model import Ridge

PROTOCOL=json.loads((HERE/"audits/protocol.json").read_bytes())
GENERATION_CACHE={}
MODEL_MAP={"M0":"Published mechanism","M1":"Training-only capacity refit","M2":"Absolute quadratic Ridge",
           "M3":"Global-scale quadratic Ridge","M4":"Shape times independently predicted amplitude"}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)).encode()).hexdigest()


def options(task):
    result=[dict(name="S0",method="Real only",share=0.)]
    result += [dict(name=f"S1_share_{share:g}",method="Repeat x8",share=share) for share in (.1,.5,.8)]
    result += [dict(name=f"S2_{fraction}_share_{share:g}",method=f"Gaussian {fraction}% x8",share=share)
               for fraction in (2,5) for share in (.1,.5,.8)]
    result.append(dict(name="S2_inner_selected",method="selected",share=None))
    if task=="replay":result += [dict(name=f"S3_share_{share:g}",method="Train-calibrated mechanism",share=share) for share in (.1,.5,.8)]
    return result


def generate(real,task,method,share):
    ids=[r["observation_id"] for r in real]
    if len(ids)!=len(set(ids)) or any("synthetic_id" in r for r in real):raise ValueError("Generate only from unique real partition rows")
    if any(r["unit"]!="nmol/kg/s" or r["barrel"] not in ("T02","T03","T05","T06","T08") for r in real):
        raise ValueError("This generator is restricted to the verified Hass primary development domain")
    if method!="Train-calibrated mechanism":
        copies,weights=shared_generate(real,task,method,share=share)
        calibration_ids=[]
    else:
        if task!="replay":raise ValueError("Mechanistic training scenarios are replay-only in this protocol")
        key=fingerprint([task,[(r["observation_id"],r[TARGET]) for r in real]])
        if key not in GENERATION_CACHE:
            fitted=calibrate_capacity(real,task,0.)
            center=list(capacity_parameters(fitted["multiplier"])); generated=[]
            for case,(index,factor) in enumerate(((0,.9),(0,1.1),(2,.9),(2,1.1)),1):
                parameters=center.copy();parameters[index]*=factor
                values=mechanism_values(real,parameters,task)
                for parent,value in zip(real,values,strict=True):
                    generated.append(dict(parent,**{TARGET:float(value)},parent_observation_id=parent["observation_id"],
                        parent_barrel=parent["barrel"],parent_day=parent["storage_day"],parent_emission=parent[TARGET],
                        augmentation_method=method,replicate=case,seed=None,data_origin="mechanistic_simulation",
                        generator_parameters=json.dumps(parameters),generator_calibration_ids=json.dumps(ids),
                        deterministic_case=case,synthetic_id=f"mechanistic:{case}:{parent['observation_id']}"))
            GENERATION_CACHE[key]=generated
        copies=[dict(r) for r in GENERATION_CACHE[key]]
        from adapter import weights as parent_weights
        weights=parent_weights(real,copies,share)
        calibration_ids=ids
    parents={r["observation_id"]:r for r in real}
    mass={k:0. for k in parents}
    for row,weight in zip(real+copies,weights,strict=True):
        parent=row.get("parent_observation_id",row["observation_id"])
        if parent not in parents:raise AssertionError("Synthetic parent outside permitted training partition")
        source=parents[parent]
        assert row["barrel"]==source["barrel"] and row["harvest"]==source["harvest"]
        assert row["temperature_C"]==source["temperature_C"] and row["storage_day"]==source["storage_day"]
        assert row["unit"]=="nmol/kg/s" and np.isfinite(row[TARGET]) and row[TARGET]>=0
        mass[parent]+=float(weight)
    for row,expected in zip(real,group_weights(real),strict=True):np.testing.assert_allclose(mass[row["observation_id"]],expected,rtol=1e-12,atol=1e-14)
    assert set(calibration_ids)<=set(parents)
    return copies,weights,calibration_ids


@dataclass
class LearnedModel:
    fitted: object
    def predict(self,rows):return self.fitted.predict(rows)[0]


def fit_once(real,task,model_name,method,share,alpha):
    copies,weights,calibration_ids=generate(real,task,method,share)
    spec=dict(family="ridge",task=task,quadratic=True,compress_copies=False,
              approach={"M2":"A absolute","M3":"B1 global","M4":"B2 shape ridge"}[model_name])
    if model_name=="M4":spec["amplitude"]="ridge"
    actual_calls=[];original_fit=Ridge.fit
    def traced_fit(estimator,x,y,*args,**kwargs):
        sample=kwargs.get("sample_weight")
        actual_calls.append(dict(rows=len(y),columns=np.asarray(x).shape[1],sample_weight_supplied=sample is not None,
            sample_weight_sum=float(np.sum(sample)) if sample is not None else None,
            input_sha256=fingerprint([np.asarray(x).tolist(),np.asarray(y).tolist(),np.asarray(sample).tolist() if sample is not None else None])))
        return original_fit(estimator,x,y,*args,**kwargs)
    with patch.object(Ridge,"fit",traced_fit):
        fitted=fit_approach(real,copies,weights,spec,{"alpha":alpha},20261114)
    # The last call is the emission learner; the optional amplitude fit uses real groups only.
    assert actual_calls[-1]["rows"]==len(real)+len(copies) and actual_calls[-1]["sample_weight_supplied"]
    if model_name=="M4":assert actual_calls[0]["rows"]==len(group_names(real))
    evidence=dict(method=method,share=share,alpha=alpha,training_ids=[r["observation_id"] for r in real],
        training_barrels=group_names(real),real_rows=len(real),synthetic_rows=len(copies),
        generator_calibration_ids=calibration_ids,real_weight=float(weights[:len(real)].sum()),synthetic_weight=float(weights[len(real):].sum()),
        actual_estimator_fit_calls=actual_calls,combined_training_sha256=fingerprint([[r["observation_id"],r[TARGET],r.get("synthetic_id")] for r in real+copies]),
        preprocessing_sha256=joblib.hash(fitted.scaler),training_scales=fitted.training_scales,global_scale=fitted.global_scale)
    return LearnedModel(fitted),evidence,copies,weights


def fit(real,task,model_name,arm):
    if model_name=="M0":return MechanisticModel(task),dict(selected="published",real_rows=len(real),synthetic_rows=0),[],group_weights(real),[]
    if model_name=="M1":
        calibration=calibrate_capacity(real,task,0.)
        return MechanisticModel(task,calibration["multiplier"]),dict(selected=calibration["multiplier"],calibration=calibration,real_rows=len(real),synthetic_rows=0),[],group_weights(real),[]
    candidates=[arm] if arm["method"]!="selected" else [a for a in options(task) if a["name"].startswith("S2_") and a["method"]!="selected"]
    trials=[];manifests=[]
    for choice in candidates:
        for alpha in PROTOCOL["ridge_alphas"]:
            errors={}
            for held in group_names(real):
                training,validation=split(real,[held])
                fitted,evidence,_,_=fit_once(training,task,model_name,choice["method"],choice["share"],alpha)
                assert not set(evidence["training_ids"]) & {r["observation_id"] for r in validation}
                predicted=fitted.predict([{k:v for k,v in r.items() if k!=TARGET} for r in validation])
                errors[held]=float(np.mean(abs(predicted-[r[TARGET] for r in validation])))
                manifests.append(dict(evidence,inner_held=held))
            trials.append(dict(method=choice["method"],share=choice["share"],alpha=alpha,errors=errors,macro_mae=float(np.mean(list(errors.values())))))
    best=min(trials,key=lambda r:round(r["macro_mae"],12))
    model,evidence,copies,weights=fit_once(real,task,model_name,best["method"],best["share"],best["alpha"])
    return model,dict(evidence,selected=best,inner_trials=trials),copies,weights,manifests
