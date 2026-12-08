"""Plain-black CFP-format redraws of the five Phase 3 figures in ../figures/final/ (AI-written (Claude)).

Redraws, with the same quantities, data and comparisons as ../src/make_figures.py (run "final"):
  figure_1_replay_curves.png        <- replay_curves.png
  figure_2_model_comparison.png     <- model_comparison.png
  figure_3_temperature_transfer.png <- temperature_transfer.png
  figure_4_early_initialization.png <- early_initialization.png
  figure_5_augmentation_control.png <- augmentation_control.png
plus a PDF of each and captions.md.

Reads only the saved result tables ../results/final/predictions.csv, macro.csv and per_barrel.csv.
It loads no models, fits nothing, writes no result file and touches nothing outside this folder
(the original script's postfit_diagnostics.csv step is deliberately not repeated). Only styling
changes: plot_style.py (model/plot_style.py) supplies the shared black, Arial, no-title format.
  python make_figures_cfp.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results" / "final"
sys.path.insert(0, str(ROOT.parents[1]))          # .../model, where plot_style.py lives
import plot_style as PS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

UNIT = "Equal-barrel MAE (nmol/kg/s)"
NAMES = {"M0": "Published mechanism", "M1": "Capacity refit", "M2": "Guarded capacity", "M3": "Bounded residual"}
# Bars: M0 solid black; other mechanism variants hatched; the three Ridge models (N*) share one open style,
# as they shared one colour in the original.
BAR = {"M0": (PS.BLACK, None), "M1": (PS.WHITE, "////"), "M2": (PS.WHITE, "xxxx"), "M3": (PS.WHITE, "...."),
       "N0": (PS.WHITE, None), "N1": (PS.WHITE, None), "N2": (PS.WHITE, None)}
# Lines: line style plus marker shape / fill.
LINE = {"M0": dict(ls="--", marker="o", mfc=PS.BLACK),
        "M1": dict(ls="-", marker="o", mfc=PS.WHITE),
        "M2": dict(ls=":", marker="^", mfc=PS.BLACK),
        "M3": dict(ls="-.", marker="s", mfc=PS.WHITE)}


def read(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def macro_value(macro, scope, task, model, method):
    return float(next(r for r in macro if (r["scope"], r["task"], r["model"], r["synthetic_method"]) ==
                      (scope, task, model, method))["macro_mae"])


def panel_label(ax, text, y=1.04):
    ax.text(0.0, y, text, transform=ax.transAxes, ha="left", va="bottom", fontsize=11)


def bars(ax, x, values, model, width):
    face, hatch = BAR[model]
    ax.bar(x, values, width=width, color=face, edgecolor=PS.BLACK, hatch=hatch, lw=0.9)


def fig_replay(rows):
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 5.6))
    pick = lambda model, barrel: sorted(  # noqa: E731
        [r for r in rows if (r["scope"], r["task"], r["model"], r["synthetic_method"], r["barrel"]) ==
         ("barrel_holdout", "replay", model, "Real only", barrel)], key=lambda r: float(r["day"]))
    for ax, barrel, letter in zip(axes.flat, ("T02", "T03", "T05", "T06", "T08"), "abcde"):
        measured = pick("M0", barrel)
        days = [float(r["day"]) for r in measured]
        for model, kw in (("M0", dict(ls="--", lw=1.3)), ("M1", dict(ls="-", lw=1.3)),
                          ("M2", dict(ls=":", lw=1.6, marker="^", ms=5, mfc=PS.WHITE, mec=PS.BLACK))):
            curve = pick(model, barrel)
            assert [float(r["day"]) for r in curve] == days
            ax.plot(days, [float(r["prediction"]) for r in curve], color=PS.BLACK, label=NAMES[model], **kw)
        ax.plot(days, [float(r["observed"]) for r in measured], "o", color=PS.BLACK, ms=5.5, ls="none",
                label="Measured means", zorder=5)
        temp = float(measured[0]["temperature_C"])
        panel_label(ax, f"({letter}) Barrel {barrel}, {temp:g} °C")
        ax.set_ylim(0, None)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_xlabel("Storage day")
        ax.set_ylabel("Efflux (nmol/kg/s)")
    last = axes.flat[-1]
    last.axis("off")
    h, lab = axes.flat[0].get_legend_handles_labels()
    order = [3, 0, 1, 2]
    last.legend([h[i] for i in order], [lab[i] for i in order], loc="center")
    fig.tight_layout(h_pad=2.2, w_pad=1.6)
    return fig


def fig_model_comparison(macro):
    labels = ("M0", "M1", "M2", "M3", "N0", "N1", "N2")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), sharey=True)
    top = 0
    for ax, task, letter in zip(axes, ("protocol", "replay"), "ab"):
        values = [macro_value(macro, "barrel_holdout", task, m, "Real only") for m in labels]
        top = max(top, max(values))
        for i, (m, v) in enumerate(zip(labels, values)):
            bars(ax, i, v, m, 0.66)
            ax.text(i, v + .005, f"{v:.3f}", ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels)
        ax.tick_params(axis="x", length=0)
        ax.set_xlabel("Frozen model")
        panel_label(ax, f"({letter}) {task.capitalize()} task")
    axes[0].set_ylabel(UNIT)
    axes[0].set_ylim(0, top * 1.14)
    axes[1].tick_params(axis="y", labelleft=True)
    fig.tight_layout(w_pad=2.0)
    return fig


def fig_temperature(per_barrel):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), sharey=True)
    temps = (5., 10., 20.)
    for ax, task, letter in zip(axes, ("protocol", "replay"), "ab"):
        for model in ("M0", "M1", "M2", "M3"):
            values = []
            for t in temps:
                group = [float(r["mae"]) for r in per_barrel if (r["scope"], r["task"], r["model"], r["synthetic_method"]) ==
                         ("temperature_holdout", task, model, "Real only") and float(r["temperature_C"]) == t]
                values.append(float(np.mean(group)))
            st = LINE[model]
            ax.plot(temps, values, color=PS.BLACK, ls=st["ls"], marker=st["marker"], mfc=st["mfc"], mec=PS.BLACK,
                    ms=6, lw=1.3, label=NAMES[model])
        ax.set_xticks(temps)
        ax.set_xlabel("Held-out temperature (°C)")
        panel_label(ax, f"({letter}) {task.capitalize()} task")
    axes[0].set_ylabel(UNIT)
    axes[0].set_ylim(0, None)
    axes[1].tick_params(axis="y", labelleft=True)
    axes[0].legend(loc="upper left", handlelength=3.0)
    fig.tight_layout(w_pad=2.0)
    return fig


def fig_early(macro):
    compared = ("M0", "M1", "M2", "M3", "N0", "N2")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6))
    for ax, window, count, groups, letter in zip(axes, (2, 4), (10, 21), (2, 5), "ab"):
        top = 0
        for task, face, offset, label in ((f"protocol_after_{window}d", PS.WHITE, -.19, "Protocol on matched later rows"),
                                          (f"initialized_{window}d", PS.BLACK, .19, "Allowed early scale update")):
            values = [macro_value(macro, "barrel_holdout", task, m, "Real only") for m in compared]
            top = max(top, max(values))
            ax.bar(np.arange(len(compared)) + offset, values, width=.38, color=face, edgecolor=PS.BLACK, lw=0.9,
                   label=label)
        ax.set_xticks(range(len(compared)))
        ax.set_xticklabels(compared)
        ax.tick_params(axis="x", length=0)
        ax.set_xlabel("Model")
        ax.set_ylabel(UNIT)
        ax.set_ylim(0, top * (1.32 if letter == "a" else 1.15))
        panel_label(ax, f"({letter}) First {window} days: {count} later means, {groups} barrels")
    axes[0].legend(loc="upper left", ncol=2, fontsize=9, handlelength=1.6, columnspacing=1.0)
    fig.tight_layout(w_pad=2.0)
    return fig


def fig_augmentation(macro):
    cases = [(task, m) for task in ("protocol", "replay") for m in ("N0", "N2", "M3")]
    fig, ax = PS.figure(width=7.5, height=3.6)
    for method, face, offset, label in (("Repeat x8", PS.WHITE, -.19, "Unchanged copies"),
                                        ("Gaussian 5% x8", PS.BLACK, .19, "Gaussian copies")):
        changes = [macro_value(macro, "barrel_holdout", t, m, method) - macro_value(macro, "barrel_holdout", t, m, "Real only")
                   for t, m in cases]
        ax.bar(np.arange(len(cases)) + offset, changes, width=.38, color=face, edgecolor=PS.BLACK, lw=0.9, label=label)
    ax.axhline(0, color=PS.BLACK, lw=0.8)
    ax.set_xticks(range(len(cases)))
    ax.set_xticklabels([f"{t.capitalize()}\n{m}" for t, m in cases])
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("MAE change from real-only\ntraining (nmol/kg/s)")
    ax.ticklabel_format(axis="y", style="plain", useOffset=False)
    ax.legend(loc="lower left")
    return fig


CAPTIONS = """# Figure captions (CFP-paper format)

Plain-black redraws of the five figures in `../figures/final/` (see `../figures/final/CAPTIONS.md`), drawn from the
saved tables in `../results/final/` by `make_figures_cfp.py`. Only the styling differs from the originals.

**Figure 1.** Predicted and Measured Ethylene Efflux in Held-Out Barrels Under Full Measured-Input Replay.

*Note.* Filled circles are the original measured means. The dashed line is the published mechanism (M0), the solid line the capacity refit (M1) and the dotted line with open triangles the guarded capacity correction (M2). Each barrel was excluded when fitting its correction. Lines join predictions at the original assay days and do not show a continuously observed curve; the dotted M2 line often lies exactly over the dashed M0 line because the guard chose the unchanged mechanism. Each panel has its own vertical scale. Storage day counts from barrel assignment. Error bars are not shown because numerical standard errors were unavailable. All five barrels come from one harvest.

**Figure 2.** Equal-Barrel Mean Absolute Error of Seven Frozen Models on the Same Thirty Real Observations.

*Note.* Each bar averages absolute prediction error equally across the five held-out barrels (T02, T03, T05, T06, T08; one harvest); lower is better. Panel (a) uses protocol inputs only; panel (b) permits measured-gas replay. M0 is the published mechanism, M1 refits its production capacity, M2 shrinks that capacity toward M0 with an unchanged fallback, and M3 adds a residual bounded to ±25% of M0. N0 is absolute Ridge prediction, N1 adds global training-only scaling, and N2 separates shape from predicted amplitude (open bars). The bars are point summaries, not confidence intervals from independent harvests, and a lower average alone does not establish reliable transfer (see Figure 3).

**Figure 3.** Error When an Entire Storage Temperature Is Absent From Correction Fitting.

*Note.* At each temperature, every barrel at that temperature was withheld while the correction was fitted; the vertical axis is the mean barrel absolute error (lower is better). Panel (a) is the protocol task and panel (b) the replay task. Connected points are three separate stress tests, not a smooth error-versus-temperature relationship. One barrel contributes at 5 °C and two at 10 and 20 °C. The separate support policy, which returns M0 outside the correction's training-temperature interval, is not plotted. All barrels belong to the same harvest.

**Figure 4.** Effect of an Allowed Early Scale Update on Later Prediction Error.

*Note.* Open bars are protocol-only predictions on the eligible later observations; filled bars update the same model's scale using only the allowed early measurements and then predict those exact later rows. Panel (a) allows the first two days (ten later means from the two warm barrels); panel (b) allows four days (twenty-one later means from all five barrels). Compare bars within a panel only: the two panels have different populations and vertical scales. The update is one scale pulled toward no change and bounded between 0.5 and 2; it does not estimate several internal biological states.

**Figure 5.** Change in Held-Barrel Error From Training-Only Synthetic Copies, Relative to Real-Only Training.

*Note.* Below zero is an improvement. Open bars are eight unchanged (weighted) copies per parent; they have zero height and coincide with the zero line because controlled replication produces the same predictions. Filled bars use eight Gaussian copies per parent with an assumed 5% noise fraction. Original test observations never change and synthetic descendants never enter evaluation. The changes are tiny compared with the errors in Figure 2, and copies do not add independent barrels, temperatures or harvests.
"""


def main():
    PS.apply()
    rows, macro, per_barrel = read("predictions.csv"), read("macro.csv"), read("per_barrel.csv")
    PS.save(fig_replay(rows), HERE / "figure_1_replay_curves.png")
    PS.apply()
    PS.save(fig_model_comparison(macro), HERE / "figure_2_model_comparison.png")
    PS.save(fig_temperature(per_barrel), HERE / "figure_3_temperature_transfer.png")
    PS.save(fig_early(macro), HERE / "figure_4_early_initialization.png")
    PS.save(fig_augmentation(macro), HERE / "figure_5_augmentation_control.png")
    (HERE / "captions.md").write_text(CAPTIONS, encoding="utf-8")
    print("figures written to", HERE)


if __name__ == "__main__":
    main()
