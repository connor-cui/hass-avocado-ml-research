"""DEVELOPMENT (not a test), 8 Dec 2026: fit ONE warm-side parameter to the already-seen holdout data, then freeze it
for the next blind test (Nthai 2017). The blind holdout showed the frozen mechanism over-predicts the ripening speed-up
above about 20 C. Model change: every Arrhenius rate is evaluated at T_eff = min(T, T_cap) during ripening, i.e. no
further acceleration above T_cap (a temperature-optimum plateau; heat suppression is not modelled). T_cap is chosen
on a 0.5 C grid (18-40 C) to minimise the summed squared log error of the central (chamber 0.0) prediction against:
  D1 (Erickson & Yamashita 1964): 9, 12, 15, 18, 24, 27 C relative to 21 C (mean of digitisers; >= 30 C excluded as
     abnormal ripening, as preregistered for the holdout);
  D2 (Hopkirk 1994, 10 d at 6 C first): 15 and 25 C relative to 20 C (30 C excluded, abnormal).
This is CALIBRATION on seen data; the fitted value is frozen in dev_warm_cap.json before the Nthai results are opened.
AI-written (Claude).   python dev_warm_cap.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import freeze_holdout as F
import score_holdout_v2 as S

HERE = Path(__file__).resolve().parent
CP, CE = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
KEY = "firmness_below_15N_day"


def days(T, cap, T_pre=None, d_pre=0.0):
    Te = min(T, cap)
    return F.run_tol(CP, CE, Te if T_pre is None else T_pre, d_pre, Te, 0.0)[KEY]


def main():
    ext = json.loads((HERE / "extracted.json").read_text(encoding="utf-8"))
    obs = []
    d1 = ext["D1"]
    ref1 = S.obs_days(d1["days_to_ripe"]["21"], "mean")
    for T in (9.0, 12.0, 15.0, 18.0, 24.0, 27.0):
        obs.append(("D1", T, 21.0, S.obs_days(d1["days_to_ripe"][f"{T:g}"], "mean") / ref1))
    d2 = ext["D2"]
    ref2 = S.obs_days(d2["days_to_ripe"]["20"], "mean")
    for T in (15.0, 25.0):
        obs.append(("D2", T, 20.0, S.obs_days(d2["days_to_ripe"][f"{T:g}"], "mean") / ref2))
    grid = np.arange(18.0, 40.01, 0.5)
    sse = []
    for cap in grid:
        e = 0.0
        for ds, T, Tref, r in obs:
            hold = (6.0, 10.0) if ds == "D2" else (None, 0.0)
            pred = days(T, cap, *hold) / days(Tref, cap, *hold)
            e += math.log(r / pred) ** 2
        sse.append(e)
    sse = np.array(sse)
    best = float(grid[int(np.argmin(sse))])
    none = sse[-1]
    out = dict(note="DEVELOPMENT calibration on seen data (D1, D2); frozen before Nthai 2017 is opened.",
               T_cap_C=best, sse_at_best=float(sse.min()), sse_uncapped_40C=float(none),
               sse_curve={f"{g:g}": round(float(s), 5) for g, s in zip(grid, sse)},
               points=[dict(dataset=ds, T_C=T, Tref_C=Tref, observed_ratio=r) for ds, T, Tref, r in obs])
    (HERE / "dev_warm_cap.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("best T_cap", best, "SSE", round(float(sse.min()), 4), "uncapped SSE", round(float(none), 4))
    print({f"{g:g}": round(float(s), 3) for g, s in zip(grid, sse) if g <= 30})


if __name__ == "__main__":
    main()
