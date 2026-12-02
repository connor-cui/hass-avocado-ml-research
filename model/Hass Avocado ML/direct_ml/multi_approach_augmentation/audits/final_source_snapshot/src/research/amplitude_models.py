"""A separate amplitude predictor composed with the frozen relative-curve learner."""

from dataclasses import dataclass

import numpy as np
from common import fit_scale, group_names
from sklearn.linear_model import Ridge


def amplitude_inputs(rows, include_dose):
    columns = [[r["temperature_C"] for r in rows]]
    if include_dose:
        columns.append([np.log1p(r["inlet_numeric_uL_L"]) for r in rows])
    return np.column_stack(columns)


@dataclass
class RefinedShapeModel:
    relative_model: object
    include_dose: bool
    amplitude_scaler: object
    amplitude_estimator: object
    amplitude_penalty: float

    def components(self, rows):
        relative, _ = self.relative_model.components(rows)
        inputs = self.amplitude_scaler.transform(amplitude_inputs(rows, self.include_dose))
        scale = np.exp(self.amplitude_estimator.predict(inputs))
        if not np.isfinite(scale).all() or np.any(scale <= 0):
            raise ValueError("Invalid predicted amplitude.")
        return relative, scale

    def predict(self, rows):
        relative, scale = self.components(rows)
        raw = relative * scale
        if not np.isfinite(raw).all():
            raise ValueError("Invalid reconstructed emission.")
        missing = np.full(len(rows), np.nan)
        return np.maximum(0, raw), missing, missing.copy(), raw


def fit_amplitude(relative_model, real, include_dose, penalty):
    representatives = [next(r for r in real if r["barrel"] == name) for name in group_names(real)]
    # Each training curve contributes one scale. Synthetic copies do not create new scale labels.
    target = np.log([relative_model.training_scales[r["barrel"]] for r in representatives])
    inputs = amplitude_inputs(representatives, include_dose)
    scaler = fit_scale(inputs, np.ones(len(inputs)))
    estimator = Ridge(alpha=penalty).fit(scaler.transform(inputs), target)
    return RefinedShapeModel(relative_model, include_dose, scaler, estimator, penalty)
