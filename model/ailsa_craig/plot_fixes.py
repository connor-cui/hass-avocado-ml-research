"""Fix study figure: held-out (cold) predictions of base, lag and cap for every development series.

AI-written (Claude), 2026-12-13. Development data only. Reads results/ailsa_craig_fixes/points_official_<v>.csv.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ailsa_craig_fixes"
STYLE = {"base": ("#444444", "-"), "lag": ("#1f77b4", "--"), "cap": ("#d62728", "-.")}

pts = {v: pd.read_csv(OUT / f"points_official_{v}.csv") for v in STYLE if (OUT / f"points_official_{v}.csv").exists()}
series = sorted(pts["base"]["series"].unique())
fig, axes = plt.subplots(4, 4, figsize=(13, 11))
for ax, sid in zip(axes.flat, series):
    b = pts["base"][pts["base"].series == sid]
    ax.plot(b.t, b.y, "ko", ms=4, label="measured")
    for v, d in pts.items():
        g = d[d.series == sid]
        ax.plot(g.t, g.pred.clip(lower=1e-3), color=STYLE[v][0], ls=STYLE[v][1], lw=1.4, label=f"{v} (held out)")
    ax.set_yscale("log")
    ax.set_title(f"{sid} ({b.temp.iloc[0]:.0f} C)", fontsize=8)
    ax.tick_params(labelsize=7)
for ax in axes.flat[len(series):]:
    ax.axis("off")
axes.flat[0].legend(fontsize=7)
fig.supxlabel("Days after harvest")
fig.supylabel("Ethylene production (uL/kg/h, log scale)")
fig.suptitle("Leave-one-lab-out predictions from ripeness at harvest (development data, exploratory variants)", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "fix_variants_cold_predictions.png", dpi=130)
print("saved")
