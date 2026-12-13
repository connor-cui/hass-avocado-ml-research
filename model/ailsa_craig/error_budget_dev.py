"""Error budget of the leave-one-lab-out cold forecasts: onset, level, kinetics transfer, structure (development only).

AI-written (Claude), 2026-12-13. Declared in the deviations log (2026-12-13 19:15). Oracle rungs fit one or two
numbers to the held-out series itself, so they are bounds on what a better onset or level rule could achieve, not
forecasts.

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/error_budget_dev.py [variant]   (base, or cap_seeded)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_cold_official as O  # noqa: E402

F, X, C, OUT = O.F, O.X, O.C, O.OUT
ORIGINAL_DEV = {"CAN09", "GAM20", "MA16", "SAL07"}


def series_rmse(res, centred=False):
    r = np.asarray(res, float)
    if centred:
        r = r - r.mean()
    return float(np.sqrt(np.mean(r ** 2)))


def best_f0(prob, sh, ser, centred):
    z = np.log(ser["y"] + C)

    def loss(lf):
        try:
            p = np.log(np.clip(prob._sim(sh, float(expit(lf)), ser, ser["t"]), 0, None) + C)
        except (RuntimeError, ValueError):
            return 1e6
        return series_rmse(z - p, centred)

    grid = np.linspace(-14, 4, 37)
    vals = [loss(g) for g in grid]
    k = int(np.argmin(vals))
    lo, hi = grid[max(k - 1, 0)], grid[min(k + 1, len(grid) - 1)]
    r = minimize_scalar(loss, bounds=(lo, hi), method="bounded", options={"xatol": 1e-4})
    return float(min(r.fun, vals[k]))


def main(variant="base"):
    kind = variant.replace("_seeded", "")
    series = F.load_series(F.DEV_SERIES)
    by_id = {s["id"]: s for s in series}
    pts = pd.read_csv(OUT / f"points_official_{variant}.csv")
    summ = json.loads((OUT / f"summary_{variant}.json").read_text(encoding="utf-8"))
    ins = json.loads((OUT / "insample" / "fits.json").read_text(encoding="utf-8"))[kind]
    prob_in = X.VProblem(series, kind)
    rows = []
    for fold in summ["folds"]:
        held, sh = fold["held"], fold["shared"]
        train = [s for s in series if s["lab"] != held]
        prob = X.VProblem(train, kind)
        for sid in sorted({s["id"] for s in series if s["lab"] == held}):
            ser = by_id[sid]
            res0 = pts.loc[pts.series == sid, "res"].to_numpy()
            rows.append({"held": held, "series": sid,
                         "R0_cold": series_rmse(res0),
                         "R1_oracle_onset": best_f0(prob, sh, ser, centred=False),
                         "R1b_oracle_level": series_rmse(res0, centred=True),
                         "R2_onset_and_level": best_f0(prob, sh, ser, centred=True),
                         "R3_insample_kinetics": best_f0(prob_in, ins["shared"], ser, centred=True)})
        print("fold", held, "done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / ("error_budget_dev.csv" if variant == "base" else f"error_budget_dev_{variant}.csv"), index=False)
    cols = ["R0_cold", "R1_oracle_onset", "R1b_oracle_level", "R2_onset_and_level", "R3_insample_kinetics"]
    for name, sub in (("all 6 labs", d), ("4 original dev labs", d[d.held.isin(ORIGINAL_DEV)])):
        lab = sub.groupby("held")[cols].mean()
        m = lab.mean()
        print(f"\n{name} (lab-mean series log-RMSE):")
        print(lab.round(3).to_string())
        print(m.round(3).to_string())
        tot = m.R0_cold
        print("onset first: onset %.0f%%, level %.0f%%, kinetics transfer %.0f%%, structural floor %.0f%%" % (
            100 * (m.R0_cold - m.R1_oracle_onset) / tot, 100 * (m.R1_oracle_onset - m.R2_onset_and_level) / tot,
            100 * (m.R2_onset_and_level - m.R3_insample_kinetics) / tot, 100 * m.R3_insample_kinetics / tot))
        print("level first: level %.0f%%, onset %.0f%%" % (
            100 * (m.R0_cold - m.R1b_oracle_level) / tot, 100 * (m.R1b_oracle_level - m.R2_onset_and_level) / tot))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "base")
