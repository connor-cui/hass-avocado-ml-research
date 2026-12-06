"""Stage 5d (2026-12-04, exploratory; critique fix 22): temperature-explicit level for cold-start Gwanpua.

The fitted lab log scales absorb the 20-vs-25 C amplitude gap that the fixed Ea_clim gets wrong
(cold residuals: +0.5 at 20 C, -0.4 at 25 C). Within each fold, the training labs' log scales are
regressed on lab temperature (equal weight per lab), and the held-out lab's cold prediction is
multiplied by exp(a + b*T). Reuses saved fold fits and cold predictions (no ODE refit).
AI-written code (Claude), 2026-12-04.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402

OUT = F.OUT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="qss_k15_lw" + F.RUN_SUFFIX)
    a = ap.parse_args()
    pts = pd.read_csv(OUT / f"lolo_{a.tag}_points.csv")
    fs = pd.read_csv(OUT / f"lolo_{a.tag}_fold_lab_scales.csv")
    lab_t = {s["lab"]: s["temp"] for s in F.load_series(F.DEV_SERIES)}
    out, coefs = [], []
    for held in sorted(pts["Held-out lab"].unique()):
        f = fs[fs["Held-out lab"] == held]
        x = np.array([lab_t[l] for l in f["Lab"]]); y = np.log(f["Scale"].to_numpy())
        if len(set(x)) < 2:
            # Fix 2026-12-06 (code audit item 4): one training temperature, so no slope can be estimated
            # (polyfit was rank-deficient). The fold is left unpredicted (NaN), not filled with a fake level.
            b1, lvl = np.nan, np.nan
        else:
            b1, b0 = np.polyfit(x, y, 1)
            lvl = float(np.exp(b0 + b1 * lab_t[held]))
        coefs.append({"Held-out lab": held, "Slope per C": b1, "Scale applied": lvl})
        for model in ["Mechanistic", "Mechanistic v2"]:
            d = pts[(pts["Held-out lab"] == held) & (pts["Model"] == model)].copy()
            d["Cold pred"] = d["Cold pred"] * lvl
            d["Model"] = f"{model} + temperature level"
            d[["Warm pred", "Warm3 pred", "Cold CRPS", "Cold PIT"]] = np.nan
            out.append(d)
    pd.concat(out).to_csv(OUT / f"lolo_level_{a.tag}_points.csv", index=False)
    print(pd.DataFrame(coefs).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
