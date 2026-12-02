"""Small corrections around the verified mechanism, with training-only selection."""

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json

from phase3_common import (HERE, TARGET, PUBLISHED, generate, group_names, group_weights,
                           split, verified_histories, simulate, INITIAL_EFFLUX)
from fit_models import fit_approach, compress_locations
from learners import fit_scale
import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.linear_model import Ridge

PROTOCOL = json.loads((HERE / "audits/protocol.json").read_bytes())
HISTORIES = verified_histories()
FIT_CACHE = {}


def mechanism_values(rows, parameters, task, histories=HISTORIES):
    result = np.empty(len(rows))
    # Each barrel has one forcing curve; solving all its requested days together is faster.
    for barrel in group_names(rows):
        indices = [i for i, row in enumerate(rows) if row["barrel"] == barrel]
        selected = [rows[i] for i in indices]
        first = selected[0]
        temperature = first["temperature_C"] + 273.15
        assert all(r["temperature_C"] == first["temperature_C"] and r["inlet_numeric_uL_L"] == first["inlet_numeric_uL_L"] for r in selected)
        if any(r.get("temperature_schedule") and any(float(p[1]) != r["temperature_C"] for p in r["temperature_schedule"]) for r in selected):
            raise ValueError("Nonconstant-temperature schedules require a separate verified adapter.")
        conversion = 1e-6 * 101325 / (8.314462618 * temperature)
        if task == "protocol":
            chamber = lambda day: first["inlet_numeric_uL_L"] * conversion
        elif task == "replay":
            if "chamber_days" in first:
                days, gas = np.asarray(first["chamber_days"], float), np.asarray(first["chamber_ethylene_uL_L"], float)
            else:
                days, gas = histories[first["barrel_id"], first["gas_scenario"]]
            if (not len(days) or days[0] != 0 or len(days) != len(gas) or np.any(np.diff(days) <= 0)
                or not np.isfinite(gas).all() or np.any(gas < 0)):
                raise ValueError("Invalid measured chamber history.")
            def chamber(day):
                if not days[0] <= day <= days[-1]: raise ValueError("Replay outside measured history.")
                return float(np.interp(day, days, gas)) * conversion
        else: raise ValueError(task)
        times = sorted({float(r["storage_day"]) for r in selected})
        if min(times) < 0: raise ValueError("Negative storage day.")
        if max(times) == 0:
            predicted = {0.: INITIAL_EFFLUX}
        else:
            _, values = simulate(times, temperature, chamber, tuple(parameters))
            predicted = dict(zip(times, values, strict=True))
        for i in indices: result[i] = predicted[float(rows[i]["storage_day"])]
    return result


def capacity_parameters(multiplier):
    return (PUBLISHED[0] * multiplier, *PUBLISHED[1:])


def calibrate_capacity(real, task, penalty):
    assert all("synthetic_id" not in row for row in real)
    key = hashlib.sha256(json.dumps([task,penalty,[(r["observation_id"],r[TARGET]) for r in real]]).encode()).hexdigest()
    if key in FIT_CACHE: return FIT_CACHE[key]
    scale = max(.001, float(np.mean([np.mean([r[TARGET] for r in real if r["barrel"] == b]) for b in group_names(real)])))
    trials = []
    def objective(log_capacity):
        multiplier = float(np.exp(log_capacity))
        values = mechanism_values(real, capacity_parameters(multiplier), task)
        errors = {b: float(np.mean([abs(v-r[TARGET]) for r,v in zip(real,values,strict=True) if r["barrel"] == b])) for b in group_names(real)}
        mae = float(np.mean(list(errors.values())))
        loss = mae / scale + penalty * float(log_capacity) ** 2
        trials.append({"multiplier":multiplier,"macro_mae":mae,"penalized_loss":loss,"barrel_mae":errors})
        return loss
    grid = np.linspace(np.log(.5),np.log(2.),9)
    losses = [objective(value) for value in grid]
    winner = int(np.argmin(losses))
    lo,hi = grid[max(0,winner-1)],grid[min(8,winner+1)]
    optimized = minimize_scalar(objective,bounds=(lo,hi),method="bounded",options={"xatol":.001,"maxiter":40})
    if not optimized.success: raise RuntimeError(optimized.message)
    best = min(trials,key=lambda r:round(r["penalized_loss"],12))
    result = {"multiplier":best["multiplier"],"penalty":penalty,"training_barrels":group_names(real),
              "training_ids":[r["observation_id"] for r in real],"training_scale":scale,"best":best,"trials":trials}
    FIT_CACHE[key] = result
    return result


@dataclass
class MechanisticModel:
    task: str
    multiplier: float = 1.

    def predict(self, rows):
        return mechanism_values(rows,capacity_parameters(self.multiplier),self.task)


def residual_inputs(rows, baseline):
    return np.column_stack((baseline,np.log1p([r["storage_day"] for r in rows]),
                            [r["temperature_C"] for r in rows],np.log1p([r["inlet_numeric_uL_L"] for r in rows])))


@dataclass
class ResidualModel:
    task: str
    scaler: object
    estimator: object
    alpha: float

    def predict(self, rows):
        baseline = mechanism_values(rows,PUBLISHED,self.task)
        correction = self.estimator.predict(self.scaler.transform(residual_inputs(rows,baseline)))
        # This design bound protects the mechanism from an unrestricted residual layer.
        correction = np.clip(correction,-.25*baseline,.25*baseline)
        return baseline + correction


def fit_residual(real, task, method, alpha):
    copies, weights = generate(real,task,method)
    rows = real + copies
    baseline = mechanism_values(rows,PUBLISHED,task)
    x = residual_inputs(rows,baseline)
    scaler = fit_scale(x[:len(real)],group_weights(real))
    x = scaler.transform(x)
    target = np.array([r[TARGET] for r in rows])-baseline
    x,target,mass = compress_locations(x,target,weights)
    estimator = Ridge(alpha=alpha).fit(x,target,sample_weight=mass)
    return ResidualModel(task,scaler,estimator,alpha)


def error_by_group(model, rows):
    values = model.predict(rows)
    return {b:float(np.mean([abs(v-r[TARGET]) for r,v in zip(rows,values,strict=True) if r["barrel"] == b])) for b in group_names(rows)}


def choose_guarded(trials):
    baseline = next(t for t in trials if t["setting"] == "identity")
    threshold = float(np.mean(list(baseline["tolerances"].values())))
    eligible = [t for t in trials if t["setting"] != "identity"
                and t["macro_mae"] < baseline["macro_mae"]-threshold
                and all(t["errors"][b] <= baseline["errors"][b]+baseline["tolerances"][b] for b in baseline["errors"])]
    return min(eligible,key=lambda t:round(t["macro_mae"],12)) if eligible else baseline


def fit_guarded(real, task, name, method):
    candidates = ["identity",*PROTOCOL["tuning"]["capacity_penalties"]] if name == "M2" else ["identity",*PROTOCOL["tuning"]["residual_alphas"]]
    trials = []
    for setting in candidates:
        errors,tolerances = {},{}
        for held in group_names(real):
            training,validation = split(real,(held,))
            if setting == "identity": model = MechanisticModel(task)
            elif name == "M2": model = MechanisticModel(task,calibrate_capacity(training,task,setting)["multiplier"])
            else: model = fit_residual(training,task,method,setting)
            errors.update(error_by_group(model,validation))
            tolerances[held] = float(np.mean([r["trace_tolerance_nmol_kg_s"] for r in validation]))
        trials.append({"setting":setting,"errors":errors,"tolerances":tolerances,"macro_mae":float(np.mean(list(errors.values())))})
    best = choose_guarded(trials)
    setting = best["setting"]
    if setting == "identity": model = MechanisticModel(task)
    elif name == "M2": model = MechanisticModel(task,calibrate_capacity(real,task,setting)["multiplier"])
    else: model = fit_residual(real,task,method,setting)
    return model,{"selected":setting,"inner_trials":trials,"identity_selected":setting == "identity"}


@dataclass
class NormalizedModel:
    fitted: object

    def predict(self,rows):
        return self.fitted.predict(rows)[0]


def fit_normalized(real, task, name, method):
    approach = {"N0":"A absolute","N1":"B1 global","N2":"B2 shape ridge"}[name]
    specification = {"family":"ridge","task":task,"approach":approach,"quadratic":True}
    if name == "N2": specification["amplitude"] = "ridge"
    trials = []
    for alpha in PROTOCOL["tuning"]["ridge_alphas"]:
        errors = {}
        for held in group_names(real):
            training,validation = split(real,(held,))
            copies,weights = generate(training,task,method)
            fitted = fit_approach(training,copies,weights,specification,{"alpha":alpha},20261111)
            errors[held] = float(np.mean(abs(fitted.predict(validation)[0]-[r[TARGET] for r in validation])))
        trials.append({"alpha":alpha,"errors":errors,"macro_mae":float(np.mean(list(errors.values())))})
    best = min(trials,key=lambda r:round(r["macro_mae"],12))
    copies,weights = generate(real,task,method)
    fitted = fit_approach(real,copies,weights,specification,{"alpha":best["alpha"]},20261111)
    return NormalizedModel(fitted),{"selected":best["alpha"],"inner_trials":trials}


def fit_model(real, task, name, method):
    if name == "M0": return MechanisticModel(task),{"selected":"published"}
    if name == "M1":
        calibrated = calibrate_capacity(real,task,0.)
        return MechanisticModel(task,calibrated["multiplier"]),{"selected":calibrated["multiplier"],"calibration":calibrated}
    if name in ("M2","M3"): return fit_guarded(real,task,name,method)
    return fit_normalized(real,task,name,method)


def initialized_prediction(model, test, window):
    prefix = [r for r in test if r["storage_day"] <= window]
    suffix = [r for r in test if r["storage_day"] > window]
    if not prefix: return [],[],{"eligible":False,"reason":"No measured outcome within the declared initialization window"}
    if not suffix: return [],[],{"eligible":False,"reason":"No original observation after the initialization window"}
    predicted = model.predict(prefix)
    denominator = float(np.sum(predicted ** 2))
    if denominator <= 1e-16:
        gain,status = 1.,"unidentifiable baseline; unchanged protocol fallback"
    else:
        ratio = float(np.dot(predicted,[r[TARGET] for r in prefix])) / denominator
        gain = float(np.clip((ratio+1.)/2.,.5,2.))
        status = "regularized one-scale initialization"
    return suffix,model.predict(suffix)*gain,{"eligible":True,"gain":gain,"status":status,
        "prefix_ids":[r["observation_id"] for r in prefix],"suffix_ids":[r["observation_id"] for r in suffix]}
