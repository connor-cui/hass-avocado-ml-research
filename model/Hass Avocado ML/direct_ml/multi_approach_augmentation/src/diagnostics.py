"""Inspect physical errors, scale recovery and simulator fidelity after predictions are frozen."""

from collections import defaultdict
import csv
import json
from pathlib import Path

from common import HERE, TARGET, load_data, write_rows, write_json
import numpy as np


def read(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def analyze(run_name):
    folder = HERE / "results" / run_name
    rows = [r for r in read(folder / "predictions.csv") if r["role"] == "test"]
    real, _, _, _, _, _ = load_data()
    source = {r["observation_id"]: r for r in real}
    curves = defaultdict(list)
    for row in rows:
        curves[row["task"], row["model"], row["barrel"]].append(row)
    detail = []
    for (task, model, barrel), points in curves.items():
        points.sort(key=lambda r: float(r["day"]))
        days = np.array([float(r["day"]) for r in points])
        actual = np.array([float(r["observed"]) for r in points])
        predicted = np.array([float(r["predicted"]) for r in points])
        high = int(np.argmax(actual))
        peak_supported = 0 < high < len(actual) - 1 and sum(actual == actual[high]) == 1
        # Cool windows can contain a small interior fluctuation without a resolved climacteric peak.
        peak_supported = peak_supported and float(points[0]["temperature_C"]) == 20
        predicted_high = int(np.argmax(predicted))
        pred_supported = 0 < predicted_high < len(predicted) - 1 and sum(predicted == predicted[predicted_high]) == 1
        error = predicted - actual
        observed_scale = float(actual.max())
        row = {"task": task, "model": model, "barrel": barrel, "points": len(points),
               "mae": float(np.mean(abs(error))), "rmse": float(np.sqrt(np.mean(error ** 2))),
               "bias": float(np.mean(error)), "observed_window_max": observed_scale,
               "predicted_sampled_max": float(predicted.max()), "observed_peak_supported": peak_supported,
               "predicted_peak_supported": pred_supported,
               "peak_day_error": float(days[predicted_high] - days[high]) if peak_supported and pred_supported else None,
               "peak_height_error": float(predicted.max() - actual.max()) if peak_supported else None,
               "rise_mae": float(np.mean(abs(error[:high + 1]))) if peak_supported else None,
               "decline_mae": float(np.mean(abs(error[high + 1:]))) if peak_supported else None,
               "raw_negative_predictions": sum(float(r["raw_prediction"]) < 0 for r in points),
               "retrospective_unit_max_shape_mae": float(np.mean(abs(predicted / predicted.max() - actual / observed_scale)))
                   if predicted.max() > 0 else None,
               "causal_simulator_fidelity_mae": float(np.mean(abs(predicted -
                   [source[r["observation_id"]]["v0_causal_nmol_kg_s"] for r in points]))) if task == "replay" else None}
        # Actual scales are accessed only here, after fitting. Never feed this table back to training.
        if points[0].get("predicted_scale") and points[0].get("approach", "").startswith(("B2", "B3")):
            target_scale = actual.mean() if points[0]["approach"] == "B2 mean scale" else observed_scale
            scales = np.array([float(r["predicted_scale"]) for r in points])
            relative = np.array([float(r["relative_prediction"]) for r in points])
            assert np.ptp(scales) == 0
            row.update(predicted_scale=float(scales[0]), observed_window_scale=float(target_scale),
                       scale_error=float(scales[0] - target_scale), scale_ratio=float(scales[0] / target_scale),
                       retrospective_shape_target_mae=float(np.mean(abs(relative - actual / target_scale))),
                       retrospective_oracle_scale_mae=float(np.mean(abs(np.maximum(0, relative) * target_scale - actual))))
        detail.append(row)
    write_rows(folder / "diagnostics.csv", detail)
    by_model = defaultdict(list)
    for row in detail:
        by_model[row["task"], row["model"]].append(row)
    influence = []
    for (task, model), barrel_scores in by_model.items():
        v0 = {r["barrel"]: r["mae"] for r in detail if r["task"] == "mechanistic_replay" and r["model"] == "V0"}
        for omitted in ("none", *sorted(v0)):
            scored = [r for r in barrel_scores if r["barrel"] != omitted]
            influence.append({"task": task, "model": model, "omitted_barrel": omitted,
                              "barrels": len(scored), "macro_mae": float(np.mean([r["mae"] for r in scored])),
                              "delta_vs_V0": float(np.mean([r["mae"] - v0[r["barrel"]] for r in scored]))})
    write_rows(folder / "barrel_influence.csv", influence)
    return detail


def figures(run_name):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = HERE / "results" / run_name
    destination = HERE / "figures" / run_name
    destination.mkdir(exist_ok=True, parents=True)
    rows = [r for r in read(folder / "predictions.csv") if r["role"] == "test"]
    macro = [r for r in read(folder / "macro.csv") if r["role"] == "test"]
    policies = ("Inner selected A real", "Inner selected A augmented", "Inner selected B real", "Inner selected B augmented")
    colors = ("#355c9c", "#729dd0", "#087d65", "#7bb7a4")
    for task in ("protocol", "replay"):
        figure, axes = plt.subplots(2, 3, figsize=(11, 6.8), layout="constrained")
        for axis, barrel in zip(axes.flat, ("T02", "T03", "T05", "T06", "T08")):
            v0 = [r for r in rows if r["model"] == "V0" and r["barrel"] == barrel]
            days = [float(r["day"]) for r in v0]
            axis.scatter(days, [float(r["observed"]) for r in v0], color="black", label="Observed", zorder=5)
            axis.plot(days, [float(r["predicted"]) for r in v0], "--", color="#b5652d", label="V0 replay")
            for label, color in zip(policies, colors, strict=True):
                curve = [r for r in rows if r["task"] == task and r["model"] == label and r["barrel"] == barrel]
                axis.plot(days, [float(r["predicted"]) for r in curve], color=color, label=label.removeprefix("Inner selected "))
            axis.set(title=f"{barrel} · {v0[0]['temperature_C']} °C · inlet {v0[0]['inlet_label']} µL/L",
                     xlabel="Storage day", ylabel="Ethylene (nmol/kg/s)", ylim=(0, None))
        axes.flat[-1].axis("off")
        axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False)
        figure.suptitle(f"Held-out real observations · {task}\nA: absolute emission; B: training-only normalized models")
        figure.savefig(destination / f"heldout_{task}.png", dpi=150)
        plt.close(figure)

    figure, axes = plt.subplots(1, 2, figsize=(10.5, 4.7), layout="constrained")
    for axis, task in zip(axes, ("protocol", "replay"), strict=True):
        values = [float(next(r for r in macro if r["task"] == task and r["model"] == label)["macro_mae"]) for label in policies]
        axis.bar(range(len(values)), values, color=colors)
        axis.set(xticks=range(4), xticklabels=("A\nreal", "A\naugmented", "B\nreal", "B\naugmented"),
                 title=task, ylabel="Equal-barrel MAE (nmol/kg/s)")
        if task == "replay":
            axis.axhline(float(next(r for r in macro if r["model"] == "V0")["macro_mae"]),
                         color="#b5652d", linestyle="--", label="V0 replay")
            axis.legend(frameon=False)
    figure.suptitle("Selection uses inner training barrels; lower test error is better")
    figure.savefig(destination / "approach_comparison.png", dpi=150)
    plt.close(figure)

    diagnostics = read(folder / "diagnostics.csv")
    figure, axes = plt.subplots(1, 2, figsize=(10.3, 4.4), layout="constrained")
    for axis, task in zip(axes, ("protocol", "replay"), strict=True):
        name = "B2 shape ridge / Ridge quadratic | Real only | share=0.5"
        group = [r for r in diagnostics if r["task"] == task and r["model"] == name]
        axis.scatter([r["barrel"] for r in group], [float(r["observed_window_scale"]) for r in group], c="black", label="Observed window maximum")
        axis.scatter([r["barrel"] for r in group], [float(r["predicted_scale"]) for r in group], c="#087d65", marker="x", label="Predicted scale")
        axis.set(title=task, ylabel="Ethylene scale (nmol/kg/s)", ylim=(0, None))
        axis.legend(frameon=False, fontsize=8)
    figure.suptitle("Amplitude recovery · real-only shape Ridge\nCool-window maxima do not establish biological peaks")
    figure.savefig(destination / "amplitude_recovery.png", dpi=150)
    plt.close(figure)
    return destination


def eaks_figure(run_name="eaks_separate"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = read(HERE / "results" / run_name / "predictions.csv")
    folder = HERE / "figures" / run_name
    folder.mkdir(exist_ok=True, parents=True)
    policies = ("Inner selected A real", "Inner selected A augmented", "Inner selected B real", "Inner selected B augmented")
    figure, axes = plt.subplots(2, 4, figsize=(13, 6.8), layout="constrained")
    for axis, series in zip(axes.flat, sorted({r["source_series"] for r in rows})):
        observed = [r for r in rows if r["source_series"] == series and r["model"] == policies[0]]
        days = [float(r["warm_day"]) for r in observed]
        axis.scatter(days, [float(r["observed"]) for r in observed], c="black", s=15, zorder=5, label="Observed")
        for label, color in zip(policies, ("#355c9c", "#729dd0", "#087d65", "#7bb7a4"), strict=True):
            curve = [r for r in rows if r["source_series"] == series and r["model"] == label]
            axis.plot(days, [float(r["predicted"]) for r in curve], color=color, label=label.removeprefix("Inner selected "))
        axis.set(title=observed[0]["condition"].split("|")[-1].strip(), xlabel="Day at 20 °C", ylabel="Ethylene (µL/kg/h)", ylim=(0, None))
    axes.flat[-1].axis("off")
    axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False, fontsize=8)
    figure.suptitle("Separate Eaks condition holdouts · native units\nPooled seasonal means; these are not seven independent harvests")
    figure.savefig(folder / "condition_holdouts.png", dpi=150)
    plt.close(figure)
    return folder


def stability_figure(run_name="stability"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = [r for r in read(HERE / "results" / run_name / "scores.csv") if r["kind"] == "noise_seed"]
    folder = HERE / "figures" / run_name
    folder.mkdir(exist_ok=True, parents=True)
    figure, axes = plt.subplots(1, 2, figsize=(11, 6.4), layout="constrained")
    for axis, task in zip(axes, ("protocol", "replay"), strict=True):
        for name in dict.fromkeys(r["model"] for r in rows if r["task"] == task):
            group = [r for r in rows if r["task"] == task and r["model"] == name]
            axis.plot(range(1, len(group) + 1), [float(r["macro_mae"]) for r in group], ".-", label=name)
        axis.set(title=task, xlabel="Prespecified noise seed", ylabel="Equal-barrel MAE (nmol/kg/s)", xticks=range(1, 6))
        axis.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(.5, -.18))
    figure.suptitle("The same real test points under five Gaussian draws\nSeed variation does not measure biological uncertainty")
    figure.savefig(folder / "seed_sensitivity.png", dpi=150)
    plt.close(figure)
    return folder


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    analyze(args.run)
    print(figures(args.run))
