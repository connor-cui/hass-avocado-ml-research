"""Exploratory, development-only cold baseline: SITAR-type shape-invariant model (logged 2026-12-07 before running).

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
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402
from model.ailsa_craig.baseline_aligned import shape  # noqa: E402  (the development shape score, unchanged)

C = F.C_LOG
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


def stage_pool(train, sid, rule):
    """Training series whose shifts set the held-out series' shift, and their weights.
    v1 (first logged run): same start-stage group, any size, equal weights; else all training series.
    gwanpua (repair 12-07, critique F1): evaluate_ac.gap_groups rule: the group only with >= 3 training series
    from >= 2 labs, lab-equal weights; else all training series, lab-equal weights.
    nostage (repair 12-07, sensitivity): all training series, lab-equal weights."""
    g = E.STAGE.get(sid)
    grp = [s for s in train if g is not None and E.STAGE.get(s["id"]) == g]
    if rule == "v1":
        sel = grp if grp else train
        return sel, np.ones(len(sel)) / len(sel)
    if rule == "gwanpua" and len(grp) >= 3 and len({s["lab"] for s in grp}) >= 2:
        sel = grp
    else:
        sel = train
    labs = [s["lab"] for s in sel]
    w = np.array([1.0 / labs.count(lab) for lab in labs])
    return sel, w / w.sum()


STAGE_RULE = "v1"


def lolo(series, labs, df):
    pts, per = [], []
    name = f"SITAR (df={df})" + ("" if df == PRIMARY_DF else " [sensitivity]")
    for held in labs:
        train = [s for s in series if s["lab"] != held]
        fit = fit_sitar(train, df)
        for ser in [s for s in series if s["lab"] == held]:
            sel, w = stage_pool(train, ser["id"], STAGE_RULE)
            grp = sel
            bbar = float(np.sum(w * np.array([fit["b"][s["id"]] for s in sel])))
            cold = np.exp(fit["h"](MC.t25(ser) - bbar)) - C
            per.append({"Held-out lab": held, "Series": ser["id"], "Stage": E.STAGE.get(ser["id"], "?"), "df": df,
                        "Primary": df == PRIMARY_DF, "Predicted shift b_bar (d)": bbar,
                        "Shift group size": len(grp), "Stage rule": STAGE_RULE, "n points": len(ser["y"]),
                        "Shape score": shape(ser["y"], cold) if len(ser["y"]) > 1 else np.nan,
                        "Abs log-RMSE": abs_logrmse(ser["y"], cold),
                        "Fold s_a": fit["s_a"], "Fold s_b (d)": fit["s_b"], "Fold s": fit["s"],
                        "Fold neg loglik": fit["nll"], "Fold starts agreeing": fit["starts_agree"],
                        "Fold converged": fit["success"]})
            pts += [{"Held-out lab": held, "Series": ser["id"], "Model": name, "df": df, "Index": j,
                     "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                     "Cold pred": float(cold[j])} for j in range(len(ser["y"]))]
    return pts, per


def lab_means(per, col):
    return per.groupby("Held-out lab")[col].mean()


# ------------------------------------------------------------------ saved comparison baselines (development LOLO)
def saved_baselines(sfx):
    src = {"Gwanpua v2": (f"lolo_qss_k15_lw{sfx}_points.csv", "Mechanistic v2"),
           "Mean curve, functional (flat ends)": (f"lolo_funcmean{sfx}_points.csv",
                                                  "Mean curve, functional (flat ends)"),
           "Mean curve (h=2 d)": (f"lolo_meancurve{sfx}_points.csv", "Mean curve (h=2 d)"),
           "Aligned mean curve (h=2 d)": (f"aligned_meancurve{sfx}_points.csv", "Aligned mean curve (h=2 d)")}
    shp, absr = {}, {}
    for name, (f, model) in src.items():
        d = pd.read_csv(F.OUT / f)
        d = d[d["Model"] == model].dropna(subset=["Cold pred"])
        rows = []
        for (lab, sid), g in d.groupby(["Held-out lab", "Series"]):
            y, p = g["y"].to_numpy(), g["Cold pred"].to_numpy()
            rows.append((lab, shape(y, p), abs_logrmse(y, p)))
        r = pd.DataFrame(rows, columns=["lab", "shape", "abs"])
        shp[name], absr[name] = r.groupby("lab")["shape"].mean(), r.groupby("lab")["abs"].mean()
    # consistency with the saved development shape scores
    label = {"_x4": "4-lab (primary)", "_scr": "5-lab (sensitivity)"}.get(sfx)
    saved = pd.read_csv(ROOT / "results" / "ailsa_craig_testA" / "scored" / "development_shape_scores.csv")
    if label is not None:
        row = saved[saved["Set"] == label].iloc[0]
        for name in ("Gwanpua v2", "Mean curve, functional (flat ends)", "Mean curve (h=2 d)"):
            assert abs(shp[name].mean() - row[name]) < 1e-9, (name, shp[name].mean(), row[name])
    al = pd.read_csv(F.OUT / f"aligned_meancurve{sfx}_shape.csv").groupby("Held-out lab")["Shape score"].mean()
    assert abs(al.mean() - shp["Aligned mean curve (h=2 d)"].mean()) < 1e-9
    return shp, absr


# ------------------------------------------------------------------ sanity checks
def in_sample(series):
    out = []
    for df in (PRIMARY_DF, *SENS_DF):
        fit = fit_sitar(series, df)
        npk, tpk, amp = peak_info(fit)
        out.append((df, fit, npk, tpk, amp))
    return out


def simulation_check(series, fit_true, n_rep=12, big_mult=4, n_big=3):
    """Known h (the in-sample df = 5 fit), s_a = 0.4, s_b = 1.5 d, s = 0.2, on the real design (t25 times, labs,
    weights). Also a design with every series replicated big_mult times (new pseudo-labs) to show consistency."""
    rng = np.random.default_rng(SEED)
    TRUE = {"s_a": 0.4, "s_b": 1.5, "s": 0.2}
    grid = np.linspace(fit_true["knots"][0], fit_true["knots"][-1], 400)
    htrue = fit_true["h"](grid)

    def one(design):
        sims = []
        for s in design:
            a, b = rng.normal(0, TRUE["s_a"]), rng.normal(0, TRUE["s_b"])
            z = a + fit_true["h"](MC.t25(s) - b) + rng.normal(0, TRUE["s"], len(s["t"]))
            sims.append({**s, "z": z, "y": np.exp(z) - C})
        f = fit_sitar(sims, PRIMARY_DF, n_starts=2)
        rm = float(np.sqrt(np.mean((f["h"](grid) - htrue) ** 2)))
        _, tpk, _ = peak_info(f)
        return f["s_b"], f["s_a"], f["s"], rm, tpk, f["success"]

    real = [one(series) for _ in range(n_rep)]
    big_design = [{**s, "id": f"{s['id']}#{k}", "lab": f"{s['lab']}#{k}"} for k in range(big_mult) for s in series]
    big = [one(big_design) for _ in range(n_big)]
    cols = ["s_b", "s_a", "s", "curve RMSE", "peak t25", "converged"]
    return TRUE, pd.DataFrame(real, columns=cols), pd.DataFrame(big, columns=cols), peak_info(fit_true)[1]


# ------------------------------------------------------------------ main
def main_stage_rule(rule):
    """Repair run (12-07, critique F1): primary df only, one stage rule; writes *_{rule}_* files."""
    global STAGE_RULE
    STAGE_RULE = rule
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    sfx = F.RUN_SUFFIX
    p, q = lolo(series, labs, PRIMARY_DF)
    tag = {"gwanpua": "stagerule", "nostage": "nostage"}[rule]
    pd.DataFrame(p).to_csv(F.OUT / f"sitar_baseline{sfx}_{tag}_points.csv", index=False)
    q = pd.DataFrame(q)
    q.to_csv(F.OUT / f"sitar_baseline{sfx}_{tag}_shape.csv", index=False)
    ls, la = lab_means(q, "Shape score"), lab_means(q, "Abs log-RMSE")
    print(q[["Held-out lab", "Series", "Stage", "Shift group size", "Predicted shift b_bar (d)", "Shape score"]]
          .round(3).to_string(index=False))
    print(f"SITAR-type df={PRIMARY_DF}, stage rule {rule} ({F.DEV_SET_ID}): shape {ls.mean():.3f} "
          f"per lab {ls.round(3).to_dict()}; abs {la.mean():.3f}")


def main():
    if "--stage-rule" in sys.argv:
        return main_stage_rule(sys.argv[sys.argv.index("--stage-rule") + 1])
    t0 = time.time()
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    sfx = F.RUN_SUFFIX
    pts, per = [], []
    for df in (PRIMARY_DF, *SENS_DF):
        p, q = lolo(series, labs, df)
        pts += p
        per += q
    pd.DataFrame(pts).to_csv(F.OUT / f"sitar_baseline{sfx}_points.csv", index=False)
    per = pd.DataFrame(per)
    per.to_csv(F.OUT / f"sitar_baseline{sfx}_shape.csv", index=False)
    t_lolo = time.time() - t0

    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(per.drop(columns=["Primary"]).round(3).to_string(index=False))
    print(f"\nDEV SET {F.DEV_SET_ID} ({len(labs)} labs, {len(series)} series)")
    summ = {}
    for df in (PRIMARY_DF, *SENS_DF):
        d = per[per["df"] == df]
        ls, la = lab_means(d, "Shape score"), lab_means(d, "Abs log-RMSE")
        summ[df] = (ls, la)
        tag = "PRIMARY" if df == PRIMARY_DF else "sensitivity"
        print(f"SITAR df={df} ({tag}): development shape score = {ls.mean():.3f}; abs log-RMSE = {la.mean():.3f}"
              f"   per lab shape: {ls.round(3).to_dict()}   per lab abs: {la.round(3).to_dict()}")

    shp, absr = saved_baselines(sfx)
    tab = pd.DataFrame({**{f"SITAR df={df}": summ[df][0] for df in summ}, **shp})
    tab.loc["MEAN over labs"] = tab.mean()
    taba = pd.DataFrame({**{f"SITAR df={df}": summ[df][1] for df in summ}, **absr})
    taba.loc["MEAN over labs"] = taba.mean()
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print("\nDevelopment shape score by held-out lab (lower is better):")
        print(tab.round(3).to_string())
        print("\nAbsolute log-RMSE by held-out lab (lower is better):")
        print(taba.round(3).to_string())
    diff = summ[PRIMARY_DF][0] - shp["Gwanpua v2"]
    print("\nSITAR df=5 minus Gwanpua v2, shape score per lab:", diff.round(3).to_dict())
    print(f"Labs where SITAR df=5 is better than Gwanpua v2 (shape): {int((diff < 0).sum())} of {len(diff)}")

    print("\nSanity check 1: in-sample fit on all development series")
    ins = in_sample(series)
    for df, fit, npk, tpk, amp in ins:
        print(f"  df={df}: s_a={fit['s_a']:.3f}, s_b={fit['s_b']:.3f} d, s={fit['s']:.3f}, local maxima of h in "
              f"knot range={npk}, peak t25={tpk:.2f} d, h range={amp:.2f} log units, starts agreeing="
              f"{fit['starts_agree']}/{N_STARTS}, converged={fit['success']}")
        print("        conditional-mode shifts b_i (d):", {k: round(v, 2) for k, v in fit["b"].items()})
    print(f"  knots (df=5): {np.round(ins[0][1]['knots'], 2).tolist()}")

    print("\nSanity check 2: simulated data from a known curve on the real design")
    TRUE, real, big, tpk_true = simulation_check(series, ins[0][1])
    print(f"  truth: {TRUE}, true peak t25 = {tpk_true:.2f} d")
    for nm, d in (("real design", real), ("design x4 (4x series, 4x pseudo-labs)", big)):
        print(f"  {nm}: {len(d)} replicates; s_b median {d['s_b'].median():.2f} (IQR {d['s_b'].quantile(.25):.2f}"
              f"-{d['s_b'].quantile(.75):.2f}); s_a median {d['s_a'].median():.2f}; s median {d['s'].median():.3f};"
              f" curve RMSE median {d['curve RMSE'].median():.3f}; peak t25 median {d['peak t25'].median():.2f};"
              f" converged {int(d['converged'].sum())}/{len(d)}")
    print(f"\nRuntime: LOLO {t_lolo:.0f} s, total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
