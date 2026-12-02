"""Refit one mechanistic parameter using only the current real training barrels."""

from dataclasses import dataclass
import hashlib
import json

import numpy as np
from scipy.optimize import minimize_scalar
from common import TARGET, group_names
from build_data import outlet_prefix, verified_histories
from fit_models import fit_approach
from mechanism import PUBLISHED, simulate
from augmentation import synthetic_record


def predicted_rate(row, parameters, histories):
    days, gas = histories[row["barrel_id"], row["gas_scenario"]]
    known_days, known_gas = outlet_prefix(row["storage_day"], days, gas)
    temperature = row["temperature_C"] + 273.15
    conversion = 1e-6 * 101325 / (8.314462618 * temperature)
    def chamber(day):
        return float(np.interp(day, known_days, known_gas)) * conversion
    return float(simulate([row["storage_day"]], temperature, chamber, parameters)[1][0])


def with_capacity(parameters, multiplier):
    result = list(parameters)
    result[0] *= multiplier
    return tuple(result)


def calibrate(real, histories):
    """Minimize equal-barrel physical MAE over one positive capacity multiplier."""
    assert real and all("synthetic_id" not in r for r in real)
    trials = []
    def objective(log_multiplier):
        multiplier = float(np.exp(log_multiplier))
        parameters = with_capacity(PUBLISHED, multiplier)
        predictions = [predicted_rate(r, parameters, histories) for r in real]
        errors = {b: float(np.mean([abs(value - row[TARGET]) for row, value in zip(real, predictions, strict=True)
                                   if row["barrel"] == b])) for b in group_names(real)}
        loss = float(np.mean(list(errors.values())))
        trials.append({"multiplier": multiplier, "macro_mae": loss, "barrel_mae": errors})
        return loss
    grid = np.linspace(np.log(.5), np.log(2.), 9)
    losses = [objective(value) for value in grid]
    winner = int(np.argmin(losses))
    lo, hi = grid[max(0, winner - 1)], grid[min(len(grid) - 1, winner + 1)]
    result = minimize_scalar(objective, bounds=(lo, hi), method="bounded", options={"xatol": .001, "maxiter": 40})
    if not result.success:
        raise RuntimeError(f"Capacity fit failed: {result.message}")
    best = min(trials, key=lambda row: round(row["macro_mae"], 12))
    signature = hashlib.sha256(json.dumps([(r["observation_id"], r[TARGET]) for r in real]).encode()).hexdigest()
    return {"parameters": list(with_capacity(PUBLISHED, best["multiplier"])), "best": best,
            "trials": trials, "training_barrels": group_names(real), "training_ids": [r["observation_id"] for r in real],
            "training_response_sha256": signature, "solver_success": bool(result.success),
            "near_bound": best["multiplier"] < .505 or best["multiplier"] > 1.995}


def prepare(real, method, parameters, histories, generate, weights):
    if method == "Mechanistic":
        copies = []
        for replicate, (index, factor) in enumerate(((0, .9), (0, 1.1), (2, .9), (2, 1.1)), 1):
            varied = list(parameters)
            varied[index] *= factor
            for parent in real:
                value = predicted_rate(parent, tuple(varied), histories)
                copies.append(synthetic_record(parent, method, replicate, parent["storage_day"], value, parameters=varied))
        sample_weights = weights(real, copies, .5)
    else:
        copies, sample_weights = generate(real, "replay", method)
    # Copies at the same predictors need the same mechanistic feature as their real parent.
    by_id = {r["observation_id"]: predicted_rate(r, parameters, histories) for r in real}
    measured = [dict(r, v0_causal_nmol_kg_s=by_id[r["observation_id"]]) for r in real]
    synthetic = [dict(r, v0_causal_nmol_kg_s=by_id[r["parent_observation_id"]]) for r in copies]
    return measured, synthetic, sample_weights


@dataclass
class MechanisticReference:
    parameters: tuple
    histories: dict

    def predict(self, rows):
        values = np.array([predicted_rate(r, self.parameters, self.histories) for r in rows])
        missing = np.full(len(rows), np.nan)
        return values, missing, missing.copy(), values.copy()


@dataclass
class CapacityFeatureModel:
    fitted: object
    parameters: tuple
    histories: dict

    def predict(self, rows):
        prepared = [dict(r, v0_causal_nmol_kg_s=predicted_rate(r, self.parameters, self.histories)) for r in rows]
        return self.fitted.predict(prepared)


def tune_capacity(real, inner, method, spec, seed, parameters, inner_parameters, histories, generate, weights):
    cache = {}
    for held, (training, validation) in inner.items():
        cache[held] = prepare(training, method, inner_parameters[held], histories, generate, weights)
    prepared_real, copies, sample_weights = prepare(real, method, parameters, histories, generate, weights)
    trials = []
    for settings in spec["grid"]:
        errors = {}
        for held, (training, validation) in inner.items():
            measured, synthetic, inner_weights = cache[held]
            fitted = fit_approach(measured, synthetic, inner_weights, spec, settings, seed)
            model = CapacityFeatureModel(fitted, tuple(inner_parameters[held]), histories)
            errors[held] = float(np.mean(abs(model.predict(validation)[0] - [r[TARGET] for r in validation])))
        trials.append({"settings": settings, "inner_barrel_mae": errors,
                       "inner_macro_mae": float(np.mean(list(errors.values())))})
    best = min(trials, key=lambda row: round(row["inner_macro_mae"], 12))
    fitted = fit_approach(prepared_real, copies, sample_weights, spec, best["settings"], seed)
    return CapacityFeatureModel(fitted, tuple(parameters), histories), trials, best
