"""Figures for the blind holdout and hardest-baseline results, in the plain-black CFP format (../plot_style.py).
Reads only committed results (frozen grids, extracted.json, results/*.json); computes nothing new. AI-written (Claude).
  python make_figures.py -> figures/figure_1.png/.pdf, figure_2, figure_3 and figures/captions.md
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plot_style as PS  # noqa: E402
import hardest_baseline as H  # noqa: E402
import score_holdout_v2 as S  # noqa: E402

OUT = HERE / "figures"
KEY = "firmness_below_15N_day"


def ratio_panel(ds, temps_curve, title_note, ylim=(0.38, 8.5)):
    ext = json.loads((HERE / "extracted.json").read_text(encoding="utf-8"))[ds]
    g = S.load_grid(ds)
    Tref = float(ext["reference_T_C"])
    fit_t3 = json.loads((HERE / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["fitted_Ea_J_mol"]["FIT-T3"]
    fig, ax = PS.figure()
    # model: central line and 90% interval (dashed bounds)
    cen, lo, hi = [], [], []
    for T in temps_curve:
        c, (a, b) = S.predict(g, T, Tref, KEY)
        cen.append(c)
        lo.append(a)
        hi.append(b)
    ax.plot(temps_curve, cen, "-", color=PS.BLACK, lw=1.6, label="Frozen mechanism factor")
    ax.plot(temps_curve, lo, "--", color=PS.BLACK, lw=0.8, label="90% interval of the factor")
    ax.plot(temps_curve, hi, "--", color=PS.BLACK, lw=0.8)
    ax.plot(temps_curve, [H.ratio(fit_t3, T, Tref) for T in temps_curve], ":", color=PS.BLACK, lw=1.4,
            label="Arrhenius rule fitted on training fruit")
    ax.axhline(1.0, color=PS.BLACK, lw=0.8, ls=(0, (6, 2, 1, 2)), label="Temperature-blind forecast")
    # observations: filled = scored, open = declared high-temperature region; triangles = did not ripen (plotted at top)
    d_ref = S.obs_days(ext["days_to_ripe"][f"{Tref:g}"], "mean")
    for k, e in ext["days_to_ripe"].items():
        T = float(k)
        d = S.obs_days(e, "mean")
        if T == Tref:
            ax.plot([T], [1.0], marker="s", ms=7, mfc=PS.WHITE, mec=PS.BLACK, ls="none")
            continue
        if d is None:
            continue
        r = d / d_ref
        hi_T = T >= 30 if ds == "D1" else T >= 30
        ax.plot([T], [r], marker="o", ms=6.5, mfc=(PS.WHITE if hi_T else PS.BLACK), mec=PS.BLACK, ls="none")
    ax.plot([], [], marker="o", ms=6.5, mfc=PS.BLACK, mec=PS.BLACK, ls="none", label="Observed (scored)")
    ax.plot([], [], marker="o", ms=6.5, mfc=PS.WHITE, mec=PS.BLACK, ls="none", label="Observed (declared high-temperature region)")
    ax.plot([], [], marker="s", ms=7, mfc=PS.WHITE, mec=PS.BLACK, ls="none", label=f"Reference ({Tref:g} °C)")
    ax.set_yscale("log")
    ax.set_xlabel("Storage temperature (°C)")
    ax.set_ylabel(f"Days to ripe, relative to {Tref:g} °C (log scale)")
    ax.set_yticks([t for t in (0.5, 0.75, 1, 1.5, 2, 3, 5, 10) if t <= ylim[1]])
    ax.get_yaxis().set_major_formatter(__import__("matplotlib").ticker.FormatStrFormatter("%g"))
    ax.minorticks_off()
    ax.set_ylim(*ylim)
    ax.legend(loc="upper right", ncol=2, fontsize=8.5, columnspacing=1.2, handlelength=2.2)
    return fig, ax


def error_bars():
    hb = json.loads((HERE / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))
    ph = json.loads((HERE / "results" / "posthoc_baseline_checks.json").read_text(encoding="utf-8"))
    e = hb["comparisons"]["D1_primary|mean"]["errors"]
    key_scored = [k for k in ph if k.startswith("reference_scored")][0]
    rows = [("Mechanism\nfactor\n(frozen)", e["FACTOR"]["mean_err"], None),
            ("Arrhenius,\nfitted on\ntraining fruit", e["FIT-T3"]["mean_err"], "////"),
            ("Best single-Ea\nrule (fitted on\ntest data)", ph[key_scored]["primary_12_15_18_24"]["ORACLE (in-sample)"]["mean"], "xxxx"),
            ("Q10 = 2\nrule", e["Q10=2"]["mean_err"], "...."),
            ("Temperature-\nblind\nforecast", e["BLIND"]["mean_err"], "\\\\\\\\")]
    fig, ax = PS.figure(width=7.5, height=3.6)
    x = np.arange(len(rows))
    for i, (lab, v, hatch) in enumerate(rows):
        ax.bar(i, v, width=0.62, color=(PS.BLACK if hatch is None else PS.WHITE), edgecolor=PS.BLACK, hatch=hatch, lw=0.9)
        ax.text(i, v + 0.008, f"{v:.3f}", ha="center", va="bottom", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([r[0] for r in rows])
    ax.set_ylabel("Mean absolute log error")
    ax.set_ylim(0, max(r[1] for r in rows) * 1.18)
    ax.tick_params(axis="x", length=0)
    return fig


def main():
    OUT.mkdir(exist_ok=True)
    fig, _ = ratio_panel("D1", list(np.arange(6.0, 39.01, 0.5)), "", ylim=(0.38, 22))
    PS.save(fig, OUT / "figure_1.png")
    fig, _ = ratio_panel("D2", [15.0, 20.0, 25.0, 30.0], "", ylim=(0.38, 6))
    PS.save(fig, OUT / "figure_2.png")
    PS.save(error_bars(), OUT / "figure_3.png")
    (OUT / "captions.md").write_text("""# Figure captions (CFP-paper format)

**Figure 1.** Days to Ripen Relative to 21 °C: Frozen Mechanism Factor Versus Observations, Erickson and Yamashita (1964).

*Note.* Filled circles are scored temperatures and open circles are the declared high-temperature region (30 °C and above); 6, 36 and 39 °C did not ripen and are not shown. The square marks the 21 °C reference. The solid line is the frozen prediction from the Gwanpua, Qian and East (2018) mechanism, with dashed lines for its 90% interval. The dotted line is an Arrhenius rule fitted on the project's training harvest (Xavier et al., 2024), and the dash-dot line is a temperature-blind forecast. Values are the mean of two independent digitisations. Predictions were frozen before the data were opened.

**Figure 2.** Days to Ripen Relative to 20 °C After 10 Days at 6 °C: Frozen Mechanism Factor Versus Observations, Hopkirk et al. (1994).

*Note.* Same symbols as Figure 1. The open circle at 30 °C marks fruit that did not ripen normally. Observations are transcribed from the 1991 experiment (Table 2).

**Figure 3.** Mean Absolute Log Error of Ripening-Time Forecasts at 12, 15, 18 and 24 °C (Erickson and Yamashita, 1964).

*Note.* Lower is better. Errors are |ln(observed ratio) − ln(predicted ratio)|, averaged over the four primary temperatures. The best single-Ea rule is fitted on the test data itself, so it is an upper limit for any one-parameter Arrhenius rule. Comparisons other than the temperature-blind forecast are post hoc. The factor's edge is fragile: it disappears if the 21 °C reference ripened on day 9 instead of about day 10.
""", encoding="utf-8")
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
