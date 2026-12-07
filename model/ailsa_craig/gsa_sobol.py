"""Exploratory, development-only global sensitivity analysis (Sobol indices) of the Ailsa Craig ethylene model.

AI-written code (Claude). Logged 2026-12-07 in docs/ailsa_craig_deviations_log.md BEFORE running (row
"Development-only global sensitivity analysis"; report task (a)6). Descriptive only: NO data are scored, and no
test-A data are read. The development series are loaded only through evaluate_ac.prob_from_fit to unpack the
saved 4-lab primary fit (shared parameters and fitted per-series f0); their measurements are not used.

Contrast with Gwanpua et al. (2018) Eq. 13, which is a local (one-parameter, small-step) analysis: here the
transferred or assumed inputs are varied jointly over wide ranges fixed in the log before running:
    Ea_clim       40-80 kJ mol-1, uniform
    Ea_diff       10-30 kJ mol-1, uniform
    kdiff at 25 C 5-40 d-1, log-uniform (converted to kdiff_ref at 283 K with the Ea_diff of the same draw)
    phi0 x        0.1-10, log-uniform multiplier on simulate_ac.PHI0_NMOL
    temperature   15-27 C, uniform
All other parameters at the 4-lab primary best fit (fit_qss_k15_lw_x4: Vmax, kclim_ref, Km_clim); f0 = median of
the fitted per-series f0; c0 mode "qss" as in that fit; no lab scale (efflux as simulated). The Ea values and phi0
are passed through simulate_efflux's own arguments (simulate_ac.py is not modified).

Quantities of interest (QoIs), from the simulated efflux on a 0.01 d grid over 0-30 d:
    time to peak (d), peak efflux (uL kg-1 h-1), take-off day (first grid day with efflux > 10 % of its peak).
Non-take-off rule (stated before running the main design): a draw whose efflux maximum over 0-30 d is at day 0
(the curve only declines: the starting state is below the autocatalytic threshold) has no climacteric peak within
30 d. It is counted and, as the fallback for the indices, its time to peak and take-off day are set to the 30 d
cap ("not within 30 d") and its peak efflux is the 0-30 d maximum (the day-0 value). A draw still rising at
day 30 (maximum at the last grid day) is counted separately; its QoIs are the capped grid values as computed.
Supplementary QoIs (not in the logged specification, labelled as such in the CSV, not in the figure):
log10 peak efflux and the 0/1 take-off indicator.

Method: scipy.stats.sobol_indices (Saltelli 2010 first order, Jansen total order), n = 2**10 base samples,
seed 20261207, 95 % bootstrap intervals from the result's bootstrap method (999 resamples).
One-at-a-time (OAT) comparison: each input at its range ends with the others at baseline (Ea_clim 59 kJ,
Ea_diff 19 kJ, kdiff 15 d-1 at 25 C, phi0 x1), at baseline temperatures 20 C and 25 C (the two development
temperatures; judgment call, temperature is not a fitted parameter).

Outputs: results/ailsa_craig_fit/gsa_sobol_x4_indices.csv, gsa_sobol_x4_oat.csv, gsa_sobol_x4.png.
Run: python -I model/ailsa_craig/gsa_sobol.py [--n-exp 10]   (AC_DEV_SET defaults to screened_x4_20261205)

v2 (2026-12-07, repair after the double critique, logged before running; run with --v2; outputs *_v2_*):
  * f0 from the median fitted gap above the take-off threshold at each draw's temperature,
    f0 = expit(logit f*(T) + max(gap, 0.05)) as in evaluate_ac.cold_f0 (critique G1); a draw that has no
    threshold (the loop can never start at that temperature) is counted as "no_threshold".
  * kclim anchored at 25 C like kdiff: kclim at 25 C held at the fit's value, kclim_ref recomputed for each
    Ea_clim draw (G2).
  * take-off day = first day efflux exceeds day-0 + 10 % of (peak - day-0) (G4).
  * Reading: all other fitted parameters stay at the kdiff = 15 fit, so indices describe the fixed fit (G3).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import os
import time
from pathlib import Path

os.environ.setdefault("AC_DEV_SET", "screened_x4_20261205")

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import simulate_ac as S  # noqa: E402

TAG = "qss_k15_lw_x4"
OUT = ROOT / "results" / "ailsa_craig_fit"
SEED = 20261207
GRID = np.round(np.arange(0.0, 30.0 + 1e-9, 0.01), 10)
T_CAP = 30.0
INPUTS = ["Ea_clim", "Ea_diff", "kdiff_25C", "phi0_mult", "temp_c"]
LABELS = {"Ea_clim": "Ea clim", "Ea_diff": "Ea diff", "kdiff_25C": "kdiff (25 C)",
          "phi0_mult": "phi0", "temp_c": "Temperature"}
RANGES = {"Ea_clim": (40e3, 80e3), "Ea_diff": (10e3, 30e3), "kdiff_25C": (5.0, 40.0),
          "phi0_mult": (0.1, 10.0), "temp_c": (15.0, 27.0)}
DISTS = [stats.uniform(40e3, 40e3), stats.uniform(10e3, 20e3), stats.loguniform(5.0, 40.0),
         stats.loguniform(0.1, 10.0), stats.uniform(15.0, 12.0)]
QOIS = ["time_to_peak_d", "peak_efflux", "takeoff_day", "log10_peak_efflux", "took_off"]
LOGGED = {"time_to_peak_d": True, "peak_efflux": True, "takeoff_day": True,
          "log10_peak_efflux": False, "took_off": False}
QLAB = {"time_to_peak_d": "Time to peak (d)", "peak_efflux": "Peak efflux (uL/kg/h)",
        "takeoff_day": "Take-off day (d)"}


V2 = "--v2" in sys.argv
GAP_FLOOR = 0.05


def load_fit():
    prob, x = E.prob_from_fit(TAG)
    shared, f0, _ = prob.unpack(x)
    return shared, float(np.median(f0)), f0


def load_gap():
    """Median fitted gap (logit f0 - logit f*(T)) over the development series of the primary fit (v2)."""
    prob, x = E.prob_from_fit(TAG)
    shared, f0, _ = prob.unpack(x)
    gaps = [E.gap_of(prob, shared, s["temp"], f0[i]) for i, s in enumerate(prob.series)]
    return float(np.median(gaps)), gaps


def f0_v2(shared, gap, ea_clim, ea_diff, kd25, temp_c):
    """v2 starting state: fixed gap above this draw's take-off threshold (nan if no threshold exists)."""
    tk = temp_c + 273.15
    kdiff_t = S.arrhenius(kdiff_ref_from_25c(kd25, ea_diff), ea_diff, tk)
    kclim_t = S.arrhenius(kclim_ref_from_25c(shared, ea_clim), ea_clim, tk)
    fs = S.take_off_threshold(shared["Vmax"], kdiff_t, kclim_t, shared["Km_clim"])
    if not np.isfinite(fs):
        return float("nan")
    lf = np.log(fs / (1 - fs)) + max(gap, GAP_FLOOR)
    return float(1.0 / (1.0 + np.exp(-lf)))


def kclim_ref_from_25c(shared, ea_clim):
    """v2: kclim_ref at 283 K that keeps the fit's kclim at 25 C for this draw's Ea_clim."""
    k25 = S.arrhenius(shared["kclim_ref"], S.EA_CLIM, 298.15)
    return k25 / S.arrhenius(1.0, ea_clim, 298.15)


def kdiff_ref_from_25c(kd25, ea_diff):
    """Invert Arrhenius (Eq. 11): kdiff_ref at 283 K that gives kd25 at 25 C with this Ea_diff."""
    return kd25 / S.arrhenius(1.0, ea_diff, 298.15)


def qois(shared, f0, ea_clim, ea_diff, kd25, phi0_mult, temp_c):
    """Returns (time to peak, peak, take-off day, log10 peak, took_off 0/1, status)."""
    if V2:
        f0 = f0_v2(shared, f0, ea_clim, ea_diff, kd25, temp_c)      # here the f0 argument carries the gap
        kc_ref = kclim_ref_from_25c(shared, ea_clim)
        if not np.isfinite(f0):
            return T_CAP, 0.0, T_CAP, np.log10(1e-300), 0.0, "no_threshold"
    else:
        kc_ref = shared["kclim_ref"]
    y = S.simulate_efflux(GRID, shared["Vmax"], kdiff_ref_from_25c(kd25, ea_diff), kc_ref,
                          shared["Km_clim"], f0, temp_c, phi0=S.PHI0_NMOL * phi0_mult, ea_diff=ea_diff,
                          ea_clim=ea_clim, c0_mode="qss")
    i = int(np.argmax(y))
    peak = float(y[i])
    if i == 0:                                  # only declines: no climacteric peak within 30 d
        return T_CAP, peak, T_CAP, np.log10(max(peak, 1e-300)), 0.0, "no_takeoff"
    tp = float(GRID[i])
    above = np.nonzero(y > (y[0] + 0.1 * (peak - y[0])) if V2 else y > 0.1 * peak)[0]
    to = float(GRID[above[0]])
    status = "rising_at_30d" if i == GRID.size - 1 else "peaked"
    return tp, peak, to, np.log10(peak), 1.0, status


def make_func(shared, f0, log):
    def func(x):
        x = np.atleast_2d(x)
        out = np.empty((len(QOIS), x.shape[1]))
        for j in range(x.shape[1]):
            r = qois(shared, f0, *x[:, j])
            out[:, j] = r[:5]
            log.append((*x[:, j], *r))
        return out
    return func


def run_sobol(shared, f0, n):
    log = []
    res = stats.sobol_indices(func=make_func(shared, f0, log), n=n, dists=DISTS, rng=SEED)
    boot = res.bootstrap(confidence_level=0.95, n_resamples=999)
    draws = pd.DataFrame(log, columns=INPUTS + QOIS + ["status"])
    return res, boot, draws


def indices_table(res, boot, n):
    rows = []
    for q, qn in enumerate(QOIS):
        for k, name in enumerate(INPUTS):
            rows.append({"qoi": qn, "logged_spec": LOGGED[qn], "input": name,
                         "first_order": res.first_order[q, k],
                         "first_lo95": boot.first_order.confidence_interval.low[q, k],
                         "first_hi95": boot.first_order.confidence_interval.high[q, k],
                         "total_order": res.total_order[q, k],
                         "total_lo95": boot.total_order.confidence_interval.low[q, k],
                         "total_hi95": boot.total_order.confidence_interval.high[q, k],
                         "n_base": n, "n_model_runs": n * (len(INPUTS) + 2), "seed": SEED})
    tab = pd.DataFrame(rows)
    # BCa intervals are undefined (NaN) when an index is the same in every resample (input has no effect).
    nan_ci = tab[["first_lo95", "first_hi95", "total_lo95", "total_hi95"]].isna().any(axis=1)
    tab["ci_note"] = np.where(nan_ci, "CI undefined: index (near) constant across bootstrap resamples", "")
    return tab


def oat_table(shared, f0):
    base = {"Ea_clim": 59000.0, "Ea_diff": S.EA_DIFF, "kdiff_25C": float(S.arrhenius(shared["kdiff_ref"],
            S.EA_DIFF, 298.15)), "phi0_mult": 1.0}
    rows = []
    for t_base in (20.0, 25.0):
        b = dict(base, temp_c=t_base)
        r0 = qois(shared, f0, *[b[k] for k in INPUTS])
        rows.append({"baseline_temp_c": t_base, "input": "baseline", "setting": "baseline",
                     "value": np.nan, **dict(zip(QOIS + ["status"], r0))})
        for name in INPUTS:
            for setting, v in zip(("low", "high"), RANGES[name]):
                p = dict(b, **{name: v})
                r = qois(shared, f0, *[p[k] for k in INPUTS])
                row = {"baseline_temp_c": t_base, "input": name, "setting": setting, "value": v,
                       **dict(zip(QOIS + ["status"], r))}
                for q in ("time_to_peak_d", "peak_efflux", "takeoff_day"):
                    row[f"d_{q}"] = r[QOIS.index(q)] - r0[QOIS.index(q)]
                rows.append(row)
    return pd.DataFrame(rows)


def figure(tab, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    qs = [q for q in QOIS if LOGGED[q]]
    fig, axes = plt.subplots(1, len(qs), figsize=(12, 3.8), sharey=True)
    xk = np.arange(len(INPUTS))
    w = 0.38
    for ax, q in zip(axes, qs):
        t = tab[tab.qoi == q].set_index("input").loc[INPUTS]
        for off, col, lo, hi, c, lab in ((-w / 2, "first_order", "first_lo95", "first_hi95", "#2a78d6",
                                          "First-order"),
                                         (w / 2, "total_order", "total_lo95", "total_hi95", "#eb6834", "Total")):
            v = t[col].to_numpy()
            err = np.nan_to_num(np.vstack([np.clip(v - t[lo].to_numpy(), 0, None),
                                           np.clip(t[hi].to_numpy() - v, 0, None)]))
            ax.bar(xk + off, v, w * 0.94, color=c, label=lab, yerr=err, capsize=2,
                   error_kw={"elinewidth": 0.8, "ecolor": "#52514e"})
        ax.set_title(QLAB[q], fontsize=10)
        ax.set_xticks(xk)
        ax.set_xticklabels([LABELS[k] for k in INPUTS], rotation=30, ha="right", fontsize=8.5)
        ax.axhline(0, color="#52514e", lw=0.6)
        ax.grid(axis="y", color="#e4e3df", lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Sobol index")
    axes[0].legend(frameon=False, fontsize=8.5)
    fig.suptitle(("v2: " if V2 else "v1: ") + "Ailsa Craig model: global sensitivity of the simulated efflux curve (development only, "
                 "no data scored; bars = 95 % bootstrap CI)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-exp", type=int, default=10)
    ap.add_argument("--probe", action="store_true", help="runtime check only; writes nothing")
    ap.add_argument("--v2", action="store_true", help="repaired design (see docstring)")
    a = ap.parse_args()
    n = 2 ** a.n_exp
    shared, f0, f0_all = load_fit()
    print(f"fit {TAG}: shared={shared}; f0 median={f0:.5f} of {np.round(f0_all, 4).tolist()}")
    if V2:
        f0, gaps = load_gap()                    # v2: the "f0" slot carries the median gap
        print(f"v2: median gap={f0:.4f} of {np.round(gaps, 3).tolist()} (floor {GAP_FLOOR})")
    t0 = time.time()
    res, boot, draws = run_sobol(shared, f0, n)
    secs = time.time() - t0
    tab = indices_table(res, boot, n)
    counts = draws.status.value_counts().to_dict()
    print(f"n={n}, model runs={len(draws)}, {secs:.1f} s; status counts {counts}")
    print(f"share no threshold: {(draws.status == 'no_threshold').mean():.4f}; "
          f"share no take-off: {(draws.status == 'no_takeoff').mean():.4f}; "
          f"share rising at 30 d: {(draws.status == 'rising_at_30d').mean():.4f}")
    pd.set_option("display.width", 200)
    print(tab.drop(columns=["n_base", "n_model_runs", "seed"]).round(3).to_string(index=False))
    if a.probe:
        return
    oat = oat_table(shared, f0)
    print(oat.round(4).to_string(index=False))
    tab["share_no_takeoff"] = (draws.status == "no_takeoff").mean()
    tab["share_no_threshold"] = (draws.status == "no_threshold").mean()
    tab["version"] = "v2 (gap fixed, kclim anchored at 25 C, take-off above day-0)" if V2 else "v1 (as first logged)"
    tab["share_rising_at_30d"] = (draws.status == "rising_at_30d").mean()
    tab["f0_median"] = f0
    tab["runtime_s"] = round(secs, 1)
    v = "_v2" if V2 else ""
    tab.to_csv(OUT / f"gsa_sobol_x4{v}_indices.csv", index=False)
    oat.to_csv(OUT / f"gsa_sobol_x4{v}_oat.csv", index=False)
    figure(tab, OUT / f"gsa_sobol_x4{v}.png")
    print(f"wrote gsa_sobol_x4{v}_indices.csv, _oat.csv, .png")


if __name__ == "__main__":
    main()
