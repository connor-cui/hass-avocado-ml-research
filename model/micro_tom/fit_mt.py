"""Micro-Tom adaptation of the Stage 3 penalised fit (pre-planned adaptation; brief "code_reuse", protocol v1.0
sections 7-8).

PROVENANCE: copied from model/ailsa_craig/fit_ac.py at tag cultivar-pipeline-v1
(commit fa40099d0ece49e5e8bd9b3d7749b5559def5792), SHA-256
a7df8a362e300294feade3ad5b341487b2b5025a12f554b2d9fb4edbb53166e2. AI-adapted (Claude), 2026-12-13.
Changes (data/path bindings and cultivar-specific needs stated in the protocol only):
  1. data come from model/micro_tom/data_mt.py (scoring-lock guard); outputs go to results/micro_tom_fit/;
  2. per-series log offset c_i (protocol section 7) instead of the single 0.1;
  3. the lab scale is per lab x basis (section 7); data weights are per lab (cluster) then series, times the
     quality-label weight (section 6: w_i / (L n_l n_i));
  4. fixed priors N(parent, 1.0^2) on log theta (= kdiff Km_clim / Vmax at 25 C) and log kclim at 25 C (section 8;
     parent = the Ailsa Craig fit fit_qss_k15_lw_x4.json at the tag; avocado parent as a sensitivity);
  5. kdiff fixed at 15 d^-1 at 25 C and c0_mode = qss by default (section 8);
  6. the Ailsa Craig series lists, censoring table and dev-set machinery are removed; the Student-t likelihood
     (nu = 4) is added as the section 7/12 sensitivity;
  7. acceptance outputs (starts within 0.1 NLL, bound check, threshold check) are computed in summarise().
Original docstring follows.

Stage 3: penalised fit of the Gwanpua (2018) ethylene module to Ailsa Craig series.

Design (docs/ailsa_craig_fit_plan.md):
- shared: log Vmax, log kdiff_ref, log kclim_ref, log Km_clim (reference T 283 K, Ea fixed);
- per series: logit f_clim,0 with a weak prior N(logit 0.24, 2.5^2);
- per lab: log scale factor s with prior N(0, 0.6^2) and a soft sum-to-zero constraint;
- data residual on log(y + 0.1), weighted 1/sqrt(n_series), sd = sqrt(sigma^2 + sd_dig^2) where
  sd_dig is the Stage 1 digitisation floor (3% of value + extraction tolerance) on the log scale.

Run:  python -I model/ailsa_craig/fit_ac.py fit --starts 60 --workers 5
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import expit, logit
from scipy.stats import norm
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig.simulate_ac import simulate_efflux, simulate_efflux_multi  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
from model.micro_tom import data_mt as DM  # noqa: E402
ETH, TEMP = "Ethylene (µL/kg/h)", "Temp (°C)"
C_LOG = 0.1
SHARED_ALL = ["Vmax", "kdiff_ref", "kclim_ref", "Km_clim", "Ea_clim", "p_ripe", "b_tail", "p_basal", "k_lag",
              "s_disp"]
SHARED = SHARED_ALL[:4]
LOG_LO = np.log([1e-3, 0.1, 0.01, 1e-7, 2.0e4, 1e-6, 0.3, 1e-8, 0.05, 0.02])
LOG_HI = np.log([2.0, 100.0, 20.0, 0.05, 1.5e5, 1.0, 6.0, 1e-2, 50.0, 3.0])
# Labelled tomato extensions (not in Gwanpua 2018). basal/lag added 2026-12-04 (critique 31/32).
EXT_PARAM = {"ripe": "p_ripe", "tail": "b_tail", "basal": "p_basal", "lag": "k_lag", "disp": "s_disp"}
# Fruit-to-fruit ripening spread (critique 33, 2026-12-04): a lab curve is the mean over fruit whose logit f0 is
# spread N(logit f0, s_disp^2) around the series value; 5-node Gauss-Hermite quadrature.
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(5)
GH_W = GH_W / GH_W.sum()
# Critique fix (2026-12-04, both reviewers): the integrand has a step at the take-off threshold f* and a
# near-singular region just above it (time to take-off diverges), so 5-node Gauss-Hermite was off by up to
# ~1.3 log units. Now: Gauss-Legendre on the probability scale u = Phi(z), split at
# u* = Phi((logit f* - logit f0) / s_disp), DISP_N nodes per side clustered towards u* (u = u* +- v^3),
# all fruit solved in one stacked ODE (simulate_efflux_multi). Checked against a 600-node reference at
# the saved fold optima: max error 0.025 log units (5-node GH: 1.37). With no threshold, split at the median.
DISP_N, DISP_P = 16, 3
GL_X, GL_W = np.polynomial.legendre.leggauss(DISP_N)


def disp_nodes(lf, sd, lfs=None):
    """Nodes (logit f0 values) and weights for E[g(lf + sd * Z)], Z ~ N(0, 1), split at logit f* = lfs."""
    u_s = norm.cdf((lfs - lf) / sd) if lfs is not None and np.isfinite(lfs) else 0.5
    u_s = float(np.clip(u_s, 1e-12, 1 - 1e-12))
    v, wv = (GL_X + 1) / 2, GL_W / 2
    dv = DISP_P * v ** (DISP_P - 1) * wv
    u = np.r_[u_s - u_s * v ** DISP_P, u_s + (1 - u_s) * v ** DISP_P]
    w = np.r_[u_s * dv, (1 - u_s) * dv]
    u = np.clip(u, 1e-15, 1 - 1e-15)
    return lf + sd * norm.ppf(u), w
# Left-censored points (critique 24, 2026-12-04): markers on the x-axis or hidden low markers, by series and day.
# Censoring level = lowest non-censored value in the series ("lowest positive value plotted" rule).
# Critique fix (2026-12-04, both reviewers): YOK09 day 3 removed. Its recorded value (0.21) is above the
# censoring level (0.15), so treating it as "<= 0.15" contradicted the reading; critique 24 named day 1 only.
CENSORED = {}   # Micro-Tom: no censored points are specified by the protocol
EA_CLIM_DEFAULT = 59000.0


def kdiff_ref_from_25c(k25):
    """Reference (283 K) kdiff giving k25 at 25 C with the fixed Ea_diff."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF
    return k25 / arrhenius(1.0, EA_DIFF, 298.15)
F0_PRIOR_MU, F0_PRIOR_SD = logit(0.24), 2.5
LAB_SD, SUM_SD = 0.6, 0.05

# ---- Micro-Tom bindings (protocol v1.0) ---------------------------------------------------------------------
KDIFF25 = 15.0                     # section 8: fixed at 15 d^-1 at 25 C (10 and 25 are sensitivities)
PRIOR_SD_SHARED = 1.0              # section 8: fixed prior SD on log theta and log kclim(25 C)
PARENT_FILE = "results/ailsa_craig_fit/fit_qss_k15_lw_x4.json"
PARENT_SHA256 = "979964844a52b9caa6b7aaaaa96a926ab7e03cfc2046f8066d97da60459b495c"
RUN_SUFFIX = "_mt"
DEV_SET_ID = "micro_tom_v1.0"


def parent_shared(source="ailsa_craig"):
    """Shared values of the prior parent. 'ailsa_craig' is read from the tag's committed bytes and hash-checked;
    'avocado' is computed from Gwanpua (2018) Table 2 by model/micro_tom/avocado_parent.py."""
    import hashlib
    import subprocess
    if source == "ailsa_craig":
        raw = subprocess.run(["git", "-C", str(ROOT), "show", f"cultivar-pipeline-v1:{PARENT_FILE}"],
                             capture_output=True, check=True).stdout
        if hashlib.sha256(raw).hexdigest() != PARENT_SHA256:
            raise RuntimeError("parent fit hash mismatch")
        return json.loads(raw)["shared"]
    if source == "avocado":
        from model.micro_tom.avocado_parent import avocado_shared
        return avocado_shared()
    raise ValueError(source)


def log_theta25_kclim25(shared):
    """Identifiable combinations on the log scale: theta = kdiff(25 C) Km_clim / Vmax and kclim(25 C)."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF
    tk = 298.15
    kd25 = arrhenius(shared["kdiff_ref"], EA_DIFF, tk)
    kc25 = arrhenius(shared["kclim_ref"], shared.get("Ea_clim", EA_CLIM_DEFAULT), tk)
    return float(np.log(kd25 * shared["Km_clim"] / shared["Vmax"])), float(np.log(kc25))


def load_series(ids, **kw):
    return DM.load_series(ids, **kw)


class Problem:
    """Parameter vector: [4 shared logs] + [n_series logit f0] + [n_lab log scale]."""

    def __init__(self, series, sigma=0.3, fixed=None, c0_mode="qss", free_ea=False, ext=None,
                 weighting="lab", censor=False, parent="ailsa_craig", prior_sd=PRIOR_SD_SHARED, lab_sd=None,
                 likelihood="gauss", free_kdiff=False):
        self.series = series
        # Micro-Tom change 3: the scale factor is per lab x basis; weights are per lab (cluster).
        self.labs = sorted({s["lab_basis"] for s in series})
        self.lab_idx = [self.labs.index(s["lab_basis"]) for s in series]
        self.clusters = sorted({s["lab"] for s in series})
        self.parent = parent
        self.prior_sd = prior_sd
        self.lab_sd = LAB_SD if lab_sd is None else lab_sd
        self.likelihood = likelihood
        self.free_kdiff = free_kdiff
        if parent is not None:
            ps = parent_shared(parent)
            self.prior_mu = np.array(log_theta25_kclim25(ps))
        else:
            self.prior_mu = None
        self.ns, self.nl = len(series), len(self.labs)
        self.sigma = sigma
        self.fixed = dict(fixed or {})     # e.g. {"kdiff_ref": 10.0}
        if not free_kdiff:
            self.fixed.setdefault("kdiff_ref", float(kdiff_ref_from_25c(KDIFF25)))
        self.c0_mode, self.free_ea, self.ext = c0_mode, free_ea, ext
        # Data weights (critique fix 20, 2026-12-04). "series": every series has total weight 1
        # (w = 1/sqrt(n), the original design). "lab": every lab has equal total weight, shared equally
        # by its series and then its points, which matches the per-lab scoring unit. Both give a total
        # weight of n_series, so the priors keep the same overall strength.
        self.weighting = weighting
        self.censor = censor
        self.cens, self.lod = [], []
        for s in series:
            m = np.isin(s["t"], CENSORED.get(s["id"], ())) if censor else np.zeros(len(s["t"]), bool)
            self.cens.append(m)
            self.lod.append(float(s["y"][~m].min()) if m.any() else np.nan)
        per_lab = {lab: sum(1 for s in series if s["lab"] == lab) for lab in self.clusters}
        ncl = len(self.clusters)
        if weighting == "series":
            self.w = [np.sqrt(s.get("weight", 1.0) / len(s["t"])) for s in series]
        elif weighting == "lab":
            # protocol section 6: point weight w_i / (L n_l n_i), scaled so the total is n_series as in the parent
            self.w = [np.sqrt(s.get("weight", 1.0) * (self.ns / ncl) / (per_lab[s["lab"]] * len(s["t"])))
                      for s in series]
        else:
            raise ValueError(weighting)
        names = list(SHARED) + (["Ea_clim"] if free_ea else []) + ([EXT_PARAM[ext]] if ext else [])
        if not free_ea:
            self.fixed.setdefault("Ea_clim", EA_CLIM_DEFAULT)
        self.free_shared = [k for k in names if k not in self.fixed]

    def options(self):
        return {"fixed": self.fixed, "c0_mode": self.c0_mode, "free_ea": self.free_ea, "ext": self.ext,
                "weighting": self.weighting, "censor": self.censor, "dev_set": DEV_SET_ID, "parent": self.parent,
                "prior_sd": self.prior_sd, "lab_sd": self.lab_sd, "likelihood": self.likelihood,
                "free_kdiff": self.free_kdiff}

    # ---- packing -------------------------------------------------------------------------
    def bounds(self):
        lo = [LOG_LO[SHARED_ALL.index(k)] for k in self.free_shared] + [-8.0] * self.ns + [-3.0] * self.nl
        hi = [LOG_HI[SHARED_ALL.index(k)] for k in self.free_shared] + [6.0] * self.ns + [3.0] * self.nl
        return np.array(lo), np.array(hi)

    def jac_sparsity(self):
        """Rows = residuals, cols = parameters. f0_i touches only series i (and its prior);
        a lab scale touches only that lab's series, its prior and the sum-to-zero row."""
        k = len(self.free_shared)
        n_data = [len(s["t"]) for s in self.series]
        n_rows = sum(n_data) + self.ns + self.nl + 1 + (2 if self.prior_mu is not None else 0)
        A = np.zeros((n_rows, k + self.ns + self.nl), dtype=int)
        row = 0
        for i, n in enumerate(n_data):
            A[row:row + n, :k] = 1
            A[row:row + n, k + i] = 1
            A[row:row + n, k + self.ns + self.lab_idx[i]] = 1
            row += n
        for i in range(self.ns):
            A[row + i, k + i] = 1
        row += self.ns
        for j in range(self.nl):
            A[row + j, k + self.ns + j] = 1
        row += self.nl
        A[row, k + self.ns:] = 1
        if self.prior_mu is not None:
            A[row + 1:row + 3, :k] = 1
        return A

    def unpack(self, x):
        k = len(self.free_shared)
        shared = {}
        for i, name in enumerate(self.free_shared):
            shared[name] = float(np.exp(x[i]))
        shared.update(self.fixed)
        f0 = expit(x[k:k + self.ns])
        s = x[k + self.ns:]
        return shared, f0, s

    # ---- model ---------------------------------------------------------------------------
    def predict(self, shared, f0_i, s_lab, ser, times=None):
        t = ser["t"] if times is None else times
        sd = shared.get("s_disp")
        if sd:
            lf = np.log(f0_i / (1.0 - f0_i))
            xs, ws = disp_nodes(lf, sd, self._logit_fstar(shared, ser["temp"]))
            f0s = np.clip(expit(xs), 1e-6, 1 - 1e-6)
            if shared.get("k_lag") is None:
                y = ws @ simulate_efflux_multi(
                    t, shared["Vmax"], shared["kdiff_ref"], shared["kclim_ref"], shared["Km_clim"], f0s,
                    ser["temp"], ea_clim=shared.get("Ea_clim", EA_CLIM_DEFAULT), c0_mode=self.c0_mode,
                    p_ripe=shared.get("p_ripe", 0.0), b_tail=shared.get("b_tail", 1.0),
                    p_basal=shared.get("p_basal", 0.0))
            else:
                y = sum(w * self._sim(shared, float(f), ser, t) for f, w in zip(f0s, ws))
            return np.exp(s_lab) * y
        return np.exp(s_lab) * self._sim(shared, f0_i, ser, t)

    @staticmethod
    def _logit_fstar(shared, temp_c):
        from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF, take_off_threshold
        if shared.get("p_ripe", 0.0) > 0 or shared.get("p_basal", 0.0) > 0:
            return None
        tk = temp_c + 273.15
        fs = take_off_threshold(shared["Vmax"], arrhenius(shared["kdiff_ref"], EA_DIFF, tk),
                                arrhenius(shared["kclim_ref"], shared.get("Ea_clim", EA_CLIM_DEFAULT), tk),
                                shared["Km_clim"], shared.get("b_tail", 1.0))
        return float(np.log(fs / (1 - fs))) if np.isfinite(fs) and 0 < fs < 1 else None

    def _sim(self, shared, f0_i, ser, t):
        return simulate_efflux(t, shared["Vmax"], shared["kdiff_ref"], shared["kclim_ref"],
                            shared["Km_clim"], float(f0_i), ser["temp"],
                            ea_clim=shared.get("Ea_clim", EA_CLIM_DEFAULT), c0_mode=self.c0_mode,
                            p_ripe=shared.get("p_ripe", 0.0), b_tail=shared.get("b_tail", 1.0),
                            p_basal=shared.get("p_basal", 0.0), k_lag=shared.get("k_lag"))

    def residuals(self, x):
        shared, f0, s = self.unpack(x)
        res = []
        for i, ser in enumerate(self.series):
            w = self.w[i]
            sd = np.sqrt(self.sigma ** 2 + ser["sd_dig"] ** 2)
            try:
                yhat = self.predict(shared, f0[i], s[self.lab_idx[i]], ser)
                c = ser.get("c", C_LOG)
                r = (np.log(ser["y"] + c) - np.log(yhat + c)) / sd
                if self.likelihood == "t4":   # Student-t, nu = 4, as a pseudo-residual sqrt(2 * nll)
                    r = np.sign(r) * np.sqrt(5.0 * np.log1p(r ** 2 / 4.0))
                r = r * w
                m = self.cens[i]
                if m.any():   # Tobit: P(y <= LOD) = Phi((log(LOD + c) - log(yhat + c)) / sd)
                    z = (np.log(self.lod[i] + c) - np.log(yhat[m] + c)) / sd[m]
                    nll = -norm.logcdf(z)
                    r[m] = (np.sqrt(2 * nll + 1e-6) - np.sqrt(1e-6)) * w
                if not np.all(np.isfinite(r)):
                    raise RuntimeError
            except (RuntimeError, ValueError):
                r = np.full(len(ser["t"]), 50.0)
            res.append(r)
        k = len(self.free_shared)
        res.append((x[k:k + self.ns] - F0_PRIOR_MU) / F0_PRIOR_SD)
        res.append(s / self.lab_sd)
        res.append(np.atleast_1d(s.sum() / SUM_SD))
        if self.prior_mu is not None:   # Micro-Tom change 4: N(parent, prior_sd^2) on log theta, log kclim(25 C)
            res.append((np.array(log_theta25_kclim25(shared)) - self.prior_mu) / self.prior_sd)
        return np.concatenate(res)

    def neg_loglik(self, x):
        """Gaussian negative log-likelihood of the penalised objective (comparable across sigma)."""
        r = self.residuals(x)
        n_data = sum(len(s["t"]) for s in self.series)
        logsd = 0.0
        for i, ser in enumerate(self.series):
            w = self.w[i]
            logsd += np.sum(np.log(np.sqrt(self.sigma ** 2 + ser["sd_dig"] ** 2) / w))
        return float(0.5 * np.sum(r ** 2) + logsd + 0.5 * n_data * np.log(2 * np.pi))

    def data_rmse_log(self, x):
        shared, f0, s = self.unpack(x)
        r = []
        for i, ser in enumerate(self.series):
            yhat = self.predict(shared, f0[i], s[self.lab_idx[i]], ser)
            # Critique fix (2026-12-04): censored points are bounds, not readings; leave them out of sigma.
            keep = ~self.cens[i]
            c = ser.get("c", C_LOG)
            r.append(np.sqrt(np.mean((np.log(ser["y"][keep] + c) - np.log(yhat[keep] + c)) ** 2)))
        return np.array(r)


def _one_start(args):
    prob, x0, seed = args
    lo, hi = prob.bounds()
    t0 = time.time()
    try:
        r = least_squares(prob.residuals, np.clip(x0, lo + 1e-9, hi - 1e-9), bounds=(lo, hi),
                          method="trf", x_scale="jac", max_nfev=300,
                          jac_sparsity=prob.jac_sparsity(), tr_solver="lsmr")
        return {"seed": seed, "cost": float(r.cost), "x": r.x.tolist(), "ok": bool(r.success),
                "nfev": int(r.nfev), "secs": round(time.time() - t0, 1)}
    except Exception as e:  # keep the multistart alive
        return {"seed": seed, "cost": float("inf"), "x": list(x0), "ok": False, "error": str(e)}


def starts(prob, n, seed=2026):
    lo, hi = prob.bounds()
    k = len(prob.free_shared)
    u = qmc.LatinHypercube(d=k, seed=seed).random(n)
    xs = []
    rng = np.random.default_rng(seed)
    for row in u:
        x = np.empty(len(lo))
        x[:k] = lo[:k] + row * (hi[:k] - lo[:k])
        x[k:k + prob.ns] = rng.normal(F0_PRIOR_MU, 1.0, prob.ns)
        x[k + prob.ns:] = 0.0
        xs.append(x)
    return xs


def multistart(prob, n, workers, seed=2026, extra=None):
    xs = starts(prob, n, seed)
    n_extra = 0
    if extra is not None:
        xs = [np.asarray(e) for e in extra] + xs
        n_extra = len(extra)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_one_start, [(prob, x, i) for i, x in enumerate(xs)]))
    for r in res:
        r["random"] = r["seed"] >= n_extra            # False for re-used seeds from an earlier round
        r["start_seed"] = seed
    return sorted(res, key=lambda r: r["cost"])


def refine_sigma(prob, x):
    """Set sigma to the (data-weighted) residual RMS on the log scale at x."""
    r = prob.data_rmse_log(x)
    prob.sigma = float(max(0.05, np.sqrt(np.mean(r ** 2))))
    return prob.sigma


def fit_until_sigma_converges(prob, n_random, workers, seed=2026, extra=None, max_rounds=5, rtol=0.01):
    """Bug fix 10: alternate (multistart fit | sigma update) until sigma changes by < rtol.
    Bug fix 9: acceptance counts only the fresh random starts of the final round; failed starts dropped."""
    history = []
    res = multistart(prob, n_random, workers, seed=seed, extra=extra)
    for rnd in range(max_rounds):
        best = next(r for r in res if r.get("ok") or np.isfinite(r["cost"]))
        old = prob.sigma
        new = refine_sigma(prob, np.asarray(best["x"]))
        history.append({"round": rnd, "sigma_used": old, "sigma_next": new, "best_cost": best["cost"]})
        if abs(new - old) / old < rtol:
            break
        res = multistart(prob, max(10, n_random // 3), workers, seed=seed + 101 * (rnd + 1),
                         extra=[r["x"] for r in res[:5]])
    return res, history


def summarise(prob, best):
    x = np.asarray(best["x"])
    shared, f0, s = prob.unpack(x)
    lt, lk = log_theta25_kclim25(shared)
    out = {"shared": shared,
           "f0": dict(zip([s_["id"] for s_ in prob.series], np.round(f0, 4).tolist())),
           "lab_scale": dict(zip(prob.labs, np.round(np.exp(s), 4).tolist())),
           "sigma": prob.sigma, "cost": best["cost"],
           "theta25": float(np.exp(lt)), "kclim25": float(np.exp(lk)),
           "rmse_log_by_series": dict(zip([s_["id"] for s_ in prob.series],
                                          np.round(prob.data_rmse_log(x), 4).tolist()))}
    # Acceptance pieces (protocol section 8): bounds and threshold
    k = len(prob.free_shared)
    lo, hi = prob.bounds()
    at_bound = {}
    for i, name in enumerate(prob.free_shared):
        rng = hi[i] - lo[i]
        at_bound[name] = bool(x[i] - lo[i] <= 0.01 * rng or hi[i] - x[i] <= 0.01 * rng)
    out["shared_at_bound"] = at_bound
    thr = {}
    for i, ser in enumerate(prob.series):
        lfs = prob._logit_fstar(shared, ser["temp"])
        lf0 = float(np.log(f0[i] / (1 - f0[i])))
        thr[ser["id"]] = {"logit_f0": round(lf0, 4), "logit_fstar": None if lfs is None else round(lfs, 4),
                          "above": bool(lfs is not None and lf0 > lfs)}
    out["threshold"] = thr
    return out


def acceptance_count(final, tol=0.1):
    """Random starts ending within tol of the best negative log-likelihood (cost differences equal NLL
    differences at fixed sigma)."""
    best = final[0]["cost"]
    rand = [r for r in final if r["random"]]
    return len(rand), sum(1 for r in rand if r["cost"] - best <= tol)


SETS = {}   # filled by model/micro_tom/sets_mt.py (primary and sensitivity series sets)


def main():
    from model.micro_tom import sets_mt
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["fit"])
    ap.add_argument("--set", default="primary", help="series set name in sets_mt.SETS")
    ap.add_argument("--starts", type=int, default=100)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--kdiff25", type=float, default=KDIFF25)
    ap.add_argument("--free-kdiff", action="store_true", help="variant V1")
    ap.add_argument("--parent", choices=["ailsa_craig", "avocado", "none"], default="ailsa_craig")
    ap.add_argument("--lab-sd", type=float, default=None, help="variant V4: 0.3")
    ap.add_argument("--likelihood", choices=["gauss", "t4"], default="gauss")
    ap.add_argument("--sd-mult", type=float, default=1.0)
    ap.add_argument("--offset-rule", choices=["primary", "one_percent"], default="primary")
    ap.add_argument("--fixed-parent", action="store_true", help="fallback package: parent shared values held fixed")
    ap.add_argument("--no-rerun", action="store_true", help="smoke tests only: skip the 300-start rerun")
    ap.add_argument("--e1-cap", action="store_true", help="exploratory E1: production capacity (1 - f)^cap")
    ap.add_argument("--tag", default="dev_full" + RUN_SUFFIX)
    a = ap.parse_args()
    if not a.tag.endswith(RUN_SUFFIX):
        raise SystemExit(f"--tag must end with {RUN_SUFFIX}")
    OUT.mkdir(parents=True, exist_ok=True)
    series = load_series(sets_mt.SETS[a.set], sd_dig_mult=a.sd_mult, offset_rule=a.offset_rule)
    fixed = {}
    if not a.free_kdiff:
        fixed["kdiff_ref"] = float(kdiff_ref_from_25c(a.kdiff25))
    if a.fixed_parent:
        ps = parent_shared("ailsa_craig")
        fixed.update({k: ps[k] for k in ["Vmax", "kclim_ref", "Km_clim"]})
    cls = Problem
    extra = None
    if a.e1_cap:
        from model.micro_tom.capacity_mt import CAP_NESTED, ProblemCap
        cls = ProblemCap
        xb = np.asarray(json.loads((OUT / f"fit_dev_full{RUN_SUFFIX}_best_x.json").read_text()), float)
        k = len(SHARED) - (0 if a.free_kdiff else 1)
        extra = [np.r_[xb[:k], np.log(CAP_NESTED), xb[k:]]]
    prob = cls(series, sigma=0.3, fixed=fixed, c0_mode="qss", weighting="lab",
               parent=None if (a.parent == "none" or a.fixed_parent) else a.parent,
               lab_sd=a.lab_sd, likelihood=a.likelihood, free_kdiff=a.free_kdiff)
    t0 = time.time()
    res, hist = fit_until_sigma_converges(prob, max(10, a.starts // 3), a.workers, extra=extra)
    final = multistart(prob, a.starts, a.workers, seed=9001, extra=[res[0]["x"]])
    final = [r for r in final if r.get("ok") or np.isfinite(r["cost"])]
    n_rand, n_hit = acceptance_count(final)
    rerun = False
    if n_hit < 5 and prob.free_shared and not a.no_rerun:
        more = multistart(prob, 300, a.workers, seed=9301, extra=[final[0]["x"]])
        final = sorted(final + [r for r in more if r.get("ok") or np.isfinite(r["cost"])],
                       key=lambda r: r["cost"])
        n_rand, n_hit = acceptance_count(final)
        rerun = True
    best = final[0]
    summ = summarise(prob, best)
    summ.update({"set": a.set, "series": [s_["id"] for s_ in series],
                 "random_starts_final": n_rand, "random_starts_within_0p1_nll": n_hit, "rerun_300": rerun,
                 "convergence_pass": bool(n_hit >= 5 or not prob.free_shared),
                 "sigma_history": hist, "neg_loglik": prob.neg_loglik(np.asarray(best["x"])),
                 "fixed": prob.fixed, "options": prob.options(), "minutes": round((time.time() - t0) / 60, 1),
                 "waterfall": [r["cost"] for r in final], "final_seed_block": 9001,
                 "secs_per_start": [r.get("secs") for r in final]})
    (OUT / f"fit_{a.tag}.json").write_text(json.dumps(summ, indent=2))
    (OUT / f"fit_{a.tag}_best_x.json").write_text(json.dumps(best["x"]))
    print(json.dumps({k: summ[k] for k in ["shared", "theta25", "kclim25", "lab_scale", "sigma", "cost",
                                           "random_starts_within_0p1_nll", "shared_at_bound", "minutes"]}, indent=1))


if __name__ == "__main__":
    main()
