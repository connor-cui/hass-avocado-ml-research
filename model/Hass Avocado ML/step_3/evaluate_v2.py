
"""Score V0, V1 or V2 measured-input replays and export barrel-level results."""

import argparse
from collections import defaultdict
import csv
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True

import numpy as np

from prepare_data import STEP2, digest, load_sources, locked_data, primary_data, run_folder, write_csv
from train_v2 import predictions


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        key = tuple(row[name] for name in ("scope", "fold", "barrel", "model"))
        groups[key].append(row)
    barrel_scores = []
    for key, group in groups.items():
        errors = np.array([float(r["predicted"]) - float(r["observed"]) for r in group])
        row = dict(zip(("scope", "fold", "barrel", "model"), key))
        row.update(unit="nmol/kg/s", points=len(group), mae=float(np.mean(np.abs(errors))),
                   rmse=float(np.sqrt(np.mean(errors**2))), bias=float(np.mean(errors)),
                   supported=sum(r["inside_support"] in (True, "True") for r in group),
                   applied=sum(r["correction_applied"] in (True, "True") for r in group))
        barrel_scores.append(row)

    grouped = defaultdict(list)
    for row in barrel_scores:
        fold = "all_barrels" if row["scope"] == "outer_barrel" else row["fold"]
        grouped[(row["scope"], fold, row["model"])].append(row)
    macro = []
    for (scope, fold, model), group in grouped.items():
        row = {"scope": scope, "fold": fold, "model": model, "unit": "nmol/kg/s",
               "barrels": len(group), "points": sum(r["points"] for r in group),
               "supported": sum(r["supported"] for r in group), "applied": sum(r["applied"] for r in group)}
        for metric in ("mae", "rmse", "bias"):
            row["macro_" + metric] = float(np.mean([r[metric] for r in group]))
        macro.append(row)
    baseline = {(r["scope"], r["fold"]): r["macro_mae"] for r in macro if r["model"] == "V1"}
    for row in macro:
        ref = baseline.get((row["scope"], row["fold"]))
        row["mae_change_vs_v1"] = None if ref is None else row["macro_mae"] - ref
    return barrel_scores, macro


def baseline_rows(data, coverage, protocol, label):
    logs = json.loads((STEP2 / "results/fit_attempts.json").read_bytes())
    family = logs["primary"]["capacity_only"]
    rows = []
    for held in data:
        fitted = family["folds"][held]
        model = {"training_barrels": fitted["train_barrels"], "v1_parameters": fitted["parameters"]}
        rows.extend(predictions([data[held]], model, coverage, "outer_barrel", held, labels=(label,)))
    for fold, fitted in logs["temperature_stress"].items():
        temperature = int(fold.split("_")[-1][:-1])
        test = [b for b in data.values() if b.temperature_C == temperature]
        model = {"training_barrels": fitted["train_barrels"], "v1_parameters": fitted["parameters"]}
        rows.extend(predictions(test, model, coverage, "temperature_stress", f"{temperature}C", labels=(label,)))
    return rows, {"training_barrels": protocol["primary_barrels"],
                  "v1_parameters": protocol["selected_primary_parameters"]}


def plot(rows, figures):
    # Keep temporary rendering files inside Step 3 as well.
    with TemporaryDirectory(dir=figures) as scratch:
        os.environ["MPLCONFIGDIR"] = scratch
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        for scope, title, filename in (
            ("outer_barrel", "Whole-barrel measured-input replay", "heldout_barrels.png"),
            ("locked", "Locked same-harvest replay · first of four stated start cases", "locked_barrels.png"),
        ):
            selected = [r for r in rows if r["scope"] == scope]
            first_case = selected[0]["fold"]
            if scope == "locked":
                selected = [r for r in selected if r["fold"] == first_case]
            barrels = list(dict.fromkeys(r["barrel"] for r in selected))
            columns = min(3, len(barrels))
            levels = (len(barrels) + columns - 1) // columns
            figure, axes = plt.subplots(levels, columns, figsize=(4 * columns, 3.4 * levels),
                                        layout="constrained", squeeze=False)
            for axis, barrel in zip(axes.flat, barrels):
                group = [r for r in selected if r["barrel"] == barrel]
                first_model = group[0]["model"]
                observed = [r for r in group if r["model"] == first_model]
                axis.scatter([float(r["storage_day"]) for r in observed],
                             [float(r["observed"]) for r in observed], color="black", label="Observed")
                for label, color, style in (("V0", "#ab5a40", "--"), ("V1", "#3a658c", ":"), ("V2", "#237b6b", "-")):
                    values = [r for r in group if r["model"] == label]
                    if values:
                        axis.plot([float(r["storage_day"]) for r in values], [float(r["predicted"]) for r in values],
                                  linestyle=style, color=color, label=label)
                axis.set(title=barrel, xlabel="Storage day", ylabel="Ethylene efflux (nmol/kg/s)", ylim=(0, None))
            for axis in list(axes.flat)[len(barrels):]:
                axis.set_visible(False)
            figure.legend(*axes.flat[0].get_legend_handles_labels(), loc="outside lower center", ncol=4)
            figure.suptitle(title)
            figure.savefig(figures / filename, dpi=155)
            plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--run", default="v2")
    parser.add_argument("--model", choices=("all", "V0", "V1", "V2"), default="all")
    args = parser.parse_args()
    ledger, coverage, protocol, hashes = load_sources(args.audit_dir)
    output = run_folder(args.run)
    name = "comparison" if args.model == "all" else args.model.lower()
    scores_folder = output / name
    if scores_folder.exists():
        parser.error("This comparison already exists. Choose a fresh run name.")
    figures = run_folder(args.run, figures=True) / name
    if figures.exists():
        parser.error("This figure folder already exists. Choose a fresh run name.")

    if args.model in ("V0", "V1"):
        data = primary_data(ledger, coverage)
        development, fitted = baseline_rows(data, coverage, protocol, args.model)
        labels = (args.model,)
    else:
        frozen = json.loads((output / "frozen_model.json").read_bytes())
        if frozen["source_sha256"] != hashes or frozen["locked_scenarios"] != protocol["locked_scenarios"]:
            raise ValueError("Source files or locked scenarios changed after training.")
        for file, expected in frozen["development_sha256"].items():
            if digest(output / file) != expected:
                raise ValueError(f"The training output changed after freezing: {file}")
        development = read_csv(output / "development_predictions.csv")
        fitted = frozen["models"]
        labels = ("V0", "V1", "V2_zero", "V2_intercept", "V2") if args.model == "all" else ("V2",)
        development = [r for r in development if r["model"] in labels]

    # Access locked responses after checking the training freeze or the original Step 2 protocol.
    locked = [row for fold, test in locked_data(ledger, coverage, protocol).items()
              for row in predictions(test, fitted, coverage, "locked", fold, labels=labels)]
    rows = development + locked
    barrel_scores, macro = summarize(rows)
    scores_folder.mkdir(parents=True)
    figures.mkdir(parents=True)
    write_csv(scores_folder / "predictions.csv", rows)
    write_csv(scores_folder / "barrel_metrics.csv", barrel_scores)
    write_csv(scores_folder / "macro_metrics.csv", macro)
    plot(rows, figures)
    for row in macro:
        if row["scope"] == "outer_barrel":
            print(f"{row['model']}: whole-barrel MAE {row['macro_mae']:.6f}, "
                  f"correction applied at {row['applied']}/{row['points']} points")


if __name__ == "__main__":
    main()

