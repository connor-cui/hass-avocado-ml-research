"""EXPLORATORY structural variants of the Gwanpua ODE for the storage failure, on development data only.
AI-written (Claude), 13 Dec 2026. Every row here was already scored (database test); results are descriptive and
selection-biased. No variant is claimed to work until it passes a preregistered test on data not used here.

Variants (central Table 2 parameters, chamber 0, days counted from transfer):
  M0      frozen structure.
  B1      + System-1 basal ethylene production at a constant rate equal to the model's own initial efflux
          (INITIAL_EFFLUX, converted to internal-gas units); no fitted parameter. Gas cannot drain to zero in cold storage.
  B1T     same basal rate but with the diffusion activation energy (Ea 19 kJ/mol), so the cold steady-state internal gas
          equals the fresh level at every temperature; no fitted parameter.
  S       M0 with all rate constants scaled per lot by s so that the lot's least-stored condition matches its observed
          days (uses that lot's control only; zero global parameters).
  B1+S, B1T+S  combinations.
Milestones: firmness < 15 N (as frozen) and, for climacteric-peak rows, the efflux peak (endpoint-matched).
  python explore_fixes.py -> results/explore_fixes.json
"""
from __future__ import annotations

import csv
import json
import math
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model" / "hass_blind_holdout"))
import freeze_holdout as F  # noqa: E402

FP = F.FP
M = FP.M
CP, CE = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
DAYS = np.linspace(0.02, 120, 6000)
FLOOR = 0.5
G_PER_EFFLUX = 86400 * M.DENSITY / 1e9      # internal gas (mol/m3) per day per (nmol/kg/s) of efflux


def rates(TC, s=1.0):
    inv = 1 / M.REFERENCE_K - 1 / (TC + 273.15)
    return tuple(s * k * math.exp(e * inv / M.GAS_CONSTANT) for k, e in zip(CP[1:], CE))


def basal(TC, mode, s=1.0):
    if mode is None:
        return 0.0
    b = M.INITIAL_EFFLUX * G_PER_EFFLUX                       # mol/m3/day at the reference (fresh fruit, initial state)
    if mode == "B1":
        return s * b
    if mode == "B1T":                                          # scale with diffusion so cold steady state = fresh level
        inv = 1 / M.REFERENCE_K - 1 / (TC + 273.15)
        return s * b * math.exp(CE[0] * inv / M.GAS_CONSTANT)
    raise ValueError(mode)


def rhs(y, r, b):
    d = list(M.rhs(y, 0.0, CP[0], r))
    d[0] += b
    return d


def run(sT, sd, rT, mode=None, s=1.0):
    """Returns (days to firmness<15N, days to efflux peak) from transfer."""
    T0 = rT if sT is None else sT
    r1 = rates(T0, s)
    y = list(M.initial_state(rates(T0)[0]))                   # initial state convention unchanged (unscaled diffusion)
    if sT is not None and sd > 0:
        b1 = basal(sT, mode, s)
        sol = solve_ivp(lambda t, z: rhs(z, r1, b1), (0, sd), y, method="LSODA", rtol=M.RTOL, atol=M.STATE_ATOL, max_step=0.5)
        y = sol.y[:, -1]
    r2 = rates(rT, s); b2 = basal(rT, mode, s)
    sol = solve_ivp(lambda t, z: rhs(z, r2, b2), (0, DAYS[-1]), y, method="LSODA", t_eval=DAYS, rtol=M.RTOL,
                    atol=M.STATE_ATOL, max_step=0.5)
    st = sol.y
    firm = float(DAYS[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else math.nan
    if st[4][0] <= 15:
        firm = 0.02
    eff = st[0] * r2[0]
    peak = float(DAYS[int(np.argmax(eff))])
    return firm, peak


def milestone(r, mode, s, use_peak):
    f, p = run(r["sT"], r["sd"], r["rT"], mode, s)
    v = p if (use_peak and r["fam"] == "climacteric_peak") else f
    return math.log(max(v, FLOOR)) if np.isfinite(v) else math.nan


def solve_scale(ref, mode, use_peak):
    """s such that the model milestone of the reference row equals its observed log days."""
    target = ref["y"]
    g = lambda ls: milestone(ref, mode, math.exp(ls), use_peak) - target
    try:
        lo, hi = math.log(0.15), math.log(6.0)
        glo, ghi = g(lo), g(hi)
        if not (np.isfinite(glo) and np.isfinite(ghi)) or glo * ghi > 0:
            return math.nan
        return math.exp(brentq(g, lo, hi, xtol=1e-3))
    except Exception:
        return math.nan


def main():
    rows = list(csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")))
    for r in rows:
        r["sT"] = None if r["sT"] in ("", "None") else float(r["sT"]); r["sd"] = float(r["sd"]); r["rT"] = float(r["rT"])
        r["y"] = float(r["y"]); r["yc"] = float(r["yc"]); r["is_ref"] = r["is_ref"] == "True"
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["block"]].append(r)
    variants = [("M0", None, False), ("B1", "B1", False), ("B1T", "B1T", False),
                ("S", None, True), ("B1+S", "B1", True), ("B1T+S", "B1T", True)]
    out = dict(label="EXPLORATORY, development data only (all seen); selection-biased; not a test.")
    for use_peak in (False, True):
        tag = "peak_matched" if use_peak else "firm15"
        res = {}
        for name, mode, scale in variants:
            recs = []
            for b, B in blocks.items():
                ref = next(r for r in B if r["is_ref"])
                s = solve_scale(ref, mode, use_peak) if scale else 1.0
                if not np.isfinite(s):
                    continue
                p = np.array([milestone(r, mode, s, use_peak) for r in B])
                if not np.isfinite(p).all():
                    continue
                y = np.array([r["y"] for r in B])
                for r, yy, pp in zip(B, y, p):
                    if r["is_ref"]:
                        continue
                    yr = y[[x["is_ref"] for x in B].index(True)]; pr = p[[x["is_ref"] for x in B].index(True)]
                    recs.append(dict(source=r["source"], block=b, fam=r["fam"], sT=r["sT"], sd=r["sd"],
                                     obs=float(yy - yr), pred=float(pp - pr), scale=s))
            e = defaultdict(list)
            for x in recs:
                e[x["source"]].append(abs(x["obs"] - x["pred"]))
            band = defaultdict(list)
            for x in recs:
                if x["sT"] is not None:
                    k = "<=2.5" if x["sT"] <= 2.5 else "3-5" if x["sT"] <= 5 else "5.5-7.5" if x["sT"] <= 7.5 else ">7.5"
                    band[k].append((x["obs"], x["pred"]))
            fam = defaultdict(list)
            for x in recs:
                fam[x["fam"]].append(abs(x["obs"] - x["pred"]))
            res[name] = dict(n_contrasts=len(recs), n_blocks=len({x["block"] for x in recs}), n_sources=len(e),
                             contrast_mae=float(np.mean([abs(x["obs"] - x["pred"]) for x in recs])),
                             source_weighted_contrast_mae=float(np.mean([np.mean(v) for v in e.values()])),
                             mean_obs=float(np.mean([x["obs"] for x in recs])), mean_pred=float(np.mean([x["pred"] for x in recs])),
                             pearson=float(np.corrcoef([x["obs"] for x in recs], [x["pred"] for x in recs])[0, 1]),
                             by_band={k: dict(n=len(v), obs=float(np.mean([a for a, _ in v])), pred=float(np.mean([b_ for _, b_ in v])))
                                      for k, v in sorted(band.items())},
                             by_family={k: dict(n=len(v), mae=float(np.mean(v))) for k, v in fam.items()},
                             by_source={k: float(np.mean(v)) for k, v in e.items()},
                             scales=sorted({round(x["scale"], 3) for x in recs}) if scale else None)
            print(tag, name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[name].items()
                              if k in ("n_contrasts", "n_sources", "contrast_mae", "source_weighted_contrast_mae", "mean_obs", "mean_pred", "pearson")}, flush=True)
            print("   bands", {k: (v["n"], round(v["obs"], 2), round(v["pred"], 2)) for k, v in res[name]["by_band"].items()}, flush=True)
        # BLIND contrast baseline (pred 0) on the same contrasts as M0
        out[tag] = res
    # unstored 20 C check: does the basal term change the calibrated constant-temperature behaviour?
    out["constant_T_days_firm15"] = {mode or "M0": {f"{T}": run(None, 0, float(T), mode)[0] for T in (10, 15, 20, 25)}
                                     for mode in (None, "B1", "B1T")}
    print(json.dumps(out["constant_T_days_firm15"], indent=1))
    (HERE / "results" / "explore_fixes.json").write_text(json.dumps(out, indent=1, default=lambda o: None), encoding="utf-8")


if __name__ == "__main__":
    main()
