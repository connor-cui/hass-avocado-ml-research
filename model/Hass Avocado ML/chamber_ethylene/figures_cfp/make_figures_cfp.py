"""CFP-format (plain black) redraw of chamber_histories.png, made by ../build_chamber_inputs.py (plot_histories).
AI-written (Claude).

Redraws from saved tables only (no tracing, no hash checks, nothing outside this folder is written):
  figure_1.png/.pdf <- ../reconciled_points.csv (traced marker centres) and ../histories.csv (replay knots)
Not restyled: overlay_figure_*.png and source/*.png (digitisation overlays on paper scans).
  python make_figures_cfp.py -> figures_cfp/figure_1 (.png and .pdf) and figures_cfp/captions.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.dont_write_bytecode = True        # add-only: no __pycache__ written next to plot_style.py
OUT = Path(__file__).resolve().parent
HERE = OUT.parent
sys.path.insert(0, str(HERE.parents[1]))   # model/ (plot_style)
import plot_style as PS  # noqa: E402

# Same panel layout and series as build_chamber_inputs.CONDITIONS: (panel, storage temp, inlet, original colour).
CONDITIONS = {
    "cal20_air": ("cal20", 20, "<0.05", "black"), "cal20_1": ("cal20", 20, "1", "blue"),
    "cal20_10": ("cal20", 20, "10", "red"),
    "cal10_air": ("cal10", 10, "<0.05", "black"), "cal10_1": ("cal10", 10, "1", "blue"),
    "cal10_10": ("cal10", 10, "10", "red"),
    "cal05_air": ("cal05", 5, "<0.05", "black"), "cal05_1": ("cal05", 5, "1", "blue"),
    "cal05_10": ("cal05", 5, "10", "red"),
    "val20": ("val", 20, "0.06", "red"), "val10": ("val", 10, "0.06", "blue"), "val05": ("val", 5, "0.06", "black"),
}
# The original told series apart by colour (black / blue / red); here by marker shape and fill.
MARK = {"black": dict(marker="o", mfc=PS.BLACK), "blue": dict(marker="s", mfc=PS.WHITE),
        "red": dict(marker="^", mfc=PS.BLACK)}
PANELS = (("cal20", "(a)"), ("cal10", "(b)"), ("cal05", "(c)"), ("val", "(d)"))
LEGEND_LOC = {"cal20": dict(loc="upper right", bbox_to_anchor=(1.0, 1.03), ncol=2, columnspacing=1.0),
              "cal10": dict(loc="upper right", bbox_to_anchor=(1.0, 1.03), ncol=2, columnspacing=1.0),
              "cal05": dict(loc="center left", bbox_to_anchor=(0.20, 0.30)),
              "val": dict(loc="upper right")}
YTOP = {"cal20": 68, "cal10": 24}   # headroom so the legend sits above the data


def main():
    points = pd.read_csv(HERE / "reconciled_points.csv")
    knots = pd.read_csv(HERE / "histories.csv")
    PS.apply()
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.6))
    for (panel, tag), ax in zip(PANELS, axes.flat):
        handles = []
        for key, (layout, temp, inlet, shade) in CONDITIONS.items():
            if layout != panel:
                continue
            label = f"{temp} °C" if panel == "val" else f"Inlet {inlet} µL/L"
            measured = points[(points.condition == key) & points.outlet_uL_L.notna()]
            history = knots[knots.condition == key]
            if history.empty:
                # partial series with no replay history (5 °C air barrel): crosses only
                ax.plot(measured.day, measured.outlet_uL_L, "x", ms=5.5, mew=1.1, color=PS.BLACK, ls="none", zorder=3)
                handles.append(Line2D([], [], marker="x", ms=5.5, mew=1.1, color=PS.BLACK, ls="none",
                                      label=label + " (partial)"))
                continue
            m = MARK[shade]
            ax.plot(measured.day, measured.outlet_uL_L, ls="none", ms=5, mec=PS.BLACK, mew=0.9, zorder=3, **m)
            scenario = (history.variant != "measured_trace").any()
            ls = "--" if scenario else "-"
            variants = list(dict.fromkeys(history.variant))
            base = history[history.variant == variants[0]].reset_index(drop=True)
            ax.plot(base.day, base.outlet_uL_L, ls=ls, color=PS.BLACK, lw=1.1 if scenario else 1.3, zorder=2)
            for variant in variants[1:]:
                # the second bound coincides with the first except next to the ambiguous knot: draw only the
                # segments that differ, so the two dashed lines do not overprint out of phase
                s = history[history.variant == variant].reset_index(drop=True)
                diff = (s.outlet_uL_L - base.outlet_uL_L).abs() > 1e-9
                for i in range(len(s) - 1):
                    if diff[i] or diff[i + 1]:
                        ax.plot(s.day[i:i + 2], s.outlet_uL_L[i:i + 2], ls=ls, color=PS.BLACK, lw=1.1, zorder=2)
            handles.append(Line2D([], [], ls=ls, color=PS.BLACK, lw=1.2, ms=5, mec=PS.BLACK, mew=0.9,
                                  label=label, **m))
        ax.set_xlabel("Storage day")
        ax.set_ylabel("Measured outlet (µL/L)")
        ax.set_ylim(0, YTOP.get(panel))
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, steps=[1, 2, 5, 10]))
        ax.text(-0.13, 1.06, tag, transform=ax.transAxes, ha="left", va="bottom", fontsize=11)
        ax.legend(handles=handles, fontsize=9, **LEGEND_LOC[panel])
    fig.subplots_adjust(hspace=0.42, wspace=0.26)
    PS.save(fig, OUT / "figure_1.png")

    (OUT / "captions.md").write_text("""# Figure captions (CFP-paper format)

Redrawn from saved tables by `make_figures_cfp.py` (original: `../chamber_histories.png`). The overlay figures
(`overlay_figure_2.png`, `overlay_figure_8a.png`) and `source/*.png` are digitisation checks on paper scans and are
not restyled.

**Figure 1.** Measured Outlet Ethylene of the Hass Avocado Storage Barrels, Traced From Gwanpua, Qian and East (2018).

*Note.* Panels (a) to (c) are the calibration barrels of Figure 2 in the paper at 20, 10 and 5 °C, with inlet ethylene
below 0.05 µL/L (filled circles), 1 µL/L (open squares) and 10 µL/L (filled triangles). Panel (d) is the validation
experiment of Figure 8A (inlet 0.06 µL/L) at 20 °C (filled triangles), 10 °C (open squares) and 5 °C (filled
circles). Markers are the means of two independent graph reads of each plotted marker (`reconciled_points.csv`).
Lines are the replay histories (`histories.csv`), joined linearly between plotted days. Solid lines join paired reads;
dashed lines are scenarios with stated bounds: where the day-0 outlet overlaps other marks it is run at both bounds
(0 and 0.8 µL/L in the calibration panels, 0 and 1.5 µL/L in panel (d)), and in panel (c) the 10 µL/L barrel is run at
both day-19 bounds (3.8 and 7.8 µL/L), because two triangles share that plotted day. The two scenario lines coincide
everywhere else. Crosses in panel (c) are partial circles of the <0.05 µL/L barrel, which has no replay history. These
are graph reads, not laboratory outlet logs; their bounds are reading bounds, not confidence intervals.
""", encoding="utf-8")
    print("written:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
