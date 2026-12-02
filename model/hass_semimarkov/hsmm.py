"""Hidden semi-Markov (regular-timing) Arrhenius model of Hass ripening stages (protocol.json).

Stage k = 0..3 (labels 1..4) lasts D_k days, D_k ~ gamma(shape kappa_k, mean m_k), discretised to whole days;
m_k(T, i) = u_i * exp(b_k + (Ea/R)(1/T - 1/Tref)); stage 4 (label 5) absorbing. Exact forward algorithm on
the expanded state (stage, days in stage); frailty u_i lognormal, integrated by Gauss-Hermite quadrature.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import gamma

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model" / "hass_multistate"))
import ms  # noqa: E402  (sequences(), first-5 helpers; loads the Xavier data by file path)
sys.path.remove(str(ROOT / "model" / "hass_multistate"))

R_GAS, TREF, DMAX, KS = 8.314, 293.15, 60, 4
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(15)
GH_W = GH_W / GH_W.sum()
NAMES = ["b1", "b2", "b3", "b4", "logk1", "logk2", "logk3", "logk4", "Ea", "log_su"]
EA_PRIOR = (66.7e3, 30e3)


def hazards(mean, shape):
    """Discrete hazard h(d) = P(D = d | D >= d), d = 1..DMAX, for D ~ gamma rounded up to whole days."""
    d = np.arange(0, DMAX + 1)
    cdf = gamma.cdf(d, a=shape, scale=mean / shape)
    pmf = np.diff(cdf)
    surv = 1.0 - cdf[:-1]
    h = np.where(surv > 1e-12, pmf / np.maximum(surv, 1e-12), 1.0)
    h[-1] = 1.0
    return np.clip(h, 0.0, 1.0)


def stage_means(th, T_C):
    T = T_C + 273.15
    return np.exp(np.asarray(th[0:4]) + (th[8] / R_GAS) * (1.0 / T - 1.0 / TREF))


def step(A, H, B):
    """One day. A: (n, KS, DMAX) occupancy of non-absorbing states, B: (n,) absorbed. H: (KS, DMAX) hazards."""
    leave = A * H[None]
    stay = A - leave
    newA = np.zeros_like(A)
    newA[:, :, 1:] = stay[:, :, :-1]
    newA[:, :, -1] += stay[:, :, -1]
    out = leave.sum(2)                                      # (n, KS) mass leaving each stage
    newA[:, 1:, 0] += out[:, :-1]
    return newA, B + out[:, -1]


def forward(Y, H):
    """Log-likelihood per fruit (Y: (n, L) labels 0..4, -1 = missing/end) and final filtered state."""
    n, L = Y.shape
    A = np.zeros((n, KS, DMAX))
    B = np.zeros(n)
    y0 = Y[:, 0]
    for k in range(KS):
        A[y0 == k, k, 0] = 1.0
    B[y0 == KS] = 1.0
    ll = np.zeros(n)
    for t in range(1, L):
        A, B = step(A, H, B)
        obs = Y[:, t]
        has = obs >= 0
        mask = np.zeros((n, KS))
        for k in range(KS):
            mask[:, k] = (obs == k) | ~has
        A = A * mask[:, :, None]
        B = B * ((obs == KS) | ~has)
        c = A.sum((1, 2)) + B
        ll += np.log(np.maximum(c, 1e-300))
        A /= np.maximum(c, 1e-300)[:, None, None]
        B /= np.maximum(c, 1e-300)
    return ll, (A, B)


def all_hazards(th, T_C, u):
    m = stage_means(th, T_C) * u
    shape = np.exp(np.asarray(th[4:8]))
    return np.stack([hazards(m[k], shape[k]) for k in range(KS)])


def log_prior(th):
    th = np.asarray(th, float)
    lp = -0.5 * np.sum(((th[0:4] - math.log(3)) / 1.5) ** 2)
    lp += -0.5 * np.sum(((th[4:8] - math.log(4)) / 1.0) ** 2)
    lp += -0.5 * ((th[8] - EA_PRIOR[0]) / EA_PRIOR[1]) ** 2
    lp += -0.5 * ((th[9] - math.log(0.15)) / 1.0) ** 2
    return lp


def log_post(th, groups):
    su = math.exp(th[9])
    total = 0.0
    for T_C, Y in groups:
        lls = np.stack([forward(Y, all_hazards(th, T_C, math.exp(su * x)))[0] for x in GH_X])
        total += logsumexp(lls + np.log(GH_W)[:, None], axis=0).sum()
    return total + log_prior(th)


def fit(groups, starts=3, seed=0):
    rng = np.random.default_rng(seed)
    scale = np.r_[np.ones(8), 1e4, 1.0]
    best = None
    for _ in range(starts):
        x0 = np.r_[math.log(3) + rng.normal(0, 0.3, 4), math.log(4) + rng.normal(0, 0.3, 4), EA_PRIOR[0], math.log(0.15)]
        res = minimize(lambda z: -log_post(z * scale, groups), x0 / scale, method="L-BFGS-B",
                       options=dict(maxiter=300))
        if best is None or res.fun < best[0]:
            best = (res.fun, res.x * scale)
    return best[1]


def forecast(th, seq, d, horizon=120):
    """Filter on days 0..d, then propagate: label probabilities for later days and the cdf of absorption."""
    su = math.exp(th[9])
    Y = seq["y"][: d + 1][None, :]
    logw, states, Hs = [], [], []
    for x, w in zip(GH_X, GH_W):
        H = all_hazards(th, seq["T_C"], math.exp(su * x))
        ll, st = forward(Y, H)
        logw.append(ll[0] + math.log(w))
        states.append(st)
        Hs.append(H)
    post = np.exp(np.array(logw) - logsumexp(logw))
    label_probs, cdf = np.zeros((horizon, KS + 1)), np.zeros(horizon)
    for pj, (A, B), H in zip(post, states, Hs):
        for h in range(horizon):
            A, B = step(A, H, B)
            label_probs[h, :KS] += pj * A[0].sum(1)
            label_probs[h, KS] += pj * B[0]
            cdf[h] += pj * B[0]
    return label_probs, cdf
