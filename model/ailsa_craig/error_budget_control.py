"""Control for the error budget: does the onset-and-level rung care which kinetic rates are used? (development only)

AI-written (Claude), 2026-12-13. Declared in the deviations log (2026-12-13 19:50).

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/error_budget_control.py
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
    ins = json.loads((B.OUT / "insample" / "fits.json").read_text(encoding="utf-8"))["base"]["shared"]
    prob = B.X.VProblem(series, "base")
    cases = {"in-sample": {}}
    for k in ("Vmax", "kclim_ref", "Km_clim"):
        for f in (0.5, 2.0):
            cases[f"{k} x{f:g}"] = {k: f}
    rows = []
    for name, mult in cases.items():
        sh = dict(ins)
        for k, f in mult.items():
            sh[k] = ins[k] * f
        for s in series:
            rows.append({"case": name, "held": s["lab"], "series": s["id"],
                         "R2": B.best_f0(prob, sh, s, centred=True)})
        print(name, "done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(B.OUT / "error_budget_control.csv", index=False)
    lab = d.groupby(["case", "held"]).R2.mean().unstack("held")
    out = pd.DataFrame({"lab_mean_R2_all6": lab.mean(axis=1),
                        "lab_mean_R2_orig4": lab[sorted(B.ORIGINAL_DEV)].mean(axis=1)})
    out["change_vs_insample"] = out.lab_mean_R2_all6 - out.loc["in-sample", "lab_mean_R2_all6"]
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
