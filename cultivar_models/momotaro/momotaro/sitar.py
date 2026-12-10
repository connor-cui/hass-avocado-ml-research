"""SITAR-type comparator: adapted copy of `model/ailsa_craig/baseline_sitar.py` (frozen protocol section 8).

AI-written (Claude), 2026-12-10. The spline basis, the Laplace-approximate marginal likelihood, its gradient and the
conditional modes are imported unchanged from the parent. Changes fixed by the protocol:
  (1) 25 C-equivalent day axis by the Arrhenius factor of the primary model's Ea_clim,
      t25 = t exp((Ea/R)(1/298.15 - 1/T))  (below 25 C, t25 < t), instead of Q10 = 2;
  (2) series weights = section 4 weights (data.add_weights), point weights nbar / n_i;
  (3) no stage groups: development mean curve h(t25 - b_bar), a = 0, b_bar = section-4-weighted mean of the
      conditional-mode shifts;
  (4) df 5 (4, 6 sensitivities), knots, 4 starts and seed 20261207 as in the parent.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from . import ROOT  # noqa: F401  (puts the repository root on sys.path)
from model.ailsa_craig import baseline_sitar as BS
from model.ailsa_craig.simulate_ac import R
from .data import C_LOG

SEED = BS.SEED                 # 20261207
PRIMARY_DF, SENS_DF = BS.PRIMARY_DF, BS.SENS_DF
N_STARTS = BS.N_STARTS
T25 = 298.15
GRID_STEP = 0.01


def arrhenius_factor(temp_c, ea_kj):
    """t25 / t at temperature temp_c (C) for activation energy ea_kj (kJ/mol)."""
    return float(np.exp((1000.0 * ea_kj / R) * (1.0 / T25 - 1.0 / (temp_c + 273.15))))


class Design:
    """Parent Design with the Arrhenius day axis and the section 4 weights (s['v'], s['w'] from data.add_weights)."""

    def __init__(self, train, ea_kj):
        S = len(train)
        nmax = max(len(s["t"]) for s in train)
        self.ids = [s["id"] for s in train]
        self.T, self.Z, self.W = np.zeros((S, nmax)), np.zeros((S, nmax)), np.zeros((S, nmax))
        for i, s in enumerate(train):
            m = len(s["t"])
            self.T[i, :m] = s["t"] * arrhenius_factor(s["temp_c"], ea_kj)
            self.Z[i, :m] = s["z"]
            self.W[i, :m] = s["w"]
        self.v = np.array([s["v"] for s in train])
        self.sw = self.W.sum(1)
        self.tall = np.concatenate([self.T[i, :len(s["t"])] for i, s in enumerate(train)])


def fit_sitar(train, ea_kj, df=PRIMARY_DF, n_starts=N_STARTS, seed=SEED):
    """Parent fit_sitar with this arm's Design (body otherwise copied unchanged)."""
    D = Design(train, ea_kj)
    sp = BS.NaturalSpline(D.tall, df)
    msk = D.W > 0
    X = BS.fullbasis(sp, D.T[msk])
    w = (D.v[:, None] * D.W)[msk]
    coef = np.linalg.lstsq(X * np.sqrt(w)[:, None], D.Z[msk] * np.sqrt(w), rcond=None)[0]
    sd0 = float(np.sqrt(np.sum(w * (D.Z[msk] - X @ coef) ** 2) / w.sum()))
    rng = np.random.default_rng(seed)
    starts = [np.r_[coef, np.log(max(sd0, 0.05)), np.log(0.5), np.log(1.5)]]
    for _ in range(n_starts - 1):
        starts.append(np.r_[coef + rng.normal(0, 0.3, coef.size), np.log(max(sd0, 0.05)) + rng.normal(0, 0.3),
                            np.log(rng.uniform(0.1, 1.5)), np.log(rng.uniform(0.5, 5.0))])
    Rq = np.linalg.qr(X * np.sqrt(w / w.mean())[:, None], mode="r")

    def to_theta(xx):
        return np.r_[np.linalg.solve(Rq, xx[:1 + df]), xx[1 + df:]]

    def obj(xx):
        f, g = BS.nll_grad(to_theta(xx), D, sp)
        return f, np.r_[np.linalg.solve(Rq.T, g[:1 + df]), g[1 + df:]]

    bounds = [(None, None)] * (1 + df) + BS.LOG_SD_BOUNDS
    res = []
    for x0 in starts:
        x0 = np.r_[Rq @ x0[:1 + df], [np.clip(u, lo, hi) for u, (lo, hi) in zip(x0[1 + df:], BS.LOG_SD_BOUNDS)]]
        res.append(minimize(obj, x0, jac=True, method="L-BFGS-B", bounds=bounds,
                            options={"maxiter": 5000, "maxfun": 20000, "ftol": 1e-13, "gtol": 1e-7}))
    nll = np.array([r.fun for r in res])
    best = res[int(nll.argmin())]
    th = to_theta(best.x)
    beta, s, sa, sb = BS.unpack(th, df)
    a, b, _ = BS.cond_modes(beta, s, sa, sb, D, sp)
    pg = np.abs(obj(best.x)[1])
    at_bound = [lo + 1e-6 >= u or u >= hi - 1e-6 for u, (lo, hi) in zip(best.x[1 + df:], BS.LOG_SD_BOUNDS)]
    pg[1 + df:][np.array(at_bound)] = 0.0
    b_bar = float(np.sum(D.v * b) / np.sum(D.v))
    return {"df": df, "ea_kj": ea_kj, "theta": th, "s": s, "s_a": sa, "s_b": sb, "nll": float(best.fun),
            "success": bool(pg.max() < 1e-4), "max_grad": float(pg.max()), "at_bound": at_bound,
            "starts_agree": int(np.sum(nll - nll.min() < 1e-4)), "a": dict(zip(D.ids, a)), "b": dict(zip(D.ids, b)),
            "b_bar": b_bar, "t25_max": float(D.tall.max()), "knots": sp.knots,
            "h": lambda xx: BS.hval(sp, beta, np.asarray(xx, float))}


def mean_log(fit, t, temp_c):
    """Development mean curve log(y + 0.1) at development day t (mature-green day 0) at temperature temp_c."""
    return fit["h"](np.asarray(t, float) * arrhenius_factor(temp_c, fit["ea_kj"]) - fit["b_bar"])


def t_breaker(fit, temp_c, frac=0.10):
    """t_br(T): first time on a 0.01-d grid (25 C-equivalent, converted to T) at which h(t25 - b_bar) has completed
    `frac` of its rise from h(-b_bar) (day 0) to its maximum over t25 in [0, largest development t25]."""
    g = np.arange(0.0, fit["t25_max"] + 1e-9, GRID_STEP)
    hz = fit["h"](g - fit["b_bar"])
    rise = hz.max() - hz[0]
    if rise <= 0:
        return float("nan")
    k = int(np.argmax(hz - hz[0] >= frac * rise))
    return float(g[k] / arrhenius_factor(temp_c, fit["ea_kj"]))


def predict_cold(fit, times, temp_c, t_start):
    """Comparator cold prediction (µL kg-1 h-1) at external times (days from external day 0)."""
    return np.exp(mean_log(fit, t_start + np.asarray(times, float), temp_c)) - C_LOG
