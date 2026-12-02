"""Plot saved training examples and real held-out comparisons."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from build_data import read_csv


def training_examples(real, synthetic, output):
    measured = sorted((r for r in real if r["barrel"] == "T02"), key=lambda r: float(r["storage_day"]))
    cases = [("A · Training curve and copies", "Combined", 4), ("B · Pointwise Gaussian noise", "Gaussian 5% x8", 3),
             ("C · Whole-curve amplitude", "Amplitude", 2), ("D · Earlier and later timing", "Timing", 2)]
    figure, axes = plt.subplots(2, 2, figsize=(9.4, 6.7), layout="constrained")
    for axis, (title, method, copies) in zip(axes.flat, cases, strict=True):
        group = [r for r in synthetic if r["barrel"] == "T02" and r["outer_test_barrel"] == "T03"
                 and r["task"] == "protocol" and r["augmentation_method"] == method]
        for replicate in range(1, copies + 1):
            points = [r for r in group if int(r["replicate"]) == replicate]
            assert points, (method, replicate)
            axis.plot([float(r["storage_day"]) for r in points], [float(r["target_nmol_kg_s"]) for r in points],
                      ".-", alpha=.75, label=f"Copy {replicate}")
        axis.scatter([float(r["storage_day"]) for r in measured], [float(r["target_nmol_kg_s"]) for r in measured],
                     c="black", zorder=5, label="Measured T02")
        axis.set(title=title, xlabel="Storage day", ylabel="Efflux (nmol/kg/s)", ylim=(0, None))
        axis.legend(fontsize=7, frameon=False)
    figure.suptitle("Examples from the T03 held-out fold · T02 is a training barrel")
    figure.savefig(output / "A-D_training_curves.png", dpi=145)
    plt.close(figure)


def heldout_plots(rows, peaks, output):
    selected = {"Inner-selected real": "#4257a3", "Inner-selected augmented": "#087c69"}
    for task in ("protocol", "replay"):
        figure, axes = plt.subplots(2, 3, figsize=(11, 6.5), layout="constrained")
        for axis, name in zip(axes.flat, ("T02", "T03", "T05", "T06", "T08")):
            v0 = [r for r in rows if r["model"] == "V0" and r["barrel"] == name]
            days = [float(r["day"]) for r in v0]
            axis.scatter(days, [float(r["observed"]) for r in v0], c="black", zorder=5, s=22, label="Real")
            axis.plot(days, [float(r["predicted"]) for r in v0], "--", color="#aa5a25", label="V0 replay")
            for label, color in selected.items():
                curve = [r for r in rows if r["task"] == task and r["model"] == label and r["barrel"] == name]
                assert [float(r["day"]) for r in curve] == days
                axis.plot(days, [float(r["predicted"]) for r in curve], color=color, label=label)
            axis.set(title=f"{name} · {v0[0]['temperature_C']} °C", xlabel="Storage day", ylabel="Efflux (nmol/kg/s)", ylim=(0, None))
        axes.flat[-1].axis("off")
        axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False)
        figure.suptitle(f"E · Real held-out predictions · {task}")
        figure.savefig(output / f"E_heldout_{task}.png", dpi=145)
        plt.close(figure)

    figure, axes = plt.subplots(1, 2, figsize=(9.4, 3.7), layout="constrained")
    comparison = [(task, model) for task in ("protocol", "replay") for model in selected]
    labels = [f"{task}\n{model.removeprefix('Inner-selected ')}" for task, model in comparison]
    for axis, barrel in zip(axes, ("T02", "T03"), strict=True):
        group = {(r["task"], r["model"]): r for r in peaks if r["barrel"] == barrel and r["observed_peak_bracketed"] == "True"}
        reference = group["mechanistic_replay", "V0"]
        obs_day, obs_rate = float(reference["observed_high_day"]), float(reference["observed_high"])
        axis.scatter([obs_day], [obs_rate], c="black", s=45, label="Observed high")
        axis.scatter(float(reference["predicted_high_day"]), float(reference["predicted_high"]), marker="x", label="V0")
        for key, label in zip(comparison, labels, strict=True):
            row = group[key]
            day = float(row["predicted_high_day"])
            value = float(row["predicted_high"])
            axis.scatter(day, value, marker="o" if row["predicted_peak_bracketed"] == "True" else "v", label=label.replace("\n", " "))
        axis.set(title=barrel, xlabel="Day of highest sampled value", ylabel="Efflux (nmol/kg/s)")
    axes[1].legend(fontsize=7, frameon=False, loc="best")
    figure.suptitle("G · Sampled highs · ▼ predicted high at a window edge\nT05, T06 and T08 have no supported observed peak")
    figure.savefig(output / "G_sampled_peak_errors.png", dpi=145)
    plt.close(figure)


def performance(deltas, output):
    names = ("T02", "T03", "T05", "T06", "T08")
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.2), layout="constrained")
    for axis, task in zip(axes, ("protocol", "replay"), strict=True):
        rows = [r for r in deltas if r["task"] == task and r["model"] == "Ridge"]
        methods = list(dict.fromkeys(r["method"] for r in rows))
        by_key = {(r["method"], r["barrel"]): r for r in rows}
        values = np.array([[float(by_key[m, b]["change_vs_real_only"]) for b in names] for m in methods])
        values = np.column_stack((values, values.mean(axis=1)))
        limit = max(.01, abs(values).max())
        axis.imshow(values, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto")
        axis.set(xticks=range(6), xticklabels=(*names, "Macro"), yticks=range(len(methods)), yticklabels=methods, title=task)
        for i, j in np.ndindex(values.shape):
            axis.text(j, i, f"{values[i, j]:+.3f}", ha="center", va="center", fontsize=8,
                      color="white" if abs(values[i, j]) > .65 * limit else "black")
    figure.suptitle("F · Ridge MAE change versus real-only training (nmol/kg/s) · negative is better")
    figure.savefig(output / "F_ridge_performance.png", dpi=145)
    plt.close(figure)


def render(run):
    output = run / "figures"
    training_examples(read_csv(run / "data/primary_real.csv"), read_csv(run / "data/synthetic_training.csv"), output)
    heldout_plots(read_csv(run / "predictions.csv"), read_csv(run / "metrics/rise_peaks.csv"), output)
    performance(read_csv(run / "metrics/matched_deltas.csv"), output)
