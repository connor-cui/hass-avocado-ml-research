"""POST HOC per-cluster dot plot of the saved test-A differences (2026-12-07; logged before running).

AI-written code (Claude). Display of results/ailsa_craig_testA/scored/verdicts.csv only: no score is computed and no
verdict changes. Output: results/ailsa_craig_testA/posthoc/testA_cluster_differences.png
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V = pd.read_csv(ROOT / "results" / "ailsa_craig_testA" / "scored" / "verdicts.csv")
OUT = ROOT / "results" / "ailsa_craig_testA" / "posthoc" / "testA_cluster_differences.png"


def main():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for ax, (st, g) in zip(axes, V.groupby("Set", sort=False)):
        g = g.reset_index(drop=True)
        labels = [f"{r.Task}: vs {r.Comparison.split(' vs ', 1)[1]}" for r in g.itertuples()]
        for i, r in g.iterrows():
            ax.plot(r["BTI network: diff (Gwanpua - comparator)"], i, "o", color="#2471a3", ms=8,
                    label="BTI network" if i == 0 else None)
            ax.plot(r["Huazhong: diff (Gwanpua - comparator)"], i, "s", color="#c0392b", ms=7,
                    label="Huazhong" if i == 0 else None)
            dev = "dev: Gwanpua worse" if r["Development direction (frozen rule)"] == "Gwanpua worse" else \
                "dev: Gwanpua better"
            ax.annotate(dev, (1.0, i), xycoords=("axes fraction", "data"), xytext=(4, 0),
                        textcoords="offset points", va="center", fontsize=7, color="#555")
        ax.axvline(0, color="black", lw=0.8)
        ax.set_yticks(range(len(g)))
        ax.set_yticklabels(labels, fontsize=8)
        ax.invert_yaxis()
        ax.set_title(st, fontsize=10)
        ax.grid(axis="x", alpha=0.3)
    axes[0].legend(fontsize=8, loc="lower left")
    fig.suptitle("Test A per-cluster differences (saved scores; POST HOC display). With 2 clusters the smallest "
                 "attainable exact sign-flip p is 0.25", fontsize=10)
    fig.supxlabel("Gwanpua minus comparator (cluster mean score; below 0 = Gwanpua better). Right-hand notes: "
                  "development direction under the frozen rule", fontsize=9)
    fig.tight_layout(rect=(0, 0, 0.93, 0.93))
    fig.savefig(OUT, dpi=150)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
