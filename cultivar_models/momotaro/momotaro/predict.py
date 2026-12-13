"""New-lot predictive distribution of the efflux peak day (added 2026-12-13; sensitivity output, not part of the
frozen protocol). AI-written (Claude).

Why: near the 15 C take-off threshold a point forecast of a new lot's peak day is not meaningful (evaluation report
8c). The output is mixed, as the population-prediction literature recommends (research note new_lot_prediction.md):
the chance that the lot peaks within the horizon, then quantiles of the peak day among lots that do.

A new lot draws its random effects from their fitted distributions (lt ~ N(0, tau^2), logit-f0 offset ~ N(0, s_f^2)
around the chosen f0 group, lag ~ N(0, delta^2) days) for each parameter set supplied. Pass several parameter sets
(e.g. profile or bootstrap draws) to include parameter uncertainty; one set gives the between-lot part only.
"""
from __future__ import annotations

import numpy as np
from scipy.special import expit

from . import model as M

HORIZON = 120.0
DT = 0.05


def peak_status(p, temp_c, logit_f0, lt=0.0, sh=0.0, horizon=HORIZON, kdiff25=M.KDIFF25):
    """(peak day, status) of efflux on the lot's clock max(t exp(lt) + sh, 0). status: 'peak' (interior maximum
    within the horizon), 'no_peak' (still rising or flat at the horizon: no take-off yet), 'past_peak' (maximum at
    day 0: the lot was already past its peak), 'solver_fail'. The day is NaN unless status is 'peak'."""
    t = np.arange(0.0, horizon, DT)
    tc = np.clip(t * np.exp(lt) + sh, 0.0, None)
    try:
        y = M.efflux(tc, np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], float(expit(logit_f0)),
                     temp_c, log_scale=0.0, kdiff25=kdiff25)
    except Exception:
        return float("nan"), "solver_fail"
    if not np.all(np.isfinite(y)):
        return float("nan"), "solver_fail"
    i = int(np.argmax(y))
    if 0 < i < t.size - 1:
        return float(t[i]), "peak"
    return float("nan"), ("past_peak" if i == 0 and y[0] > y[-1] else "no_peak")


def peak_day(p, temp_c, logit_f0, lt=0.0, sh=0.0, horizon=HORIZON, kdiff25=M.KDIFF25):
    """Peak day of efflux (see peak_status); NaN if there is no interior maximum within the horizon."""
    return peak_status(p, temp_c, logit_f0, lt, sh, horizon, kdiff25)[0]


def new_lot_peak(param_sets, temp_c, spec, f0_group="A3", n_draws=400, seed=20261213, horizon=HORIZON,
                 quantiles=(0.05, 0.25, 0.5, 0.75, 0.95)):
    """Mixed predictive summary for a new lot at temp_c. param_sets: one parameter dict or a list of them (draws are
    split evenly across the sets). Returns p_peak (chance of an interior peak within the horizon), the peak-day
    quantiles among peaking draws (None if no draw peaks), the typical-lot peak (random effects 0, first set) and
    the number of draws."""
    sets = [param_sets] if isinstance(param_sets, dict) else list(param_sets)
    rng = np.random.default_rng(seed)
    per = max(1, n_draws // len(sets))
    days, stat = [], []
    for p in sets:
        for _ in range(per):
            lt = rng.normal(0, spec.time_re_sd) if spec.time_re_sd else 0.0
            mf = rng.normal(0, spec.f0_re_sd) if spec.f0_re_sd else 0.0
            sh = rng.normal(0, spec.shift_re_sd) if spec.shift_re_sd else 0.0
            dd, st = peak_status(p, temp_c, p[f"f0:{f0_group}"] + mf, lt, sh, horizon, spec.kdiff25)
            days.append(dd); stat.append(st)
    days = np.array(days); stat = np.array(stat)
    ok = np.isfinite(days)
    return {"p_peak": float(ok.mean()), "n_draws": int(days.size),
            "shares": {k: float(np.mean(stat == k)) for k in ("peak", "no_peak", "past_peak", "solver_fail")},
            "quantiles": dict(zip([str(q) for q in quantiles], np.quantile(days[ok], quantiles).tolist())) if ok.any() else None,
            "typical_lot_peak": peak_day(sets[0], temp_c, sets[0][f"f0:{f0_group}"], horizon=horizon, kdiff25=spec.kdiff25)}
