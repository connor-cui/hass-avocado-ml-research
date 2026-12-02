"""Verify the separate Eaks results on their original native-unit means."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
from common import TARGET, check_protected, generate, load_data, sha256, without, write_json, write_rows
from eaks_study import CONVERSION, load_eaks
from workflow import manifest
import joblib
import numpy as np


def read(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def verify(name="eaks_separate"):
    output = HERE / "results" / name
    source = [r for r in load_eaks() if r["include"]]
    rows, macro = read(output / "predictions.csv"), read(output / "macro.csv")
    actual = {r["observation_id"]: r for r in source}
    grouped = defaultdict(lambda: defaultdict(list))
    for row in rows:
        parent = actual[row["observation_id"]]
        assert float(row["observed"]) == parent["original_rate_uL_kg_h"] and row["unit"] == "µL/kg/h"
        assert row["fold"] not in row["training_series"].split(",")
        np.testing.assert_allclose(float(row["predicted"]) * CONVERSION, float(row["predicted_converted_nmol_kg_s"]),
                                   atol=1e-13, rtol=1e-13)
        grouped[row["model"]][row["fold"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        curves = grouped[score["model"]]
        assert len(curves) == 7 and sum(len(v) for v in curves.values()) == 68
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(abs(np.array(e))) for e in curves.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(e))) for e in curves.values()]), rtol=1e-12)
    logs = json.loads((output / "tuning.json").read_bytes())
    negative = []
    for log in logs:
        path = Path(log["path"])
        assert sha256(path) == log["sha256"]
        model = joblib.load(path)
        real, test = without(source, (log["fold"],))
        saved = {r["observation_id"]: float(r["predicted_converted_nmol_kg_s"]) for r in rows
                 if r["model"] == log["model"] and r["fold"] == log["fold"]}
        prediction = model.predict(test)[0]
        np.testing.assert_allclose(prediction, [saved[r["observation_id"]] for r in test], rtol=1e-12, atol=1e-13)
        hidden = [{k: v for k, v in r.items() if k not in (TARGET, "original_rate_uL_kg_h")} for r in test]
        np.testing.assert_array_equal(prediction, model.predict(hidden)[0])
        assert log["fold"] not in model.training_scales
        negative.append({"model": log["model"], "fold": log["fold"],
                         "negative_raw_predictions": int(sum(model.predict(test)[3] < 0))})
    manifests = json.loads((output / "manifests.json").read_bytes())
    from common import generate
    for saved in manifests:
        held = saved["outer_test_barrel"], saved["inner_validation_barrel"]
        real, _ = without(source, held)
        copies, weights = generate(real, "protocol", saved["method"], share=saved["share"])
        assert manifest(real, copies, weights, "protocol", saved["method"], saved["share"], *held) == saved
    # Positive unit changes must not drive a conclusion about normalization.
    from eaks_comparison import bank
    from fit_models import fit_approach
    _, _, _, _, _, config = load_data()
    real, test = without(source, (sorted({r["barrel"] for r in source})[0],))
    _, weights = generate(real, "protocol", "Real only")
    native = [dict(r, **{TARGET: r[TARGET] / CONVERSION}) for r in real]
    unit_checks = 0
    for name in ("A absolute / Ridge quadratic", "A absolute / Gaussian Process",
                 "B2 shape ridge / Ridge quadratic", "B2 shape ridge / Gaussian Process"):
        spec = bank(config)[name]
        settings = spec["grid"][0]
        converted_fit = fit_approach(real, [], weights, spec, settings, config["seed"])
        native_fit = fit_approach(native, [], weights, spec, settings, config["seed"])
        np.testing.assert_allclose(converted_fit.predict(test)[0] / CONVERSION, native_fit.predict(test)[0], rtol=2e-12, atol=2e-10)
        unit_checks += 1
    # Keep validation rerunnable; these are new audit outputs, not experimental inputs.
    output_file = output / "negative_raw_counts.json"
    write_json(output_file, negative)
    result = {"passed": True, "models_reopened": len(logs), "source_means_scored_per_model": 68,
              "condition_curves_per_model": 7, "native_units_verified": "µL/kg/h",
              "metrics_recomputed": len(macro), "manifests_regenerated": len(manifests),
              "native_vs_converted_fit_checks": unit_checks,
              "prediction_works_without_outcomes": True, "pressure_conversion_cancels_in_native_scores": True,
              "protected_files_byte_identical": check_protected()}
    write_json(output / "verification.json", result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="eaks_separate")
    args = parser.parse_args()
    verify(args.run)
