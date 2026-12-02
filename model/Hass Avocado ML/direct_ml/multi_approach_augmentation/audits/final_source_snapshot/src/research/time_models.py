"""Small time-basis alternatives that leave the measured emission scale intact."""

from dataclasses import dataclass

import numpy as np
from common import TARGET
from fit_models import fit_approach

INTERACTIONS = ("time_temperature", "time_log_dose", "squared_time_temperature", "squared_time_log_dose")


def time_inputs(rows, basis):
    if basis != "time interactions":
        return rows
    result = []
    for row in rows:
        time = row["storage_day"] / 10.
        temperature = (row["temperature_C"] - 10.) / 10.
        dose = np.log1p(row["inlet_numeric_uL_L"])
        # Products let time's slope and curvature differ with the known treatment.
        # These fixed units only keep the numbers small; training still fits its own scaler.
        values = (time * temperature, time * dose, time ** 2 * temperature, time ** 2 * dose)
        result.append(dict(row, **dict(zip(INTERACTIONS, values, strict=True))))
    return result


@dataclass
class TimeBasisModel:
    fitted: object
    basis: str

    def predict(self, rows):
        return self.fitted.predict(time_inputs(rows, self.basis))

    def components(self, rows):
        return self.fitted.components(time_inputs(rows, self.basis))


def fit_time(real, copies, weights, original_spec, settings, seed, basis):
    if basis not in ("ordinary quadratic", "thermal quadratic", "time interactions"):
        raise ValueError("Unknown time representation.")
    spec = dict(original_spec, thermal=basis == "thermal quadratic")
    if basis == "time interactions":
        spec["extra_columns"] = INTERACTIONS
    fitted = fit_approach(time_inputs(real, basis), time_inputs(copies, basis), weights, spec, settings, seed)
    assert fitted.global_scale == 1. and fitted.amplitude is None and not fitted.training_scales
    return TimeBasisModel(fitted, basis)


def tune_time(real, copies, weights, inner, spec, seed, basis):
    trials = []
    for settings in spec["grid"]:
        errors = {}
        for held, (training, synthetic, inner_weights, validation) in inner.items():
            model = fit_time(training, synthetic, inner_weights, spec, settings, seed, basis)
            errors[held] = float(np.mean(np.abs(model.predict(validation)[0] - [r[TARGET] for r in validation])))
        trials.append({"settings": settings, "inner_barrel_mae": errors,
                       "inner_macro_mae": float(np.mean(list(errors.values())))})
    best = min(trials, key=lambda trial: round(trial["inner_macro_mae"], 12))
    return fit_time(real, copies, weights, spec, best["settings"], seed, basis), trials, best
