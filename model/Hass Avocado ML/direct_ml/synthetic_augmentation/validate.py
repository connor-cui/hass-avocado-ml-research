"""Run three preflight stages. Full training requires all three recorded passes."""

import argparse
from collections import defaultdict
from datetime import datetime
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from run import (DIRECT, GATES, HERE, augmentation_partitions, fit_augmented, lock_state, model_bank,
                 parent_manifest, read_inputs, tune, write_json)

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from augmentation import BASE_SEED, GAUSSIAN, METHODS, bracketed_peak, generate, training_weights, wt_draws
from build_data import read_csv, sha256
from inventory import copy_provenance, inventory
from learners import TARGET, group_names, group_weights
from train import audit_future_gas, without


def physical_and_data(primary):
    assert len(primary) == len({r["observation_id"] for r in primary}) == 30
    assert len(group_names(primary)) == 5 and len({r["harvest"] for r in primary}) == 1
    assert {r["barrel"]: sum(q["barrel"] == r["barrel"] for q in primary) for r in primary} == {
        "T02": 6, "T03": 6, "T05": 6, "T06": 5, "T08": 7}
    assert all(r["storage_day"] == r["source_day"] and r["assay_temperature_C"] == r["temperature_C"]
               and r["gas_last_source_day"] <= r["storage_day"] and r["unit"] == "nmol/kg/s" for r in primary)
    source = {r["observation_id"]: r for r in primary}
    catalog = inventory()
    copies = copy_provenance(HERE)
    assert len(copies) == 3 and len([r for r in catalog if r["status"] == "directly eligible"]) == 1
    count = 0
    for held in group_names(primary):
        training, _ = without(primary, (held,))
        for task, methods in METHODS.items():
            for method in methods:
                synthetic = generate(training, task, method)
                assert len({r["synthetic_id"] for r in synthetic}) == len(synthetic)
                by_curve = defaultdict(list)
                for row in synthetic:
                    parent = source[row["parent_observation_id"]]
                    assert row["barrel"] == row["parent_barrel"] == parent["barrel"] != held
                    assert all(row[k] == parent[k] for k in ("unit", "inlet_label_uL_L", "temperature_C", "time_origin"))
                    assert row["parent_emission"] == parent[TARGET] and row["parent_day"] == parent["storage_day"]
                    assert row[TARGET] >= 0 and np.isfinite(row[TARGET])
                    if method in ("Timing", "Combined"):
                        assert task == "protocol" and row["barrel"] in ("T02", "T03")
                        assert row["outlet_last_uL_L"] is None and row["v0_causal_nmol_kg_s"] is None
                        assert row["storage_day"] == row["parent_day"] * row["time_scale"]
                    if method in GAUSSIAN:
                        assert row["seed"] == BASE_SEED + int(row["barrel"][1:])
                        assert parent[TARGET] != 0 or row[TARGET] == 0
                    if method == "Mechanistic":
                        assert row["data_origin"] == "mechanistic_simulation"
                    by_curve[row["barrel"], row["replicate"]].append(row)
                for (barrel, _), rows in by_curve.items():
                    real = [r for r in training if r["barrel"] == barrel]
                    days = np.array([r["storage_day"] for r in rows])
                    assert min(r["storage_day"] for r in real) <= min(days) <= max(days) <= max(r["storage_day"] for r in real)
                    assert np.all(np.diff(days) > 0)
                    if method in ("Timing", "Combined"):
                        assert bracketed_peak(days, np.array([r[TARGET] for r in rows])) is not None
                weights = training_weights(training, synthetic)
                grouped = defaultdict(float)
                for row, weight in zip(training + synthetic, weights, strict=True):
                    grouped[row["observation_id"]] += weight
                for row, weight in zip(training, group_weights(training), strict=True):
                    np.testing.assert_allclose(grouped[row["observation_id"]], weight, rtol=1e-13)
                count += len(synthetic)
    try:
        generate([dict(primary[0], unit="µL/kg/h")], "protocol", "Amplitude")
    except ValueError:
        pass
    else:
        raise AssertionError("Incompatible units passed the adapter.")
    np.testing.assert_array_equal(wt_draws(np.zeros(4), .05, BASE_SEED), np.zeros(4))
    return [f"Matched 30 native-unit real observations and 90 reference predictions, in five barrels from one harvest.",
            f"Verified three literal notebook copies and cataloged {len(catalog)} table or source entries.",
            f"Checked {count:,} generated rows for parent links, finite nonnegative values, and native units.",
            "Checked monotonic warm timing copies and unchanged observation support. Cool curves were excluded from timing.",
            "Checked every parent's total training weight and rejection of mismatched units."]


def leakage(primary, config):
    checks = 0
    for held in group_names(primary):
        training, test = without(primary, (held,))
        poisoned = [dict(r, **{TARGET: 100 + i}) if r["barrel"] == held else r for i, r in enumerate(primary)]
        second_training, second_test = without(poisoned, (held,))
        for task, methods in METHODS.items():
            spec = model_bank(config, task)["Ridge"]
            for method in methods:
                synthetic, inner = augmentation_partitions(training, task, method)
                repeated, second_inner = augmentation_partitions(second_training, task, method)
                assert synthetic == repeated and inner == second_inner
                assert all(r["parent_barrel"] != held for r in synthetic)
                for inner_held, (real, copies, validation) in inner.items():
                    assert {r["barrel"] for r in validation} == {inner_held}
                    assert inner_held not in group_names(real) and held not in group_names(real)
                    assert all(r["parent_barrel"] not in (held, inner_held) for r in copies)
                first, a, _ = tune(training, synthetic, inner, spec, config)
                second, b, _ = tune(second_training, repeated, second_inner, spec, config)
                assert a == b and joblib.hash(first) == joblib.hash(second)
                np.testing.assert_array_equal(first.predict(test)[0], second.predict(second_test)[0])
                assert all(r[TARGET] != s[TARGET] for r, s in zip(test, second_test, strict=True))
                checks += 1
    assert audit_future_gas(primary) == 30
    return [f"Changed held-out targets in memory across {checks} method/task/fold Ridge pipeline checks.",
            "Augmented rows, inner tuning, fitted model fingerprints, and held-out predictions matched exactly.",
            "Checked the four inner validation partitions per outer fold. Each excludes its own parents and the outer barrel.",
            "Checked that all 30 replay feature rows are invariant to changes in gas markers after the assay."]


def repeat_and_smoke(primary, config):
    train, test = without(primary, ("T03",))
    legacy = read_csv(DIRECT / "results/verified/predictions/primary.csv") + read_csv(DIRECT / "results/verified/predictions/extended.csv")
    checks = 0
    for task in METHODS:
        synthetic, inner = augmentation_partitions(train, task, "Gaussian 5% x8")
        assert parent_manifest(train, synthetic, task, "Gaussian 5% x8", "T03", "") == parent_manifest(
            train, generate(train, task, "Gaussian 5% x8"), task, "Gaussian 5% x8", "T03", "")
        for name, spec in model_bank(config, task).items():
            settings = spec["grid"][0]
            first = fit_augmented(train, synthetic, spec, settings, config)
            second = fit_augmented(train, generate(train, task, "Gaussian 5% x8"), spec, settings, config)
            np.testing.assert_array_equal(first.predict(test)[0], second.predict(test)[0])
            assert joblib.hash(first) == joblib.hash(second)
            model, _, _ = tune(train, [], augmentation_partitions(train, task, "Real only")[1], spec, config)
            prior = {r["observation_id"]: float(r["predicted"]) for r in legacy if r["role"] == "test"
                     and r["task"] == task and r["model"] == name and r["barrel"] == "T03"
                     and r["scope"] in ("primary", "ablation")}
            np.testing.assert_allclose(model.predict(test)[0], [prior[r["observation_id"]] for r in test], atol=1e-12, rtol=1e-12)
            assert inner
            checks += 1
    with TemporaryDirectory(dir=HERE) as scratch:
        folder = Path(scratch)
        os.environ["MPLCONFIGDIR"] = scratch
        from plots import training_examples
        fixture = [dict(r, task="protocol", outer_test_barrel="T03") for m in ("Combined", "Gaussian 5% x8", "Amplitude", "Timing")
                   for r in generate(train, "protocol", m)]
        training_examples(train, fixture, folder)
        image = folder / "A-D_training_curves.png"
        checksum = sha256(image)
        training_examples(train, fixture, folder)
        assert sha256(image) == checksum
        artifact = folder / "smoke.joblib"
        joblib.dump(first, artifact)
        np.testing.assert_array_equal(joblib.load(artifact).predict(test)[0], first.predict(test)[0])
    return [f"Trained and repeated {checks} task/model smoke fits on one fold, including Random Forest and XGBoost.",
            "Matched saved real-only direct predictions on T03 and reproduced the Gaussian training manifest.",
            "Reopened a fitted model and reproduced a training-curve plot byte for byte in a temporary folder.",
            f"The runnable Python is {sys.executable}. Verified source code and inputs are pinned in gates.json."]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--stage", type=int, choices=(1, 2, 3), required=True)
    args = parser.parse_args()
    config, primary, _, hashes = read_inputs(args.audit_dir)
    lock = lock_state(hashes)
    before = list(range(1, args.stage))
    if before:
        state = json.loads(GATES.read_bytes())
        if state["passed"] != before or state["locked"] != lock:
            raise SystemExit("Earlier stage results or locked inputs differ. Start at stage 1.")
    functions = {1: lambda: physical_and_data(primary), 2: lambda: leakage(primary, config),
                 3: lambda: repeat_and_smoke(primary, config)}
    with threadpool_limits(limits=1):
        checks = functions[args.stage]()
    GATES.parent.mkdir(exist_ok=True)
    report = GATES.parent / f"audit_{args.stage}.md"
    body = [f"# Validation stage {args.stage}", "", f"Passed at {datetime.now().astimezone().isoformat()}.", "",
            *[f"- {check}" for check in checks]]
    report.write_text("\n".join(body) + "\n", encoding="utf-8")
    write_json(GATES, {"passed": [*before, args.stage], "locked": lock})
    print("\n".join(body))


if __name__ == "__main__":
    main()
