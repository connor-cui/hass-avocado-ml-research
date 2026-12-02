"""Challenge frozen comparisons without changing any validation target or fitting a winner."""

from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, write_json, write_rows
from capacity_models import predicted_rate
from build_data import verified_histories
from mechanism import PUBLISHED
from verify_amplitude import table
import numpy as np


def trace_bounds(observed, tolerance, candidate, reference):
    # The difference of two absolute errors changes slope only at the predictions.
    low, high = max(0., observed - tolerance), observed + tolerance
    knots = (low, high, min(high, max(low, candidate)), min(high, max(low, reference)))
    differences = [abs(candidate - value) - abs(reference - value) for value in knots]
    return min(differences), max(differences)


def main():
    destination = HERE / "results/final_diagnostics"
    destination.mkdir()
    primary, _, _, _, inputs, _ = load_data()
    source = {r["observation_id"]: r for r in primary}
    capacity = table(HERE / "results/capacity_verified/predictions.csv")
    original = table(HERE / "results/verified/predictions.csv")
    losses = table(HERE / "results/loss_refinement/predictions.csv")
    def extract(rows, task, name):
        result = {r["observation_id"]: float(r["predicted"]) for r in rows
                  if r["task"] == task and r["model"] == name and r["role"] == "test"}
        assert set(result) == set(source)
        return result
    comparisons = [
        ("Training-only capacity vs causal V0", extract(capacity, "replay", "Mechanism: training-only capacity"),
         extract(capacity, "replay", "Mechanism: published capacity")),
        ("C mechanistic copies vs real only", extract(original, "replay", "C mechanistic feature / Ridge | Mechanistic | share=0.5"),
         extract(original, "replay", "C mechanistic feature / Ridge | Real only | share=0.5")),
        ("A Gaussian copies vs real only", extract(original, "replay", "A absolute / Ridge quadratic | Gaussian 5% x8 | share=0.5"),
         extract(original, "replay", "A absolute / Ridge quadratic | Real only | share=0.5")),
        ("B2 physical weights vs relative weights", extract(losses, "replay", "B2 shape ridge / Ridge quadratic | Real only | physical-error weights"),
         extract(losses, "replay", "B2 shape ridge / Ridge quadratic | Real only | relative-error weights")),
    ]
    rows, bounds = [], []
    for name, candidate, reference in comparisons:
        by_barrel = defaultdict(list)
        for ident, row in source.items():
            observed, tolerance = row[TARGET], float(row["trace_tolerance_nmol_kg_s"])
            low, high = trace_bounds(observed, tolerance, candidate[ident], reference[ident])
            actual = abs(candidate[ident] - observed) - abs(reference[ident] - observed)
            assert low - 1e-12 <= actual <= high + 1e-12
            # Independently check the analytic extrema against a dense diagnostic grid.
            values = np.linspace(max(0, observed - tolerance), observed + tolerance, 1001)
            differences = abs(candidate[ident] - values) - abs(reference[ident] - values)
            assert differences.min() >= low - 1e-12 and differences.max() <= high + 1e-12
            by_barrel[row["barrel"]].append((actual, low, high))
            rows.append({"comparison": name, "observation_id": ident, "barrel": row["barrel"],
                         "observed": observed, "trace_tolerance": tolerance, "actual_error_change": actual,
                         "minimum_error_change": low, "maximum_error_change": high})
        average = np.mean([np.mean(v, axis=0) for v in by_barrel.values()], axis=0)
        bounds.append({"comparison": name, "barrels": len(by_barrel), "actual_macro_MAE_change": float(average[0]),
                       "lower_trace_bound": float(average[1]), "upper_trace_bound": float(average[2]),
                       "gain_direction_survives_fixed_prediction_trace_bounds": bool(average[2] < 0)})
    write_rows(destination / "trace_sensitivity_rows.csv", rows)
    write_rows(destination / "trace_sensitivity_summary.csv", bounds)
    # Each temperature-specific calibration was already fitted in an inner split.
    # Reuse it only after verifying that both held-temperature barrels were absent.
    checkpoint = json.loads((HERE / "results/capacity_verified/calibration_checkpoint.json").read_bytes())
    histories = verified_histories()
    stress = []
    for temperature in (5., 10., 20.):
        training = [r for r in primary if r["temperature_C"] != temperature]
        test = [r for r in primary if r["temperature_C"] == temperature]
        record = checkpoint["fits"][",".join(group_names(training))]
        assert record["training_ids"] == [r["observation_id"] for r in training]
        assert set(record["training_barrels"]).isdisjoint(group_names(test))
        for name, parameters in (("Causal V0", PUBLISHED), ("Train-only capacity", record["parameters"])):
            for row in test:
                stress.append({"model": name, "held_temperature_C": temperature, "barrel": row["barrel"],
                               "observation_id": row["observation_id"], "day": row["storage_day"], "observed": row[TARGET],
                               "predicted": predicted_rate(row, parameters, histories), "training_barrels": ",".join(group_names(training)),
                               "capacity_multiplier": parameters[0] / PUBLISHED[0]})
    grouped = defaultdict(lambda: defaultdict(list))
    for row in stress:
        grouped[row["model"], row["held_temperature_C"]][row["barrel"]].append(row["predicted"] - row["observed"])
    scores = [{"model": model, "held_temperature_C": temperature, "barrels": len(groups),
               "macro_mae": float(np.mean([np.mean(np.abs(v)) for v in groups.values()])),
               "macro_rmse": float(np.mean([np.sqrt(np.mean(np.square(v))) for v in groups.values()]))}
              for (model, temperature), groups in grouped.items()]
    write_rows(destination / "capacity_temperature_predictions.csv", stress)
    write_rows(destination / "capacity_temperature_scores.csv", scores)
    # All learner families should reproduce unchanged copies at the same fitting mass.
    controls = []
    for task in ("protocol", "replay"):
        names = list(dict.fromkeys(r["model"] for r in original if r["task"] == task and " | Repeat x8 | share=0.5" in r["model"]))
        for name in names:
            repeated = extract(original, task, name)
            real = extract(original, task, name.replace(" | Repeat x8 | ", " | Real only | "))
            gap = max(abs(repeated[k] - real[k]) for k in real)
            assert gap < 1e-10
            controls.append({"task": task, "model": name.split(" | ")[0], "maximum_prediction_gap": gap})
    write_rows(destination / "all_family_duplicate_controls.csv", controls)
    write_json(destination / "verification.json", {"passed": True, "timestamp_local": datetime.now().astimezone().isoformat(),
        "source_files": {str(p): sha256(p) for p in (Path(__file__), HERE / "results/capacity_verified/calibration_checkpoint.json")},
        "input_hashes": inputs, "comparisons": len(bounds), "analytic_bound_dense_grid_checks": len(rows),
        "all_family_duplicate_controls": len(controls), "temperature_scores": len(scores),
        "protected_files_byte_identical": check_protected(),
        "limits": "Trace bounds hold predictions fixed; they are neither probability intervals nor refits under measurement error. Original scored targets were never replaced."})
    print(json.dumps(bounds, indent=2))
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
