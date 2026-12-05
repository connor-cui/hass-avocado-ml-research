"""Stage 5c (2026-12-04, exploratory; critique fix 23): ordinal start-stage covariate for cold-start f0.

Instead of a median gap per coarse group (MG / lateMG / BR+), the gap above the take-off threshold is
regressed on an ordinal colour-stage score (MG 0, breaker 1, early orange 2, red ripe 3) within each
training fold, with lab-equal weights. MA16-MG2/MG3 are staged by their own ethylene (outcome-defined),
so they are left out of the regression; when predicted, they get score 0.5 (stated assumption).
Reuses the saved fold fits (no ODE refit). Output: lolo_stagecov_<tag>_points.csv (cold only).
AI-written code (Claude), 2026-12-04.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402

OUT = F.OUT
SCORE = {"YOK09-F5-WT-no1MCP": 0, "SAL07-F2A-WT": 0, "GAM20-F2A-MG": 0, "MA16-F1-MG1": 0, "LI20-F2B-AIR": 0,
         "WU26-F2B-CON": 0, "CAN09-T1-MGH": 0, "GAM20-F2B-BR": 1, "ITO21-F3C-WT": 1, "GAM20-F2C-EO": 2,
         "CAN09-T1-RRH": 3, "MA16-AF1-MG2": 0.5, "MA16-AF1-MG3": 0.5}
OUTCOME_STAGED = {"MA16-AF1-MG2", "MA16-AF1-MG3"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="qss_k15_lw" + F.RUN_SUFFIX)
    a = ap.parse_args()
    meta = json.loads((OUT / f"fit_{a.tag}.json").read_text())
    fp = pd.read_csv(OUT / f"lolo_{a.tag}_fold_parameters.csv").set_index("Held-out lab")
    ff = pd.read_csv(OUT / f"lolo_{a.tag}_fold_f0.csv")
    series = F.load_series(F.DEV_SERIES)
    pts, coefs = [], []
    for held in sorted(fp.index):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        prob = E.problem_from_meta(train, meta)
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        g = ff[ff["Held-out lab"] == held].set_index("Series")["gap"]
        use = [s for s in train if s["id"] not in OUTCOME_STAGED]
        labs = [s["lab"] for s in use]
        w = np.array([1.0 / labs.count(l) for l in labs])
        x = np.array([SCORE[s["id"]] for s in use], float)
        yv = np.array([g[s["id"]] for s in use])
        b1, b0 = np.polyfit(x, yv, 1, w=np.sqrt(w))
        coefs.append({"Held-out lab": held, "Intercept (MG gap)": b0, "Slope per stage": b1,
                      "Stages with >= 2 labs": int(sum(len({s['lab'] for s in use if SCORE[s['id']] == k}) >= 2
                                                       for k in (0, 1, 2, 3)))})
        for ser in test:
            gap = b0 + b1 * SCORE[ser["id"]]
            lf = E._logit_floor(prob, shared, ser["temp"], eps=0.0)
            f0 = float(expit(lf + max(gap, 0.05))) if lf > -8 else float(expit(gap))
            cold = prob.predict(shared, f0, 0.0, ser)
            for j in range(len(ser["y"])):
                pts.append({"Held-out lab": held, "Series": ser["id"], "Model": "Gwanpua, stage covariate",
                            "Index": j, "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                            "Cold pred": float(cold[j]), "Warm pred": np.nan, "Warm3 pred": np.nan})
    pd.DataFrame(pts).to_csv(OUT / f"lolo_stagecov_{a.tag}_points.csv", index=False)
    print(pd.DataFrame(coefs).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
