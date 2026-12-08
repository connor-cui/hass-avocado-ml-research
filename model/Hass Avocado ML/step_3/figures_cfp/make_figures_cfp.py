"""Redraws the two Step 3 comparison figures in the plain-black CFP format (../../../plot_style.py).

What it redraws (same quantities, data and comparisons; only the styling changes):
  figures/v2/comparison/heldout_barrels.png -> figures_cfp/figure_1.png/.pdf
  figures/v2/comparison/locked_barrels.png  -> figures_cfp/figure_2.png/.pdf
Source data: results/v2/comparison/predictions.csv only (the rows evaluate_v2.py passed to its plot()).
It reruns nothing, fits nothing and writes only into figures_cfp/ (figures and captions.md).
AI-written (Claude).
  python make_figures_cfp.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
sys.path.insert(0, str(HERE.parents[2]))  # model/ (plot_style.py)
import plot_style as PS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PRED = STEP / "results" / "v2" / "comparison" / "predictions.csv"
# Same three models and line styles as evaluate_v2.py (V0 dashed, V1 dotted, V2 solid); colour removed.
MODELS = (("V0", dict(ls="--", lw=1.2)),
          ("V1", dict(ls=":", lw=1.6)),
          ("V2", dict(ls="-", lw=1.0)))


def read_rows():
    with PRED.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def select(rows, scope):
    """Same selection rule as evaluate_v2.plot(): locked scope keeps only the first start case in file order."""
    chosen = [r for r in rows if r["scope"] == scope]
    first_case = chosen[0]["fold"]
    if scope == "locked":
        chosen = [r for r in chosen if r["fold"] == first_case]
    return chosen, first_case


def draw_barrel(ax, group):
    first_model = group[0]["model"]
    obs = [r for r in group if r["model"] == first_model]
    for label, style in MODELS:
        vals = [r for r in group if r["model"] == label]
        ax.plot([float(r["storage_day"]) for r in vals], [float(r["predicted"]) for r in vals],
                color=PS.BLACK, label=label, **style)
    ax.plot([float(r["storage_day"]) for r in obs], [float(r["observed"]) for r in obs],
            ls="none", marker="o", ms=4.5, mfc=PS.BLACK, mec=PS.BLACK, label="Observed", zorder=5)
    ax.set_ylim(0, None)
    ax.set_xlabel("Storage day", fontsize=10)
    ax.tick_params(labelsize=9)


def panel_label(ax, text):
    ax.text(0.0, 1.06, text, transform=ax.transAxes, ha="left", va="bottom", fontsize=10)


def legend_handles(ax):
    h, lab = ax.get_legend_handles_labels()
    order = [lab.index(k) for k in ("Observed", "V0", "V1", "V2")]
    return [h[i] for i in order], [lab[i] for i in order]


def heldout(rows):
    chosen, _ = select(rows, "outer_barrel")
    barrels = list(dict.fromkeys(r["barrel"] for r in chosen))
    PS.apply()
    fig, axes = plt.subplots(2, 3, figsize=(7.5, 5.0))
    for k, (ax, barrel) in enumerate(zip(axes.flat, barrels)):
        draw_barrel(ax, [r for r in chosen if r["barrel"] == barrel])
        panel_label(ax, f"({'abcde'[k]}) {barrel}")
        if k % 3 == 0:
            ax.set_ylabel("Ethylene efflux (nmol/kg/s)", fontsize=10)
    spare = axes.flat[len(barrels)]
    spare.axis("off")
    spare.legend(*legend_handles(axes.flat[0]), loc="center", fontsize=10, handlelength=2.8)
    fig.tight_layout(h_pad=1.6, w_pad=1.0)
    return fig


def locked(rows):
    chosen, case = select(rows, "locked")
    barrels = list(dict.fromkeys(r["barrel"] for r in chosen))
    PS.apply()
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.0))
    for k, (ax, barrel) in enumerate(zip(axes, barrels)):
        draw_barrel(ax, [r for r in chosen if r["barrel"] == barrel])
        panel_label(ax, f"({'ab'[k]}) {barrel}")
    axes[0].set_ylabel("Ethylene efflux (nmol/kg/s)", fontsize=10)
    fig.legend(*legend_handles(axes[0]), loc="lower center", ncol=4, fontsize=10, handlelength=2.8,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=2.0)
    return fig, case


CAPTIONS = """# Figure captions (CFP-paper format)

Redrawn from `results/v2/comparison/predictions.csv` by `make_figures_cfp.py`; the originals are
`figures/v2/comparison/heldout_barrels.png` and `locked_barrels.png`. Nothing was re-run.

**Figure 1.** Observed and Predicted Ethylene Efflux in Five Held-Out Barrels: Whole-Barrel Measured-Input Replay of V0, V1 and V2.

*Note.* Each panel is one barrel held out of all fitting (leave one barrel out); the vertical scale differs by panel. Filled circles are the observed efflux readings (Gwanpua et al., Figure 3). The dashed line is V0, the published rates; the dotted line is V1, the one-rate (capacity-only) refit from Step 2; the solid line is V2, V1 plus a small Ridge correction to the reported efflux. Lines join predictions on the observed days. V1 and V2 overlap wherever the correction could not act. Equal-barrel macro mean absolute error was 0.1657 (V0), 0.1712 (V1) and 0.1728 (V2) nmol/kg/s, and V2 changed V1 at 16 of 30 points. The base model uses the measured chamber outlet gas during the test window, so this is a replay, not a forecast.

**Figure 2.** Observed and Predicted Ethylene Efflux in the Locked Same-Harvest Barrels T10 and T11, First of Four Stated Start Cases ({case}).

*Note.* Same symbols as Figure 1. Panels show the first of the four stated start cases in file order (the low-low case). The locked barrels use a lower flow and an inlet dose outside the training set, so V2 fell back to V1 at every scored row and the dotted V1 line lies under the solid V2 line. Across the four start cases macro mean absolute error was 0.1563-0.1612 for V0 and 0.1421-0.1457 for V1 and V2 (nmol/kg/s). These barrels come from the same harvest and test the fallback rule, not the learned correction.
"""


def main():
    rows = read_rows()
    PS.save(heldout(rows), HERE / "figure_1.png")
    fig, case = locked(rows)
    PS.save(fig, HERE / "figure_2.png")
    (HERE / "captions.md").write_text(CAPTIONS.replace("{case}", case), encoding="utf-8")
    print("figures written to", HERE)


if __name__ == "__main__":
    main()
