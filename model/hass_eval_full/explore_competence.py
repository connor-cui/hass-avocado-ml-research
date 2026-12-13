"""EXPLORATORY: ethylene-independent ripening-competence creep during storage (development data only; all seen).
AI-written (Claude), 13 Dec 2026. Selection-biased; not a test.

Variant C(a, Rc, Ea_c) on top of B1 (System-1 basal ethylene = initial efflux, no fitted parameter):
during STORAGE only, dR/dt += a * exp(Ea_c/Rgas * (1/283 - 1/T)) * max(Rc - R, 0),
i.e. the ripening fraction creeps toward a competence ceiling Rc regardless of internal ethylene. Grid over
a (per day), Rc, and Ea_c in {0 (temperature independent), 19 kJ/mol (= diffusion)}. Parameters are chosen
leave-one-source-out (the held-out source's contrasts are scored with the grid point that minimises the
source-weighted contrast MAE on the other 12 sources). Firmness milestone, plus endpoint-matched peak milestone.
  python explore_competence.py -> results/explore_competence.json
"""
from __future__ import annotations

import csv
import json
import math
import sys
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import explore_fixes as X  # noqa: E402

M = X.M
A_GRID = (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5)
RC_GRID = (0.26, 0.28, 0.30, 0.33, 0.37, 0.42, 0.5)
EA_GRID = (0.0, 19000.0)


def run_c(sT, sd, rT, a, rc, eac):
    T0 = rT if sT is None else sT
    y = list(M.initial_state(X.rates(T0)[0]))
    if sT is not None and sd > 0:
        r1 = X.rates(sT); b1 = X.basal(sT, "B1")
        kc = a * math.exp(eac / M.GAS_CONSTANT * (1 / M.REFERENCE_K - 1 / (sT + 273.15)))
        def f(t, z):
            d = X.rhs(z, r1, b1)
            d[1] += kc * max(rc - z[1], 0.0)
            return d
        sol = solve_ivp(f, (0, sd), y, method="LSODA", rtol=M.RTOL, atol=M.STATE_ATOL, max_step=0.5)
        y = sol.y[:, -1]
    r2 = X.rates(rT); b2 = X.basal(rT, "B1")
    sol = solve_ivp(lambda t, z: X.rhs(z, r2, b2), (0, X.DAYS[-1]), y, method="LSODA", t_eval=X.DAYS, rtol=M.RTOL,
                    atol=M.STATE_ATOL, max_step=0.5)
    st = sol.y
    firm = float(X.DAYS[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else math.nan
    if st[4][0] <= 15:
        firm = 0.02
    peak = float(X.DAYS[int(np.argmax(st[0] * r2[0]))])
    return firm, peak


def eval_combo(args):
    combo, conds = args
    a, rc, eac = combo
    return combo, {c: run_c(*c, a, rc, eac) for c in conds}


def main():
    rows = list(csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")))
    for r in rows:
        r["sT"] = None if r["sT"] in ("", "None") else float(r["sT"]); r["sd"] = float(r["sd"]); r["rT"] = float(r["rT"])
        r["y"] = float(r["y"]); r["is_ref"] = r["is_ref"] == "True"
    conds = sorted({(r["sT"], r["sd"], r["rT"]) for r in rows}, key=str)
    combos = [c for c in product(A_GRID, RC_GRID, EA_GRID) if not (c[0] == 0.0 and (c[1] != RC_GRID[0] or c[2] != 0.0))]
    sims = {}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for combo, res in ex.map(eval_combo, [(c, conds) for c in combos]):
            sims[combo] = res
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["block"]].append(r)
    out = dict(label="EXPLORATORY, development data only; parameters chosen leave-one-source-out; selection-biased; not a test.",
               grid=dict(a=A_GRID, Rc=RC_GRID, Ea_c=EA_GRID))
    for use_peak in (False, True):
        tag = "peak_matched" if use_peak else "firm15"
        # per combo, per source: list of |obs - pred| contrasts
        err = {}
        for combo in combos:
            e = defaultdict(list)
            for b, B in blocks.items():
                ref = next(r for r in B if r["is_ref"])
                def lg(r):
                    f, p = sims[combo][(r["sT"], r["sd"], r["rT"])]
                    v = p if (use_peak and r["fam"] == "climacteric_peak") else f
                    return math.log(max(v, X.FLOOR)) if np.isfinite(v) else math.nan
                pr = lg(ref)
                for r in B:
                    if r["is_ref"]:
                        continue
                    pv = lg(r)
                    if np.isfinite(pv) and np.isfinite(pr):
                        e[r["source"]].append(abs((r["y"] - ref["y"]) - (pv - pr)))
                    else:
                        e[r["source"]].append(np.nan)
            err[combo] = e
        srcs = sorted({r["source"] for r in rows})
        def swmae(combo, exclude=None):
            v = [np.nanmean(err[combo][s]) for s in srcs if s != exclude and err[combo].get(s)]
            return float(np.mean(v)) if v else np.inf
        best_all = min(combos, key=swmae)
        loso = {}
        for s in srcs:
            c = min(combos, key=lambda cc: swmae(cc, s))
            loso[s] = dict(combo=c, mae=float(np.nanmean(err[c][s])), b1_only=float(np.nanmean(err[(0.0, RC_GRID[0], 0.0)][s])))
        out[tag] = dict(in_sample_best=dict(combo=best_all, source_weighted_mae=swmae(best_all)),
                        b1_only_source_weighted_mae=swmae((0.0, RC_GRID[0], 0.0)),
                        loso_source_weighted_mae=float(np.mean([v["mae"] for v in loso.values()])),
                        loso_by_source=loso,
                        top10_in_sample=sorted(((swmae(c), c) for c in combos))[:10])
        print(tag, "in-sample best", best_all, round(swmae(best_all), 3), "| B1 only", round(swmae((0.0, RC_GRID[0], 0.0)), 3),
              "| LOSO", round(out[tag]["loso_source_weighted_mae"], 3), flush=True)
        print("   LOSO picks", {s[:14]: v["combo"] for s, v in loso.items()}, flush=True)
    (HERE / "results" / "explore_competence.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
