"""Fit absolute rates or a relative curve with a separately predicted scale."""

from dataclasses import dataclass

from common import TARGET, fit_scale, group_names, group_weights
import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from sklearn.linear_model import Ridge
from learners import make_estimator


def features(rows, task, *, quadratic=False, thermal=False, mechanism=False, extra_columns=()):
    days = np.array([r["storage_day"] for r in rows], dtype=float)
    temperature = np.array([r["temperature_C"] for r in rows], dtype=float)
    if thermal:
        # The published climacteric activation energy maps a day to its equivalent at 20 degrees Celsius.
        days = days * np.exp(59000 / 8.314 * (1 / 293.15 - 1 / (temperature + 273.15)))
    columns = [days, temperature, [r["inlet_numeric_uL_L"] for r in rows]]
    if task == "replay":
        columns.append([r["outlet_last_uL_L"] for r in rows])
    if mechanism:
        if task != "replay":
            raise ValueError("The causal mechanistic feature requires measured-input replay.")
        columns.append([r["v0_causal_nmol_kg_s"] for r in rows])
    if quadratic:
        columns.append((days / 10) ** 2)
    columns.extend([r[name] for r in rows] for name in extra_columns)
    x = np.column_stack(columns).astype(float)
    if not np.isfinite(x).all():
        raise ValueError("Missing/nonfinite predictors; check time and forcing compatibility.")
    return x


def barrel_scales(real, statistic="max"):
    # This is the maximum within each training observation window, not an assumed biological peak.
    if statistic not in ("max", "mean"):
        raise ValueError("Use a training-window maximum or arithmetic mean.")
    summary = max if statistic == "max" else np.mean
    result = {b: float(summary([r[TARGET] for r in real if r["barrel"] == b])) for b in group_names(real)}
    if any(not np.isfinite(v) or v <= 0 for v in result.values()):
        raise ValueError("Each training curve needs a positive observed-window scale.")
    return result


def amplitude_features(rows, extra_columns=()):
    # These two protocol fields are known before observing the new fruit's response curve.
    return np.array([[r["temperature_C"], np.log1p(r["inlet_numeric_uL_L"]),
                      *[r[name] for name in extra_columns]] for r in rows])


def fit_amplitude(real, scales, method, penalty, extra_columns=()):
    if method not in ("mean", "median", "ridge"):
        raise ValueError("Unknown amplitude estimator.")
    representatives = [next(r for r in real if r["barrel"] == b) for b in sorted(scales)]
    target = np.array([scales[r["barrel"]] for r in representatives])
    if method in ("mean", "median"):
        return {"mean": float(np.mean(target) if method == "mean" else np.median(target))}
    x = amplitude_features(representatives, extra_columns)
    scaler = fit_scale(x, np.ones(len(x)))
    model = Ridge(alpha=penalty).fit(scaler.transform(x), np.log(target))
    return {"model": model, "scaler": scaler, "extra_columns": extra_columns}


def predict_amplitude(fitted, rows):
    if "mean" in fitted:
        return np.full(len(rows), fitted["mean"])
    logged = fitted["model"].predict(fitted["scaler"].transform(amplitude_features(rows, fitted.get("extra_columns", ()))))
    values = np.exp(logged)
    if not np.isfinite(values).all() or np.any(values <= 0):
        raise ValueError("The amplitude model returned an invalid scale.")
    return values


def compress_locations(x, target, weights):
    # Identical predictors need only their weighted mean target and summed weight.
    used = weights > 0
    x, target, weights = x[used], target[used], weights[used]
    locations, indices = np.unique(x, axis=0, return_inverse=True)
    mass = np.bincount(indices, weights=weights)
    average = np.bincount(indices, weights=weights * target) / mass
    return locations, average, mass


@dataclass
class FittedApproach:
    specification: dict
    settings: dict
    scaler: object
    estimator: object
    global_scale: float
    amplitude: dict | None
    training_scales: dict
    target_center: float = 0.
    target_spread: float = 1.

    def components(self, rows):
        spec = self.specification
        x = features(rows, spec["task"], quadratic=spec.get("quadratic", False),
                     thermal=spec.get("thermal", False), mechanism=spec.get("mechanism", False),
                     extra_columns=spec.get("extra_columns", ()))
        if self.scaler is not None:
            x = self.scaler.transform(x)
        shape = self.estimator.predict(x) * self.target_spread + self.target_center
        scale = predict_amplitude(self.amplitude, rows) if self.amplitude is not None else np.full(len(rows), self.global_scale)
        return shape, scale

    def predict(self, rows):
        # Prediction reads predictors only. It never requests a test-barrel maximum or response value.
        shape, scale = self.components(rows)
        raw = shape * scale
        if not np.isfinite(raw).all():
            raise ValueError("A prediction is nonfinite.")
        missing = np.full(len(rows), np.nan)
        return np.maximum(0, raw), missing, missing.copy(), raw


def fit_approach(real, synthetic, weights, spec, settings, seed):
    rows = real + synthetic
    y = np.array([r[TARGET] for r in rows])
    base_weights = group_weights(real)
    if np.any(y < 0) or not np.isfinite(y).all():
        raise ValueError("Training rates must be finite and nonnegative.")
    training_scales, amplitude = {}, None
    global_scale = 1.
    if spec["approach"] == "B1 global":
        global_scale = float(np.sqrt(np.average(np.array([r[TARGET] for r in real]) ** 2, weights=base_weights)))
        if global_scale <= 0:
            raise ValueError("Training-only global scale is zero.")
        y = y / global_scale
    elif spec["approach"].startswith(("B2", "B3")):
        training_scales = barrel_scales(real, spec.get("scale_statistic", "max"))
        y = y / np.array([training_scales[r["barrel"]] for r in rows])
        amplitude = fit_amplitude(real, training_scales, spec["amplitude"], settings.get("amplitude_penalty", 10),
                                  spec.get("amplitude_columns", ()))

    x = features(rows, spec["task"], quadratic=spec.get("quadratic", False),
                 thermal=spec.get("thermal", False), mechanism=spec.get("mechanism", False),
                 extra_columns=spec.get("extra_columns", ()))
    scaler = None
    family = spec["family"]
    if family in ("linear", "ridge", "gp"):
        scaler = fit_scale(x[:len(real)], base_weights)
        x = scaler.transform(x)
    estimator_settings = {k: v for k, v in settings.items() if k != "amplitude_penalty"}
    center, spread = 0., 1.
    if family == "gp":
        # Keep normalization anchored to real training rows as the number of copies changes.
        center = float(np.average(y[:len(real)], weights=base_weights))
        spread = float(np.sqrt(np.average((y[:len(real)] - center) ** 2, weights=base_weights))) or 1.
        target = (y - center) / spread
        locations, average, mass = compress_locations(x, target, weights)
        kernel = Matern(length_scale=settings["length"], length_scale_bounds="fixed", nu=2.5)
        estimator = GaussianProcessRegressor(kernel=kernel, alpha=settings["noise"] / mass,
                                             normalize_y=False, optimizer=None, random_state=seed)
        estimator.fit(locations, average)
    else:
        if family in ("linear", "ridge") and spec.get("compress_copies", True):
            # With squared-error loss, this preserves the fit and avoids solving over repeated rows.
            x, y, weights = compress_locations(x, y, weights)
        estimator = make_estimator(family, estimator_settings, seed)
        estimator.fit(x, y, sample_weight=weights)
    return FittedApproach(spec, settings, scaler, estimator, global_scale, amplitude, training_scales, center, spread)


def specifications(config, task, phase):
    families = {"Linear": {"family": "linear", "grid": [{}]},
                "Ridge": config["core"]["Ridge"],
                "Ridge quadratic": config["core"]["Ridge quadratic"],
                "XGBoost": config["core"]["XGBoost"],
                "Gaussian Process": {"family": "gp", "grid": [{"length": l, "noise": n}
                    for l, n in ((1.6, .20), (1.6, .08), (.8, .20))]}}
    approaches = {"A absolute": {}}
    if phase in ("B", "C", "final"):
        approaches.update({"B1 global": {}, "B2 shape mean": {"amplitude": "mean"},
                           "B2 shape ridge": {"amplitude": "ridge"},
                           "B3 thermal shape": {"amplitude": "ridge", "thermal": True}})
    if phase == "final":
        approaches.update({"B2 mean scale": {"amplitude": "ridge", "scale_statistic": "mean"},
                           "B2 median amplitude": {"amplitude": "median"}})
    output = {}
    for approach, extra in approaches.items():
        for name, family in families.items():
            if approach in ("B2 mean scale", "B2 median amplitude") and name != "Ridge quadratic":
                continue
            if approach != "A absolute" and name not in ("Ridge quadratic", "Gaussian Process", "XGBoost"):
                continue
            if approach == "B1 global" and name != "Ridge quadratic":
                continue
            spec = dict(family, approach=approach, task=task, **extra)
            if name == "Ridge quadratic":
                spec["quadratic"] = True
            output[f"{approach} / {name}"] = spec
    if phase in ("C", "final") and task == "replay":
        output["C mechanistic feature / Ridge"] = dict(families["Ridge"], approach="C mechanistic feature",
                                                        task=task, mechanism=True)
    return output
