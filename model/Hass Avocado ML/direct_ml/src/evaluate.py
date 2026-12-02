"""Summarize matched held-out predictions and draw the primary plots."""

from collections import defaultdict

import numpy as np


def point_metrics(rows):
    error = np.array([r["predicted"] - r["observed"] for r in rows])
    with_interval = [r for r in rows if r["interval_low"] is not None]
    metrics = {"points": len(rows), "mae": float(np.mean(abs(error))), "rmse": float(np.sqrt(np.mean(error**2))),
               "bias": float(np.mean(error)), "negative_raw": sum(r["raw_prediction"] < 0 for r in rows),
               "unseen_temperature": sum(r["temperature_seen"] is False for r in rows),
               "unseen_inlet": sum(r["inlet_seen"] is False for r in rows),
               "unseen_pair": sum(r["condition_seen"] is False for r in rows),
               "time_outside_training": sum(r["day_in_training_range"] is False for r in rows),
               "outlet_outside_training": sum(r["outlet_in_training_range"] is False for r in rows),
               "interval_points": len(with_interval), "interval_hits": 0, "interval_coverage": None,
               "interval_width": None, "interval_score_90": None}
    if with_interval:
        lower = np.array([r["interval_low"] for r in with_interval])
        upper = np.array([r["interval_high"] for r in with_interval])
        actual = np.array([r["observed"] for r in with_interval])
        width = upper - lower
        hits = int(np.sum((lower <= actual) & (actual <= upper)))
        metrics.update(interval_hits=hits, interval_coverage=hits / len(actual), interval_width=float(np.mean(width)),
                       interval_score_90=float(np.mean(width + 20 * (np.maximum(lower - actual, 0)
                                                                      + np.maximum(actual - upper, 0)))))
    return metrics


def summarize(rows):
    group = defaultdict(list)
    keys = ("scope", "task", "model", "scenario", "role")
    for r in rows:
        group[tuple(r[k] for k in keys)].append(r)
    per_barrel, macro, peaks = [], [], []
    for key, values in group.items():
        labels = dict(zip(keys, key))
        barrels = defaultdict(list)
        for row in values:
            # Retain the outer fold in training scores, which repeat train rows across folds.
            barrels[(row["fold"], row["barrel"])].append(row)
        scores = []
        for (fold, barrel), points in sorted(barrels.items()):
            scores.append(dict(labels, fold=fold, barrel=barrel, **point_metrics(points)))
            if key[-1] == "test":
                peaks.append(dict(labels, fold=fold, barrel=barrel, **sampled_peak(points)))
        per_barrel.extend(scores)
        macro.append(dict(labels, barrels=len({r["barrel"] for r in values}), barrel_fold_scores=len(scores),
                          **{f"macro_{k}": float(np.mean([r[k] for r in scores])) for k in ("mae", "rmse", "bias")},
                          **point_metrics(values)))
    return per_barrel, macro, peaks


def sampled_peak(rows):
    rows = sorted(rows, key=lambda row: row["day"])
    observed = [r["observed"] for r in rows]
    predicted = [r["predicted"] for r in rows]
    i, j = int(np.argmax(observed)), int(np.argmax(predicted))
    obs_bracketed = 0 < i < len(rows) - 1 and observed.count(observed[i]) == 1
    pred_bracketed = 0 < j < len(rows) - 1 and predicted.count(predicted[j]) == 1
    return {"observed_high_day": rows[i]["day"], "predicted_high_day": rows[j]["day"],
            "observed_high": observed[i], "predicted_high": predicted[j], "observed_peak_bracketed": obs_bracketed,
            "predicted_peak_bracketed": pred_bracketed,
            "signed_peak_day_error": rows[j]["day"] - rows[i]["day"] if obs_bracketed and pred_bracketed else None,
            "signed_peak_magnitude_error": predicted[j] - observed[i] if obs_bracketed else None}


def plot_primary(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    reference = [r for r in rows if r["scope"] == "primary" and r["task"] == "mechanistic_replay"]
    candidates = [r for r in rows if r["scope"] == "primary" and r["role"] == "test"
                  and r["task"] in ("protocol", "replay")]
    for task in ("protocol", "replay"):
        for model in sorted({r["model"] for r in candidates if r["task"] == task}):
            subset = [r for r in candidates if r["task"] == task and r["model"] == model]
            figure, axes = plt.subplots(2, 3, figsize=(11, 6.4), layout="constrained")
            for axis, name in zip(axes.flat, sorted({r["barrel"] for r in subset})):
                points = sorted((r for r in subset if r["barrel"] == name), key=lambda r: r["day"])
                first = points[0]
                day = [r["day"] for r in points]
                axis.scatter(day, [r["observed"] for r in points], label="Observed", color="#202124", zorder=6, s=24)
                for base, color, style in (("V0", "#a35423", "--"), ("V1", "#4d7b9d", ":"), ("V2", "#686674", "-.")):
                    ordered = sorted((r for r in reference if r["barrel"] == name and r["model"] == base),
                                     key=lambda r: r["day"])
                    axis.plot(day, [r["predicted"] for r in ordered], color=color, linestyle=style, label=base)
                axis.plot(day, [r["predicted"] for r in points], color="#05796a", linewidth=2, label=model)
                if first["interval_low"] is not None:
                    axis.fill_between(day, [r["interval_low"] for r in points], [r["interval_high"] for r in points],
                                      color="#05796a", alpha=.14, label="90% pointwise GP interval")
                axis.set(title=f"{name}  |  {first['temperature_C']:g} °C, inlet {first['inlet_label']} µL/L",
                         xlabel="Storage day", ylabel="Efflux (nmol/kg/s)", ylim=(0, None))
                axis.grid(axis="y", alpha=.18)
            axes.flat[-1].axis("off")
            axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False)
            context = "protocol inputs" if task == "protocol" else "measured-input replay"
            figure.suptitle(f"{model} · {context}\nV0–V2 use measured-input replay")
            path = f"{task}_{model.lower().replace(' ', '_')}.png"
            figure.savefig(output / path, dpi=130)
            plt.close(figure)


def leave_one_out_of_score(per_barrel):
    group = defaultdict(dict)
    for row in per_barrel:
        if row["scope"] == "primary" and row["role"] == "test":
            group[row["task"], row["model"]][row["barrel"]] = row["mae"]
    influence = []
    for (task, model), barrels in group.items():
        assert set(barrels) == set(group["mechanistic_replay", "V0"])
        for omitted in ("none", *sorted(barrels)):
            remaining = [b for b in barrels if b != omitted]
            candidate = float(np.mean([barrels[b] for b in remaining]))
            v0 = float(np.mean([group["mechanistic_replay", "V0"][b] for b in remaining]))
            influence.append({"task": task, "model": model, "omitted_from_score": omitted,
                              "remaining_barrels": len(remaining), "macro_mae": candidate, "change_vs_V0": candidate - v0})
    return influence
