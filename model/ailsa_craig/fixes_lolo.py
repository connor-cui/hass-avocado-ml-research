"""Fix study (docs/ailsa_craig_fix_study_PLAN_20261213.md): like-for-like LOLO of 5 pre-declared variants.

AI-written (Claude), 2026-12-13, under the student's overnight instruction. EXPLORATORY DEVELOPMENT WORK: it never
changes the frozen test-B protocol, never touches test-B data and never re-scores test A as confirmation.
The frozen modules (fit_ac.py, simulate_ac.py, evaluate_ac.py; fit_ac.py is hashed) are imported, NOT edited.

Pipeline (identical for every variant, including the baseline, so comparisons are like-for-like):
- data: development set testB_train6_T22_20261212 (13 series, 6 labs);
- per held-out lab: fit on the other 5 labs with fit_ac's penalised least squares (lab weighting, qss start,
  kdiff fixed at 15 /d at 25 C, Ea_clim fixed at 59 kJ/mol unless the variant frees it), N_STARTS fold-only Latin
  hypercube starts, sigma refined until it changes < 1 %;
- cold prediction of each held-out series: f0 = median training logit f0 of the same stage (MG / lateMG / BR+,
  else all), lab scale 1; predictive distribution = equal-weight mixture over the same-stage training f0 values,
  each with Gaussian sigma (fold sigma, plus digitisation SD) on log(y + 0.1);
- scores: per-lab mean over series of log-RMSE (primary), CRPS, PIT coverage, rise-phase RMSE, low-signal bias, DW.
This pipeline is simpler than evaluate_ac.lolo (no f* gap reference), so its baseline number differs from the
official 1.017; only within-pipeline differences are interpreted.

Variants (declared in results/ailsa_craig_fixes/variants.csv before the first fit):
  base      Gwanpua v2 structure as fitted in step 3 (reference)
  ea_prior  Ea_clim free with prior log Ea ~ N(ln 55 kJ/mol, 0.30^2) (tomato colour-timing literature)
  lag       first-order lag on ethylene-forming capacity (existing extension k_lag; re-run on the 6-lab set)
  hill      Hill exponent n on the ethylene gate C^n / (Km^n + C^n), n in [1, 8]
  hill_lag  both hill and lag
Round 2 (declared 2026-12-13 02:55, after the research report and before any round-1 result):
  cap       production capacity grows with ripening: dC/dt = Vmax f^m df/dt - kdiff C, m in (0.01, 8]
            (ACC oxidase accumulates during ripening; breaks the f <-> 1-f mirror symmetry of the peak)
  hier      calibration only, computed for every variant from the same fits: the cold predictive also
            integrates over the unknown lab scale, log s ~ N(0, SD of the fold's fitted log lab scales)
Usage: .venv/Scripts/python.exe -I model/ailsa_craig/fixes_lolo.py <variant> [--workers 4] [--starts 8]
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("AC_DEV_SET", "testB_train6_T22_20261212")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.integrate import odeint  # noqa: E402
from scipy.optimize import brentq  # noqa: E402
from scipy.special import expit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig.simulate_ac import (ATOL, EA_DIFF, F_TOL, PHI0_NMOL, RHO_TOMATO, RTOL, arrhenius,  # noqa: E402
                                           efflux_nmol, nmol_s_to_ul_h)

OUT = ROOT / "results" / "ailsa_craig_fixes"
C = F.C_LOG
KDIFF25 = 15.0
EA0 = 59000.0
EA_PRIOR_MU, EA_PRIOR_SD = np.log(55000.0), 0.30
VARIANTS = {"base": [], "ea_prior": ["Ea_clim"], "lag": ["k_lag"], "hill": ["n_hill"], "hill_lag": ["n_hill", "k_lag"],
            "cap": ["m_cap"], "anticap": ["m_anti"], "sym": ["m_sym"], "cap_kmfix": ["m_cap"]}
BOUNDS = {"Vmax": (1e-3, 2.0), "kdiff_ref": (0.1, 100.0), "kclim_ref": (0.01, 20.0), "Km_clim": (1e-7, 0.05),
          "Ea_clim": (2.0e4, 1.5e5), "k_lag": (0.05, 50.0), "n_hill": (1.0, 8.0), "m_cap": (0.01, 8.0),
          "m_anti": (0.01, 8.0), "m_sym": (0.01, 8.0)}


# ------------------------------------------------------------------ simulator (hill / lag aware)
def _gate(c, km, n):
    c = max(c, 0.0)
    if n == 1.0:
        return c / (km + c)
    r = (c / km) ** n
    return r / (1.0 + r)


def _cap(f, m):
    """Production multiplier: f^m_cap (1-f)^m_anti (f(1-f))^m_sym; m is a float (m_cap) or a 3-tuple."""
    mc, ma, ms = (m, 0.0, 0.0) if np.isscalar(m) else m
    f = min(max(f, 0.0), 1.0)
    return f ** mc * (1.0 - f) ** ma * (f * (1.0 - f)) ** ms


def _rhs(t, y, vmax, kdiff, kclim, km, n, k_lag, m):
    if k_lag is None:
        c, f = y
        dfdt = kclim * _gate(c, km, n) * f * (1.0 - f)
        return [vmax * _cap(f, m) * dfdt - kdiff * c, dfdt]
    c, f, a = y
    dfdt = kclim * _gate(c, km, n) * f * (1.0 - f)
    return [a - kdiff * c, dfdt, k_lag * (vmax * _cap(f, m) * dfdt - a)]


def qss_c0_hill(vmax, kdiff, kclim, km, f, n):
    """Largest positive root of kdiff C = Vmax kclim f(1-f) gate(C) (stable balance); 0 if none.
    n = 1 gives max(Vmax kclim g / kdiff - Km, 0), as simulate_ac.qss_c0 with P = 0."""
    a = vmax * kclim * f * (1.0 - f)
    if n == 1.0:
        return max(a / kdiff - km, 0.0)
    hi = a / kdiff
    if hi <= 0:
        return 0.0
    g = lambda c: a * _gate(c, km, n) - kdiff * c  # noqa: E731
    grid = np.geomspace(max(hi * 1e-9, 1e-15), hi, 400)
    v = np.array([g(c) for c in grid])
    pos = np.where(v > 0)[0]
    if pos.size == 0:
        return 0.0
    j = pos[-1]
    if j == len(grid) - 1:
        return hi
    return brentq(g, grid[j], grid[j + 1], xtol=1e-18, rtol=1e-12)


def simulate(times, sh, f0, temp_c, n=1.0, k_lag=None, m=0.0):
    times = np.asarray(times, float)
    tk = temp_c + 273.15
    kdiff = arrhenius(sh["kdiff_ref"], EA_DIFF, tk)
    kclim = arrhenius(sh["kclim_ref"], sh.get("Ea_clim", EA0), tk)
    vmax, km = sh["Vmax"], sh["Km_clim"]
    veff = vmax * _cap(f0, m)
    c0 = max(PHI0_NMOL * 86400.0 * RHO_TOMATO / (kdiff * 1e9), qss_c0_hill(veff, kdiff, kclim, km, f0, n))
    order = np.argsort(times)
    grid = np.unique(np.r_[0.0, times[order]])
    if k_lag is None:
        y0 = [c0, f0]
    else:
        y0 = [c0, f0, veff * kclim * _gate(c0, km, n) * f0 * (1 - f0)]
    if grid.size == 1:
        sol = np.array([y0]).T
    else:
        y, info = odeint(_rhs, y0, grid, args=(vmax, kdiff, kclim, km, n, k_lag, m), tfirst=True, rtol=RTOL,
                         atol=ATOL, full_output=True, mxstep=50000)
        if info.get("message") != "Integration successful.":
            raise RuntimeError("ODE solver failed")
        sol = y.T
    c_at = np.interp(times[order], grid, sol[0])
    f_at = np.interp(times[order], grid, sol[1])
    if np.any(c_at < -1e-10) or np.any(f_at < -F_TOL) or np.any(f_at > 1 + F_TOL):
        raise RuntimeError("non-physical trajectory")
    out = np.empty_like(times)
    out[order] = nmol_s_to_ul_h(efflux_nmol(c_at, kdiff, RHO_TOMATO), tk)
    return out


# ------------------------------------------------------------------ problem
class VProblem(F.Problem):
    def __init__(self, series, variant, sigma=0.3):
        kd_ref = KDIFF25 / float(np.exp(-(EA_DIFF / 8.314) * (1 / 298.15 - 1 / 283.0)))
        super().__init__(series, sigma=sigma, fixed={"kdiff_ref": kd_ref}, c0_mode="qss", free_ea=False,
                         ext=None, weighting="lab", censor=False)
        self.variant = variant
        extra = VARIANTS[variant]
        if "Ea_clim" in extra:
            self.fixed.pop("Ea_clim", None)
        self.free_shared = [k for k in list(F.SHARED) + extra if k not in self.fixed]

    def options(self):
        return {"variant": self.variant, "fixed": self.fixed, "dev_set": F.DEV_SET_ID}

    def bounds(self):
        lo = [np.log(BOUNDS[k][0]) for k in self.free_shared] + [-8.0] * self.ns + [-3.0] * self.nl
        hi = [np.log(BOUNDS[k][1]) for k in self.free_shared] + [6.0] * self.ns + [3.0] * self.nl
        return np.array(lo), np.array(hi)

    def _sim(self, shared, f0_i, ser, t):
        return simulate(t, shared, float(f0_i), ser["temp"], n=shared.get("n_hill", 1.0), k_lag=shared.get("k_lag"),
                        m=(shared.get("m_cap", 0.0), shared.get("m_anti", 0.0), shared.get("m_sym", 0.0)))

    def predict(self, shared, f0_i, s_lab, ser, times=None):
        return np.exp(s_lab) * self._sim(shared, f0_i, ser, ser["t"] if times is None else times)

    def residuals(self, x):
        r = super().residuals(x)
        if "Ea_clim" in self.free_shared:
            i = self.free_shared.index("Ea_clim")
            r = np.r_[r, (x[i] - EA_PRIOR_MU) / EA_PRIOR_SD]
        return r

    def jac_sparsity(self):
        A = super().jac_sparsity()
        if "Ea_clim" in self.free_shared:
            row = np.zeros((1, A.shape[1]), dtype=int)
            row[0, self.free_shared.index("Ea_clim")] = 1
            A = np.vstack([A, row])
        return A


# ------------------------------------------------------------------ fold
NEST = {"k_lag": 50.0 * 0.999, "m_cap": 0.01 * 1.001, "m_anti": 0.01 * 1.001, "m_sym": 0.01 * 1.001,
        "n_hill": 1.0 * 1.001, "Ea_clim": EA0}


def base_seed(prob, held):
    """Start at the base fold optimum with the extra parameters at their nesting values (base = limit case).
    Optimiser fix 2026-12-13: without it, nested variants ended with a higher training cost than base."""
    f = OUT / "summary_base.json"
    fold = next(x for x in json.loads(f.read_text(encoding="utf-8"))["folds"] if x["held"] == held)
    sh = dict(fold["shared"])
    x = [np.log(sh[k]) if k in sh and k not in NEST else np.log(NEST.get(k, sh.get(k))) for k in prob.free_shared]
    f0 = np.array([fold["f0"][s["id"]] for s in prob.series])
    x += list(np.log(f0 / (1 - f0)))
    x += list(np.log([fold["lab_scale"][lab] for lab in prob.labs]))
    lo, hi = prob.bounds()
    return np.clip(np.array(x), lo + 1e-6, hi - 1e-6)


def fit(prob, n_starts, seed, extra=None):
    cands = ([extra] if extra is not None else []) + F.starts(prob, n_starts, seed=seed)
    best = min((F._one_start((prob, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    for rnd in range(4):
        old = prob.sigma
        new = F.refine_sigma(prob, np.asarray(best["x"]))
        if abs(new - old) / old < 0.01:
            break
        cands = [np.asarray(best["x"])] + F.starts(prob, 4, seed=seed + 97 * (rnd + 1))
        best = min((F._one_start((prob, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    return best


def fold(args):
    variant, held, n_starts, seeded = (args + (False,))[:4]
    t0 = time.time()
    series = F.load_series(F.DEV_SERIES)
    train = [s for s in series if s["lab"] != held]
    test = [s for s in series if s["lab"] == held]
    prob = VProblem(train, variant)
    seed = sum(map(ord, held)) * 7 + 11
    best = fit(prob, n_starts, seed, extra=base_seed(prob, held) if seeded else None)
    shared, f0, s_lab = prob.unpack(np.asarray(best["x"]))
    lf = np.log(f0 / (1 - f0))
    sd_lab = float(np.std(s_lab, ddof=1)) if len(s_lab) > 1 else 0.6
    by_stage = {}
    for i, s in enumerate(train):
        by_stage.setdefault(E.STAGE.get(s["id"], "all"), []).append(lf[i])
    rows = []
    for ser in test:
        st = E.STAGE.get(ser["id"], "all")
        pool = np.array(by_stage.get(st) or list(lf))
        z = np.log(ser["y"] + C)
        try:
            yh = prob._sim(shared, float(expit(np.median(pool))), ser, ser["t"])
            comps = np.array([np.log(np.clip(prob._sim(shared, float(expit(v)), ser, ser["t"]), 0, None) + C)
                              for v in pool])
        except (RuntimeError, ValueError):
            yh = np.full(len(z), np.nan)
            comps = np.full((len(pool), len(z)), np.nan)
        sd = np.sqrt(prob.sigma ** 2 + ser["sd_dig"] ** 2)
        for j in range(len(z)):
            w = np.full(len(pool), 1.0 / len(pool))
            crps, pit = E.crps_pit(z[j], comps[:, j], np.full(len(pool), sd[j]), w)
            sdh = np.sqrt(sd[j] ** 2 + sd_lab ** 2)
            crps_h, pit_h = E.crps_pit(z[j], comps[:, j], np.full(len(pool), sdh), w)
            rows.append({"variant": variant, "held": held, "series": ser["id"], "stage": st, "t": float(ser["t"][j]),
                         "temp": ser["temp"], "y": float(ser["y"][j]), "pred": float(yh[j]),
                         "res": float(z[j] - np.log(max(yh[j], 0) + C)), "crps": float(crps), "pit": float(pit),
                         "crps_hier": float(crps_h), "pit_hier": float(pit_h)})
    return {"variant": variant, "held": held, "shared": shared, "sigma": prob.sigma, "cost": best["cost"],
            "f0": dict(zip([s_["id"] for s_ in train], f0.round(5).tolist())),
            "lab_scale": dict(zip(prob.labs, np.exp(s_lab).round(4).tolist())), "sd_log_lab": sd_lab,
            "secs": round(time.time() - t0, 1), "rows": rows}


def summarise(rows):
    import pandas as pd
    d = pd.DataFrame(rows)

    def phase(g):
        ip = int(np.argmax(g["y"].values))
        return pd.Series(np.where(np.arange(len(g)) < ip, "rise", np.where(np.arange(len(g)) == ip, "peak", "fall")),
                         index=g.index)
    d = d.sort_values(["series", "t"])
    d["phase"] = d.groupby("series", group_keys=False)[["y"]].apply(phase)
    ser = d.groupby(["held", "series"]).agg(rmse=("res", lambda r: float(np.sqrt(np.mean(r ** 2)))),
                                            dw=("res", lambda r: float(np.sum(np.diff(r) ** 2) / np.sum(r ** 2))
                                                if len(r) > 2 else np.nan)).reset_index()
    lab = ser.groupby("held")["rmse"].mean()
    pit = d["pit"].values
    out = {"lab_mean_cold_log_rmse": float(lab.mean()), "per_lab": lab.round(4).to_dict(),
           "pointwise_cold_log_rmse": float(np.sqrt(np.mean(d["res"] ** 2))), "crps_mean": float(d["crps"].mean()),
           "cov90": float(np.mean((pit > .05) & (pit < .95))), "cov50": float(np.mean((pit > .25) & (pit < .75))),
           "rise_log_rmse": float(np.sqrt(np.mean(d.loc[d.phase == "rise", "res"] ** 2))),
           "low_signal_bias": float(d.loc[d.y < 1, "res"].mean()), "median_dw": float(ser["dw"].median()),
           "crps_hier": float(d["crps_hier"].mean()),
           "cov90_hier": float(np.mean((d["pit_hier"] > .05) & (d["pit_hier"] < .95))),
           "cov50_hier": float(np.mean((d["pit_hier"] > .25) & (d["pit_hier"] < .75))),
           "n_points": int(len(d))}
    return out, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("variant", choices=list(VARIANTS))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--starts", type=int, default=8)
    ap.add_argument("--seed-base", action="store_true",
                    help="add a start at the base fold optimum (nesting values); outputs get the suffix _seeded")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    labs = sorted({F.lab_of(s) for s in F.DEV_SERIES})
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(fold, [(a.variant, h, a.starts, a.seed_base) for h in labs]))
    rows = [r for f in res for r in f["rows"]]
    summ, d = summarise(rows)
    summ.update({"variant": a.variant, "starts": a.starts, "minutes": round((time.time() - t0) / 60, 1),
                 "dev_set": F.DEV_SET_ID,
                 "folds": [{k: f[k] for k in ("held", "shared", "sigma", "cost", "secs", "f0", "lab_scale", "sd_log_lab")}
                           for f in res]})
    tag = a.variant + ("_seeded" if a.seed_base else "")
    summ["seeded_from_base"] = bool(a.seed_base)
    d.to_csv(OUT / f"points_{tag}.csv", index=False)
    (OUT / f"summary_{tag}.json").write_text(json.dumps(summ, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if k != "folds"}, indent=1, default=float))


if __name__ == "__main__":
    main()
