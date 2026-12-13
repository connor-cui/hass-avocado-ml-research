"""Mechanistic diagnosis of M0's storage response. AI-written (Claude), 13 Dec 2026. POST HOC, model-only plus a
descriptive re-read of already-scored database rows (no new data, not a test).

1. Linearised ethylene loop at the start state (ripening fraction r0 = 0.24): net gas growth rate
   lambda(T) = Vmax * k_clim(T) * r0 (1 - r0) / 0.016 - k_diff(T)   [per day; mechanism.rhs, small-gas limit]
   changes sign at T*, where production (Ea_clim) and diffusion loss (Ea_diff) balance. Below T* stored fruit LOSE
   internal ethylene, above it the autocatalysis grows exponentially. T* for the central parameters and for the
   frozen Monte Carlo draws (Table 2 marginals, same draw rule as freeze_holdout.freeze).
2. Two-phase simulations (central parameters, chamber 0): end-of-storage gas, ripening fraction, firmness, and
   post-storage days to firmness < 15 N and to the ethylene-efflux peak.
3. Endpoint matching: for the climacteric-peak rows of the database S blocks, M0's own climacteric milestone
   (days from transfer to the efflux peak) instead of the firmness milestone the frozen test used.
  python diag_threshold.py -> results/diag_threshold.json
"""
from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model" / "hass_blind_holdout"))
import freeze_holdout as F  # noqa: E402

FP = F.FP
M = FP.M
CP, CE = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
R0 = 0.24


def lam(T_C, p=CP, E=CE, r0=R0):
    TK = T_C + 273.15
    inv = 1 / M.REFERENCE_K - 1 / TK
    kd = p[1] * math.exp(E[0] * inv / M.GAS_CONSTANT)
    kc = p[2] * math.exp(E[1] * inv / M.GAS_CONSTANT)
    return p[0] * kc * r0 * (1 - r0) / 0.016 - kd


def t_star(p=CP, E=CE, r0=R0):
    a = p[0] * p[2] * r0 * (1 - r0) / 0.016
    if E[1] == E[0]:
        return None
    inv = math.log(p[1] / a) * M.GAS_CONSTANT / (E[1] - E[0])      # = 1/Tref - 1/T*
    return 1 / (1 / M.REFERENCE_K - inv) - 273.15


def simulate(T_pre, d_pre, T_rip=20.0, p=CP, E=CE):
    from scipy.integrate import solve_ivp
    def rates(TC):
        inv = 1 / M.REFERENCE_K - 1 / (TC + 273.15)
        return tuple(k * math.exp(e * inv / M.GAS_CONSTANT) for k, e in zip(p[1:], E))
    r1 = rates(T_pre)
    y = list(M.initial_state(r1[0]))
    y_start = list(y)
    if d_pre > 0:
        s = solve_ivp(lambda t, s: M.rhs(s, 0.0, p[0], r1), (0, d_pre), y, method="LSODA", rtol=M.RTOL, atol=M.STATE_ATOL, max_step=0.5)
        y = s.y[:, -1]
    r2 = rates(T_rip)
    s2 = solve_ivp(lambda t, s: M.rhs(s, 0.0, p[0], r2), (0, FP.DAYS[-1]), y, method="LSODA", t_eval=FP.DAYS,
                   rtol=M.RTOL, atol=M.STATE_ATOL, max_step=0.5)
    st = s2.y
    eff = M.ethylene_efflux(st[0], r2[0])
    firm = float(FP.DAYS[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else math.nan
    peak = float(FP.DAYS[int(np.argmax(eff))])
    return dict(gas_start=float(y_start[0]), gas_end_storage=float(y[0]), ripening_end_storage=float(y[1]),
                firmness_end_storage=float(y[4]), firm15_days=firm, efflux_peak_days=peak)


def main():
    out = dict(label="POST HOC model diagnosis; descriptive; not a test.")
    out["lambda_central"] = {f"{t}": lam(t) for t in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25)}
    out["T_star_central_C"] = t_star()
    rng = np.random.default_rng(20261208)
    draw = lambda k: max(rng.normal(*FP.TABLE2[k]), 0.05 * FP.TABLE2[k][0])
    ts = []
    for _ in range(4000):
        p = (draw("Vmax"), draw("kdiff"), draw("kclim"), draw("kEsoft"), draw("kEHue"))
        E = (draw("Eadiff"), draw("Eaclim"), draw("EaEsoft"), draw("EaEHue"))
        t = t_star(p, E)
        if t is not None and np.isfinite(t):
            ts.append(t)
    ts = np.array(ts)
    out["T_star_draws_C"] = dict(n=len(ts), q05=float(np.quantile(ts, 0.05)), q25=float(np.quantile(ts, 0.25)),
                                 median=float(np.median(ts)), q75=float(np.quantile(ts, 0.75)), q95=float(np.quantile(ts, 0.95)),
                                 share_between_0_and_12C=float(np.mean((ts > 0) & (ts < 12))))
    base = simulate(20.0, 0.0)
    out["unstored_20C"] = base
    grid = {}
    for sT in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12):
        for sd in (7, 14, 21, 28, 42):
            r = simulate(float(sT), float(sd))
            r["log_contrast_firm15"] = (math.log(max(r["firm15_days"], 0.5)) - math.log(base["firm15_days"])) if np.isfinite(r["firm15_days"]) else None
            r["log_contrast_peak"] = math.log(max(r["efflux_peak_days"], 0.5)) - math.log(base["efflux_peak_days"])
            r["gas_end_over_fresh20"] = r["gas_end_storage"] / base["gas_start"]
            grid[f"{sT}_{sd}"] = r
    out["two_phase_grid_central"] = grid
    # 3. endpoint matching on the database S rows (climacteric_peak endpoint)
    import csv
    rows = list(csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")))
    cp = [r for r in rows if r["fam"] == "climacteric_peak"]
    blocks = {}
    for r in cp:
        blocks.setdefault(r["block"], []).append(r)
    recs = []
    cache = {}
    for b, B in blocks.items():
        ys = np.array([float(r["y"]) for r in B])
        pk, fm = [], []
        for r in B:
            sT = None if r["sT"] in ("", "None") else float(r["sT"]); sd = float(r["sd"]); rT = float(r["rT"])
            key = (sT, sd, rT)
            if key not in cache:
                cache[key] = simulate(rT if sT is None else sT, 0.0 if sT is None else sd, rT)
            pk.append(math.log(max(cache[key]["efflux_peak_days"], 0.5)))
            fm.append(float(r["pc_M0"]))
        pk = np.array(pk); fm = np.array(fm)
        yc = ys - ys.mean()
        for r, y_, p_, f_ in zip(B, yc, pk - pk.mean(), fm):
            recs.append(dict(source=r["source"], block=b, sT=r["sT"], sd=r["sd"], rT=r["rT"], yc=float(y_),
                             pc_peak=float(p_), pc_firm=float(f_)))
    e_peak = np.array([abs(r["yc"] - r["pc_peak"]) for r in recs]); e_firm = np.array([abs(r["yc"] - r["pc_firm"]) for r in recs])
    bysrc = {}
    for r, a, b_ in zip(recs, e_peak, e_firm):
        bysrc.setdefault(r["source"], [[], []]); bysrc[r["source"]][0].append(a); bysrc[r["source"]][1].append(b_)
    out["endpoint_matching_climacteric_rows"] = dict(
        n=len(recs), mae_with_peak_milestone=float(e_peak.mean()), mae_with_firm15_milestone=float(e_firm.mean()),
        by_source={s: dict(n=len(v[0]), peak=float(np.mean(v[0])), firm=float(np.mean(v[1]))) for s, v in bysrc.items()},
        note="Central parameters, chamber 0; frozen test used the firmness milestone for every endpoint family.")
    (HERE / "results" / "diag_threshold.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("T_star_central_C", "T_star_draws_C", "unstored_20C", "endpoint_matching_climacteric_rows")}, indent=1))
    for k in ("1_28", "2_28", "4_28", "5_28", "7_28", "10_28", "12_14"):
        g = grid[k]; print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in g.items()})


if __name__ == "__main__":
    main()
