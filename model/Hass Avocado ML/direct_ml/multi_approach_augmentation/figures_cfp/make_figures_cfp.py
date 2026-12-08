"""Redraw this experiment's current figures in the plain-black CFP-paper format (../../../../plot_style.py).

AI-written (Claude). Reads SAVED results only; fits nothing, re-runs no analysis and writes only into figures_cfp/.
Same quantities, data and comparisons as the original plots; only the styling changes.

  Figure 1  approach_comparison   <- results/verified_final/macro.csv                (orig. src/diagnostics.py figures)
  Figure 2  heldout_protocol      <- results/verified_final/predictions.csv          (orig. src/diagnostics.py figures)
  Figure 3  heldout_replay        <- results/verified_final/predictions.csv          (orig. src/diagnostics.py figures)
  Figure 4  amplitude_recovery    <- results/verified_final/diagnostics.csv          (orig. src/diagnostics.py figures)
  Figure 5  controlled_refinements<- results/{time,amplitude,loss}_refinement/macro.csv (orig. src/research/plot_refinements.py)
  Figure 6  capacity_holdouts     <- results/capacity_verified/predictions.csv       (orig. src/research/plot_refinements.py)
  Figure 7  capacity_tradeoffs    <- results/capacity_verified/per_barrel.csv,
                                     results/final_diagnostics/capacity_temperature_scores.csv (orig. plot_refinements.py)
  Figure 8  seed_sensitivity      <- results/stability/scores.csv                    (orig. src/diagnostics.py stability_figure)
  Figure 9  condition_holdouts    <- results/eaks_separate/predictions.csv           (orig. src/diagnostics.py eaks_figure)

The superseded figures/verified/ set is not redrawn (figures/verified_final/ is the version restyled here).
Run:  .venv_dl/Scripts/python.exe "model/Hass Avocado ML/direct_ml/multi_approach_augmentation/figures_cfp/make_figures_cfp.py"
"""
from __future__ import annotations

import csv
import sys
from collections import OrderedDict
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
EXP = OUT.parent                                  # multi_approach_augmentation/
RES = EXP / "results"
sys.path.insert(0, str(EXP.parents[2]))           # .../model/ (holds plot_style.py)
import plot_style as PS  # noqa: E402

PS.apply()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

BARRELS = ("T02", "T03", "T05", "T06", "T08")
POLICIES = ("Inner selected A real", "Inner selected A augmented", "Inner selected B real", "Inner selected B augmented")
LETTERS = "abcdefghij"
UNIT = "nmol/kg/s"

# Black-only series styles: (line style, marker, filled?)
POLICY_STYLE = {
    "Inner selected A real": dict(ls="-", marker="s", mfc=PS.BLACK, ms=3.6),
    "Inner selected A augmented": dict(ls="-", marker="s", mfc=PS.WHITE, ms=6.2),
    "Inner selected B real": dict(ls=":", marker="^", mfc=PS.BLACK, ms=3.8),
    "Inner selected B augmented": dict(ls=":", marker="^", mfc=PS.WHITE, ms=6.6),
}
# Open (augmented) markers are larger and drawn first, so a filled (real-only) marker stays visible inside
# an open one where the two predictions coincide.
DRAW_ORDER = ("Inner selected A augmented", "Inner selected A real", "Inner selected B augmented", "Inner selected B real")
# Bar fills: (face colour, hatch)
POLICY_BAR = {
    "Inner selected A real": (PS.BLACK, None),
    "Inner selected A augmented": (PS.WHITE, "////"),
    "Inner selected B real": (PS.WHITE, "xxxx"),
    "Inner selected B augmented": (PS.WHITE, "...."),
}


def read(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def panel_label(ax, letter, text=""):
    ax.text(0.0, 1.03, f"({letter})" + (f" {text}" if text else ""), transform=ax.transAxes,
            ha="left", va="bottom", fontsize=10)


def line(ax, x, y, ls="-", marker=None, mfc=PS.BLACK, label=None, lw=1.1, ms=4.5, zorder=3):
    ax.plot(x, y, ls=ls, marker=marker, mfc=mfc, mec=PS.BLACK, color=PS.BLACK, lw=lw, ms=ms,
            label=label, zorder=zorder)


def observed(ax, x, y, label="Observed", ms=6):
    ax.plot(x, y, ls="none", marker="o", ms=ms, mfc=PS.BLACK, mec=PS.BLACK, label=label, zorder=6)


def grid_5(height=6.4):
    """Five panels in a 3 x 2 grid; the sixth slot holds the legend."""
    fig, axes = plt.subplots(3, 2, figsize=(7.5, height), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.06, w_pad=0.06, hspace=0.06, wspace=0.04)
    return fig, axes


def legend_slot(fig, axes, handles_from, **kw):
    slot = axes.flat[-1]
    slot.axis("off")
    h, l = handles_from.get_legend_handles_labels()
    slot.legend(h, l, loc="center", frameon=False, fontsize=9, **kw)


# ---------------------------------------------------------------- Figures 2, 3: held-out curves (verified_final)
def heldout(task, rows_all):
    rows = [r for r in rows_all if r["role"] == "test"]
    fig, axes = grid_5()
    for i, (ax, barrel) in enumerate(zip(axes.flat, BARRELS)):
        v0 = sorted((r for r in rows if r["model"] == "V0" and r["barrel"] == barrel), key=lambda r: float(r["day"]))
        ids = [r["observation_id"] for r in v0]
        days = [float(r["day"]) for r in v0]
        line(ax, days, [float(r["predicted"]) for r in v0], ls="--", marker=None, label="V0 replay", lw=1.2)
        for name in DRAW_ORDER:
            by_id = {r["observation_id"]: r for r in rows if r["task"] == task and r["model"] == name and r["barrel"] == barrel}
            assert set(by_id) == set(ids), (task, name, barrel)
            line(ax, days, [float(by_id[k]["predicted"]) for k in ids], label=name.removeprefix("Inner selected "),
                 **POLICY_STYLE[name])
        observed(ax, days, [float(r["observed"]) for r in v0])
        t = float(v0[0]["temperature_C"])
        panel_label(ax, LETTERS[i], f"{barrel}, {t:g} °C, inlet {v0[0]['inlet_label']} µL/L")
        ax.set_ylim(0, None)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    fig.supxlabel("Storage day", fontsize=11)
    fig.supylabel(f"Ethylene ({UNIT})", fontsize=11)
    # legend order: observed first
    h, l = axes.flat[0].get_legend_handles_labels()
    order = [l.index("Observed"), l.index("V0 replay")] + [l.index(p.removeprefix("Inner selected ")) for p in POLICIES]
    slot = axes.flat[-1]
    slot.axis("off")
    slot.legend([h[k] for k in order], [l[k] for k in order], loc="center", frameon=False, fontsize=9.5)
    return fig


# ---------------------------------------------------------------- Figure 1: approach comparison
def approach_comparison():
    macro = [r for r in read(RES / "verified_final" / "macro.csv") if r["role"] == "test"]
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.3), sharey=True, layout="constrained")
    labels = ("A\nreal", "A\naugmented", "B\nreal", "B\naugmented")
    for i, (ax, task) in enumerate(zip(axes, ("protocol", "replay"))):
        vals = [float(next(r for r in macro if r["task"] == task and r["model"] == p)["macro_mae"]) for p in POLICIES]
        for j, (p, v) in enumerate(zip(POLICIES, vals)):
            fc, hatch = POLICY_BAR[p]
            ax.bar(j, v, width=0.62, color=fc, edgecolor=PS.BLACK, hatch=hatch, lw=0.9)
            ax.text(j, v + 0.006, f"{v:.3f}", ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(4))
        ax.set_xticklabels(labels)
        ax.tick_params(axis="x", length=0)
        panel_label(ax, LETTERS[i], task.capitalize())
        if task == "replay":
            v0 = float(next(r for r in macro if r["model"] == "V0")["macro_mae"])
            ax.axhline(v0, color=PS.BLACK, ls="--", lw=1.1, label=f"V0 replay ({v0:.3f})")
            ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=9)
    axes[0].set_ylabel(f"Equal-barrel MAE ({UNIT})")
    axes[0].set_ylim(0, 0.36)
    return fig


# ---------------------------------------------------------------- Figure 4: amplitude recovery
def amplitude_recovery():
    diag = read(RES / "verified_final" / "diagnostics.csv")
    name = "B2 shape ridge / Ridge quadratic | Real only | share=0.5"
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.1), sharey=True, layout="constrained")
    for i, (ax, task) in enumerate(zip(axes, ("protocol", "replay"))):
        group = [r for r in diag if r["task"] == task and r["model"] == name]
        x = np.arange(len(group))
        ax.plot(x, [float(r["observed_window_scale"]) for r in group], ls="none", marker="o", ms=6.5,
                mfc=PS.BLACK, mec=PS.BLACK, label="Observed window maximum")
        ax.plot(x, [float(r["predicted_scale"]) for r in group], ls="none", marker="x", ms=7, mew=1.4,
                color=PS.BLACK, label="Predicted scale")
        ax.set_xticks(x)
        ax.set_xticklabels([r["barrel"] for r in group])
        ax.set_xlim(-0.5, len(group) - 0.5)
        ax.set_xlabel("Held-out barrel")
        panel_label(ax, LETTERS[i], task.capitalize())
        ax.legend(loc="upper right", fontsize=9)
    axes[0].set_ylabel(f"Ethylene scale ({UNIT})")
    axes[0].set_ylim(0, 2.0)
    return fig


# ---------------------------------------------------------------- Figure 5: controlled refinements
def controlled_refinements():
    scores = {run: read(RES / run / "macro.csv") for run in ("time_refinement", "amplitude_refinement", "loss_refinement")}
    alts = (
        ("Absolute: ordinary time", "time_refinement", "Absolute Ridge: ordinary quadratic | Real only", PS.BLACK, None),
        ("Absolute: thermal time", "time_refinement", "Absolute Ridge: thermal quadratic | Real only", PS.WHITE, "////"),
        ("Absolute: time interactions", "time_refinement", "Absolute Ridge: time interactions | Real only", PS.WHITE, "\\\\\\\\"),
        ("Shape: fixed amplitude rule", "amplitude_refinement",
         "B2 shape ridge / Ridge quadratic | Real only | fixed amplitude 10", PS.WHITE, "xxxx"),
        ("Shape: broader amplitude search", "amplitude_refinement",
         "B2 shape ridge / Ridge quadratic | Real only | nested amplitude grid", PS.WHITE, "...."),
        ("Shape: physical-error weights", "loss_refinement",
         "B2 shape ridge / Ridge quadratic | Real only | physical-error weights", PS.WHITE, None),
    )
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.4), sharey=True, layout="constrained")
    fig.get_layout_engine().set(wspace=0.08)
    for i, (ax, task) in enumerate(zip(axes, ("protocol", "replay"))):
        vals = [float(next(r for r in scores[run] if r["task"] == task and r["model"] == name)["macro_mae"])
                for _, run, name, _, _ in alts]
        for j, (v, a) in enumerate(zip(vals, alts)):
            ax.barh(j, v, height=0.62, color=a[3], edgecolor=PS.BLACK, hatch=a[4], lw=0.9)
            ax.text(v + 0.005, j, f"{v:.3f}", va="center", fontsize=9)
        ax.set_yticks(range(len(alts)))
        ax.set_yticklabels([a[0] for a in alts])
        ax.tick_params(axis="y", length=0)
        ax.set_xlim(0, 0.4)
        ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4])
        ax.set_xlabel(f"Equal-barrel MAE ({UNIT})")
        panel_label(ax, LETTERS[i], task.capitalize())
    axes[0].invert_yaxis()
    return fig


# ---------------------------------------------------------------- Figure 6: capacity holdouts
def capacity_holdouts():
    rows = read(RES / "capacity_verified" / "predictions.csv")
    models = (("Mechanism: published capacity", "Published mechanism, causal gas", dict(ls="--", marker=None)),
              ("Mechanism: training-only capacity", "Mechanism, fitted capacity", dict(ls="-", marker="s", mfc=PS.WHITE)),
              ("C Ridge: training-only capacity | Mechanistic", "ML, fitted capacity + simulations",
               dict(ls=":", marker="^", mfc=PS.BLACK)))
    fig, axes = grid_5()
    for i, (ax, barrel) in enumerate(zip(axes.flat, BARRELS)):
        ref = sorted((r for r in rows if r["model"] == models[0][0] and r["barrel"] == barrel), key=lambda r: float(r["day"]))
        days = [float(r["day"]) for r in ref]
        for name, label, st in models:
            sel = sorted((r for r in rows if r["model"] == name and r["barrel"] == barrel), key=lambda r: float(r["day"]))
            assert [float(r["day"]) for r in sel] == days
            line(ax, days, [float(r["predicted"]) for r in sel], label=label, **st)
        observed(ax, days, [float(r["observed"]) for r in ref])
        panel_label(ax, LETTERS[i], f"{barrel}, {float(ref[0]['temperature_C']):g} °C")
        ax.set_ylim(0, None)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    fig.supxlabel("Storage day", fontsize=11)
    fig.supylabel(f"Ethylene ({UNIT})", fontsize=11)
    h, l = axes.flat[0].get_legend_handles_labels()
    order = [l.index("Observed")] + [l.index(m[1]) for m in models]
    slot = axes.flat[-1]
    slot.axis("off")
    slot.legend([h[k] for k in order], [l[k] for k in order], loc="center", frameon=False, fontsize=9.5)
    return fig


# ---------------------------------------------------------------- Figure 7: capacity tradeoffs
def capacity_tradeoffs():
    by_barrel = read(RES / "capacity_verified" / "per_barrel.csv")
    temp = read(RES / "final_diagnostics" / "capacity_temperature_scores.csv")
    V0_STYLE = (PS.WHITE, "////")      # causal V0 / worse than V0
    CAP_STYLE = (PS.BLACK, None)       # training-only capacity / better than V0
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.4), layout="constrained")
    changes = []
    for b in BARRELS:
        vals = {r["model"]: float(r["mae"]) for r in by_barrel if r["barrel"] == b}
        changes.append(vals["Mechanism: training-only capacity"] - vals["Mechanism: published capacity"])
    for j, v in enumerate(changes):
        fc, hatch = CAP_STYLE if v < 0 else V0_STYLE
        axes[0].bar(j, v, width=0.62, color=fc, edgecolor=PS.BLACK, hatch=hatch, lw=0.9)
    axes[0].axhline(0, color=PS.BLACK, lw=0.8)
    axes[0].set_xticks(range(len(BARRELS)))
    axes[0].set_xticklabels(BARRELS)
    axes[0].tick_params(axis="x", length=0)
    axes[0].set_xlabel("Held-out barrel")
    axes[0].set_ylabel(f"MAE change from causal V0 ({UNIT})")
    axes[0].set_ylim(-0.05, 0.075)
    panel_label(axes[0], "a", "One barrel held out")
    for name, (fc, hatch), shift in (("Causal V0", V0_STYLE, -0.18), ("Train-only capacity", CAP_STYLE, 0.18)):
        vals = [float(next(r for r in temp if r["model"] == name and float(r["held_temperature_C"]) == t)["macro_mae"])
                for t in (5.0, 10.0, 20.0)]
        axes[1].bar(np.arange(3) + shift, vals, width=0.36, color=fc, edgecolor=PS.BLACK, hatch=hatch, lw=0.9, label=name)
    axes[1].set_xticks(range(3))
    axes[1].set_xticklabels(("5 °C", "10 °C", "20 °C"))
    axes[1].tick_params(axis="x", length=0)
    axes[1].set_xlabel("Held-out temperature")
    axes[1].set_ylabel(f"Equal-barrel MAE ({UNIT})")
    axes[1].set_ylim(0, 0.4)
    axes[1].legend(loc="upper left", fontsize=9)
    panel_label(axes[1], "b", "An entire temperature held out")
    return fig


# ---------------------------------------------------------------- Figure 8: seed sensitivity
def seed_sensitivity():
    rows = [r for r in read(RES / "stability" / "scores.csv") if r["kind"] == "noise_seed"]
    styles = OrderedDict((
        ("A absolute / Ridge quadratic", dict(ls="-", marker="o", mfc=PS.BLACK)),
        ("A absolute / Gaussian Process", dict(ls="--", marker="o", mfc=PS.WHITE)),
        ("B2 shape ridge / Ridge quadratic", dict(ls="-", marker="s", mfc=PS.WHITE)),
        ("B3 thermal shape / Ridge quadratic", dict(ls=":", marker="^", mfc=PS.BLACK)),
        ("C mechanistic feature / Ridge", dict(ls="-.", marker="D", mfc=PS.WHITE)),
    ))
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.6), layout="constrained")
    for i, (ax, task) in enumerate(zip(axes, ("protocol", "replay"))):
        for name in dict.fromkeys(r["model"] for r in rows if r["task"] == task):
            g = [r for r in rows if r["task"] == task and r["model"] == name]
            line(ax, range(1, len(g) + 1), [float(r["macro_mae"]) for r in g], label=name, ms=5, **styles[name])
        ax.set_xticks(range(1, 6))
        ax.set_xlim(0.7, 5.3)
        ax.set_xlabel("Prespecified noise seed")
        panel_label(ax, LETTERS[i], task.capitalize())
    axes[0].set_ylabel(f"Equal-barrel MAE ({UNIT})")
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=2, frameon=False, fontsize=9, columnspacing=2.0)
    return fig


# ---------------------------------------------------------------- Figure 9: Eaks condition holdouts
def condition_holdouts():
    rows = read(RES / "eaks_separate" / "predictions.csv")
    fig, axes = plt.subplots(4, 2, figsize=(7.5, 8.2), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.06, w_pad=0.06, hspace=0.06, wspace=0.04)
    for i, (ax, series) in enumerate(zip(axes.flat, sorted({r["source_series"] for r in rows}))):
        obs = [r for r in rows if r["source_series"] == series and r["model"] == POLICIES[0]]
        ids = [r["observation_id"] for r in obs]
        days = [float(r["warm_day"]) for r in obs]
        for name in DRAW_ORDER:
            by_id = {r["observation_id"]: r for r in rows if r["source_series"] == series and r["model"] == name}
            assert set(by_id) == set(ids)
            line(ax, days, [float(by_id[k]["predicted"]) for k in ids], label=name.removeprefix("Inner selected "),
                 **POLICY_STYLE[name])
        observed(ax, days, [float(r["observed"]) for r in obs], ms=5)
        cond = obs[0]["condition"].split("|")[-1].strip().replace("°C", " °C")
        cond = cond[0].upper() + cond[1:]
        panel_label(ax, LETTERS[i], cond)
        ax.set_ylim(0, None)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    fig.supxlabel("Day at 20 °C", fontsize=11)
    fig.supylabel("Ethylene (µL/kg/h)", fontsize=11)
    h, l = axes.flat[0].get_legend_handles_labels()
    order = [l.index("Observed")] + [l.index(p.removeprefix("Inner selected ")) for p in POLICIES]
    slot = axes.flat[-1]
    slot.axis("off")
    slot.legend([h[k] for k in order], [l[k] for k in order], loc="center", frameon=False, fontsize=9.5)
    return fig


CAPTIONS = """# Figure captions (CFP-paper format)

Redrawn in plain black from saved results by `make_figures_cfp.py` (AI-written, Claude). Each figure repeats the
quantities and comparisons of the original plot named in brackets; only the styling changed. The older
`figures/verified/` set is superseded by `figures/verified_final/` and is not redrawn.

**Figure 1.** Equal-Barrel Prediction Error of the Four Inner-Selected Approaches, Protocol and Replay Tasks [verified_final/approach_comparison].

*Note.* Bars are mean absolute errors (nmol/kg/s) with equal weight for the five real held-out barrels (T02, T03, T05, T06, T08); lower is better. A predicts the emission rate directly; B predicts a relative curve and its scale separately. "Real" uses only real training rows and "augmented" adds parent-linked synthetic copies. The model family and augmentation for each held-out barrel were chosen inside that fold's training barrels, so the bars assess a selection policy, not one model chosen after inspecting test errors. Panel (b) adds gas readings available by each assay; its dashed line is the published V0 replay reference. The two panels use different information and should be read as separate tasks. Data: `results/verified_final/macro.csv`.

**Figure 2.** Held-Out Barrel Predictions Versus Observations, Protocol Task [verified_final/heldout_protocol].

*Note.* Filled circles are the original measurements. Each line links predictions at those same measured days from a model that excluded that barrel; the dashed line is the V0 mechanistic replay. Squares mark approach A and triangles approach B; small filled markers are real-only training and larger open markers are augmented training. Several real-only and augmented lines overlap because their predictions barely differ; there the filled marker sits inside the open one. Each panel has its own vertical scale, so compare tick values before judging curve heights. The lines do not add interpolated validation targets. Data: `results/verified_final/predictions.csv`.

**Figure 3.** Held-Out Barrel Predictions Versus Observations, Measured-Input Replay Task [verified_final/heldout_replay].

*Note.* Same symbols as Figure 2. Replay adds the gas readings available by each assay; it is not prospective forecasting. Each panel has its own vertical scale. Data: `results/verified_final/predictions.csv`.

**Figure 4.** Observed Window Maximum and Predicted Scale for Each Held-Out Barrel, Real-Only Shape Ridge [verified_final/amplitude_recovery].

*Note.* Filled circles are the largest rate recorded in each barrel's observation window; crosses are the scale predicted for that barrel without using its hidden response curve (B2 shape ridge, quadratic Ridge, real only). The warm-barrel scales are underestimated and the T08 scale is much too high. The observed maxima are shown only after prediction for this comparison and were never used to normalize a held-out barrel. A maximum in a cool observation window does not establish the full biological peak. Data: `results/verified_final/diagnostics.csv`.

**Figure 5.** Controlled Real-Only Refinements of Absolute and Shape Models [refinements/controlled_refinements].

*Note.* Bars are equal-barrel mean absolute errors (nmol/kg/s) on the same 30 real observations in five held-out barrels; shorter is better. The three "Absolute" bars keep ethylene in its original units and change only how time enters Ridge regression. The three "Shape" bars separate shape from amplitude; the last changes the training weights so small curves no longer gain extra influence from division by small scales. All settings are chosen using inner training barrels; no bar uses a hidden test maximum. These are exploratory comparisons on the same previously examined harvest. Data: `results/time_refinement/`, `results/amplitude_refinement/` and `results/loss_refinement/` (`macro.csv`).

**Figure 6.** Capacity Refinement of the Mechanism on Each Held-Out Barrel [refinements/capacity_holdouts].

*Note.* Filled circles are the original measurements. The dashed line uses the published eight-state model with causal gas input. The solid line with open squares keeps those equations and changes only ethylene-production capacity, fitted using the other barrels. The dotted line with filled triangles adds Ridge learning and simulated training values around that training-fitted capacity. All three use only chamber gas readings available by each assay. Each panel has its own vertical scale; lines connect predictions at the original assay days. The capacity-only mechanism has the lowest overall absolute error, but T03 becomes worse. The published fixed terms come from the same study, so these curves do not show independent harvest validation. Data: `results/capacity_verified/predictions.csv`.

**Figure 7.** Where the Capacity Gain Holds and Fails: Single-Barrel and Whole-Temperature Holdouts [refinements/capacity_tradeoffs].

*Note.* Panel (a): change in mean absolute error (nmol/kg/s) from the causal V0 mechanism to the training-only capacity mechanism, one held-out barrel at a time; black bars (below zero) are improvements and the hatched bar (T03) is a worsening. Panel (b): equal-barrel mean absolute error when both barrels at one temperature are absent from fitting (one barrel at 5 °C); hatched bars are causal V0 and black bars are training-only capacity. Capacity fitting helps at 5 and 10 °C but worsens the 20 °C holdout (0.336989 to 0.355627). The overall one-barrel error falls from 0.169642 to 0.160794 nmol/kg/s, but root mean squared error rises from 0.209199 to 0.215233. Data: `results/capacity_verified/per_barrel.csv`, `results/final_diagnostics/capacity_temperature_scores.csv`.

**Figure 8.** Equal-Barrel Error Under Five Prespecified Gaussian Noise Seeds [stability/seed_sensitivity].

*Note.* Each line repeats one fixed modeling approach with five prespecified Gaussian draws, keeping the original real test observations unchanged. Near-horizontal lines show that the changes from another draw are small; the larger vertical gaps between approaches reflect their different physical errors. The C mechanistic-feature model is a replay model and appears only in panel (b). This is a sensitivity check on the generator's random seed, not a confidence interval or a measurement of biological variation. No seed was selected by its outer test score. Data: `results/stability/scores.csv`.

**Figure 9.** Separate Eaks (1983) Condition-Curve Holdouts in Native Units [eaks_separate/condition_holdouts].

*Note.* Each panel label gives the cold history before observation at 20 °C. Filled circles are pooled source means in µL/kg/h; model fitting excludes the entire displayed condition curve. Line and marker symbols are as in Figure 2. Panel scales differ, and some low-rate conditions represent chilling responses. These are seven condition curves from pooled seasonal means, not seven independent harvests, and they are not combined with the Gwanpua scores. Data: `results/eaks_separate/predictions.csv`.
"""


def main():
    pred = read(RES / "verified_final" / "predictions.csv")
    jobs = [
        ("figure_1_approach_comparison.png", approach_comparison),
        ("figure_2_heldout_protocol.png", lambda: heldout("protocol", pred)),
        ("figure_3_heldout_replay.png", lambda: heldout("replay", pred)),
        ("figure_4_amplitude_recovery.png", amplitude_recovery),
        ("figure_5_controlled_refinements.png", controlled_refinements),
        ("figure_6_capacity_holdouts.png", capacity_holdouts),
        ("figure_7_capacity_tradeoffs.png", capacity_tradeoffs),
        ("figure_8_seed_sensitivity.png", seed_sensitivity),
        ("figure_9_condition_holdouts.png", condition_holdouts),
    ]
    for fname, make in jobs:
        PS.save(make(), OUT / fname)
        print("wrote", OUT / fname)
    (OUT / "captions.md").write_text(CAPTIONS, encoding="utf-8")
    print("wrote", OUT / "captions.md")


if __name__ == "__main__":
    main()
