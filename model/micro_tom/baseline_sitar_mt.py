"""Micro-Tom copy of the SITAR-type comparator (pre-planned adaptation; protocol v1.0 section 9).

PROVENANCE: copied from model/ailsa_craig/baseline_sitar.py at tag cultivar-pipeline-v1
(commit fa40099d0ece49e5e8bd9b3d7749b5559def5792), SHA-256
4e1e094dba74189959028181848f4f6dab8c61e74bc6ceba0d2d4cdd805bbba1. AI-adapted (Claude), 2026-12-13.
Changes (data/path bindings and protocol-stated needs only):
  1. kept: the natural spline, design, Laplace marginal likelihood, fit_sitar, abs_logrmse, peak_info (unchanged);
     the Ailsa Craig lolo/main/report functions are not copied (model/micro_tom/evaluate_mt.py runs the folds);
  2. time axis: 25 C-equivalent days from the SAME borrowed Arrhenius term as the mechanistic model
     (Ea_clim 59 kJ/mol; protocol section 9), precomputed per series as s["t25"]; Q10 = 2 is the sensitivity;
  3. z = log(y + c_i) with the per-series offset (protocol section 7), precomputed as s["z"];
  4. the lab used for weights is the cluster (s["lab"]), as in the parent;
  5. the 2-of-4 start-agreement rule with one 12-start rerun is applied by the caller (evaluate_mt).
Original docstring follows.

Exploratory, development-only cold baseline: SITAR-type shape-invariant model (logged 2026-12-07 before running).

AI-written code (Claude). Exploratory and development-only: it reads development series only (F.DEV_SERIES) and is
never to be scored on test A. Specification: docs/ailsa_craig_deviations_log.md, row 12-07 "Exploratory
development-only baseline: SITAR-type shape-invariant model" (report task (a)8). It is the standard published
version of the aligned mean curve (baseline_aligned.py): SITAR, Cole et al. 2010, doi:10.1093/ije/dyq115, fitted
with SciPy (the R `sitar` package is not installed).

Model, on the 25 C-equivalent day axis t25 = t * 2**((T - 25)/10) (Q10 = 2, baseline_meancurve.t25):
    z_ij = log(y_ij + 0.1) = a_i + h(t25_ij - b_i) + e_ij,   a_i ~ N(0, s_a^2), b_i ~ N(0, s_b^2), e_ij ~ N(0, s^2).
  h = beta0 + natural cubic regression spline with `df` columns (df = 5 PRIMARY, fixed before running; 4 and 6
  are sensitivities, reported beside, never chosen). Basis: the truncated-power natural-spline basis of Hastie,
  Tibshirani & Friedman (ESL eq. 5.4-5.5), linear beyond the boundary knots, as R's ns(x, df).
  Knots (documented choice): df - 1 interior knots at the quantiles (1/df, ..., (df-1)/df) of the pooled, UNSHIFTED
  training t25 values; boundary knots at the training t25 range extended by 4% at each end. This is the R `sitar`
  default (knots from quantiles of x, bounds = 0.04); quantiles of shifted times would make the knots depend on the
  estimated shifts. Because E[b_i] = 0 the shifted and unshifted times have the same centre.

Estimation: spline coefficients and log s_a, log s_b, log s maximise a Laplace-approximate marginal likelihood
(scipy.optimize.minimize, L-BFGS-B with the exact gradient by implicit differentiation, checked against
finite differences, on an orthonormalised spline parameterisation; N_STARTS = 4 starts, the first deterministic
(pooled weighted least squares, b = 0), the rest random perturbations from a generator seeded with 20261207; the
best is kept; "converged" = largest projected gradient component < 1e-4).
For each series the random effects (a_i, b_i) are integrated out with a Laplace approximation around their
conditional mode: the global mode is found by a grid search over b in [-15, 15] d, step 0.5 (a profiled out
exactly, since z is linear in a), then polished by damped Newton; the Hessian in the Laplace term is the
Gauss-Newton one (J'WJ/s^2 + prior precisions), as in the Lindstrom-Bates / nlme approximation.

Lab weighting (matches baseline_meancurve.build_curve, where point j of series i in lab l has weight
1/(L * n_series(l) * n_i)): a two-level pseudo-likelihood (Pfeffermann et al. 1998; Rabe-Hesketh & Skrondal 2006),
    logL = sum_i v_i * log Integral prod_j N(z_ij | a_i + h(t_ij - b_i), s^2)^{w_j|i} N(a_i|0,s_a^2) N(b_i|0,s_b^2) du_i,
  with series weight v_i = S / (L * n_series(lab_i)) (each lab's series weights sum to S/L) and within-series point
  weight w_j|i = nbar / n_i (nbar = N/S, mean points per series). The product v_i * w_j|i equals N times the
  build_curve point weight, so the data enter exactly as in the other baselines (normalised to total weight N) and
  each lab also contributes equally to the random-effect (variance component) terms.

Cold forecast for a held-out series (leave-one-lab-out, everything refitted inside each fold): z_hat(t) =
h(t25 - b_bar_g), where b_bar_g is the mean conditional-mode shift b_i of the training series in the held-out
series' start-stage group (evaluate_ac.STAGE; all training series when that group is empty), and a = 0.
Scores: the development shape score (baseline_aligned.shape: centred log RMSE per series, mean per lab, mean over
labs) and the absolute (uncentred) log-RMSE, aggregated the same way.
Sanity checks: in-sample fit on all development series (single climacteric peak? shift SD?) and a simulated-data
recovery check on the real design (known h, s_a, s_b, s).

Outputs: results/ailsa_craig_fit/sitar_baseline{sfx}_points.csv and sitar_baseline{sfx}_shape.csv (per series,
with a df column); a printed summary and comparison table. Select the development set with AC_DEV_SET as for fit_ac.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig.simulate_ac import EA_CLIM, R, T_REF  # noqa: E402,F401

C = 0.1   # only used by abs_logrmse for fresh-weight callers; evaluate_mt scores with per-series offsets


def t25_arrhenius(t, temp_c, ea=EA_CLIM):
    """25 C-equivalent days with the borrowed Arrhenius term (rate ratio k(T)/k(25 C))."""
    return np.asarray(t, float) * np.exp(-(ea / R) * (1.0 / (temp_c + 273.15) - 1.0 / 298.15))


def t25_q10(t, temp_c, q10=2.0):
    return np.asarray(t, float) * q10 ** ((temp_c - 25.0) / 10.0)


class MC:   # shim so the copied Design code reads the precomputed axis
    @staticmethod
    def t25(s):
        return s["t25"]
SEED = 20261207
PRIMARY_DF, SENS_DF = 5, (4, 6)
N_STARTS = 4
BOUND_EXT = 0.04
B_GRID = np.arange(-15.0, 15.0 + 1e-9, 0.5)           # conditional-mode search grid for b (days)
LOG_SD_BOUNDS = [(np.log(1e-3), np.log(5.0)),         # s   (residual, log scale)
                 (np.log(1e-3), np.log(5.0)),         # s_a (size)
                 (np.log(1e-2), np.log(15.0))]        # s_b (shift, days)


# ------------------------------------------------------------------ natural cubic spline basis
class NaturalSpline:
    """Natural cubic spline basis without intercept (df columns), knots as documented in the header."""

    def __init__(self, x, df, ext=BOUND_EXT):
        x = np.asarray(x, float)
        lo, hi = float(x.min()), float(x.max())
        inner = np.quantile(x, np.arange(1, df) / df)
        self.knots = np.r_[lo - ext * (hi - lo), inner, hi + ext * (hi - lo)]
        if np.any(np.diff(self.knots) <= 1e-9):
            raise ValueError(f"tied knots {self.knots}")
        self.lo, self.sc = self.knots[0], self.knots[-1] - self.knots[0]
        self.k = (self.knots - self.lo) / self.sc
        self.df = df

    def basis(self, x, deriv=0):
        u = (np.asarray(x, float) - self.lo) / self.sc
        k, K = self.k, len(self.k)

        p, fac = 3 - deriv, (1.0, 3.0 / self.sc, 6.0 / self.sc ** 2)[deriv]

        def d(j):
            return fac * (np.clip(u - k[j], 0, None) ** p - np.clip(u - k[-1], 0, None) ** p) / (k[-1] - k[j])
        last = d(K - 2)
        first = (u, np.full_like(u, 1.0 / self.sc), np.zeros_like(u))[deriv]
        cols = [first] + [d(j) - last for j in range(K - 2)]
        return np.stack(cols, -1)


# ------------------------------------------------------------------ data and weights
class Design:
    def __init__(self, train):
        S = len(train)
        nlab = {}
        for s in train:
            nlab[s["lab"]] = nlab.get(s["lab"], 0) + 1
        L, nmax = len(nlab), max(len(s["t"]) for s in train)
        n = np.array([len(s["t"]) for s in train], float)
        nbar = n.sum() / S
        self.ids = [s["id"] for s in train]
        self.T, self.Z, self.W = np.zeros((S, nmax)), np.zeros((S, nmax)), np.zeros((S, nmax))
        for i, s in enumerate(train):
            m = len(s["t"])
            self.T[i, :m] = MC.t25(s)
            self.Z[i, :m] = s["z"] if "z" in s else np.log(s["y"] + C)
            self.W[i, :m] = nbar / m                          # w_j|i
        self.v = np.array([S / (L * nlab[s["lab"]]) for s in train])   # v_i
        self.sw = self.W.sum(1)
        self.tall = np.concatenate([MC.t25(s) for s in train])


def unpack(theta, df):
    """theta = [beta0, beta_1..beta_df, log s, log s_a, log s_b]."""
    return theta[:1 + df], *np.exp(theta[1 + df:4 + df])


def hval(sp, beta, x, deriv=0):
    return (beta[0] if deriv == 0 else 0.0) + sp.basis(x, deriv) @ beta[1:]


def fullbasis(sp, x, deriv=0):
    return np.concatenate([np.full(x.shape + (1,), 1.0 if deriv == 0 else 0.0), sp.basis(x, deriv)], -1)


# ------------------------------------------------------------------ Laplace-approximate marginal likelihood
def cond_modes(beta, s, sa, sb, D, sp):
    """Conditional modes (a_i, b_i) of Q_i(u) = -log[p(z_i | u) p(u)] (up to constants) and Q_i at the mode.
    Global search: grid over b with a profiled out exactly; then damped Newton (exact Hessian where positive
    definite, Gauss-Newton otherwise) with step halving."""
    W, Z, T, sw = D.W, D.Z, D.T, D.sw
    lam, ka, kb = 1 / s ** 2, 1 / sa ** 2, 1 / sb ** 2
    prec_a = lam * sw + ka

    def Q(a, b, idx=slice(None)):
        r = Z[idx] - a[:, None] - hval(sp, beta, T[idx] - b[:, None])
        return 0.5 * lam * (W[idx] * r ** 2).sum(1) + 0.5 * ka * a ** 2 + 0.5 * kb * b ** 2

    R = Z[:, None, :] - hval(sp, beta, T[:, None, :] - B_GRID[None, :, None])
    a_g = lam * (W[:, None, :] * R).sum(-1) / prec_a[:, None]
    Q_g = (0.5 * lam * (W[:, None, :] * (R - a_g[..., None]) ** 2).sum(-1) + 0.5 * ka * a_g ** 2
           + 0.5 * kb * B_GRID[None, :] ** 2)
    gi = Q_g.argmin(1)
    a, b = a_g[np.arange(len(gi)), gi], B_GRID[gi].astype(float)
    q = Q(a, b)
    for _ in range(200):
        x = T - b[:, None]
        hp, hpp = hval(sp, beta, x, 1), hval(sp, beta, x, 2)
        r = Z - a[:, None] - hval(sp, beta, x)
        ga = -lam * (W * r).sum(1) + ka * a
        gb = lam * (W * r * hp).sum(1) + kb * b
        Hab, Hbb = -lam * (W * hp).sum(1), lam * (W * hp ** 2).sum(1) + kb
        Hbb_x = Hbb - lam * (W * r * hpp).sum(1)
        Hbb = np.where((Hbb_x > 0) & (prec_a * Hbb_x - Hab ** 2 > 0), Hbb_x, Hbb)
        det = prec_a * Hbb - Hab ** 2
        da, db = -(Hbb * ga - Hab * gb) / det, -(-Hab * ga + prec_a * gb) / det
        st = np.ones_like(a)
        qn = Q(a + da, b + db)
        for _h in range(40):
            bad = np.flatnonzero(qn > q)
            if bad.size == 0:
                break
            st[bad] *= 0.5
            qn[bad] = Q(a[bad] + st[bad] * da[bad], b[bad] + st[bad] * db[bad], bad)
        st[qn > q] = 0.0
        a, b, q = a + st * da, b + st * db, np.minimum(qn, q)
        if np.max(np.abs(st * da)) < 1e-11 and np.max(np.abs(st * db)) < 1e-11:
            break
    return a, b, q


def nll_grad(theta, D, sp):
    """Weighted Laplace-approximate negative log marginal likelihood and its exact gradient (implicit
    differentiation through the conditional modes; the Laplace term uses the Gauss-Newton Hessian)."""
    p = sp.df + 1
    beta, s, sa, sb = unpack(theta, sp.df)
    lam, ka, kb = 1 / s ** 2, 1 / sa ** 2, 1 / sb ** 2
    W, Z, T, sw, v = D.W, D.Z, D.T, D.sw, D.v
    a, b, q = cond_modes(beta, s, sa, sb, D, sp)
    x = T - b[:, None]
    X0, X1 = fullbasis(sp, x), fullbasis(sp, x, 1)
    h, hp, hpp = X0 @ beta, X1 @ beta, hval(sp, beta, x, 2)
    r = Z - a[:, None] - h
    Haa, Hab, Hbb = lam * sw + ka, -lam * (W * hp).sum(1), lam * (W * hp ** 2).sum(1) + kb
    det = Haa * Hbb - Hab ** 2
    f = q + 0.5 * sw * np.log(2 * np.pi * s ** 2) + np.log(sa) + np.log(sb) + 0.5 * np.log(det)
    # partial derivatives at fixed modes
    dHab_be = -lam * np.einsum("in,inp->ip", W, X1)
    dHbb_be = 2 * lam * np.einsum("in,inp->ip", W * hp, X1)
    pf_be = (-lam * np.einsum("in,inp->ip", W * r, X0)
             + 0.5 * (Haa[:, None] * dHbb_be - 2 * Hab[:, None] * dHab_be) / det[:, None])
    dHaa_ls, dHab_ls, dHbb_ls = -2 * lam * sw, 2 * lam * (W * hp).sum(1), -2 * lam * (W * hp ** 2).sum(1)
    pf_ls = -lam * (W * r ** 2).sum(1) + sw + 0.5 * (Hbb * dHaa_ls + Haa * dHbb_ls - 2 * Hab * dHab_ls) / det
    pf_lsa = -ka * a ** 2 + 1 + 0.5 * Hbb * (-2 * ka) / det
    pf_lsb = -kb * b ** 2 + 1 + 0.5 * Haa * (-2 * kb) / det
    # implicit part: the modes move with theta (dQ/du = 0 at the mode, so only the log det term contributes)
    g_b = 0.5 * (Haa * (-2 * lam * (W * hp * hpp).sum(1)) - 2 * Hab * (lam * (W * hpp).sum(1))) / det
    Hbb_x = Hbb - lam * (W * r * hpp).sum(1)
    det_x = Haa * Hbb_x - Hab ** 2
    y_a, y_b = -Hab * g_b / det_x, Haa * g_b / det_x
    Ma_be, Mb_be = lam * np.einsum("in,inp->ip", W, X0), lam * np.einsum("in,inp->ip", W, -X0 * hp[..., None]
                                                                          + r[..., None] * X1)
    Ma_ls, Mb_ls = 2 * lam * (W * r).sum(1), -2 * lam * (W * r * hp).sum(1)
    g_be = pf_be - y_a[:, None] * Ma_be - y_b[:, None] * Mb_be
    g_ls = pf_ls - y_a * Ma_ls - y_b * Mb_ls
    g_lsa = pf_lsa - y_a * (-2 * ka * a)
    g_lsb = pf_lsb - y_b * (-2 * kb * b)
    grad = np.r_[(v[:, None] * g_be).sum(0), (v * g_ls).sum(), (v * g_lsa).sum(), (v * g_lsb).sum()]
    assert grad.size == p + 3
    return float((v * f).sum()), grad


def neg_loglik(theta, D, sp):
    return nll_grad(theta, D, sp)[0]


def fit_sitar(train, df, n_starts=N_STARTS, seed=SEED):
    D = Design(train)
    sp = NaturalSpline(D.tall, df)
    # deterministic start: pooled weighted least squares with b = a = 0
    msk = D.W > 0
    X = fullbasis(sp, D.T[msk])
    w = (D.v[:, None] * D.W)[msk]
    coef = np.linalg.lstsq(X * np.sqrt(w)[:, None], D.Z[msk] * np.sqrt(w), rcond=None)[0]
    sd0 = float(np.sqrt(np.sum(w * (D.Z[msk] - X @ coef) ** 2) / w.sum()))
    rng = np.random.default_rng(seed)
    starts = [np.r_[coef, np.log(max(sd0, 0.05)), np.log(0.5), np.log(1.5)]]
    for _ in range(n_starts - 1):
        starts.append(np.r_[coef + rng.normal(0, 0.3, coef.size), np.log(max(sd0, 0.05)) + rng.normal(0, 0.3),
                            np.log(rng.uniform(0.1, 1.5)), np.log(rng.uniform(0.5, 5.0))])
    # the truncated-power basis is badly conditioned, so the optimiser works on gamma = Rq @ (beta0, beta), where
    # Rq is the R factor of the weighted training design matrix (an orthonormalised spline basis; same model)
    Rq = np.linalg.qr(X * np.sqrt(w / w.mean())[:, None], mode="r")

    def to_theta(xx):
        return np.r_[np.linalg.solve(Rq, xx[:1 + df]), xx[1 + df:]]

    def obj(xx):
        f, g = nll_grad(to_theta(xx), D, sp)
        return f, np.r_[np.linalg.solve(Rq.T, g[:1 + df]), g[1 + df:]]

    bounds = [(None, None)] * (1 + df) + LOG_SD_BOUNDS
    res = []
    for x0 in starts:
        x0 = np.r_[Rq @ x0[:1 + df], [np.clip(u, lo, hi) for u, (lo, hi) in zip(x0[1 + df:], LOG_SD_BOUNDS)]]
        res.append(minimize(obj, x0, jac=True, method="L-BFGS-B", bounds=bounds,
                            options={"maxiter": 5000, "maxfun": 20000, "ftol": 1e-13, "gtol": 1e-7}))
    nll = np.array([r.fun for r in res])
    best = res[int(nll.argmin())]
    th = to_theta(best.x)
    beta, s, sa, sb = unpack(th, df)
    a, b, _ = cond_modes(beta, s, sa, sb, D, sp)
    pg = np.abs(obj(best.x)[1])
    at_bound = [lo + 1e-6 >= u or u >= hi - 1e-6 for u, (lo, hi) in zip(best.x[1 + df:], LOG_SD_BOUNDS)]
    pg[1 + df:][np.array(at_bound)] = 0.0
    return {"df": df, "theta": th, "s": s, "s_a": sa, "s_b": sb, "nll": float(best.fun),
            # converged = largest projected gradient component (orthonormalised coordinates) below 1e-4; SciPy's
            # own flag often reports ABNORMAL line-search termination at machine precision after convergence
            "success": bool(pg.max() < 1e-4), "msg": str(best.message), "max_grad": float(pg.max()),
            "at_bound": at_bound, "starts_agree": int(np.sum(nll - nll.min() < 1e-4)), "nll_starts": nll,
            "a": dict(zip(D.ids, a)), "b": dict(zip(D.ids, b)), "knots": sp.knots,
            "h": lambda xx: hval(sp, beta, np.asarray(xx, float))}


# ------------------------------------------------------------------ scores
def abs_logrmse(y, pred):
    return float(np.sqrt(np.mean((np.log(y + C) - np.log(np.clip(pred, 0, None) + C)) ** 2)))


def peak_info(fit):
    lo, hi = fit["knots"][0], fit["knots"][-1]
    g = np.linspace(lo, hi, 2001)
    hz = fit["h"](g)
    d = np.diff(hz)
    nmax = int(np.sum((d[:-1] > 0) & (d[1:] <= 0)))
    return nmax, float(g[int(np.argmax(hz))]), float(hz.max() - hz.min())


