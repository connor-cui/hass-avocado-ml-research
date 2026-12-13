"""Warm task (two early readings set the onset) for base vs the capacity variant (development only).

AI-written (Claude), 2026-12-13. The warm rule copies evaluate_ac.mech_warm_emp (fix 15) for any fix-study variant,
using the variant's own take-off reference. Declared in the deviations log (2026-12-13 21:00).

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/warm_variants_dev.py [k_fit]   (2 by default; 1 = one early reading)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_cold_official as O  # noqa: E402

F, E, X, C, OUT = O.F, O.E, O.X, O.C, O.OUT
K_FIT = 2


def warm_pred(prob, sh, ser, lf, ok, mu, sd, k_fit=K_FIT):
    t, yf = ser["t"], ser["y"][:k_fit]
    g_lo, g_hi = (0.02, 12.0) if ok else (-12.0, 12.0)

    def res(q):
        try:
            yh = prob.predict(sh, float(expit(lf + q[0])), q[1], ser, times=t[:k_fit])
        except (RuntimeError, ValueError):
            return np.full(k_fit + 2, 50.0)
        return np.r_[(np.log(yf + C) - np.log(yh + C)) / prob.sigma, (q[0] - mu) / sd, q[1] / F.LAB_SD]

    best = None
    for g0 in sorted({0.05, mu, mu + 1.0, mu + 2.5}):
        g0 = float(np.clip(g0, g_lo + 0.01, g_hi - 0.01))
        r = least_squares(res, [g0, 0.0], bounds=([g_lo, -3], [g_hi, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(sh, float(expit(lf + best.x[0])), best.x[1], ser)


def run(variant, k_fit=K_FIT):
    summ = json.loads((OUT / f"summary_{variant}.json").read_text(encoding="utf-8"))
    series = F.load_series(F.DEV_SERIES)
    temps = sorted({s["temp"] for s in series})
    kind = variant.replace("_seeded", "")
    rows = []
    for fold in summ["folds"]:
        held, sh = fold["held"], fold["shared"]
        train = [s for s in series if s["lab"] != held]
        ref, ok = O.reference(sh, temps)
        f0 = np.array([fold["f0"][s["id"]] for s in train])
        gaps = [float(logit(f0[i]) - ref[s["temp"]]) for i, s in enumerate(train)]
        groups = E.gap_groups(train, gaps)
        prob = X.VProblem(train, kind)
        prob.sigma = float(fold["sigma"])
        for ser in [s for s in series if s["lab"] == held and len(s["y"]) >= k_fit + 2]:
            gv, gw = E.pick_group(groups, ser["id"])
            mu, sd = E.weighted_mean_sd(gv, gw)
            yh = warm_pred(prob, sh, ser, ref[ser["temp"]], ok, mu, sd, k_fit)
            r = np.log(ser["y"][k_fit:] + C) - np.log(np.clip(yh[k_fit:], 0, None) + C)
            rows.append({"variant": variant, "held": held, "series": ser["id"],
                         "warm_score": float(np.sqrt(np.mean(r ** 2)))})
    return pd.DataFrame(rows)


def main(k_fit=K_FIT):
    d = pd.concat([run("base", k_fit), run("cap_seeded", k_fit)])
    d.to_csv(OUT / ("warm_variants_dev.csv" if k_fit == 2 else f"warm_variants_dev_k{k_fit}.csv"), index=False)
    lab = d.groupby(["variant", "held"]).warm_score.mean().unstack("variant")
    print(lab.round(3).to_string())
    print(lab.mean().round(3).to_string())
    dl = lab["cap_seeded"] - lab["base"]
    print("cap - base per lab: mean %.3f, labs better %d/%d" % (dl.mean(), (dl < 0).sum(), len(dl)))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else K_FIT)
