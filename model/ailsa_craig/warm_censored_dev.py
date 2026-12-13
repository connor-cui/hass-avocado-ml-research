"""Warm task with low early readings treated as censored at a floor (development only).

AI-written (Claude), 2026-12-13. Declared in the deviations log (2026-12-13 22:20). Same rule as
warm_variants_dev.py, except that an early reading below the floor only penalises predictions above the floor.

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/warm_censored_dev.py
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


def warm_pred(prob, sh, ser, lf, ok, mu, sd, floor):
    t, yf = ser["t"], ser["y"][:K_FIT]
    cens = yf < floor
    g_lo, g_hi = (0.02, 12.0) if ok else (-12.0, 12.0)

    def res(q):
        try:
            yh = prob.predict(sh, float(expit(lf + q[0])), q[1], ser, times=t[:K_FIT])
        except (RuntimeError, ValueError):
            return np.full(K_FIT + 2, 50.0)
        lp = np.log(np.clip(yh, 0, None) + C)
        r = np.where(cens, np.maximum(0.0, lp - np.log(floor + C)), np.log(yf + C) - lp)
        return np.r_[r / prob.sigma, (q[0] - mu) / sd, q[1] / F.LAB_SD]

    best = None
    for g0 in sorted({0.05, mu, mu + 1.0, mu + 2.5}):
        g0 = float(np.clip(g0, g_lo + 0.01, g_hi - 0.01))
        r = least_squares(res, [g0, 0.0], bounds=([g_lo, -3], [g_hi, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(sh, float(expit(lf + best.x[0])), best.x[1], ser)


def run(variant, floor):
    summ = json.loads((OUT / f"summary_{variant}.json").read_text(encoding="utf-8"))
    series = F.load_series(F.DEV_SERIES)
    temps = sorted({s["temp"] for s in series})
    rows = []
    for fold in summ["folds"]:
        held, sh = fold["held"], fold["shared"]
        train = [s for s in series if s["lab"] != held]
        ref, ok = O.reference(sh, temps)
        f0 = np.array([fold["f0"][s["id"]] for s in train])
        groups = E.gap_groups(train, [float(logit(f0[i]) - ref[s["temp"]]) for i, s in enumerate(train)])
        prob = X.VProblem(train, variant.replace("_seeded", ""))
        prob.sigma = float(fold["sigma"])
        for ser in [s for s in series if s["lab"] == held and len(s["y"]) >= 4]:
            mu, sd = E.weighted_mean_sd(*E.pick_group(groups, ser["id"]))
            yh = warm_pred(prob, sh, ser, ref[ser["temp"]], ok, mu, sd, floor)
            r = np.log(ser["y"][2:] + C) - np.log(np.clip(yh[2:], 0, None) + C)
            rows.append({"variant": variant, "floor": floor, "held": held, "series": ser["id"],
                         "n_censored": int((ser["y"][:K_FIT] < floor).sum()), "score": float(np.sqrt(np.mean(r ** 2)))})
    return rows


def cold_same_readings(variant, ids):
    p = pd.read_csv(OUT / f"points_official_{variant}.csv").sort_values(["series", "t"])
    p["i"] = p.groupby("series").cumcount()
    q = p[(p.i >= 2) & p.series.isin(ids)]
    return q.groupby(["held", "series"]).res.apply(lambda r: float(np.sqrt(np.mean(r ** 2)))).groupby("held").mean()


def main():
    d = pd.DataFrame([r for v in ("base", "cap_seeded") for fl in (1.0, 0.5) for r in run(v, fl)])
    d.to_csv(OUT / "warm_censored_dev.csv", index=False)
    plain = pd.read_csv(OUT / "warm_variants_dev.csv").groupby(["variant", "held"]).warm_score.mean()
    for v in ("base", "cap_seeded"):
        cold = cold_same_readings(v, d.series.unique())
        tab = pd.DataFrame({"cold": cold, "warm": plain[v]})
        for fl in (1.0, 0.5):
            tab[f"censored_{fl:g}"] = d[(d.variant == v) & (d.floor == fl)].groupby("held").score.mean()
        print(f"\n{v}:")
        print(tab.round(3).to_string())
        print(tab.mean().round(3).to_string())
        for c in ("warm", "censored_1", "censored_0.5"):
            print(f"  {c} better than cold in {(tab[c] < tab.cold).sum()}/{len(tab)} labs")
    print("\ncensored series per floor:", d[d.variant == "base"].groupby("floor").n_censored.sum().to_dict())


if __name__ == "__main__":
    main()
