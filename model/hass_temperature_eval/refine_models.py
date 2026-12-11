"""Refinement candidates for the temperature factor (protocol_refine.json fixes their use and decision rules).
AI-written (Claude).
  M0  FACTOR      frozen mechanism ratio (central chamber-0.0), Monte Carlo interval from the frozen draws
  M1  HIER-SENS   ln r = s_j * ln r_M0 + e;  s_j ~ N(s0, tau^2), s0 ~ N(1, 0.12^2), tau ~ HalfNormal(0.25),
                  sigma ~ HalfNormal(0.10); s0 and s_j integrated analytically, (tau, sigma) on a grid; predictive for
                  a NEW data set draws s_new ~ N(s0, tau^2) (one shared draw per data set) -> honest between-set error
  M2  AVG         equal-weight log-average of M0, Q10 = 2 and FIT-T3 (0 parameters)
  M3  THERMAL     thermal time: ratio = (Tref - Tb) / (T - Tb), Tb fitted by least squares on ln ratios (1 parameter)
Each fit(train_points) returns predict(point) -> dict(central, lo, hi, draws?) as lodo.py expects. Points need keys
obs, T, Tref, dataset, factor, draws (factor draws), 'Q10=2', 'FIT-T3' (see eval_all.collect).
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats
from scipy.optimize import minimize_scalar

S0_SD, TAU_SCALE, SIG_SCALE = 0.12, 0.25, 0.10
TAU_GRID = np.linspace(0.005, 1.2, 120)
SIG_GRID = np.linspace(0.005, 0.5, 100)
RNG_SEED = 20261210


def m0_fit(train):
    def pred(p):
        d = p["draws"]
        return dict(central=p["factor"], lo=float(np.quantile(d, 0.05)), hi=float(np.quantile(d, 0.95)), draws=d)
    return pred


def _hier_posterior(train, s0_sd=S0_SD, tau_scale=TAU_SCALE, sig_scale=SIG_SCALE):
    y = np.log([p["obs"] for p in train])
    g = np.log([p["factor"] for p in train])
    groups = sorted({p["dataset"] for p in train})
    Z = np.array([[1.0 if p["dataset"] == gname else 0.0 for gname in groups] for p in train])   # point x group
    Gz = Z * g[:, None]                                         # loading of each group's deviation
    n = len(y)
    logw, post = [], []
    for tau in TAU_GRID:
        for sig in SIG_GRID:
            Sig = (s0_sd ** 2) * np.outer(g, g) + tau ** 2 * Gz @ Gz.T + sig ** 2 * np.eye(n)
            mu = g * 1.0
            try:
                L = np.linalg.cholesky(Sig)
            except np.linalg.LinAlgError:
                continue
            a = np.linalg.solve(L, y - mu)
            ll = -0.5 * a @ a - np.log(np.diag(L)).sum()
            lp = stats.halfnorm.logpdf(tau, scale=tau_scale) + stats.halfnorm.logpdf(sig, scale=sig_scale)
            # posterior of s0 | y, tau, sig (Gaussian conditioning)
            c = (s0_sd ** 2) * g                                 # Cov(s0, y)
            k = np.linalg.solve(Sig, c)
            m_s0 = 1.0 + k @ (y - mu)
            v_s0 = s0_sd ** 2 - c @ k
            logw.append(ll + lp)
            post.append((tau, sig, m_s0, max(v_s0, 1e-12)))
    logw = np.array(logw)
    w = np.exp(logw - logw.max())
    return w / w.sum(), post


def m1_fit(train, n_draws=4000, **kw):
    w, post = _hier_posterior(train, **kw)
    rng = np.random.default_rng(RNG_SEED)
    idx = rng.choice(len(post), size=n_draws, p=w)
    tau = np.array([post[i][0] for i in idx])
    sig = np.array([post[i][1] for i in idx])
    s0 = np.array([post[i][2] + math.sqrt(post[i][3]) * rng.standard_normal() for i in idx])
    s_new = s0 + tau * rng.standard_normal(n_draws)              # one draw per new data set (shared across its points)
    eps = rng.standard_normal(n_draws)
    summary = dict(s0_mean=float(np.mean(s0)), tau_median=float(np.median(tau)), sigma_median=float(np.median(sig)),
                   s_new_q05_q95=[float(np.quantile(s_new, 0.05)), float(np.quantile(s_new, 0.95))])

    def pred(p):
        g = math.log(p["factor"])
        ln_r = s_new * g + sig * eps
        r = np.exp(ln_r)
        return dict(central=float(np.exp(np.median(ln_r))), lo=float(np.quantile(r, 0.05)), hi=float(np.quantile(r, 0.95)),
                    draws=r)
    pred.summary = summary
    return pred


def m2_fit(train):
    def pred(p):
        return dict(central=float(math.exp(np.mean([math.log(p["factor"]), math.log(p["Q10=2"]), math.log(p["FIT-T3"])]))))
    return pred


def m3_fit(train):
    def loss(tb):
        return sum((math.log(p["obs"]) - math.log((p["Tref"] - tb) / (p["T"] - tb))) ** 2 for p in train)
    upper = min(min(p["T"] for p in train), min(p["Tref"] for p in train)) - 1.0
    r = minimize_scalar(loss, bounds=(-15.0, upper), method="bounded")
    tb = float(r.x)

    def pred(p):
        return dict(central=(p["Tref"] - tb) / (p["T"] - tb) if p["T"] > tb else float("inf"))
    pred.summary = dict(Tb=tb)
    return pred


MODELS = {"M0 FACTOR": m0_fit, "M1 HIER-SENS": m1_fit, "M2 AVG": m2_fit, "M3 THERMAL": m3_fit}
