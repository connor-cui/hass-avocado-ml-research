
"""Bounded output correction for the Hass mechanistic efflux prediction."""

import numpy as np


def features(base_efflux, days, rate_scale):
    return np.column_stack((np.log1p(base_efflux / rate_scale), days))


def predict(model, base_efflux, days, *, temperature, inlet, flow):
    """Return corrected efflux and a flag showing where training supports it."""
    base = np.asarray(base_efflux, dtype=float)
    days = np.asarray(days, dtype=float)
    if (base.ndim != 1 or days.shape != base.shape or not np.isfinite(base).all()
            or not np.isfinite(days).all() or np.any(base < 0) or np.any(days < 0)):
        raise ValueError("Use aligned, finite and nonnegative efflux and storage days.")

    scale = model["rate_scale"]
    x = features(base, days, scale)
    support = model["support"]
    protocol_ok = (flow in support["flows"] and inlet in support["inlets"]
                   and support["temperature"][0] <= temperature <= support["temperature"][1])
    # The hull keeps the combination of predicted emission and day inside the training cloud.
    hull = np.asarray(support["hull"])
    supported = np.zeros(len(base), dtype=bool)
    if protocol_ok and hull.size:
        supported = np.all(x @ hull[:, :2].T + hull[:, 2] <= 1e-10, axis=1)
    result = base.copy()
    if model["kind"] == "zero" or not supported.any():
        return result, supported

    coefficients = np.asarray(model["coefficients"])
    correction = np.full(len(base), coefficients[0])
    if model["kind"] == "ridge":
        scaled = (x - model["center"]) / model["spread"]
        correction += scaled @ coefficients[1:]
    correction = np.clip(correction, -model["cap"], model["cap"])
    active = supported & (correction != 0)
    result[active] = scale * np.expm1(np.maximum(0, x[active, 0] + correction[active]))
    if not np.isfinite(result).all():
        raise ValueError("Residual correction returned nonfinite efflux.")
    return result, supported

