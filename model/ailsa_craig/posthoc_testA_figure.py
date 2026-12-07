"""POST HOC display figure of test A (2026-12-07; logged in docs/ailsa_craig_deviations_log.md before running).

AI-written code (Claude). Plots, for each test-A series, the measured ethylene points (frozen data file) and the
frozen models' saved predictions from results/ailsa_craig_testA/scored/predictions_{x4,scr}.csv. Top row: cold start
(no points from the series used). Bottom row: warm start (first points used, as in the frozen protocol). It
computes no score, refits nothing and changes no verdict; the scored verdict is
docs/ailsa_craig_testA_RESULT_20261206.md.
Output: results/ailsa_craig_testA/posthoc/testA_observed_vs_predicted_{x4,scr}.png
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402

SCORED = ROOT / "results" / "ailsa_craig_testA" / "scored"
OUT = ROOT / "results" / "ailsa_craig_testA" / "posthoc"
C = F.C_LOG
ORDER = ["BAR12-F4B-AC", "CHY24-F1F-30H", "GAR24-F4B-C", "WAN14-F5B-AC", "CHY24-F1F-20H", "CHY24-F1F-15H"]
LABEL = {"BAR12-F4B-AC": "BAR12 (BTI network, MG start)", "CHY24-F1F-30H": "CHY24-30H (BTI network, BR+)",
         "GAR24-F4B-C": "GAR24 (BTI network, BR+)", "WAN14-F5B-AC": "WAN14 (Huazhong, BR+)",
         "CHY24-F1F-20H": "CHY24-20H (secondary)", "CHY24-F1F-15H": "CHY24-15H (secondary)"}
STYLE = {"Gwanpua v2": dict(color="#c0392b", lw=2.2, zorder=4),
         "Naive": dict(color="#7f8c8d", lw=1.2, ls=":"),
         "Template (hand-set prior)": dict(color="#2471a3", lw=1.3, ls="--"),
         "Template (CV prior strength)": dict(color="#1abc9c", lw=1.3, ls="--"),
         "Mean curve (h=2 d)": dict(color="#8e44ad", lw=1.3, ls="-."),
         "Mean curve h=2 d (CV prior strength)": dict(color="#8e44ad", lw=1.3, ls="-."),
         "Mean curve, functional (flat ends)": dict(color="#d68910", lw=1.3, ls="-.")}


def main():
    obs = {s["id"]: s for s in F.load_series(ORDER, default_temp=22.0)}
    for sfx in ("x4", "scr"):
        pred = pd.read_csv(SCORED / f"predictions_{sfx}.csv")
        fig, axes = plt.subplots(2, len(ORDER), figsize=(3.1 * len(ORDER), 6.4), sharey=True)
        for j, sid in enumerate(ORDER):
            s = obs[sid]
            for i, task in enumerate(("cold", "warm")):
                ax = axes[i, j]
                p = pred[(pred["Series"] == sid) & (pred["Task"] == task)]
                for model, g in p.groupby("Model"):
                    g = g.sort_values("t")
                    ax.plot(g["t"], np.exp(g["Pred log(y+0.1)"]) - C, label=model, **STYLE.get(model, {}))
                ax.plot(s["t"], s["y"], "o", color="black", ms=4.5, zorder=5, label="Measured (digitised)")
                ax.set_yscale("symlog", linthresh=1.0)
                ax.grid(alpha=0.25)
                if i == 0:
                    ax.set_title(LABEL[sid], fontsize=9)
                if i == 1:
                    ax.set_xlabel("Day from the paper's time origin")
                if j == 0:
                    ax.set_ylabel(f"{task.capitalize()} start\nethylene (uL/kg/h; lab units)")
        handles = {}
        for ax in axes.ravel():
            for h, lab in zip(*ax.get_legend_handles_labels()):
                handles.setdefault(lab, h)
        fig.legend(handles.values(), handles.keys(), loc="lower center", ncol=4, fontsize=8, frameon=False)
        set_name = "4-lab primary fit" if sfx == "x4" else "5-lab sensitivity fit"
        fig.suptitle(f"Test A ({set_name}): measured points vs frozen predictions. POST HOC display only; "
                     "scores and verdicts are in the dated RESULT file", fontsize=10)
        fig.tight_layout(rect=(0, 0.08, 1, 0.95))
        out = OUT / f"testA_observed_vs_predicted_{sfx}.png"
        fig.savefig(out, dpi=150)
        plt.close(fig)
        print("wrote", out)


if __name__ == "__main__":
    main()
