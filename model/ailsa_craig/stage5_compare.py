"""Stage 5 comparison (2026-12-04): every exploratory method on the development folds, repaired rule.

All methods here were chosen after development results were seen, so every verdict is exploratory.
Revised after the double critique (2026-12-04): comparator per task = warm: template with CV-chosen prior
strength (the fair baseline); cold: mean curve h = 2 d. Holm family = candidate methods only; baselines and
controls form their own family. Hybrids must beat the "template shape + mean-curve level" control; other
candidates have no control, so under the plan they cannot "work". The output also reports the smallest
achievable adjusted p (with n labs and a family of m, at least m * 2/2^n; 2026-12-05: 5 labs), so an unpassable
test is visible. 2026-12-05: synthetic-trained methods (stage5_synth.py) are judged against their own controls.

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
EXT_TAGS = {"ripe": "qss_k15_ripe_lw" + S.SFX, "tail": "qss_k15_tail_lw" + S.SFX, "Ea free": "qss_k15_ea_lw" + S.SFX,
            "basal": "qss_k15_basal_lw" + S.SFX, "lag": "qss_k15_lag_lw" + S.SFX, "fruit spread": "qss_k15_disp_lw" + S.SFX,
            "censored likelihood": "qss_k15_tobit_lw" + S.SFX}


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
    mc = pd.read_csv(OUT / f"lolo_meancurve{S.SFX}_points.csv")
    mc2 = pick(mc, "Mean curve (h=2 d)")
    warm, cold = {}, {}
    warm["Template (hand-set prior)"] = (pick(base, "Template (shift+scale)"), "Warm pred")
    warm["Gwanpua v2 (parent)"] = (pick(base, "Mechanistic v2"), "Warm pred")
    cold["Mean curve h=2 d"] = (mc2, "Cold pred")
    cold["Gwanpua median f0"] = (pick(base, "Mechanistic"), "Cold pred")
    cold["Gwanpua v2 (parent)"] = (pick(base, "Mechanistic v2"), "Cold pred")
    for f, kind in [("lolo_cvprior_", "warm"), ("lolo_eb_", "warm"), ("lolo_stagecov_", "cold"), ("lolo_level_", "cold")]:
        p = OUT / f"{f}{TAG}_points.csv"
        if S.require(p):
            d = pd.read_csv(p)
            for m in d["Model"].unique():
                (warm if kind == "warm" else cold)[m] = (pick(d, m), "Warm pred" if kind == "warm" else "Cold pred")
    for name, tag in EXT_TAGS.items():
        p = OUT / f"lolo_{tag}_points.csv"
        if S.require(p):
            e = S.load_points(tag)
            warm[f"Extension {name} (v2)"] = (pick(e, "Mechanistic v2"), "Warm pred")
            cold[f"Extension {name} (median f0)"] = (pick(e, "Mechanistic"), "Cold pred")
            cold[f"Extension {name} shape + mean-curve level"] = (hybrid(pick(e, "Mechanistic"), mc2), "pred")
    # 2026-12-06 (post hoc, research review): functional-mean baseline (baseline_funcmean.py). Its names start
    # with "Mean curve", so it joins the baseline family; effect_report.py uses the hardest baseline per task.
    p = OUT / f"lolo_funcmean{S.SFX}_points.csv"
    if S.require(p):
        d = pd.read_csv(p)
        for m in d["Model"].unique():
            warm[m] = (pick(d, m), "Warm pred")
            cold[m] = (pick(d, m), "Cold pred")
    p = OUT / f"lolo_stretch{S.SFX}_points.csv"
    if S.require(p):
        d = pd.read_csv(p)
        warm["Template + stretch (CV prior strength)"] = (d, "Warm pred")
        cold["Template + stretch"] = (d, "Cold pred")
    # 2026-12-05: predictors trained on fold-honest synthetic data (stage5_synth.py), each with its own control.
    p = OUT / f"lolo_synth_{TAG}_points.csv"
    if S.require(p):
        d = pd.read_csv(p)
        for m in d["Model"].unique():
            warm[m] = (pick(d, m), "Warm pred")
            cold[m] = (pick(d, m), "Cold pred")
    cold["Gwanpua shape + mean-curve level"] = (hybrid(pick(base, "Mechanistic"), mc2), "pred")
    cold["Gwanpua v2 shape + mean-curve level"] = (hybrid(pick(base, "Mechanistic v2"), mc2), "pred")
    # Critique fix (2026-12-04, reviewer A): controls for the hybrid. Same mean-curve level, but the shape
    # comes from the template (a non-mechanistic shape) or is flat (no shape at all).
    cold["Control: template shape + mean-curve level"] = (hybrid(pick(base, "Template (shift+scale)"), mc2), "pred")
    flat = pick(base, "Mechanistic").assign(**{"Cold pred": 1.0})
    cold["Control: flat shape + mean-curve level"] = (hybrid(flat, mc2), "pred")

    # Critique fix (2026-12-04, both reviewers): baselines and controls are not candidates, so they are kept
    # out of the Holm family; the warm comparator is the fair CV-tuned template; hybrids must beat the
    # template-shape control; other candidates have no control, so (as the plan requires) cannot "work".
    is_base = lambda k: (k.startswith("Template") or k.startswith("Mean curve") or k.startswith("Control"))  # noqa: E731
    rows = []
    tables = {}
    for kind, frames, base_name in [("Warm", warm, "Template (CV prior strength)"),
                                    ("Cold", cold, "Mean curve h=2 d")]:
        sc = {k: S.lab_scores(v, c, warm=(kind == "Warm")) for k, (v, c) in frames.items()}
        tables[kind] = pd.DataFrame(sc)
        if kind == "Cold":   # 2026-12-06: the cold bar is the better of the kernel and functional mean curves
            base_name = min([k for k in ("Mean curve h=2 d", "Mean curve, functional (flat ends)") if k in sc],
                            key=lambda k: sc[k].mean())
        shp = {k: shape_score(v, c).mean() for k, (v, c) in frames.items()} if kind == "Cold" else {}
        ctrl = sc.get("Control: template shape + mean-curve level")
        synth_ctrl = {"Synthetic: mean curve on mechanistic interpolation": "Control: mean curve on log-linear interpolation",
                      "Synthetic: parameter-sample bank": "Control: observed-noise bank"}
        ctrl_for = lambda k: (ctrl if "shape + mean-curve level" in k else sc.get(synth_ctrl.get(k)))  # noqa: E731
        cand = [k for k in sc if not is_base(k)]
        r_ = [S.decide(sc[base_name], sc[k], f"{kind}: {k} vs {base_name}",
                       control=ctrl_for(k), n_boot=50) for k in cand]
        r_ = S.finalise(r_, list(range(len(r_))))
        for r in r_:
            r["Role"] = "candidate"
        b_ = [S.decide(sc[base_name], sc[k], f"{kind}: {k} vs {base_name}", n_boot=50)
              for k in sc if is_base(k) and k != base_name]
        b_ = S.finalise(b_, list(range(len(b_))))
        for r in b_:
            r["Role"] = "baseline or control (own family)"
        for r in r_ + b_:
            r["Task"] = kind
            if kind == "Cold":
                nm = r["Comparison"].split(": ", 1)[1].split(" vs ")[0]
                r["Child shape score"] = round(shp.get(nm, np.nan), 3)
        rows += r_ + b_
    dec = pd.DataFrame(rows).drop(columns=["_core", "_effect", "_t_lo", "Bootstrap 95% CI",
                                           "Works (old rule, dev only)", "Test-A direction"])
    stf = S.single_temperature_folds()        # fix 2026-12-06 (code audit item 4)
    dec["Caveat"] = ""
    if stf:
        dec["Caveat"] = np.where(dec["Comparison"].str.contains("|".join(S.TEMP_DEPENDENT) + "|level, temperature|temperature level"),
                                 f"uninformative in this set: fold(s) {', '.join(stf)} train on one temperature", "")
    dec.insert(1, "Development set", S.F.DEV_SET_ID)
    dec.to_csv(OUT / f"stage5{S.SFX}_decisions.csv", index=False)
    for kind, tab in tables.items():
        tab.round(3).to_csv(OUT / f"stage5{S.SFX}_{kind.lower()}_per_lab.csv")
        print(f"\n{kind}: mean per-lab log-RMSE\n", tab.mean().sort_values().round(3).to_string())
    pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 90)
    print("\n", dec[["Comparison", "Role", "Parent mean", "Child mean", "Labs improved", "Worst lab change",
                     "Sign-flip p", "Beats control", "Effect criteria met", "Verdict",
                     "Works (dev effect rule, 2026-12-05)"] + (["Child shape score"] if "Child shape score" in dec else [])
                ].to_string(index=False))


if __name__ == "__main__":
    main()
