"""Calibration fit, Laplace SD and profiles (frozen protocol section 7). AI-written (Claude), 2026-12-10.

Objective (negative log posterior, up to constants):
  sum_i v_i sum_j w_ij [ log sd_ij + (z_ij - zhat_ij)^2 / (2 sd_ij^2) ],  sd_ij^2 = sigma^2 + sd_dig_ij^2,
  z = log(y + 0.1), zhat = log(efflux * exp(log_scale) + 0.1);  total point weight = N (data.add_weights);
  + priors: log theta25 ~ N(log theta_AC, 1), log kclim25 ~ N(log kclim_AC, 1), Ea_clim ~ N(59, SD) kJ/mol
    (SD 20 primary; 40 or None = flat as sensitivities), log lab scale ~ N(0, 0.6^2); logit f0 bounds only.
Parameter vector x (free entries only): log theta25, log kclim25, Ea (kJ/mol), logit f0 per f0 group,
  log lab scale(s), log sigma.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

from . import model as M
from .data import C_LOG

SEED = 20261208
N_STARTS = 8
LN100, LN10 = np.log(100.0), np.log(10.0)
EA_BOUNDS = (20.0, 150.0)
F0_BOUNDS = (float(logit(0.001)), float(logit(0.999)))
SIGMA_BOUNDS = (np.log(0.01), np.log(3.0))
PENALTY = 1e10


@dataclass
class Spec:
    """What is free and which priors apply (primary: all defaults)."""
    ea_fixed: float | None = None          # kJ/mol; E2 refit / fallback
    theta_fixed: float | None = None       # theta25 value; fallback
    ea_prior_sd: float | None = 20.0       # None = flat (bounds only)
    drop_prior: tuple = ()                 # names whose prior is removed ("ea", "theta", "kclim") for profiles
    per_series_f0: bool = False            # sensitivity: one f0 per A3 series
    scale_groups: tuple = ("DEV",)         # one log lab scale per group (per paper if a prefix is unreadable)
    kdiff25: float = M.KDIFF25
    fixed: dict = field(default_factory=dict)   # name -> value (profiles)


def f0_key(s, spec):
    return s["id"] if spec.per_series_f0 else s["f0_group"]


def scale_key(s, spec):
    return "DEV" if spec.scale_groups == ("DEV",) else s["experiment"]


def layout(series, spec):
    names = ["log_theta", "log_kclim", "ea"]
    names += [f"f0:{g}" for g in dict.fromkeys(f0_key(s, spec) for s in series)]
    names += [f"ls:{g}" for g in dict.fromkeys(scale_key(s, spec) for s in series)]
    names += ["log_sigma"]
    fixed = dict(spec.fixed)
    if spec.ea_fixed is not None:
        fixed["ea"] = spec.ea_fixed
    if spec.theta_fixed is not None:
        fixed["log_theta"] = np.log(spec.theta_fixed)
    free = [n for n in names if n not in fixed]
    return names, free, fixed


def bounds_for(name):
    if name == "log_theta":
        c = np.log(M.AC["theta25"]); return (c - LN100, c + LN100)
    if name == "log_kclim":
        c = np.log(M.AC["kclim25"]); return (c - LN100, c + LN100)
    if name == "ea":
        return EA_BOUNDS
    if name.startswith("f0:"):
        return F0_BOUNDS
    if name.startswith("ls:"):
        return (-LN10, LN10)
    if name == "log_sigma":
        return SIGMA_BOUNDS
    raise KeyError(name)


def unpack(x, series, spec):
    names, free, fixed = layout(series, spec)
    p = dict(fixed)
    p.update(dict(zip(free, x)))
    return p


def predict_series(p, s, spec):
    """Predicted efflux for development series s under parameter dict p (lab-scaled)."""
    f0 = float(expit(p[f"f0:{f0_key(s, spec)}"]))
    return M.efflux(s["t"], np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], f0, s["temp_c"],
                    log_scale=p[f"ls:{scale_key(s, spec)}"], kdiff25=spec.kdiff25)


def data_nll(p, series, spec):
    sig2 = np.exp(2 * p["log_sigma"])
    tot = 0.0
    for s in series:
        try:
            yhat = predict_series(p, s, spec)
        except (RuntimeError, ValueError):
            return PENALTY
        if not np.all(np.isfinite(yhat)):
            return PENALTY
        r = s["z"] - np.log(np.clip(yhat, 0, None) + C_LOG)
        sd2 = sig2 + s["sd_dig"] ** 2
        tot += s["v"] * np.sum(s["w"] * (0.5 * np.log(sd2) + 0.5 * r ** 2 / sd2))
    return float(tot)


def prior_nll(p, spec):
    out = 0.0
    if "theta" not in spec.drop_prior and spec.theta_fixed is None:
        out += 0.5 * (p["log_theta"] - np.log(M.AC["theta25"])) ** 2
    if "kclim" not in spec.drop_prior:
        out += 0.5 * (p["log_kclim"] - np.log(M.AC["kclim25"])) ** 2
    if "ea" not in spec.drop_prior and spec.ea_fixed is None and spec.ea_prior_sd is not None:
        out += 0.5 * ((p["ea"] - 59.0) / spec.ea_prior_sd) ** 2
    for k, v in p.items():
        if k.startswith("ls:"):
            out += 0.5 * (v / 0.6) ** 2
    return float(out)


def objective(x, series, spec):
    p = unpack(x, series, spec)
    d = data_nll(p, series, spec)
    return d if d >= PENALTY else d + prior_nll(p, spec)


def start_points(series, spec, n_starts=N_STARTS, seed=SEED, centre=None):
    """Start 0: Ailsa Craig theta and kclim(25 C), Ea 59, every logit f0 = logit 0.24, log scale 0, sigma 0.5;
    starts 1..: jittered (SD 0.5 on log and logit scales, 15 kJ/mol on Ea), clipped to the bounds."""
    names, free, fixed = layout(series, spec)
    base = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0,
            "log_sigma": np.log(0.5)}
    if centre is not None:
        base.update(centre)
    x0 = []
    for n in free:
        if n in base:
            x0.append(base[n])
        elif n.startswith("f0:"):
            x0.append(float(logit(0.24)) if centre is None or n not in centre else centre[n])
        elif n.startswith("ls:"):
            x0.append(0.0 if centre is None or n not in centre else centre[n])
    x0 = np.array(x0, float)
    rng = np.random.default_rng(seed)
    sds = np.array([15.0 if n == "ea" else 0.5 for n in free])
    bnds = np.array([bounds_for(n) for n in free])
    pts = [np.clip(x0, bnds[:, 0], bnds[:, 1])]
    for _ in range(n_starts - 1):
        pts.append(np.clip(x0 + rng.normal(0, sds), bnds[:, 0] + 1e-9, bnds[:, 1] - 1e-9))
    return pts


def optimise(series, spec, starts):
    names, free, fixed = layout(series, spec)
    bnds = [bounds_for(n) for n in free]
    best = None
    vals = []
    for x0 in starts:
        r = minimize(objective, x0, args=(series, spec), method="L-BFGS-B", bounds=bnds,
                     options={"maxiter": 3000, "maxfun": 60000, "ftol": 1e-12, "gtol": 1e-7, "eps": 1e-6})
        vals.append(float(r.fun))
        if best is None or r.fun < best.fun:
            best = r
    return best, np.array(vals)


def fit(series, spec=Spec(), n_starts=N_STARTS, seed=SEED, centre=None):
    starts = start_points(series, spec, n_starts, seed, centre)
    best, vals = optimise(series, spec, starts)
    names, free, fixed = layout(series, spec)
    p = unpack(best.x, series, spec)
    at_bound = {}
    for n, v in zip(free, best.x):
        lo, hi = bounds_for(n)
        tol = 1.0 if n == "ea" else 0.01 * (hi - lo)        # protocol: 1 % of range; 1 kJ/mol for Ea
        at_bound[n] = bool(v - lo <= tol or hi - v <= tol)
    return {"x": best.x, "free": free, "params": p, "objective": float(best.fun), "success": bool(best.success),
            "message": str(best.message), "start_objectives": vals,
            "starts_reaching_best": int(np.sum(vals - vals.min() < 1e-4)), "at_bound": at_bound}


def numeric_hessian(fun, x, h=None):
    x = np.asarray(x, float)
    n = x.size
    h = np.full(n, 1e-3) if h is None else h
    H = np.zeros((n, n))
    f0 = fun(x)
    for i in range(n):
        for j in range(i, n):
            ei, ej = np.eye(n)[i] * h[i], np.eye(n)[j] * h[j]
            if i == j:
                H[i, i] = (fun(x + ei) - 2 * f0 + fun(x - ei)) / h[i] ** 2
            else:
                H[i, j] = H[j, i] = (fun(x + ei + ej) - fun(x + ei - ej) - fun(x - ei + ej) + fun(x - ei - ej)) / (
                    4 * h[i] * h[j])
    return H


def laplace_sd(res, series, spec, name="ea"):
    """Posterior SD of one parameter from the inverse Hessian of the full objective at the mode."""
    free = res["free"]
    h = np.array([0.5 if n == "ea" else 1e-3 for n in free])
    H = numeric_hessian(lambda x: objective(x, series, spec), res["x"], h)
    try:
        cov = np.linalg.inv(H)
        var = cov[free.index(name), free.index(name)]
        pd_ok = bool(np.all(np.linalg.eigvalsh(H) > 0))
    except np.linalg.LinAlgError:
        return float("nan"), False
    return (float(np.sqrt(var)) if var > 0 else float("nan")), pd_ok


def profile_interval(series, spec, name, res_free=None, tol=None, n_starts=2, seed=SEED):
    """95 % profile interval of `name` with its own prior removed: re-optimised minimum + 1.92 (protocol sections
    7, D1). Bisection on each side from the prior-free minimiser, warm-started. Returns (lo, hi, minimiser,
    cut_lo, cut_hi); a side cut at the bound returns the bound and cut_* = True."""
    pname = {"ea": "ea", "log_theta": "theta", "log_kclim": "kclim"}[name]
    sp0 = Spec(**{**spec.__dict__, "drop_prior": tuple(set(spec.drop_prior) | {pname})})
    if res_free is None:
        res_free = fit(series, sp0, n_starts=n_starts, seed=seed)
    fmin, xhat = res_free["objective"], res_free["params"][name]
    tol = tol if tol is not None else (0.5 if name == "ea" else 0.01)
    lo_b, hi_b = bounds_for(name)

    def prof(v):
        spv = Spec(**{**sp0.__dict__, "fixed": {**sp0.fixed, name: v}})
        centre = {k: val for k, val in res_free["params"].items() if k != name}
        r = fit(series, spv, n_starts=1, seed=seed, centre=centre)
        return r["objective"] - fmin

    def side(edge):
        if prof(edge) <= 1.92:
            return edge, True
        a, b = xhat, edge
        while abs(b - a) > tol:
            m = 0.5 * (a + b)
            if prof(m) <= 1.92:
                a = m
            else:
                b = m
        return 0.5 * (a + b), False
    lo, cut_lo = side(lo_b)
    hi, cut_hi = side(hi_b)
    return lo, hi, xhat, cut_lo, cut_hi
