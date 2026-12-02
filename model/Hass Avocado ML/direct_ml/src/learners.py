"""Fit small direct regressors using one explicit feature set at a time."""

from dataclasses import dataclass

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, RBF, WhiteKernel
from sklearn.linear_model import LinearRegression, Ridge
from xgboost import XGBRegressor

TARGET = "target_nmol_kg_s"


def group_names(rows):
    return sorted({row["barrel"] for row in rows})


def group_weights(rows):
    groups = np.array([row["barrel"] for row in rows])
    names, counts = np.unique(groups, return_counts=True)
    sizes = dict(zip(names, counts))
    return np.array([len(rows) / len(names) / sizes[group] for group in groups])


def design(rows, columns, quadratic):
    x = np.array([[row[k] for k in columns] for row in rows], dtype=float)
    if not np.isfinite(x).all():
        raise ValueError(f"Missing or nonfinite model inputs in {columns}")
    if quadratic:
        x = np.column_stack((x, (x[:, 0] / 10) ** 2))
    return x


@dataclass
class Scale:
    center: np.ndarray
    spread: np.ndarray

    def transform(self, x):
        return (x - self.center) / self.spread


def fit_scale(x, weights):
    # Center before taking the second moment. A constant feature gets unit scale.
    center = np.average(x, axis=0, weights=weights)
    constant = np.ptp(x, axis=0) == 0
    center[constant] = x[0, constant]
    spread = np.sqrt(np.average((x - center) ** 2, axis=0, weights=weights))
    spread[constant] = 1
    return Scale(center, spread)


def make_estimator(family, settings, seed):
    if family == "linear":
        return LinearRegression()
    if family == "ridge":
        return Ridge(**settings)
    if family == "forest":
        return RandomForestRegressor(**settings, random_state=seed, n_jobs=1)
    if family == "boost":
        return XGBRegressor(**settings, objective="reg:squarederror", tree_method="hist", subsample=1,
                            reg_alpha=0, n_jobs=1, random_state=seed, verbosity=0)
    if family == "gp":
        length = settings["length"]
        signal = (Matern(length_scale=length, nu=2.5, length_scale_bounds="fixed")
                  if settings["kernel"] == "matern" else RBF(length, length_scale_bounds="fixed"))
        noise = WhiteKernel(settings["noise"], noise_level_bounds="fixed")
        return GaussianProcessRegressor(kernel=signal + noise, alpha=1e-8, optimizer=None, normalize_y=True,
                                        random_state=seed)
    raise ValueError(f"Unknown estimator family {family}")


@dataclass
class DirectFit:
    spec: dict
    settings: dict
    target_scale: float
    scaler: object
    estimator: object

    def raw_rate(self, values):
        if self.spec.get("log_target"):
            return self.target_scale * np.expm1(values)
        return values

    def predict(self, rows):
        family = self.spec["family"]
        lower = upper = np.full(len(rows), np.nan)
        if family == "mean":
            raw = np.full(len(rows), self.estimator)
        elif family == "time":
            days = [row["storage_day"] for row in rows]
            raw = np.mean([np.interp(days, times, values) for times, values in self.estimator], axis=0)
        else:
            x = design(rows, self.spec["columns"], self.spec.get("quadratic"))
            if self.scaler is not None:
                x = self.scaler.transform(x)
            if family == "gp":
                center, std = self.estimator.predict(x, return_std=True)
                raw = self.raw_rate(center)
                # WhiteKernel includes new-observation noise in these pointwise intervals.
                lower = np.maximum(0, self.raw_rate(center - 1.6448536269514722 * std))
                upper = np.maximum(0, self.raw_rate(center + 1.6448536269514722 * std))
            else:
                raw = self.raw_rate(self.estimator.predict(x))
        if not np.isfinite(raw).all():
            raise ValueError("A model produced nonfinite rates.")
        if family == "gp" and (not np.isfinite(lower).all() or not np.isfinite(upper).all() or np.any(lower > upper)):
            raise ValueError("A Gaussian Process produced an invalid interval.")
        return np.maximum(0, raw), lower, upper, raw


def fit(rows, spec, settings, config):
    family = spec["family"]
    target = np.array([row[TARGET] for row in rows], dtype=float)
    assert np.isfinite(target).all() and np.all(target >= 0)
    weights = group_weights(rows)
    scaler = None
    if family == "mean":
        estimator = float(np.average(target, weights=weights))
    elif family == "time":
        estimator = []
        for name in group_names(rows):
            ordered = sorted((r["storage_day"], r[TARGET]) for r in rows if r["barrel"] == name)
            times, values = np.array(ordered).T
            assert np.all(np.diff(times) > 0)
            estimator.append((times, values))
    else:
        x = design(rows, spec["columns"], spec.get("quadratic"))
        if family in ("linear", "ridge", "gp"):
            scaler = fit_scale(x, weights)
            x = scaler.transform(x)
        if spec.get("log_target"):
            target = np.log1p(target / config["target_scale_nmol_kg_s"])
        estimator = make_estimator(family, settings, config["seed"])
        if family == "gp":
            estimator.fit(x, target)
        else:
            estimator.fit(x, target, sample_weight=weights)
    return DirectFit(spec, settings, config["target_scale_nmol_kg_s"], scaler, estimator)
