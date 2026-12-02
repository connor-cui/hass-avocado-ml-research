"""Recompute saved scores and reopen every fitted model without retraining the benchmark."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
from common import AUDIT, TARGET, check_protected, code_hashes, load_data, sha256, without, write_json
from fit_models import barrel_scales, features
from workflow import fingerprint, manifest, partitions
import joblib
import numpy as np


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify(output, audit=AUDIT):
    primary, _, _, _, inputs, _ = load_data(audit)
    execution = json.loads((output / "execution.json").read_bytes())
    if execution["phase"] == "final":
        assert execution["source_hashes"] == {**inputs, **code_hashes()}
    rows, metrics = table(output / "predictions.csv"), table(output / "macro.csv")
    keys = ("scope", "task", "model", "scenario", "role")
    grouped = defaultdict(list)
    for row in rows:
        grouped[tuple(row[k] for k in keys)].append(row)
    for metric in metrics:
        points = grouped[tuple(metric[k] for k in keys)]
        by_barrel = defaultdict(list)
        for row in points:
            by_barrel[row["fold"], row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
        for field, calculate in (("mae", lambda v: np.mean(np.abs(v))),
                                  ("rmse", lambda v: np.sqrt(np.mean(np.square(v)))),
                                  ("bias", lambda v: np.mean(v))):
            errors = np.array([float(r["predicted"]) - float(r["observed"]) for r in points])
            np.testing.assert_allclose(float(metric[field]), calculate(errors), atol=1e-13, rtol=1e-12)
            np.testing.assert_allclose(float(metric["macro_" + field]), np.mean([calculate(v) for v in by_barrel.values()]),
                                       atol=1e-13, rtol=1e-12)
        for field, flag in (("unseen_temperature", "temperature_seen"), ("unseen_inlet", "inlet_seen"),
                            ("unseen_pair", "condition_seen"), ("time_outside_training", "day_in_training_range"),
                            ("outlet_outside_training", "outlet_in_training_range")):
            assert int(metric[field]) == sum(r[flag] == "False" for r in points), (metric["model"], field)
        if metric["role"] == "test":
            assert len(points) == 30 and len(by_barrel) == 5
            assert {r["observation_id"] for r in points} == {r["observation_id"] for r in primary}
    logs = json.loads((output / "tuning.json").read_bytes())
    models = 0
    for log in logs:
        if "model_path" not in log:
            if execution["phase"] == "final" and log.get("selection_policy", "").startswith("Inner selected B"):
                assert not log["chosen_model"].startswith("B1 global")
            continue
        path = Path(log["model_path"])
        assert sha256(path) == log["model_sha256"]
        model = joblib.load(path)
        real, test = without(primary, (log["fold"],))
        assert log["fold"] not in log["training_barrels"]
        if model.training_scales:
            assert model.training_scales == barrel_scales(real, model.specification.get("scale_statistic", "max"))
        for role, source in (("test", test), ("fit", real)):
            saved = {r["observation_id"]: r for r in rows if r["task"] == log["task"] and r["fold"] == log["fold"]
                     and r["model"] == log["label"] and r["role"] == role and r["scope"] != "selection"}
            predicted = model.predict(source)[0]
            np.testing.assert_allclose(predicted, [float(saved[r["observation_id"]]["predicted"]) for r in source],
                                       atol=1e-13, rtol=1e-12)
            input_only = [{k: v for k, v in r.items() if k != TARGET} for r in source]
            np.testing.assert_array_equal(predicted, model.predict(input_only)[0])
            if role == "test":
                assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in source)
        best = min(log["trials"], key=lambda t: round(t["inner_macro_mae"], 12))
        assert best["settings"] == log["selected_settings"]
        for trial in log["trials"]:
            np.testing.assert_allclose(trial["inner_macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), atol=1e-14)
        models += 1
    manifests = json.loads((output / "training_manifests.json").read_bytes())
    seed_offset = json.loads((output / "checkpoint.json").read_bytes())["seed_offset"]
    for saved in manifests:
        held = (saved["outer_test_barrel"], saved["inner_validation_barrel"])
        real, _ = without(primary, held)
        from common import generate
        synthetic, weights = generate(real, saved["task"], saved["method"], share=saved["share"], seed_offset=seed_offset)
        repeated = manifest(real, synthetic, weights, saved["task"], saved["method"], saved["share"], *held)
        assert repeated == saved
    result = {"passed": True, "models_reopened": models, "metric_rows_recomputed": len(metrics),
              "training_manifests_regenerated": len(manifests), "test_observations_per_arm": 30,
              "all_saved_test_targets_match_frozen_observations": True, "prediction_works_without_response_column": True,
              "support_flags_recomputed": True, "protected_files_byte_identical": check_protected()}
    write_json(output / "verification.json", result)
    print(str(output.name) + ": " + json.dumps(result), flush=True)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--audit-dir", type=Path, default=AUDIT)
    args = parser.parse_args()
    verify(HERE / "results" / args.run, args.audit_dir)
