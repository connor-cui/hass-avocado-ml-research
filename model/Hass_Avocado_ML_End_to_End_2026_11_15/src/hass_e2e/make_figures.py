"""Research figures built only from this run's saved predictions, metrics and audits.

Colors follow the entity (fixed categorical order), never rank: M0 blue, M1 orange, M2 aqua,
M3 yellow, M4 magenta; measured observations are black. One y-axis per panel.
"""

from __future__ import annotations

from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from .common import read_json, read_rows  # noqa: E402

COLORS = {"M0": "#2a78d6", "M1": "#eb6834", "M2": "#1baf7a", "M3": "#eda100", "M4": "#e87ba4"}
NAMES = {"M0": "M0 published mechanism", "M1": "M1 capacity refit", "M2": "M2 absolute Ridge",
         "M3": "M3 global-scale Ridge", "M4": "M4 shape x amplitude"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
DEV = "DEVELOPMENT EVIDENCE (same harvest, grouped holdout) - not independent validation"


def _style():
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                         "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110,
                         "savefig.dpi": 200, "legend.frameon": False})


def _note(fig, text):
    import textwrap
    fig.text(0.01, -0.01, "\n".join(textwrap.wrap(text, 190)), fontsize=7, color=MUTED, ha="left", va="top")


def _save(fig, run_dir, name, outputs, caption):
    path = run_dir / "figures" / f"{name}.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    outputs.append(dict(figure=name, path=str(path), caption=caption))


def _f(v):
    return None if v in ("", None) else float(v)


def make_all(run_dir) -> dict:
    _style()
    metrics = read_rows(run_dir / "metrics" / "metrics.csv")
    per_barrel = read_rows(run_dir / "metrics" / "per_barrel.csv")
    predictions = read_rows(run_dir / "predictions" / "predictions.csv")
    state = read_json(run_dir / "pipeline_state.json")
    outputs = []
    by = {(r["scope"], r["task"], r["model"], r["arm"]): r for r in metrics}
    fig1_workflow(run_dir, state, outputs)
    fig2_comparison(run_dir, by, outputs)
    fig3_curves(run_dir, predictions, outputs)
    fig4_augmentation(run_dir, by, outputs)
    fig5_temperature(run_dir, per_barrel, outputs)
    fig6_residuals(run_dir, predictions, outputs)
    fig7_coverage(run_dir, outputs)
    fig8_validation_status(run_dir, outputs)
    fig9_fair_baseline(run_dir, outputs)
    fig10_paper_validation(run_dir, outputs)
    from .common import write_json
    write_json(run_dir / "figures" / "figure_index.json", outputs)
    return dict(figures=len(outputs), files=[o["path"] for o in outputs])


def fig1_workflow(run_dir, state, outputs):
    steps = [("preflight", "Verify paths, Phase 4 gates,\nprotected-file hashes"),
             ("data", "Load 30 real means; registry of\n140 records; compatibility checks"),
             ("splits", "Whole-barrel / whole-temperature\nouter + inner grouped splits"),
             ("train", "Training-only calibration &\nsynthetic generation; nested fits"),
             ("evaluate", "Blind prediction of untouched\nreal barrels; nmol/kg/s metrics"),
             ("verify", "Reopen models; pre- and post-\ntraining poisoning; lineage"),
             ("freeze", "Full-development freeze;\ncompare with Phase 4 freeze"),
             ("external", "Fixture: predict -> seal ->\nseparate score; intake gate"),
             ("report", "Figures, tables, REPORT.md")]
    stages = state.get("stages", {})
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.6, 9.4)
    centers = []
    for i, (key, label) in enumerate(steps):
        row, col = divmod(i, 3)
        col = col if row % 2 == 0 else 2 - col
        x, y = 0.3 + col * 4.0, 7.2 - row * 3.0
        centers.append((x, y))
        status = "this step" if key == "report" else stages.get(key, {}).get("status", "pending")
        edge = INK if status == "passed" else MUTED
        ax.add_patch(FancyBboxPatch((x, y), 3.2, 1.9, boxstyle="round,pad=0.05", fc="#f4f3f0", ec=edge, lw=1))
        ax.text(x + 1.6, y + 1.55, f"{i + 1}. {key.upper()}", ha="center", va="center", fontsize=8.5, weight="bold",
                color=INK)
        ax.text(x + 1.6, y + 0.9, label, ha="center", va="center", fontsize=7.5, color=INK)
        ax.text(x + 1.6, y + 0.2, f"status: {status}", ha="center", va="center", fontsize=7, color=MUTED)
    for (x0, y0), (x1, y1) in zip(centers, centers[1:]):
        if y0 == y1:
            if x1 > x0:
                start, end = (x0 + 3.25, y0 + 0.95), (x1 - 0.05, y1 + 0.95)
            else:
                start, end = (x0 - 0.05, y0 + 0.95), (x1 + 3.25, y1 + 0.95)
        else:
            start, end = (x0 + 1.6, y0 - 0.05), (x1 + 1.6, y1 + 1.95)
        ax.annotate("", end, start, arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.2))
    ax.add_patch(FancyBboxPatch((4.3, -0.5), 7.2, 0.9, boxstyle="round,pad=0.05", fc="white", ec="#e34948", lw=1.2,
                                ls="--"))
    ax.text(7.9, -0.05, "Independent-harvest confirmation: BLOCKED\n(no accepted untouched compatible dataset)",
            ha="center", va="center", fontsize=7.5,
            color="#a32b2a")
    ax.set_title("Figure 1. End-to-end Hass ethylene research workflow (stage status from this run)", loc="left",
                 fontsize=10)
    _note(fig, f"Run {run_dir.name}. Boxes show the executed pipeline stages; outlined red dashed box = blocked step.")
    _save(fig, run_dir, "fig1_workflow", outputs, "Pipeline stages and their status for this run.")


def fig2_comparison(run_dir, by, outputs):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, task, title in zip(axes, ("protocol", "replay"), ("Task A: protocol (nominal inlet)",
                                                              "Task B: measured-gas replay (retrospective)")):
        labels, values, colors, worst = [], [], [], []
        for model in ("M0", "M1", "M2", "M3", "M4"):
            r = by.get(("barrel_holdout", task, model, "S0"))
            if r:
                labels.append(model)
                values.append(float(r["macro_mae"]))
                worst.append(float(r["worst_barrel_mae"]))
                colors.append(COLORS[model])
        bars = ax.bar(labels, values, color=colors, width=0.6, edgecolor="white", linewidth=2)
        ax.scatter(labels, worst, marker="_", s=300, color=INK, zorder=3, label="worst held-out barrel")
        for b, v in zip(bars, values):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.01, f"{v:.3f}", ha="center", fontsize=7, color=INK)
        if task == "replay" and ("barrel_holdout", "replay", "M2", "S3_share_0.8") in by:
            v = float(by["barrel_holdout", "replay", "M2", "S3_share_0.8"]["macro_mae"])
            ax.hlines(v, 1.62, 2.38, color=INK, ls=":", lw=1.6, label=f"M2 + 80% mechanistic synthetic ({v:.3f})")
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlabel("Model (real-only training, S0)")
        ax.set_ylim(0, 0.78)
        ax.legend(loc="upper left", fontsize=7)
    axes[0].set_ylabel("Equal-barrel MAE (nmol/kg/s)")
    fig.suptitle("Figure 2. Leave-one-barrel-out error by model (5 held-out barrels, 30 real means)", x=0.01, ha="left",
                 fontsize=10)
    _note(fig, DEV + ". Bars = equal-barrel MAE; black tick = worst barrel. M3 equals M2 under Ridge by construction. "
               "M0 (and M1, which rescales it) use parameters estimated from these same barrels: in-sample references.")
    _save(fig, run_dir, "fig2_model_comparison", outputs,
          "Equal-barrel MAE (bars) and worst-barrel MAE (ticks) for M0-M4 on tasks A and B, barrel holdout.")


def fig3_curves(run_dir, predictions, outputs):
    rows = [r for r in predictions if r["scope"] == "barrel_holdout" and r["arm"] == "S0"
            and r["model"] in ("M0", "M1", "M2", "M4") and r["task"] in ("protocol", "replay")]
    s3 = [r for r in predictions if r["scope"] == "barrel_holdout" and r["arm"] == "S3_share_0.8" and r["model"] == "M2"]
    barrels = sorted({r["barrel"] for r in rows})
    fig, axes = plt.subplots(2, len(barrels), figsize=(13, 5.6), squeeze=False)
    for i, task in enumerate(("protocol", "replay")):
        for j, barrel in enumerate(barrels):
            ax = axes[i][j]
            own = [r for r in rows if r["task"] == task and r["barrel"] == barrel]
            obs = sorted({(float(r["day"]), float(r["observed"])) for r in own})
            for model in ("M0", "M1", "M2", "M4"):
                pts = sorted((float(r["day"]), float(r["prediction"])) for r in own if r["model"] == model)
                ax.plot(*zip(*pts), color=COLORS[model], lw=2, marker="o", ms=3, label=NAMES[model])
            if task == "replay":
                pts = sorted((float(r["day"]), float(r["prediction"])) for r in s3 if r["barrel"] == barrel)
                if pts:
                    ax.plot(*zip(*pts), color=COLORS["M2"], lw=1.2, ls="--", label="M2 + 80% mechanistic synthetic")
            ax.scatter(*zip(*obs), color=INK, s=22, zorder=5, label="measured mean (real)")
            t = own[0]["temperature_C"]
            ax.set_title(f"{barrel} ({float(t):g} C) - {task}", fontsize=8, loc="left")
            if j == 0:
                ax.set_ylabel("Ethylene efflux (nmol/kg/s)")
            if i == 1:
                ax.set_xlabel("Days in storage")
    handles, labels = axes[1][0].get_legend_handles_labels()
    fig.suptitle("Figure 3. Held-out barrels: measured means vs. predictions (corrections M1-M4 fitted without the "
                 "panel's barrel)", x=0.01, y=0.995, ha="left", fontsize=10)
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=6, fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 0.9))
    _note(fig, DEV + ". Points = graph-derived Figure 3 means (Gwanpua et al. 2018). M0's published parameters were "
               "estimated from all five barrels, so M0 is not a held-out prediction. Each panel has its own y-axis scale.")
    _save(fig, run_dir, "fig3_actual_vs_predicted", outputs,
          "Observed vs predicted ethylene for every held-out barrel; protocol (top) and replay (bottom).")


def fig4_augmentation(run_dir, by, outputs):
    arms = [("S1_share_0.1", "copy 10%"), ("S1_share_0.5", "copy 50%"), ("S1_share_0.8", "copy 80%"),
            ("S2_2_share_0.1", "G2% 10%"), ("S2_2_share_0.5", "G2% 50%"), ("S2_2_share_0.8", "G2% 80%"),
            ("S2_5_share_0.1", "G5% 10%"), ("S2_5_share_0.5", "G5% 50%"), ("S2_5_share_0.8", "G5% 80%"),
            ("S2_inner_selected", "G inner-sel."), ("S3_share_0.1", "mech 10%"), ("S3_share_0.5", "mech 50%"),
            ("S3_share_0.8", "mech 80%")]
    fig, axes = plt.subplots(2, 2, figsize=(12, 6.2), sharex=True)
    for col, scope in enumerate(("barrel_holdout", "temperature_holdout")):
        for row, task in enumerate(("protocol", "replay")):
            ax = axes[row][col]
            for k, model in enumerate(("M2", "M4")):
                base = by.get((scope, task, model, "S0"))
                xs, ys = [], []
                for i, (arm, _) in enumerate(arms):
                    r = by.get((scope, task, model, arm))
                    if r and base:
                        xs.append(i + (k - 0.5) * 0.3)
                        ys.append(float(r["macro_mae"]) - float(base["macro_mae"]))
                ax.bar(xs, ys, width=0.28, color=COLORS[model], label=f"{NAMES[model]}: augmented - real-only")
            m0, m2 = by.get((scope, task, "M0", "S0")), by.get((scope, task, "M2", "S0"))
            if m0 and m2:
                gap = float(m0["macro_mae"]) - float(m2["macro_mae"])
                gap_text = f"  [M2 real-only is {-gap:.3f} worse than M0; matching M0 needs a change of {gap:.3f}]"
            else:
                gap_text = ""
            seeds_path = run_dir / "metrics" / "tables" / "13_gaussian_seed_sensitivity.csv"
            if scope == "barrel_holdout" and seeds_path.exists():
                # Range across independent Gaussian draws for the 5%/80% arm (position of "G5% 80%").
                seeds = read_rows(seeds_path)
                for k, model in enumerate(("M2", "M4")):
                    vals = [float(r["change_vs_real_only"]) for r in seeds if r["task"] == task and r["model"] == model]
                    if vals:
                        x = 8 + (k - 0.5) * 0.3
                        ax.vlines(x, min(vals), max(vals), color=INK, lw=1.2,
                                  label="range over 6 Gaussian draws (G5% 80%)" if k == 0 else None)
                        ax.scatter([x, x], [min(vals), max(vals)], color=INK, s=8, zorder=4)
            ax.axhline(0, color=INK, lw=0.8)
            ax.set_title(f"{scope.replace('_', ' ')} - {task}{gap_text}", fontsize=8, loc="left")
            ax.set_ylabel("Change in equal-barrel MAE\n(nmol/kg/s; <0 = better)")
            low, high = ax.get_ylim()
            if task == "protocol":
                for i in range(10, 13):
                    ax.text(i, 0, "n/a", ha="center", va="bottom", fontsize=6.5, color=MUTED)
            if high - low < 0.005:
                ax.text(0.01, 0.97, "NOTE: y-axis spans < 0.005 nmol/kg/s (noise level)", transform=ax.transAxes,
                        fontsize=7, color="#a32b2a", va="top")
    axes[1][0].set_xticks(range(len(arms)), [a[1] for a in arms], rotation=60, fontsize=7)
    axes[1][1].set_xticks(range(len(arms)), [a[1] for a in arms], rotation=60, fontsize=7)
    handles, labels = axes[1][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", fontsize=7, ncol=3)
    fig.suptitle("Figure 4. Effect of synthetic training rows relative to real-only training (same learner, same folds)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    _note(fig, DEV + ". Mechanistic (mech) arms exist for replay only. Shares are total synthetic weight per real parent. "
               "Copy controls should be ~0 by construction.")
    _save(fig, run_dir, "fig4_synthetic_augmentation", outputs,
          "Change in equal-barrel MAE from each synthetic arm relative to real-only training for M2 and M4.")


def fig5_temperature(run_dir, per_barrel, outputs):
    rows = [r for r in per_barrel if r["scope"] == "temperature_holdout"]
    temps = sorted({float(r["temperature_C"]) for r in rows})
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    series = [("M0", "S0", None), ("M1", "S0", None), ("M2", "S0", None), ("M4", "S0", None),
              ("M2", "S3_share_0.8", "//"), ("M4", "S3_share_0.8", "//")]
    for ax, task in zip(axes, ("protocol", "replay")):
        present = [s for s in series if s[1] == "S0" or task == "replay"]
        width = 0.8 / len(present)
        for k, (model, arm, hatch) in enumerate(present):
            ys = []
            for t in temps:
                own = [float(r["mae"]) for r in rows if r["task"] == task and r["model"] == model and r["arm"] == arm
                       and float(r["temperature_C"]) == t]
                ys.append(sum(own) / len(own))
            label = NAMES[model] + (" + 80% mechanistic synthetic" if arm != "S0" else "")
            ax.bar([i - 0.4 + width * (k + 0.5) for i in range(len(temps))], ys, width=width * 0.92,
                   color=COLORS[model], hatch=hatch, edgecolor="white" if not hatch else INK, linewidth=0.6,
                   label=label)
        ax.set_xticks(range(len(temps)), [f"{t:g} C held out" for t in temps])
        ax.set_title(f"{task}", loc="left", fontsize=9)
    axes[0].set_ylabel("Equal-barrel MAE on held-out\ntemperature (nmol/kg/s)")
    axes[1].legend(fontsize=7, loc="upper left")
    fig.suptitle("Figure 5. Whole-temperature transfer: corrections fitted without the held-out temperature", x=0.01,
                 ha="left", fontsize=10)
    _note(fig, DEV + ". 20 C = extrapolation from 5/10 C barrels; 10 C = interpolation; the 5 C fold equals the T08 barrel "
               "fold. M0 is never refitted (its published parameters reflect all barrels), so its bars are in-sample.")
    _save(fig, run_dir, "fig5_temperature_transfer", outputs,
          "Equal-barrel MAE when an entire storage temperature is excluded from correction fitting.")


def fig6_residuals(run_dir, predictions, outputs):
    rows = [r for r in predictions if r["scope"] == "barrel_holdout" and r["arm"] == "S0" and r["task"] == "replay"]
    markers = {"5.0": "v", "10.0": "s", "20.0": "o"}
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, model in zip(axes, ("M0", "M1", "M2")):
        for t, marker in markers.items():
            own = [r for r in rows if r["model"] == model and r["temperature_C"] == t]
            ax.scatter([float(r["day"]) for r in own], [float(r["prediction"]) - float(r["observed"]) for r in own],
                       color=COLORS[model], marker=marker, s=28, edgecolor="white", linewidth=0.8, label=f"{float(t):g} C")
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_title(NAMES[model], fontsize=8.5, loc="left")
        ax.set_xlabel("Days in storage")
    axes[0].set_ylabel("Residual: predicted - measured\n(nmol/kg/s)")
    axes[0].legend(fontsize=7, title="storage temperature", title_fontsize=7)
    fig.suptitle("Figure 6. Held-out residuals over time, measured-gas replay task (barrel holdout)", x=0.01, ha="left",
                 fontsize=10)
    _note(fig, DEV + ". Each point is one real held-out mean; points within a barrel are correlated in time.")
    _save(fig, run_dir, "fig6_residuals", outputs,
          "Replay task, barrel holdout: residuals (predicted - measured) vs storage day by temperature for M0, M1, M2.")


def fig7_coverage(run_dir, outputs):
    registry = read_rows(run_dir / "audits" / "data_registry.csv")
    sources = defaultdict(lambda: defaultdict(int))
    for r in registry:
        sources[r["source_study"]][r["classification"]] += 1
    order = ["A", "B", "C", "D"]
    names = {"A": "A matched primary (training)", "B": "B qualified (exploratory)", "C": "C out-of-domain",
             "D": "D incompatible"}
    colors = {"A": "#2a78d6", "B": "#1baf7a", "C": "#eda100", "D": "#e34948"}
    labels = list(sources)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    left = [0] * len(labels)
    for cls in order:
        vals = [sources[s][cls] for s in labels]
        ax.barh(labels, vals, left=left, color=colors[cls], edgecolor="white", linewidth=2, label=names[cls])
        for i, v in enumerate(vals):
            if v:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", fontsize=7, color=INK)
        left = [a + b for a, b in zip(left, vals)]
    ax.set_xlabel("Audited source records (count)")
    ax.set_xlim(0, max(left) * 1.05)
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.set_title("Figure 7. Scientific data coverage: 140 audited Hass records, only 30 admitted to training",
                 loc="left", fontsize=10)
    _note(fig, "The 30 admitted records are graph-derived means of 5 barrels from ONE harvest (2017-01-09, NZ). "
               "Records are not independent biological observations.")
    _save(fig, run_dir, "fig7_data_coverage", outputs, "Compatibility class of every audited source record.")


def fig8_validation_status(run_dir, outputs):
    status = read_json(run_dir / "audits" / "independent_confirmation_status.json") if \
        (run_dir / "audits" / "independent_confirmation_status.json").exists() else {"status": "not run"}
    ext = read_json(run_dir / "audits" / "external_summary.json") if \
        (run_dir / "audits" / "external_summary.json").exists() else {}
    items = [("Grouped development evaluation\n(5 barrels, 3 temperatures, one harvest)", "COMPLETED", "#008300"),
             ("Leakage / lineage / poisoning tests", "COMPLETED", "#008300"),
             ("External interface fixture\n(software test on development data)",
              "PASSED" if ext.get("phase4_freeze", {}).get("passed") else "NOT RUN", "#008300"),
             ("Exploratory same-harvest transfer\n(qualified B rows; previously viewed)",
              "EXPLORATORY ONLY" if (run_dir / "audits" / "exploratory_transfer.json").exists() else "NOT RUN",
              "#c98500"),
             ("Independent-harvest confirmation\n(untouched compatible data)", status.get("status", "?"), "#e34948")]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.axis("off")
    for i, (label, state, color) in enumerate(items):
        y = len(items) - i
        ax.add_patch(FancyBboxPatch((0.0, y - 0.4), 0.62, 0.8, boxstyle="round,pad=0.02", fc="#f4f3f0", ec=GRID))
        ax.text(0.02, y, label, va="center", fontsize=8, color=INK)
        ax.add_patch(FancyBboxPatch((0.66, y - 0.3), 0.3, 0.6, boxstyle="round,pad=0.02", fc="white", ec=color, lw=1.5))
        ax.text(0.81, y, state, va="center", ha="center", fontsize=8, weight="bold", color=INK)
    ax.set_xlim(-0.03, 1)
    ax.set_ylim(0.4, len(items) + 0.6)
    ax.set_title("Figure 8. Evidence maturity: what has and has not been validated", loc="left", fontsize=10)
    _note(fig, "Status words carry the meaning; color only reinforces it. " + (status.get("blocker") or ""))
    _save(fig, run_dir, "fig8_validation_status", outputs, "Status of each validation level for this run.")


def fig9_fair_baseline(run_dir, outputs):
    path = run_dir / "metrics" / "tables" / "17_paired_inference.csv"
    rows = [r for r in read_rows(path) if r.get("reference") == "M0-CV-wide"] if path.exists() else []
    if not rows:
        return
    import json
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), sharey=False)
    palette = {"M0-published": COLORS["M0"], "M1": COLORS["M1"], "M2": COLORS["M2"], "M4": COLORS["M4"],
               "M2+S3 80%": "#1b6f50", "M0-CV-prior": "#6250d6", "M0-CV-free": "#9a9894", "H1-residual": "#e34948"}
    for ax, task in zip(axes, ("protocol", "replay")):
        own = [r for r in rows if r["task"] == task]
        for i, r in enumerate(own):
            diffs = json.loads(r["differences"])
            ax.scatter([i] * len(diffs), list(diffs.values()), color=palette.get(r["model"], INK), s=26, zorder=3,
                       edgecolor="white", linewidth=0.6)
            ax.scatter([i], [float(r["mean_difference"])], marker="_", s=400, color=INK, zorder=4)
        if own:
            margin = float(own[0]["margin"])
            ax.axhspan(-margin, margin, color=GRID, alpha=0.8, zorder=0, label=f"equivalence margin +/-{margin:.3f}")
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_xticks(range(len(own)), [r["model"] for r in own], rotation=35, fontsize=7.5, ha="right")
        ax.set_title(f"{task}: per-barrel MAE minus fair reference (M0-CV-wide)", fontsize=8.5, loc="left")
        ax.set_ylabel("Difference in barrel MAE (nmol/kg/s; <0 = better)")
        ax.legend(fontsize=7, loc="upper left")
    fig.suptitle("Figure 9. Comparison with a fair, fold-refitted mechanistic baseline (dots = barrels, tick = mean)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    _note(fig, DEV + ". The reference refits Vmax, kdiff and kclim inside each fold with a 3x-widened Table 2 prior. "
               "With 5 barrels the exact two-sided sign-flip p can never fall below 0.0625.")
    _save(fig, run_dir, "fig9_fair_baseline_paired", outputs,
          "Per-barrel MAE differences of every model against the fold-refitted mechanism, with the predeclared margin.")


def fig10_paper_validation(run_dir, outputs):
    path = run_dir / "predictions" / "paper_fig8_validation_replay_predictions.csv"
    if not path.exists():
        return
    rows = read_rows(path)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
    styles = {"replay_M0": (COLORS["M0"], "-"), "replay_M1": (COLORS["M1"], "-"), "replay_M2": (COLORS["M2"], "-"),
              "replay_M4": (COLORS["M4"], "-"), "protocol_M0": (COLORS["M0"], ":")}
    for ax, group in zip(axes, ("F8B-20C", "F8B-10C")):
        own = [r for r in rows if r["group"] == group]
        obs = sorted({(float(r["day"]), float(r["observed"])) for r in own})
        for model, (color, ls) in styles.items():
            pts = sorted((float(r["day"]), float(r["prediction"])) for r in own if r["model"] == model)
            if pts:
                label = model.replace("_", " ") + (" (nominal 0.06 uL/L inlet)" if model.startswith("protocol") else
                                                   " (measured chamber gas)")
                ax.plot(*zip(*pts), color=color, ls=ls, lw=2, marker="o", ms=3, label=label)
        ax.scatter(*zip(*obs), color=INK, s=24, zorder=5, label="measured mean (Gwanpua Fig. 8B)")
        ax.set_title(f"{group.replace('F8B-', '')} validation barrel (0.06 uL/L supplied, low flow)", fontsize=8.5,
                     loc="left")
        ax.set_xlabel("Days in storage")
        ax.set_ylabel("Ethylene efflux (nmol/kg/s)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle("Figure 10. The paper's own validation series replayed with its digitized measured chamber gas (Fig. 8A)",
                 x=0.01, y=0.995, ha="left", fontsize=10)
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.95), ncol=3, fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 0.84))
    _note(fig, "PREVIOUSLY VIEWED same-harvest data (not confirmation). Chamber gas reached 13-45 uL/L although 0.06 uL/L "
               "was supplied, so the nominal-inlet prediction (dotted) misrepresents the exposure. Learners extrapolate "
               "beyond their training gas range.")
    _save(fig, run_dir, "fig10_paper_validation_replay", outputs,
          "Gwanpua et al.'s Figure 8 validation series: measured means vs frozen-model replay with measured gas.")
