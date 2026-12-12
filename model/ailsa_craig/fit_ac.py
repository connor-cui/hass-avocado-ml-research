"""Stage 3: penalised fit of the Gwanpua (2018) ethylene module to Ailsa Craig series.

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

DATA = ROOT / "data" / "experimental" / "ailsa_craig" / "Ailsa_Craig_Integrated.csv"
OUT = ROOT / "results" / "ailsa_craig_fit"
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
CENSORED = {"MA16-F1-MG1": (0.0, 1.0), "YOK09-F5-WT-no1MCP": (1.0,)}
EA_CLIM_DEFAULT = 59000.0


def kdiff_ref_from_25c(k25):
    """Reference (283 K) kdiff giving k25 at 25 C with the fixed Ea_diff."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF
    return k25 / arrhenius(1.0, EA_DIFF, 298.15)
F0_PRIOR_MU, F0_PRIOR_SD = logit(0.24), 2.5
LAB_SD, SUM_SD = 0.6, 0.05

DEV_SERIES_PRE_SCREEN = ["YOK09-F5-WT-no1MCP", "SAL07-F2A-WT", "GAM20-F2A-MG", "GAM20-F2B-BR", "GAM20-F2C-EO",
                         "MA16-F1-MG1", "MA16-AF1-MG2", "MA16-AF1-MG3", "ITO21-F3C-WT", "LI20-F2B-AIR",
                         "WU26-F2B-CON", "CAN09-T1-MGH", "CAN09-T1-RRH"]
# Protocol-fitness screen (2026-12-05, user request; rules and evidence in docs/ailsa_craig_protocol_screen.md).
# These controls were kept enclosed without ethylene scrubbing, so headspace ethylene built up (rule X3); each
# was confirmed in the paper's own Methods. Excluded from fitting, not deleted. Post hoc (logged).
_X3 = {"YOK09-F5-WT-no1MCP": "X3: airtight chamber with soda lime, opened once a day for ventilation",
       "LI20-F2B-AIR": "X3: air-tight 1 L container, kept continually, air replaced every 24 h",
       "WU26-F2B-CON": "X3: sealed container, gas replaced every 24 h for 3 cycles"}
# 2026-12-05, after the double critique: ITO21's only temperature sentence describes the firmness fruit, so its
# ethylene series fails X4 as written. Decided before any 4-lab result was seen: the rule is applied as written
# (PRIMARY, 4 labs); the 5-lab set stays as a pre-specified sensitivity analysis. Select with AC_DEV_SET.
DEV_SETS = {"screened_x4_20261205": (dict(_X3, **{"ITO21-F3C-WT": "X4: no stated storage temperature for the "
                                                  "ethylene fruit (the 25 C sentence is about firmness fruit)"}), "_x4"),
            "screened_20261205": (_X3, "_scr"),
            # 2026-12-06 (post hoc sensitivity, after the 4-lab results were seen): the 4-lab set at 20 C only.
            # MA16 is the only 25 C lab, so in the 4-lab LOLO it is a temperature transfer for every method and
            # trains the 25 C behaviour of the others; this set removes it from training and testing alike.
            "screened_x4_20C_20261206": (dict(_X3, **{
                "ITO21-F3C-WT": "X4 (as in the 4-lab set)",
                "MA16-F1-MG1": "20 C-only sensitivity set: MA16 is the only 25 C lab",
                "MA16-AF1-MG2": "20 C-only sensitivity set: MA16 is the only 25 C lab",
                "MA16-AF1-MG3": "20 C-only sensitivity set: MA16 is the only 25 C lab"}), "_20c")}
# Test-B step 3 (2026-12-12; additive training-set registry only, logged as a clarification in the deviations log
# row "Test-B step 3 (6-lab refit) resolutions"; plan docs/ailsa_craig_testB_step3_refit_PLAN.md). Training set = the
# 4 primary development labs (x4 exclusions) plus the 4 test-A headline series, which have no stated temperature and
# are fitted at an assumed temperature (22 C primary; 19 and 25 C sensitivity). The 3 BTI-network papers are one lab.
TESTB_TRAIN_EXTRA = ["BAR12-F4B-AC", "CHY24-F1F-30H", "GAR24-F4B-C", "WAN14-F5B-AC"]
TESTB_CLUSTER_OF = {"BAR12": "BTI", "CHY24": "BTI", "GAR24": "BTI", "WAN14": "HZAU"}
ASSUMED_TEMP = {}
for _T, _sfx in ((22, "_b6"), (19, "_b6t19"), (25, "_b6t25")):
    DEV_SETS[f"testB_train6_T{_T}_20261212"] = (DEV_SETS["screened_x4_20261205"][0], _sfx)
    ASSUMED_TEMP[f"testB_train6_T{_T}_20261212"] = {s: float(_T) for s in TESTB_TRAIN_EXTRA}
DEV_SET_ID = os.environ.get("AC_DEV_SET", "screened_x4_20261205")   # recorded in every fit's options
EXCLUDED, RUN_SUFFIX = DEV_SETS[DEV_SET_ID]   # suffix is appended to tags and untagged outputs
DEV_SERIES = [s for s in DEV_SERIES_PRE_SCREEN if s not in EXCLUDED] + (
    TESTB_TRAIN_EXTRA if DEV_SET_ID in ASSUMED_TEMP else [])
TEST_A = ["BAR12-F4B-AC", "CHY24-F1F-30H", "GAR24-F4B-C", "WAN14-F5B-AC"]


def lab_of(dataset_id: str) -> str:
    prefix = dataset_id.split("-")[0]
    return TESTB_CLUSTER_OF.get(prefix, prefix) if DEV_SET_ID in ASSUMED_TEMP else prefix


# Stage 1 digitisation floor (bug fix 11, 2026-12-02): 3% of value plus max(point tolerance, 1% of the
# series' full scale) in quadrature; doubled for line-only / hidden-marker / low-resolution series;
# plus a time-axis term sigma_t*|dy/dt| where day placement is uncertain.
DOUBLE_FLOOR = {"SAL07-F2A-WT", "BAR12-F4B-AC", "CHY24-F1F-30H", "CHY24-F1F-20H", "CHY24-F1F-15H"}
TIME_SD = {"SAL07-F2A-WT": 0.5}


def digitisation_sd(ds, t, y, tol):
    fs = max(float(np.max(y)), 1e-9)                    # series full scale used as the axis proxy
    sd = np.sqrt((0.03 * y) ** 2 + np.maximum(tol, 0.01 * fs) ** 2)
    if ds in DOUBLE_FLOOR:
        sd = 2.0 * sd
    if ds in TIME_SD and len(t) > 1:
        sd = np.sqrt(sd ** 2 + (TIME_SD[ds] * np.abs(np.gradient(y, t))) ** 2)
    return sd


DUPLICATES = DATA.parent / "duplicates.csv"


def duplicate_guard(ids):
    """Fix 30 (2026-12-04): refuse to pool a series with its recorded duplicate (duplicates.csv)."""
    if not DUPLICATES.exists():
        return
    dup = pd.read_csv(DUPLICATES)
    ids = set(ids)
    for _, r in dup.iterrows():
        if r["Dataset ID"] in ids and r["Duplicate of"] in ids:
            raise ValueError(f"{r['Dataset ID']} duplicates {r['Duplicate of']}; do not pool both")


def load_series(ids, default_temp=None):
    duplicate_guard(ids)
    d = pd.read_csv(DATA, encoding="utf-8-sig")
    out = []
    for ds in ids:
        g = d[d["Dataset ID"] == ds].copy()
        g["t"] = pd.to_numeric(g["Time (days)"], errors="coerce")
        g["y"] = pd.to_numeric(g[ETH], errors="coerce")
        g = g.dropna(subset=["t", "y"]).sort_values("t")
        temp = pd.to_numeric(g[TEMP], errors="coerce").median()
        if np.isnan(temp):
            dflt = default_temp if default_temp is not None else ASSUMED_TEMP.get(DEV_SET_ID, {}).get(ds)  # test-B step 3
            if dflt is None:
                raise ValueError(f"{ds} has no temperature")
            temp = dflt
        tol = pd.to_numeric(g.get("Extraction tolerance"), errors="coerce").fillna(0).to_numpy()
        y = g["y"].to_numpy()
        sd_dig = digitisation_sd(ds, g["t"].to_numpy(), y, tol) / (y + C_LOG)
        out.append({"id": ds, "lab": lab_of(ds), "t": g["t"].to_numpy(), "y": y, "temp": float(temp),
                    "sd_dig": sd_dig})
    return out


class Problem:
    """Parameter vector: [4 shared logs] + [n_series logit f0] + [n_lab log scale]."""

    def __init__(self, series, sigma=0.3, fixed=None, c0_mode="phi0", free_ea=False, ext=None,
                 weighting="series", censor=False):
        self.series = series
        self.labs = sorted({s["lab"] for s in series})
        self.lab_idx = [self.labs.index(s["lab"]) for s in series]
        self.ns, self.nl = len(series), len(self.labs)
        self.sigma = sigma
        self.fixed = dict(fixed or {})     # e.g. {"kdiff_ref": 10.0}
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
        per_lab = {lab: sum(1 for s in series if s["lab"] == lab) for lab in self.labs}
        if weighting == "series":
            self.w = [1.0 / np.sqrt(len(s["t"])) for s in series]
        elif weighting == "lab":
            self.w = [np.sqrt((self.ns / self.nl) / (per_lab[s["lab"]] * len(s["t"]))) for s in series]
        else:
            raise ValueError(weighting)
        names = list(SHARED) + (["Ea_clim"] if free_ea else []) + ([EXT_PARAM[ext]] if ext else [])
        if not free_ea:
            self.fixed.setdefault("Ea_clim", EA_CLIM_DEFAULT)
        self.free_shared = [k for k in names if k not in self.fixed]

    def options(self):
        return {"fixed": self.fixed, "c0_mode": self.c0_mode, "free_ea": self.free_ea, "ext": self.ext,
                "weighting": self.weighting, "censor": self.censor, "dev_set": DEV_SET_ID}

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
        n_rows = sum(n_data) + self.ns + self.nl + 1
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
                r = (np.log(ser["y"] + C_LOG) - np.log(yhat + C_LOG)) / sd * w
                m = self.cens[i]
                if m.any():   # Tobit: P(y <= LOD) = Phi((log(LOD + c) - log(yhat + c)) / sd)
                    z = (np.log(self.lod[i] + C_LOG) - np.log(yhat[m] + C_LOG)) / sd[m]
                    nll = -norm.logcdf(z)
                    r[m] = (np.sqrt(2 * nll + 1e-6) - np.sqrt(1e-6)) * w
                if not np.all(np.isfinite(r)):
                    raise RuntimeError
            except (RuntimeError, ValueError):
                r = np.full(len(ser["t"]), 50.0)
            res.append(r)
        k = len(self.free_shared)
        res.append((x[k:k + self.ns] - F0_PRIOR_MU) / F0_PRIOR_SD)
        res.append(s / LAB_SD)
        res.append(np.atleast_1d(s.sum() / SUM_SD))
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
            r.append(np.sqrt(np.mean((np.log(ser["y"][keep] + C_LOG) - np.log(yhat[keep] + C_LOG)) ** 2)))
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
    shared, f0, s = prob.unpack(np.asarray(best["x"]))
    return {"shared": shared,
            "f0": dict(zip([s_["id"] for s_ in prob.series], np.round(f0, 4).tolist())),
            "lab_scale": dict(zip(prob.labs, np.round(np.exp(s), 4).tolist())),
            "sigma": prob.sigma, "cost": best["cost"],
            "rmse_log_by_series": dict(zip([s_["id"] for s_ in prob.series],
                                           np.round(prob.data_rmse_log(np.asarray(best["x"])), 4).tolist()))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["fit"])
    ap.add_argument("--starts", type=int, default=60)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--fix-kdiff", type=float, default=None, help="kdiff_ref at 283 K")
    ap.add_argument("--kdiff25", type=float, default=None, help="fix kdiff to this value at 25 C (d-1)")
    ap.add_argument("--c0", choices=["phi0", "qss"], default="phi0")
    ap.add_argument("--free-ea", action="store_true", help="estimate Ea_clim instead of fixing 59 kJ/mol")
    ap.add_argument("--ext", choices=list(EXT_PARAM), default=None, help="labelled tomato extension")
    ap.add_argument("--weighting", choices=["series", "lab"], default="series",
                    help="data weights: per series (original) or per lab then series (fix 20)")
    ap.add_argument("--censor", action="store_true", help="left-censored likelihood for non-detects (fix 24)")
    ap.add_argument("--tag", default="dev_full" + RUN_SUFFIX)
    a = ap.parse_args()
    # Fix 2026-12-06 (code audit item 6): the tag must carry the development-set suffix, so a run on one set
    # can never overwrite the other set's files.
    if not a.tag.endswith(RUN_SUFFIX):
        raise SystemExit(f"--tag {a.tag!r} must end with {RUN_SUFFIX!r} for development set {DEV_SET_ID}")
    OUT.mkdir(parents=True, exist_ok=True)
    series = load_series(DEV_SERIES)
    fixed = {}
    if a.fix_kdiff:
        fixed["kdiff_ref"] = a.fix_kdiff
    if a.kdiff25:
        fixed["kdiff_ref"] = float(kdiff_ref_from_25c(a.kdiff25))
    prob = Problem(series, sigma=0.3, fixed=fixed, c0_mode=a.c0, free_ea=a.free_ea, ext=a.ext,
                   weighting=a.weighting, censor=a.censor)
    t0 = time.time()
    res, hist = fit_until_sigma_converges(prob, a.starts, a.workers)
    # Final acceptance round at the converged sigma: fresh random starts only (plus the incumbent).
    final = multistart(prob, a.starts, a.workers, seed=9001, extra=[res[0]["x"]])
    final = [r for r in final if r.get("ok") or np.isfinite(r["cost"])]
    best = final[0]
    tol = 1e-3 * max(1.0, abs(best["cost"]))
    rand = [r for r in final if r["random"]]
    n_hit = sum(1 for r in rand if r["cost"] - best["cost"] <= tol)
    summ = summarise(prob, best)
    summ.update({"random_starts_final": len(rand), "random_starts_reaching_best": n_hit,
                 "starts_reaching_best": n_hit, "sigma_history": hist,
                 "neg_loglik": prob.neg_loglik(np.asarray(best["x"])),
                 "fixed": prob.fixed, "options": prob.options(),
                 "minutes": round((time.time() - t0) / 60, 1),
                 "waterfall": [r["cost"] for r in final],
                 "final_seed_block": 9001})
    (OUT / f"fit_{a.tag}.json").write_text(json.dumps(summ, indent=2))
    (OUT / f"fit_{a.tag}_best_x.json").write_text(json.dumps(best["x"]))
    print(json.dumps({k: summ[k] for k in ["shared", "lab_scale", "sigma", "cost", "starts_reaching_best",
                                           "minutes"]}, indent=1))


if __name__ == "__main__":
    main()
