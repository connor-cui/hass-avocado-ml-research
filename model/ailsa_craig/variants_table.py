"""Every development (LOLO) variant tried, in one dated table (2026-12-06; forking-paths record).

AI-written code (Claude). The deviations log promised a section "Development (LOLO) scores of every variant
tried"; the research review (Steegen et al. 2016, multiverse) asked for it with each variant's date and whether it
was pre-specified. This script reads the saved per-lab tables (no refitting) for every development set found:
stage4{sfx}_{warm,cold}_per_lab.csv, stage5{sfx}_{warm,cold}_per_lab.csv, stage5_fairwarm{sfx}_per_lab.csv,
and writes results/ailsa_craig_fit/variants_all.csv (one row per set, task and variant) plus
variants_summary.csv (per set and task: how many variants, best pre-specified, best overall).
"First logged" is the date of the deviations-log row that introduced the family (docs/ailsa_craig_deviations_log.md);
"Pre-specified" is yes only for what the fit plan (docs/ailsa_craig_fit_plan.md, Stage 3-4) named before any fit.
Descriptive only; the scores are the same numbers as in the source tables.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ailsa_craig_fit"
SETS = {"_x4": "4-lab (primary)", "_scr": "5-lab (sensitivity)", "_20c": "3-lab 20 C only (sensitivity)"}
# (substring in the variant name, family, first logged, pre-specified in the plan); first match wins
RULES = [
    ("Control", "control", "", "no"),
    ("fair prior", "warm prior, one rule for all methods", "12-06", "no"),
    ("functional", "baseline: functional mean curve", "12-06", "no"),
    ("Synthetic", "synthetic-data predictor", "12-05", "no"),
    ("bank", "synthetic-data predictor", "12-05", "no"),
    ("prior SD x", "prior-strength sensitivity", "12-04", "no"),
    ("CV prior", "warm prior strength by inner LOLO", "12-04", "no"),
    ("EB priors", "empirical-Bayes priors", "12-04", "no"),
    ("stretch", "template with time stretch", "12-04", "no"),
    ("stage covariate", "f0 stage covariate (plan Stage-4 candidate 1, simplified)", "12-02", "yes"),
    ("temperature level", "temperature-explicit level", "12-04", "no"),
    ("shape + mean-curve level", "hybrid: mechanistic shape + mean-curve level", "12-04", "no"),
    ("LOLO-chosen weight", "stacking by LOLO weight (plan Stage-4 candidate 2)", "12-02", "yes"),
    ("blend", "fixed blend with the template", "12-04", "no"),
    ("recalibration", "recalibration of Gwanpua", "12-04", "no"),
    ("KRR", "residual kernel ridge (plan Stage-4 candidate 3, GP -> KRR)", "12-02", "yes"),
    ("ripe", "extension ripe (not in plan)", "12-02", "no"),
    ("tail", "extension tail (not in plan)", "12-02", "no"),
    ("Ea free", "variant Ea free", "12-04", "no"),
    ("basal", "extension basal", "12-04", "no"),
    ("lag", "extension lag", "12-04", "no"),
    ("fruit spread", "extension fruit spread", "12-04", "no"),
    ("ensored", "censored (Tobit) likelihood", "12-04", "no"),
    ("Gwanpua v2", "Gwanpua parent v2 (gap-pooled f0, empirical prior)", "12-04", "no"),
    ("Mechanistic v2", "Gwanpua parent v2 (gap-pooled f0, empirical prior)", "12-04", "no"),
    ("Gwanpua", "Gwanpua parent v1 (plan)", "12-02", "yes"),
    ("Mean curve", "baseline: kernel mean curve", "12-03", "no"),
    ("Template", "baseline: template (plan)", "12-02", "yes"),
    ("Naive", "baseline: naive (plan)", "12-02", "yes"),
]


def classify(name):
    for key, fam, date, pre in RULES:
        if key in name:
            if key == "Template" and "hand-set" not in name and name not in ("Template",):
                continue
            return fam, date, pre
    return "other", "", "no"


def main():
    rows = []
    for sfx, label in SETS.items():
        srcs = [(f"stage4{sfx}_warm_per_lab.csv", "warm k=2"), (f"stage5{sfx}_warm_per_lab.csv", "warm k=2"),
                (f"stage4{sfx}_cold_per_lab.csv", "cold"), (f"stage5{sfx}_cold_per_lab.csv", "cold")]
        for f, task in srcs:
            p = OUT / f
            if not p.exists():
                continue
            t = pd.read_csv(p, index_col=0)
            for c in t.columns:
                v = t[c].dropna()
                rows.append({"Set": label, "Task": task, "Variant": c, "Mean per-lab log-RMSE": v.mean(),
                             "Labs": len(v), "Source": f})
        p = OUT / f"stage5_fairwarm{sfx}_per_lab.csv"
        if p.exists():
            t = pd.read_csv(p)
            for task, g in t[t["Task"] == "warm k=2"].groupby("Task"):   # stage 4/5 tables are k = 2 only
                for c in [c for c in g.columns if "fair prior" in c]:
                    v = g[c].dropna()
                    rows.append({"Set": label, "Task": task, "Variant": c, "Mean per-lab log-RMSE": v.mean(),
                                 "Labs": len(v), "Source": p.name})
    df = pd.DataFrame(rows).drop_duplicates(["Set", "Task", "Variant"], keep="first")
    cl = df["Variant"].map(classify)
    df["Family"], df["First logged"], df["Pre-specified"] = zip(*cl)
    df["Second-order leak"] = df["Variant"].str.contains("KRR|recalibration|LOLO-chosen", regex=True)
    df["Sensitivity or control"] = df["Variant"].str.contains(r"\[sensitivity\]|Control", regex=True)
    df = df.sort_values(["Set", "Task", "Mean per-lab log-RMSE"])
    df.to_csv(OUT / "variants_all.csv", index=False)
    summ = []
    for (s, task), g in df.groupby(["Set", "Task"], sort=False):
        main_ = g[~g["Sensitivity or control"]]
        pre = main_[(main_["Pre-specified"] == "yes") & ~main_["Second-order leak"]]
        nl = main_[~main_["Second-order leak"]]
        bp, bo = pre.iloc[0] if len(pre) else None, nl.iloc[0]
        summ.append({"Set": s, "Task": task, "Variants (excl. sensitivities, controls)": len(main_),
                     "Pre-specified": len(pre),
                     "Best pre-specified (no leak)": None if bp is None else f"{bp['Variant']} ({bp['Mean per-lab log-RMSE']:.3f})",
                     "Leaky variants": int(main_["Second-order leak"].sum()),
                     "Best overall (no leak)": f"{bo['Variant']} ({bo['Mean per-lab log-RMSE']:.3f})",
                     "Its first logged": bo["First logged"]})
    summ = pd.DataFrame(summ)
    summ.to_csv(OUT / "variants_summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_colwidth", 70):
        print(summ.to_string(index=False))


if __name__ == "__main__":
    main()
