"""Exploratory development-only fairness check (2026-12-08; logged before running).

AI-written code (Claude). Recomputes the Gwanpua v2 leave-one-lab-out cold forecasts from the SAVED fold fits
(lolo_qss_k15_lw{sfx}_fold_parameters.csv and _fold_f0.csv; nothing refitted, test A never read):
  1. frozen start-stage pooling (evaluate_ac.gap_groups + pick_group): reproduction check against the saved
     'Mechanistic v2' cold predictions in lolo_qss_k15_lw{sfx}_points.csv (must match to 1e-8);
  2. no stage information: every series uses the lab-weighted pool of all training gaps (group 'all'), the same
     no-stage rule as the SITAR-type sensitivity (baseline_sitar.py --stage-rule nostage).
Scores: development shape score (centred log RMSE per series, mean per lab, mean over labs). Output:
results/ailsa_craig_fit/gwanpua_stage_rule_check_{x4,scr}.csv
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402

C = F.C_LOG
KEYS = ["Vmax", "kclim_ref", "Km_clim", "kdiff_ref", "Ea_clim"]


def shape(y, pred):
    z, zc = np.log(y + C), np.log(np.clip(pred, 0, None) + C)
    return float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))


def main():
    sfx = F.RUN_SUFFIX
    tag = f"qss_k15_lw{sfx}"
    series = F.load_series(F.DEV_SERIES)
    meta = json.loads((F.OUT / f"fit_{tag}.json").read_text())
    par = pd.read_csv(F.OUT / f"lolo_{tag}_fold_parameters.csv").set_index("Held-out lab")
    ff0 = pd.read_csv(F.OUT / f"lolo_{tag}_fold_f0.csv")
    saved = pd.read_csv(F.OUT / f"lolo_{tag}_points.csv")
    saved = saved[saved["Model"] == "Mechanistic v2"]
    rows, worst = [], 0.0
    for held in sorted({s["lab"] for s in series}):
        train = [s for s in series if s["lab"] != held]
        prob = E.problem_from_meta(train, meta)
        shared = {k: float(par.loc[held, k]) for k in KEYS}
        g_by_id = ff0[ff0["Held-out lab"] == held].set_index("Series")["gap"]
        gaps = [float(g_by_id[s["id"]]) for s in train]
        groups = E.gap_groups(train, gaps)
        for ser in [s for s in series if s["lab"] == held]:
            out = {}
            for rule in ("frozen", "nostage"):
                gv, gw = E.pick_group(groups, ser["id"]) if rule == "frozen" else groups["all"]
                comp = E.mech_cold_components(prob, shared, gv, ser)
                out[rule] = np.exp(gw @ np.log(np.clip(comp, 0, None) + C)) - C
            sv = saved[saved["Series"] == ser["id"]].sort_values("Index")["Cold pred"].to_numpy()
            worst = max(worst, float(np.max(np.abs(out["frozen"] - sv))))
            rows.append({"Held-out lab": held, "Series": ser["id"], "Stage": E.STAGE.get(ser["id"]),
                         "Group used (frozen)": E.STAGE.get(ser["id"]) if E.STAGE.get(ser["id"]) in groups else "all",
                         "Shape, frozen pooling": shape(ser["y"], out["frozen"]),
                         "Shape, no stage": shape(ser["y"], out["nostage"])})
    print(f"{F.DEV_SET_ID}: reproduction max |diff| vs saved Mechanistic v2 cold = {worst:.2e}")
    if worst > 1e-8:
        raise SystemExit("reproduction check failed; nothing written")
    d = pd.DataFrame(rows)
    d.to_csv(F.OUT / f"gwanpua_stage_rule_check{sfx}.csv", index=False)
    lab = d.groupby("Held-out lab")[["Shape, frozen pooling", "Shape, no stage"]].mean()
    print(d.round(3).to_string(index=False)); print(lab.round(3).to_string()); print(lab.mean().round(3).to_string())


if __name__ == "__main__":
    main()
