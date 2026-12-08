"""Redraws the three Step 4 audit figures in the plain-black CFP format (../../../plot_style.py).

What it redraws (same quantities, data and comparisons; only the styling changes):
  verified/predictions.png -> figures_cfp/figure_1.png/.pdf  (observed and predicted efflux, five held-out barrels)
  verified/residuals.png   -> figures_cfp/figure_2.png/.pdf  (prediction minus observation, same barrels)
  verified/t03.png         -> figures_cfp/figure_3.png/.pdf  (T03 outlet gas and V2 error)
Source data: verified/residuals.csv only (the rows audit_v2.py passed to its plot()).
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

RES = STEP / "verified" / "residuals.csv"
# Same models, draw order and line styles as audit_v2.plot() (V0 dashed, V2 solid, V1 dotted); colour removed.
MODELS = (("V0", dict(ls="--", lw=1.2)),
          ("V2", dict(ls="-", lw=1.0)),
          ("V1", dict(ls=":", lw=1.6)))


def read_rows():
    with RES.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for r in rows:
        for k, v in r.items():
            if k.endswith(("_nmol_kg_s", "_uL_L", "_C")) or k == "storage_day":
                r[k] = float(v)
        r["V2_inside_support"] = r["V2_inside_support"] == "True"
    return rows


def barrel_label(group):
    r = group[0]
    return f"{r['barrel']}, {r['temperature_C']:g} °C, inlet {r['nominal_inlet_uL_L']:g} µL/L"


def panel_label(ax, text):
    ax.text(0.0, 1.06, text, transform=ax.transAxes, ha="left", va="bottom", fontsize=10)


def zero_line(ax):
    ax.axhline(0, color=PS.BLACK, lw=0.6, zorder=0)


def grid_figure(rows, kind):
    barrels = list(dict.fromkeys(r["barrel"] for r in rows))
    PS.apply()
    fig, axes = plt.subplots(2, 3, figsize=(7.5, 5.0))
    key = "predicted" if kind == "predictions" else "error"
    ylab = "Efflux (nmol/kg/s)" if kind == "predictions" else "Error (nmol/kg/s)"
    for k, (ax, name) in enumerate(zip(axes.flat, barrels)):
        group = [r for r in rows if r["barrel"] == name]
        days = [r["storage_day"] for r in group]
        if kind == "residuals":
            zero_line(ax)
        for model, style in MODELS:
            ax.plot(days, [r[f"{model}_{key}_nmol_kg_s"] for r in group], color=PS.BLACK, label=model, **style)
        if kind == "predictions":
            ax.plot(days, [r["observed_nmol_kg_s"] for r in group], ls="none", marker="o", ms=4.5,
                    mfc=PS.BLACK, mec=PS.BLACK, label="Observed", zorder=5)
        panel_label(ax, f"({'abcde'[k]}) {barrel_label(group)}")
        ax.set_xlabel("Storage day", fontsize=10)
        ax.tick_params(labelsize=9)
        if k % 3 == 0:
            ax.set_ylabel(ylab, fontsize=10)
    spare = axes.flat[len(barrels)]
    spare.axis("off")
    h, lab = axes.flat[0].get_legend_handles_labels()
    order = [lab.index(m) for m in (("Observed",) if kind == "predictions" else ()) + ("V0", "V1", "V2")]
    spare.legend([h[i] for i in order], [lab[i] for i in order], loc="center", fontsize=10, handlelength=2.8)
    fig.tight_layout(h_pad=1.6, w_pad=1.0)
    return fig


def t03_figure(rows):
    t03 = [r for r in rows if r["barrel"] == "T03"]
    days = [r["storage_day"] for r in t03]
    PS.apply()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7.5, 5.0), sharex=True)
    top.plot(days, [r["chamber_outlet_uL_L"] for r in t03], "-", color=PS.BLACK, lw=1.2,
             marker="s", ms=5, mfc=PS.BLACK, mec=PS.BLACK)
    top.set_ylabel("Outlet ethylene (µL/L)", fontsize=10)
    panel_label(top, f"(a) Chamber outlet gas, {barrel_label(t03)}")
    zero_line(bottom)
    bottom.plot(days, [r["V2_error_nmol_kg_s"] for r in t03], "-", color=PS.BLACK, lw=1.2,
                marker="o", ms=4.5, mfc=PS.BLACK, mec=PS.BLACK, label="V2 error")
    sup = [r for r in t03 if r["V2_inside_support"]]
    bottom.plot([r["storage_day"] for r in sup], [r["V2_error_nmol_kg_s"] for r in sup], ls="none",
                marker="o", ms=10, mfc="none", mec=PS.BLACK, mew=0.9, label="Ridge in support")
    bottom.set_xlabel("Storage day", fontsize=10)
    bottom.set_ylabel("Error (nmol/kg/s)", fontsize=10)
    panel_label(bottom, "(b) V2 prediction minus observation")
    bottom.legend(loc="lower right", fontsize=10)
    for ax in (top, bottom):
        ax.tick_params(labelsize=9)
    top.tick_params(labelbottom=False)
    fig.tight_layout(h_pad=1.8)
    return fig


CAPTIONS = """# Figure captions (CFP-paper format)

Redrawn from `verified/residuals.csv` by `make_figures_cfp.py`; the originals are `verified/predictions.png`,
`verified/residuals.png` and `verified/t03.png`. Nothing was re-run.

**Figure 1.** Observed and Predicted Ethylene Efflux in the Five Held-Out Barrels Under V0, V1 and V2.

*Note.* Each panel is one held-out barrel, labelled with its storage temperature and nominal inlet ethylene dose; the vertical scale differs by panel. Filled circles are the laboratory means read from Gwanpua et al. (Figure 3). The dashed line is V0 (published rates), the dotted line is V1 (one-rate refit) and the solid line is V2 (V1 plus the Ridge residual correction). Lines join the predictions on the observed days. V1 and V2 overlap in many places, including both 20 °C peaks. Equal-barrel macro mean absolute error was 0.165689 (V0), 0.171208 (V1) and 0.172769 (V2) nmol/kg/s.

**Figure 2.** Prediction Minus Observation by Barrel and Storage Day in the Five Held-Out Barrels.

*Note.* Same panels and line styles as Figure 1. Values above the horizontal zero line mean the model predicts too much ethylene. Errors are in nmol/kg/s. Both 20 °C barrels (panels a and b) show a large miss at the sampled peak. T02's low day-3 reading and T06's high first reading come from single points that are worth checking against the raw assay.

**Figure 3.** Chamber Outlet Ethylene and V2 Prediction Error for Barrel T03 (20 °C, Inlet 10 µL/L).

*Note.* Panel (a) shows the outlet gas read from Gwanpua et al. (Figure 2) at the assay days, in µL/L. Panel (b) shows the V2 error (prediction minus observation) in nmol/kg/s; the horizontal line marks zero. An open ring marks a day when the Ridge correction could act (inside the training feature support). Days 2 to 4 lie outside that support, so V2 equals V1 there; these points account for about 75% of V2's absolute error in this barrel.
"""


def main():
    rows = read_rows()
    PS.save(grid_figure(rows, "predictions"), HERE / "figure_1.png")
    PS.save(grid_figure(rows, "residuals"), HERE / "figure_2.png")
    PS.save(t03_figure(rows), HERE / "figure_3.png")
    (HERE / "captions.md").write_text(CAPTIONS, encoding="utf-8")
    print("figures written to", HERE)


if __name__ == "__main__":
    main()
