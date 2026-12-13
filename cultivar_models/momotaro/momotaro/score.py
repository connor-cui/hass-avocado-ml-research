"""Cold- and warm-start predictions and scores for the model and the SITAR-type comparator (protocol sections 8-9).

AI-written (Claude), 2026-12-10.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

from . import model as M
from . import sitar as SI
from .data import C_LOG
from model.ailsa_craig.baseline_aligned import shape  # the parent's centred log(y + 0.1) RMSE, unchanged

TURNING_OFFSET = 1.0          # turning start = t_br + 1 d (sensitivities 0 and 2)


def shared_f0(res, spec):
    """A3's shared absolute f0; under the per-series f0 sensitivity, the weighted mean logit f0 of the A3 series."""
    p = res["params"]
    if not spec.per_series_f0:
        return float(expit(p["f0:A3"]))
    keys = [k for k in p if k.startswith("f0:A3")]
    w = np.array([res["weights"][k[3:]] for k in keys])
    return float(expit(np.sum(w * np.array([p[k] for k in keys])) / w.sum()))


def t_start_for(start, sitar_fit, temp_c, offset=TURNING_OFFSET):
    if start == "mature_green":
        return 0.0
    tb = SI.t_breaker(sitar_fit, temp_c)
    return tb if start == "breaker" else tb + offset


def model_cold(res, spec, times, temp_c, t_start):
    """Model cold start: development trajectory at temp_c from A3's shared f0 (QSS C at day 0), state at t_start,
    lab scale 1. Returns (prediction, f at t_start, C at t_start)."""
    p = res["params"]
    th, kc, ea = np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"]
    f0 = shared_f0(res, spec)
    if t_start > 0:
        f, c = M.state_at(t_start, th, kc, ea, f0, temp_c, kdiff25=spec.kdiff25)
    else:
        f, c = f0, M.qss_c(f0, temp_c, th, kc, ea, kdiff25=spec.kdiff25)
    y = M.efflux_from_state(times, f, c, th, kc, ea, temp_c, kdiff25=spec.kdiff25)
    return y, f, c


def logrmse(y, pred):
    return float(np.sqrt(np.mean((np.log(y + C_LOG) - np.log(np.clip(pred, 0, None) + C_LOG)) ** 2)))


def model_warm(res, spec, ext, temp_c, t_start, n_fit=2):
    """Warm start: logit f at external day 0 ~ N(cold value, 0.5^2), log lab scale ~ N(0, 1), C reset to QSS at f;
    fitted on the first n_fit points with residual SD sqrt(sigma^2 + sd_dig^2); score = log RMSE on the rest."""
    p = res["params"]
    th, kc, ea = np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"]
    sig2 = np.exp(2 * p["log_sigma"])
    _, f_cold, _ = model_cold(res, spec, ext["t"][:1], temp_c, t_start)
    lf0 = float(logit(np.clip(f_cold, 1e-9, 1 - 1e-9)))
    t, z, d = ext["t"], ext["z"], ext["sd_dig"]

    def pred(u, tt):
        f = float(expit(u[0]))
        c = M.qss_c(f, temp_c, th, kc, ea, kdiff25=spec.kdiff25)
        return M.efflux_from_state(tt, f, c, th, kc, ea, temp_c, log_scale=u[1], kdiff25=spec.kdiff25)

    def nlp(u):
        try:
            r = z[:n_fit] - np.log(pred(u, t[:n_fit]) + C_LOG)
        except (RuntimeError, ValueError):
            return 1e10
        sd2 = sig2 + d[:n_fit] ** 2
        return float(np.sum(0.5 * r ** 2 / sd2) + 0.5 * ((u[0] - lf0) / 0.5) ** 2 + 0.5 * u[1] ** 2)

    best = min((minimize(nlp, x0, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 4000})
                for x0 in ([lf0, 0.0], [lf0 + 0.5, 0.0], [lf0 - 0.5, 0.0])), key=lambda r: r.fun)
    yhat = pred(best.x, t)
    return logrmse(ext["y"][n_fit:], yhat[n_fit:]), yhat, best.x


def sitar_warm(sfit, ext, temp_c, t_start, n_fit=2):
    """Comparator warm start: time shift (prior centred on t_start, SD 5 d) and log size (prior N(0, 1)), residual
    SD sqrt(s^2 + sd_dig^2); score = log RMSE on points n_fit + 1 onward."""
    t, z, d = ext["t"], ext["z"], ext["sd_dig"]
    s2 = sfit["s"] ** 2

    def zhat(u, tt):
        return u[1] + SI.mean_log(sfit, u[0] + tt, temp_c)

    def nlp(u):
        r = z[:n_fit] - zhat(u, t[:n_fit])
        return float(np.sum(0.5 * r ** 2 / (s2 + d[:n_fit] ** 2)) + 0.5 * ((u[0] - t_start) / 5.0) ** 2
                     + 0.5 * u[1] ** 2)

    best = min((minimize(nlp, x0, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 4000})
                for x0 in ([t_start, 0.0], [t_start + 2, 0.0], [t_start - 2, 0.0])), key=lambda r: r.fun)
    yhat = np.exp(zhat(best.x, t)) - C_LOG
    return logrmse(ext["y"][n_fit:], yhat[n_fit:]), yhat, best.x


def classify(d, margin):
    return "better" if d < -margin else ("worse" if d > margin else "no clear difference")
