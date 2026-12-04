"""Stage 5 comparison (2026-12-04): every exploratory method on the development folds, repaired rule.

All methods here were chosen after development results were seen, so every verdict is exploratory.
Family (Holm) per task = the stage-5 methods compared with that task's best hand-set baseline
(warm: template; cold: mean curve h = 2 d). Extra rows compare against the fairer baselines
introduced here (template and mean curve with cross-validated prior strength).

Cold hybrid "Gwanpua shape + mean-curve level": the Gwanpua cold prediction is shifted on the log scale
so that its mean over the series' observation times equals the mean curve's mean over the same times
(only times are used, never the held-out values). Both parts are trained on the fold's training labs.
AI-written code (Claude), 2026-12-04.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import stage4_ml as S  # noqa: E402

OUT = S.OUT
TAG = S.TAG
KEY = ["Held-out lab", "Series", "Index"]
EXT_TAGS = {"ripe": "qss_k15_ripe_lw", "tail": "qss_k15_tail_lw", "Ea free": "qss_k15_ea_lw",
            "basal": "qss_k15_basal_lw", "lag": "qss_k15_lag_lw", "fruit spread": "qss_k15_disp_lw",
            "censored likelihood": "qss_k15_tobit_lw"}


def hybrid(gw, mc):
    d = gw.merge(mc[KEY + ["Cold pred"]], on=KEY, suffixes=("", "_mc"))
    zg = np.log(d["Cold pred"].clip(lower=0) + S.C)
    zm = np.log(d["Cold pred_mc"].clip(lower=0) + S.C)
    d["pred"] = np.exp(zg - zg.groupby(d["Series"]).transform("mean") + zm.groupby(d["Series"]).transform("mean")) - S.C
    return d


def shape_score(df, col):
    """Scale-free cold score: RMSE of centred log values per series, then lab mean."""
    d = df.dropna(subset=[col]).copy()
    d["r"] = np.log(d["y"] + S.C) - np.log(d[col].clip(lower=0) + S.C)
    d["rc"] = d["r"] - d.groupby("Series")["r"].transform("mean")
    s = d.groupby(["Held-out lab", "Series"])["rc"].apply(lambda v: np.sqrt(np.mean(v ** 2)) if len(v) > 1 else np.nan)
    return s.groupby("Held-out lab").mean()


def main():
    base = S.load_points(TAG)
    pick = lambda df, m: df[df["Model"] == m].copy()  # noqa: E731
    mc = pd.read_csv(OUT / "lolo_meancurve_points.csv")
    mc2 = pick(mc, "Mean curve (h=2 d)")
    warm, cold = {}, {}
    warm["Template (hand-set prior)"] = (pick(base, "Template (shift+scale)"), "Warm pred")
    warm["Gwanpua v2 (parent)"] = (pick(base, "Mechanistic v2"), "Warm pred")
    cold["Mean curve h=2 d"] = (mc2, "Cold pred")
    cold["Gwanpua median f0"] = (pick(base, "Mechanistic"), "Cold pred")
    cold["Gwanpua v2 (parent)"] = (pick(base, "Mechanistic v2"), "Cold pred")
    for f, kind in [("lolo_cvprior_", "warm"), ("lolo_eb_", "warm"), ("lolo_stagecov_", "cold"), ("lolo_level_", "cold")]:
        p = OUT / f"{f}{TAG}_points.csv"
        if p.exists():
            d = pd.read_csv(p)
            for m in d["Model"].unique():
                (warm if kind == "warm" else cold)[m] = (pick(d, m), "Warm pred" if kind == "warm" else "Cold pred")
    for name, tag in EXT_TAGS.items():
        p = OUT / f"lolo_{tag}_points.csv"
        if p.exists():
            e = S.load_points(tag)
            warm[f"Extension {name} (v2)"] = (pick(e, "Mechanistic v2"), "Warm pred")
            cold[f"Extension {name} (median f0)"] = (pick(e, "Mechanistic"), "Cold pred")
            cold[f"Extension {name} shape + mean-curve level"] = (hybrid(pick(e, "Mechanistic"), mc2), "pred")
    p = OUT / "lolo_stretch_points.csv"
    if p.exists():
        d = pd.read_csv(p)
        warm["Template + stretch (CV prior strength)"] = (d, "Warm pred")
        cold["Template + stretch"] = (d, "Cold pred")
    cold["Gwanpua shape + mean-curve level"] = (hybrid(pick(base, "Mechanistic"), mc2), "pred")
    cold["Gwanpua v2 shape + mean-curve level"] = (hybrid(pick(base, "Mechanistic v2"), mc2), "pred")

    rows, tables = [], {}
    for kind, frames, base_name, fair in [
            ("Warm", warm, "Template (hand-set prior)", "Template (CV prior strength)"),
            ("Cold", cold, "Mean curve h=2 d", None)]:
        sc = {k: S.lab_scores(v, c, warm=(kind == "Warm")) for k, (v, c) in frames.items()}
        tab = pd.DataFrame(sc)
        tables[kind] = tab
        if kind == "Cold":
            shp = {k: shape_score(v, c).mean() for k, (v, c) in frames.items()}
        r_ = []
        family = []
        for k in sc:
            if k in (base_name,):
                continue
            family.append(len(r_))
            r_.append(S.decide(sc[base_name], sc[k], f"{kind}: {k} vs {base_name}", n_boot=50))
        if fair and fair in sc:
            for k in sc:
                if k.startswith("Gwanpua") or k.startswith("Extension"):
                    r_.append(S.decide(sc[fair], sc[k], f"{kind}: {k} vs {fair} (fair baseline)", n_boot=50))
        r_ = S.finalise(r_, family)
        for r in r_:
            r["Task"] = kind
            if kind == "Cold":
                nm = r["Comparison"].split(": ", 1)[1].split(" vs ")[0]
                r["Child shape score"] = round(shp.get(nm, np.nan), 3)
        rows += r_
    dec = pd.DataFrame(rows).drop(columns=["_core", "_t_lo", "Bootstrap 95% CI", "Works (old rule, dev only)",
                                           "Test-A direction"])
    dec.to_csv(OUT / "stage5_decisions.csv", index=False)
    for kind, tab in tables.items():
        tab.round(3).to_csv(OUT / f"stage5_{kind.lower()}_per_lab.csv")
        print(f"\n{kind}: mean per-lab log-RMSE\n", tab.mean().sort_values().round(3).to_string())
    pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 90)
    print("\n", dec[["Comparison", "Parent mean", "Child mean", "Labs improved", "Sign-flip p", "Holm p",
                     "Works (repaired rule, dev only)"] + (["Child shape score"] if "Child shape score" in dec else [])
                ].to_string(index=False))


if __name__ == "__main__":
    main()
