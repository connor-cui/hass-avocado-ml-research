"""Structural floor of each fix-study shape variant, and cap's fold-rate rung (development only).

AI-written (Claude), 2026-12-13. Declared in the deviations log (2026-12-13 20:15).

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/error_budget_variants.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import error_budget_dev as B  # noqa: E402


def main():
    series = B.F.load_series(B.F.DEV_SERIES)
    fits = json.loads((B.OUT / "insample" / "fits.json").read_text(encoding="utf-8"))
    rows = []
    for v, fit in fits.items():
        prob = B.X.VProblem(series, v)
        for s in series:
            rows.append({"variant": v, "rung": "R3_insample", "held": s["lab"], "series": s["id"],
                         "rmse": B.best_f0(prob, fit["shared"], s, centred=True)})
        print(v, "R3 done", flush=True)
    summ = json.loads((B.OUT / "summary_cap_seeded.json").read_text(encoding="utf-8"))
    for fold in summ["folds"]:
        train = [s for s in series if s["lab"] != fold["held"]]
        prob = B.X.VProblem(train, "cap")
        for s in series:
            if s["lab"] == fold["held"]:
                rows.append({"variant": "cap", "rung": "R2_fold", "held": s["lab"], "series": s["id"],
                             "rmse": B.best_f0(prob, fold["shared"], s, centred=True)})
    print("cap R2 done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(B.OUT / "error_budget_variants.csv", index=False)
    lab = d.groupby(["variant", "rung", "held"]).rmse.mean().unstack("held")
    out = pd.DataFrame({"all6": lab.mean(axis=1), "orig4": lab[sorted(B.ORIGINAL_DEV)].mean(axis=1)})
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
