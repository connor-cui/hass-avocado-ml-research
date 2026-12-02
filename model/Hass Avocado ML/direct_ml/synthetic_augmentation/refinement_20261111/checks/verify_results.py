"""Independently check saved scores, fitted models, training manifests, and source protection."""

import argparse
import ast
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from experiment import (check_originals, generate_arm, lock_state, pipeline, training_weights)
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from learners import TARGET, group_names
from train import without
from build_data import sha256


def load(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    out = HERE / "results" / args.run
    config, primary, _, hashes = pipeline.read_inputs(args.audit_dir)
    rows = load(out / "predictions.csv")
    macro = load(out / "metrics/macro.csv")
    groups = defaultdict(list)
    keys = ("scope", "task", "model", "scenario", "role")
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    # Average per-fold/barrel scores; training observations repeat in several outer folds.
    for score in macro:
        group = groups[tuple(score[k] for k in keys)]
        by_barrel = defaultdict(list)
        for row in group:
            by_barrel[row["fold"], row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
        statistics = {"macro_mae": lambda e: np.mean(np.abs(e)),
                      "macro_rmse": lambda e: np.sqrt(np.mean(np.square(e))),
                      "macro_bias": lambda e: np.mean(e)}
        for field, statistic in statistics.items():
            np.testing.assert_allclose(float(score[field]), np.mean([statistic(e) for e in by_barrel.values()]),
                                       atol=1e-14, rtol=1e-13)
        if score["role"] == "test":
            assert len(group) == 30 and len(by_barrel) == 5
            assert {r["observation_id"] for r in group} == {r["observation_id"] for r in primary}

    checked, repeated = 0, 0
    tuning = json.loads((out / "tuning.json").read_bytes())
    with threadpool_limits(limits=1):
        for item in tuning:
            if "selection_policy" in item:
                continue
            task, held, name, method = [item[k] for k in ("task", "outer_test_barrel", "model", "method")]
            real, test = without(primary, (held,))
            label = f"{name} | {method}"
            path = out / "models" / f"{task}_{held}_{pipeline.slug(name)}_{pipeline.slug(method)}.joblib"
            model = joblib.load(path)
            # Restoring tree arrays can change their object hash. Check stored predictions and repeatability instead.
            np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(test)[0])
            saved = {r["observation_id"]: float(r["predicted"]) for r in rows
                     if r["task"] == task and r["model"] == label and r["fold"] == held and r["role"] == "test"}
            np.testing.assert_allclose(model.predict(test)[0], [saved[r["observation_id"]] for r in test],
                                       atol=1e-14, rtol=1e-13)
            assert item["training_barrels"] == group_names(real) and held not in item["training_barrels"]
            best = min(item["inner_trials"], key=lambda trial: round(trial["macro_mae"], 12))
            assert best["settings"] == item["selected"]
            for trial in item["inner_trials"]:
                np.testing.assert_allclose(trial["macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), rtol=1e-13)
            if held == "T03" and method == "Gaussian 5% x8 (10% weight)":
                copies = generate_arm(real, task, method)
                refit = pipeline.fit_augmented(real, copies, pipeline.model_bank(config, task)[name], item["selected"], config)
                np.testing.assert_array_equal(refit.predict(test)[0], model.predict(test)[0])
                repeated += 1
            checked += 1

    # A simpler generator must reproduce every old common-arm prediction.
    old = load(HERE.parent / "results/verified/predictions.csv")
    row_keys = (*keys, "fold", "barrel", "observation_id")
    current = {tuple(r[k] for k in row_keys): r for r in rows}
    comparisons = 0
    for row in old:
        if row["scope"] == "selection":
            continue
        second = current[tuple(row[k] for k in row_keys)]
        for field in ("observed", "predicted", "raw_prediction"):
            np.testing.assert_allclose(float(second[field]), float(row[field]), atol=1e-13, rtol=1e-12)
        comparisons += 1

    exports = load(out / "data/synthetic_training.csv") + load(out / "data/low_weight_training.csv")
    by_arm = defaultdict(list)
    for row in exports:
        by_arm[row["task"], row["outer_test_barrel"], row["augmentation_method"],
               bool(row.get("synthetic_weight_share"))].append(row)
    manifests = load(out / "data/parent_manifest.csv")
    for manifest in manifests:
        outer, inner = manifest["outer_test_barrel"], manifest["inner_validation_barrel"]
        real, _ = without(primary, (outer, inner) if inner else (outer,))
        copies = generate_arm(real, manifest["task"], manifest["method"])
        fresh = pipeline.parent_manifest(real, copies, manifest["task"], manifest["method"], outer, inner)
        assert manifest["synthetic_sha256"] == fresh["synthetic_sha256"]
        for field in ("real_training_rows", "synthetic_training_rows", "total_training_rows", "real_weight", "synthetic_weight"):
            np.testing.assert_allclose(float(manifest[field]), fresh[field], atol=1e-13, rtol=1e-13)
        if not inner and copies:
            share = "synthetic_weight_share" in copies[0]
            base = manifest["method"].removesuffix(" (10% weight)")
            saved = by_arm[manifest["task"], outer, base, share]
            assert len(saved) == len(copies)
            for row, fresh, weight in zip(saved, copies, training_weights(real, copies)[len(real):], strict=True):
                assert row["synthetic_id"] == fresh["synthetic_id"]
                assert row["parent_observation_id"] == fresh["parent_observation_id"]
                np.testing.assert_allclose([float(row["storage_day"]), float(row[TARGET]), float(row["training_weight"])],
                                           [fresh["storage_day"], fresh[TARGET], weight], atol=1e-14, rtol=1e-13)

    original = json.loads((HERE / "source_copy/Gaussian_Noise_WT.ipynb").read_bytes())
    refined = json.loads((HERE / "wt/Gaussian_Noise_WT.ipynb").read_bytes())
    for i, cell in enumerate(original["cells"]):
        if cell["cell_type"] == "markdown" or i in (5, 6, 8, 10):
            assert cell["source"] == refined["cells"][i]["source"]
    def strings(notebook):
        return {n.value for n in ast.walk(ast.parse("".join(notebook["cells"][1]["source"])))
                if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    assert strings(refined) - strings(original) == {
        "model/Hass Avocado ML/direct_ml/synthetic_augmentation/refinement_20261111/wt"}
    assert strings(original) - strings(refined) == {"WT_synthetic_data"}
    embedded = next(n for n in ast.parse("".join(refined["cells"][1]["source"])).body
                    if isinstance(n, ast.FunctionDef) and n.name == "gaussian_values")
    shared = next(n for n in ast.parse((HERE / "gaussian_kernel.py").read_text()).body if isinstance(n, ast.FunctionDef))
    assert ast.dump(embedded) == ast.dump(shared)
    assert json.loads((HERE / "gates.json").read_bytes())["locked"] == lock_state(hashes)
    result = {"passed": True, "saved_models_reopened": checked, "seeded_refits_exact": repeated,
              "historical_prediction_rows_reproduced": comparisons, "training_manifests_recomputed": len(manifests),
              "all_exported_synthetic_rows_recomputed": len(exports), "metric_rows_recomputed": len(macro),
              "protected_files_byte_identical": check_originals(), "markdown_and_plot_code_unchanged": True,
              "shared_WT_Hass_function_AST_equal": True, "all_test_arms_same_30_real_observation_ids": True,
              "validation_gate_still_matches": True, "verification_script_sha256": sha256(Path(__file__))}
    (out / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
