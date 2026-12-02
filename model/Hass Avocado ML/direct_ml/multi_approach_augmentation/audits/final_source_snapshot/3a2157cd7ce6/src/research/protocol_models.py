"""Protocol-only learners that treat air controls as a category, not an exact gas reading."""

from dataclasses import dataclass

from common import TARGET, fit_scale, group_weights
from fit_models import compress_locations
from learners import make_estimator
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
import numpy as np


def design(rows, quadratic):
    result = []
    for row in rows:
        label = row["inlet_label_uL_L"]
        if label not in ("<0.05", "1", "10"):
            raise ValueError(f"Unverified protocol category: {label}")
        day = row["storage_day"]
        # Air is the reference category. Neither indicator asserts an exact air concentration.
        values = [day, row["temperature_C"], float(label == "1"), float(label == "10")]
        if quadratic:
            values.append((day / 10.) ** 2)
        result.append(values)
    return np.array(result, dtype=float)


@dataclass
class ProtocolModel:
    family: str
    quadratic: bool
    scaler: object
    estimator: object
    center: float
    spread: float
    settings: dict

    def predict(self, rows):
        values = design(rows, self.quadratic)
        if self.scaler is not None:
            values = self.scaler.transform(values)
        raw = self.estimator.predict(values) * self.spread + self.center
        assert np.isfinite(raw).all()
        missing = np.full(len(rows), np.nan)
        return np.maximum(0, raw), missing, missing.copy(), raw


def fit_protocol(real, copies, weights, specification, settings, seed):
    quadratic = specification.get("quadratic", False)
    x = design(real + copies, quadratic)
    y = np.array([r[TARGET] for r in real + copies])
    assert np.isfinite(y).all() and np.all(y >= 0)
    family = specification["family"]
    scaler, center, spread = None, 0., 1.
    base = group_weights(real)
    if family in ("linear", "ridge", "gp"):
        scaler = fit_scale(x[:len(real)], base)
        x = scaler.transform(x)
    if family == "gp":
        center = float(np.average(y[:len(real)], weights=base))
        spread = float(np.sqrt(np.average((y[:len(real)] - center) ** 2, weights=base))) or 1.
        x, y, mass = compress_locations(x, (y - center) / spread, weights)
        kernel = Matern(length_scale=settings["length"], length_scale_bounds="fixed", nu=2.5)
        estimator = GaussianProcessRegressor(kernel=kernel, alpha=settings["noise"] / mass, optimizer=None,
                                             normalize_y=False, random_state=seed).fit(x, y)
    else:
        if family in ("linear", "ridge"):
            x, y, weights = compress_locations(x, y, weights)
        estimator = make_estimator(family, settings, seed).fit(x, y, sample_weight=weights)
    return ProtocolModel(family, quadratic, scaler, estimator, center, spread, settings)
