"""Development leave-one-lab-out prediction figure (2026-12-07). Display of saved development outputs only.

AI-written code (Claude), research-grade report task (a)3. Reads saved LOLO point files (no refit, no test-A data):
lolo_qss_k15_lw{sfx}_points.csv (Gwanpua v2, template, naive), lolo_funcmean{sfx}_points.csv,
lolo_meancurve{sfx}_points.csv, aligned_meancurve{sfx}_points.csv. Each held-out series' predictions come from
models fitted without its lab. Measured points are black dots. Output: results/ailsa_craig_fit/lolo_dev_{cold,warm}{sfx}.png
No prediction bands: the Gwanpua predictive distribution is a mixture over start-stage gaps whose fold-specific
SDs are not saved per point; CRPS and PIT, which use it, are in the point files.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

R = Path(__file__).resolve().parents[2] / "results" / "ailsa_craig_fit"
STY = {"Mechanistic v2": ("Gwanpua v2", dict(color="#c0392b", lw=2.2, zorder=4)),
       "Mean curve, functional (flat ends)": ("Functional mean curve", dict(color="#d68910", lw=1.3, ls="-.")),
       "Mean curve (h=2 d)": ("Kernel mean curve h=2 d", dict(color="#8e44ad", lw=1.3, ls="-.")),
       "Aligned mean curve (h=2 d)": ("Aligned mean curve (exploratory)", dict(color="#16a085", lw=1.3, ls="--")),
       "Template (shift+scale)": ("Template", dict(color="#2471a3", lw=1.3, ls="--")),
       "Naive": ("Naive", dict(color="#7f8c8d", lw=1.2, ls=":"))}


def load(sfx):
    parts = [pd.read_csv(R / f"lolo_qss_k15_lw{sfx}_points.csv"), pd.read_csv(R / f"lolo_funcmean{sfx}_points.csv"),
             pd.read_csv(R / f"lolo_meancurve{sfx}_points.csv"), pd.read_csv(R / f"aligned_meancurve{sfx}_points.csv")]
    d = pd.concat(parts, ignore_index=True)
    return d[d["Model"].isin(STY)]


def panel(d, col, sfx, title):
    series = list(dict.fromkeys(d["Series"]))
    n = len(series)
    nc = 4 if n > 9 else 3
    nr = -(-n // nc)
    fig, axes = plt.subplots(nr, nc, figsize=(4.0 * nc, 3.0 * nr), squeeze=False)
    for ax, sid in zip(axes.ravel(), series):
        g = d[d["Series"] == sid]
        for m, gm in g.groupby("Model"):
            gm = gm.dropna(subset=[col]).sort_values("t")
            if len(gm):
                lab, st = STY[m]
                ax.plot(gm["t"], gm[col], label=lab, **st)
        obs = g.drop_duplicates("Index").sort_values("t")
        ax.plot(obs["t"], obs["y"], "o", color="black", ms=4, zorder=5, label="Measured (digitised)")
        ax.set_yscale("symlog", linthresh=1.0)
        ax.set_title(f"{sid} (held-out {g['Held-out lab'].iloc[0]}, {g['Temp'].iloc[0]:.0f} C)", fontsize=8)
        ax.grid(alpha=0.25)
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    h = {}
    for ax in axes.ravel():
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            h.setdefault(ll, hh)
    fig.legend(h.values(), h.keys(), loc="lower center", ncol=4, fontsize=8, frameon=False)
    fig.supxlabel("Day from the paper's time origin", fontsize=9, y=0.06)
    fig.supylabel("Ethylene (uL/kg/h; lab units)", fontsize=9)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(rect=(0.02, 0.09, 1, 0.95))
    return fig


def main():
    for sfx, set_name in (("_x4", "4-lab primary"), ("_scr", "5-lab sensitivity")):
        d = load(sfx)
        f = panel(d, "Cold pred", sfx, f"Development leave-one-lab-out, cold start ({set_name}): measured points vs "
                  "predictions from models fitted without the held-out lab")
        f.savefig(R / f"lolo_dev_cold{sfx}.png", dpi=140); plt.close(f)
        dw = d[d["Model"].isin(["Mechanistic v2", "Template (shift+scale)", "Naive"])]
        f = panel(dw, "Warm pred", sfx, f"Development leave-one-lab-out, warm start, first 2 points used ({set_name})")
        f.savefig(R / f"lolo_dev_warm{sfx}.png", dpi=140); plt.close(f)
        print("wrote", sfx)


if __name__ == "__main__":
    main()
