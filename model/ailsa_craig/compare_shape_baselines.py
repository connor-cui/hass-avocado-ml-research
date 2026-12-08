"""Development shape-score comparison of the shape-aware cold baselines after the 12-07 critique (descriptive).

AI-written code (Claude), 2026-12-07. Reads saved development LOLO outputs only (no test-A data, nothing refitted)
and applies the project's method decision rule per comparison against Gwanpua v2: gain >= 10 % of Gwanpua's
lab-mean score, >= 75 % of labs improved, no lab worse by more than 3x the 10 % margin, exact two-sided sign-flip
p (reported only; smallest attainable 0.125 with 4 labs, 0.0625 with 5). Every variant is exploratory and the
no-stage rule was a sensitivity: a "meets" here is a development result, not evidence for test B.
Output: results/ailsa_craig_fit/shape_baselines_compared_{x4,scr}.csv
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2] / "results" / "ailsa_craig_fit"
G = Path(__file__).resolve().parents[2] / "results" / "ailsa_craig_testA" / "scored"


def gw_per_lab(sfx):
    d = pd.read_csv(R / f"lolo_qss_k15_lw{sfx}_points.csv")
    d = d[d["Model"] == "Mechanistic v2"].dropna(subset=["Cold pred"])
    per = []
    for (lab, sid), g in d.groupby(["Held-out lab", "Series"]):
        z, zc = np.log(g["y"].to_numpy() + 0.1), np.log(np.clip(g["Cold pred"].to_numpy(), 0, None) + 0.1)
        per.append((lab, float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))))
    return pd.DataFrame(per, columns=["lab", "s"]).groupby("lab")["s"].mean()


def sign_flip(d):
    d = np.asarray(d, float)
    f = np.array(list(itertools.product([1.0, -1.0], repeat=len(d))))
    return float((np.abs((f * d).mean(1)) >= abs(d.mean()) - 1e-12).mean())


def main():
    for sfx in ("_x4", "_scr"):
        gw = gw_per_lab(sfx)
        assert abs(gw.mean() - pd.read_csv(G / "development_shape_scores.csv").iloc[0 if sfx == "_x4" else 1]
                   ["Gwanpua v2"]) < 1e-9
        cands = {"SITAR-type df5, v1 stage rule": ("sitar_baseline", "", "df", 5),
                 "SITAR-type df5, Gwanpua stage rule (repair primary)": ("sitar_baseline", "_stagerule", None, None),
                 "SITAR-type df5, no stage (repair sensitivity)": ("sitar_baseline", "_nostage", None, None),
                 "Aligned mean curve, v1 stage rule": ("aligned_meancurve", "", None, None),
                 "Aligned mean curve, Gwanpua stage rule": ("aligned_meancurve", "_stagerule", None, None),
                 "Aligned mean curve, no stage": ("aligned_meancurve", "_nostage", None, None)}
        rows = []
        for name, (stem, tag, col, val) in cands.items():
            d = pd.read_csv(R / f"{stem}{sfx}{tag}_shape.csv")
            if col:
                d = d[d[col] == val]
            lab = d.groupby("Held-out lab")["Shape score"].mean().reindex(gw.index)
            diff = lab - gw
            margin = 0.10 * gw.mean()
            gain = 1 - lab.mean() / gw.mean()
            k = int((diff < 0).sum())
            need = int(np.ceil(0.75 * len(diff)))
            worst = float(diff.max())
            meets = gain >= 0.10 and k >= need and worst <= 3 * margin
            rows.append({"Set": sfx, "Baseline": name, "Lab-mean shape": round(lab.mean(), 3),
                         "Gwanpua v2": round(gw.mean(), 3), "Gain vs Gwanpua": round(gain, 3),
                         "Labs better": f"{k}/{len(diff)} (need {need})", "Worst lab diff": round(worst, 3),
                         "Harm limit (3 x margin)": round(3 * margin, 3), "Sign-flip p": sign_flip(diff),
                         "Effect criteria met vs Gwanpua": meets,
                         "Per-lab diff": {k_: round(v, 3) for k_, v in diff.items()}})
        # Like-for-like (critique 12-08): no-stage SITAR-type vs Gwanpua with no stage information, both from saved
        # development outputs (gwanpua_stage_rule_check.py); and Gwanpua no-stage vs Gwanpua registered.
        gns = pd.read_csv(R / f"gwanpua_stage_rule_check{sfx}.csv").groupby("Held-out lab")["Shape, no stage"].mean()
        sit = pd.read_csv(R / f"sitar_baseline{sfx}_nostage_shape.csv").groupby("Held-out lab")["Shape score"].mean()
        for name, cand, ref, refname in (("SITAR-type df5, no stage", sit, gns, "Gwanpua v2, no stage"),
                                         ("Gwanpua v2, no stage", gns, gw, "Gwanpua v2 (registered pooling)")):
            cand, ref = cand.reindex(gw.index), ref.reindex(gw.index)
            diff = cand - ref
            margin = 0.10 * ref.mean()
            gain = 1 - cand.mean() / ref.mean()
            k = int((diff < 0).sum()); need = int(np.ceil(0.75 * len(diff))); worst = float(diff.max())
            rows.append({"Set": sfx, "Baseline": f"{name} [vs {refname}]", "Lab-mean shape": round(cand.mean(), 3),
                         "Gwanpua v2": round(ref.mean(), 3), "Gain vs Gwanpua": round(gain, 3),
                         "Labs better": f"{k}/{len(diff)} (need {need})", "Worst lab diff": round(worst, 3),
                         "Harm limit (3 x margin)": round(3 * margin, 3), "Sign-flip p": sign_flip(diff),
                         "Effect criteria met vs Gwanpua": gain >= 0.10 and k >= need and worst <= 3 * margin,
                         "Per-lab diff": {k_: round(v, 3) for k_, v in diff.items()}})
        out = pd.DataFrame(rows)
        out.to_csv(R / f"shape_baselines_compared{sfx}.csv", index=False)
        with pd.option_context("display.width", 260, "display.max_columns", 20, "display.max_colwidth", 80):
            print(out.to_string(index=False))


if __name__ == "__main__":
    main()
