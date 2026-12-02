"""Independent re-verification and adversarial leakage tests for a completed run.

Checks are executed, not inferred from partition labels:
 1. every saved model is reopened (hash-checked) and re-predicts the saved values from target-free rows;
 2. post-hoc poisoning: replacing held-out targets by 1000 leaves predictions unchanged;
 3. PRE-TRAINING poisoning: held-out targets are corrupted BEFORE splitting, caches are cleared and
    every full-dataset loader is disabled; refitting (calibration, synthetic generation, nested
    hyperparameter selection, estimator fit) must give identical selections and predictions;
 4. synthetic descendants are regenerated and must match the saved training matrix and weights;
 5. inner manifests contain only outer-training, non-inner-validation observations;
 6. protocol models are invariant to every measured-gas field (no future chamber information);
 7. initialized predictions are invariant to post-window (future) targets;
 8. unchanged-copy (S1) controls reproduce real-only fits, and M3 reproduces M2 under Ridge;
 9. a replay look-ahead diagnostic quantifies the mechanism's use of the next gas reading.
"""

from __future__ import annotations

import copy
import gzip
import json
from collections import defaultdict
from contextlib import ExitStack
from unittest.mock import patch

from . import model_adapters as legacy  # must precede joblib/threadpoolctl (.deps path)
import joblib
import numpy as np

from .common import StageError, read_json, read_rows, sha256, write_json

GAS_FIELDS = ("outlet_last_uL_L", "outlet_integral_uL_L_day", "outlet_log1p", "gas_last_source_day",
              "v0_causal_nmol_kg_s")


def _typed(rows):
    for r in rows:
        for k in ("observed", "prediction", "day", "predicted_shape", "predicted_scale"):
            if k in r:
                r[k] = float(r[k]) if r[k] not in ("", None) else None
    return rows


LOADER_NAMES = ("load_data", "build", "observation_rows", "load_sources", "observations", "read_csv", "read_table",
                 "read_rows", "verified_histories")


def _no_full_data_access():
    """Make any attempt to reload data fail loudly while a model is fitted.

    * Every module-level binding (in every loaded module) of every data-loading function object is
      replaced, found by object identity, so `from x import load_data` aliases are covered too.
    * builtins/io `open` refuse every file, so fitting cannot read any data file from disk.
    (Chamber histories are read once at import time; they contain gas readings, not emission targets.)
    """
    import builtins
    import io
    import sys

    def refuse(*args, **kwargs):
        raise AssertionError("A fitting routine attempted to load data or open a file (possible leakage)")

    targets = set()
    for module in list(sys.modules.values()):
        for name in LOADER_NAMES:
            obj = getattr(module, name, None)
            if callable(obj) and getattr(obj, "__module__", "") in sys.modules and \
                    "Hass Avocado ML" in str(getattr(sys.modules[obj.__module__], "__file__", "")):
                targets.add(id(obj))
    stack = ExitStack()
    patched = 0
    for module in list(sys.modules.values()):
        try:
            items = list(vars(module).items())
        except TypeError:
            continue
        for name, obj in items:
            if id(obj) in targets:
                stack.enter_context(patch.object(module, name, refuse))
                patched += 1
    stack.enter_context(patch.object(builtins, "open", refuse))
    stack.enter_context(patch.object(io, "open", refuse))
    stack.patched = patched
    return stack


def _scan_globals_for_targets(held_ids) -> int:
    """Count module-level objects (depth <= 3) in historical modules that hold a held-out observation id."""
    import sys
    hits = 0

    def visit(obj, depth):
        nonlocal hits
        if depth > 3:
            return
        if isinstance(obj, dict):
            if obj.get("observation_id") in held_ids and TARGET in obj:
                hits += 1
                return
            for v in list(obj.values())[:2000]:
                visit(v, depth + 1)
        elif isinstance(obj, (list, tuple)):
            for v in list(obj)[:2000]:
                visit(v, depth + 1)

    for module in list(sys.modules.values()):
        if "Hass Avocado ML" in str(getattr(module, "__file__", "")):
            for value in list(vars(module).values()):
                visit(value, 0)
    return hits


TARGET = legacy.TARGET


def verify(run_dir, primary, profile) -> dict:
    logs = read_json(run_dir / "models" / "outer_models.json")
    predictions = _typed(read_rows(run_dir / "predictions" / "predictions.csv"))
    training = read_rows(run_dir / "synthetic" / "training_rows.csv.gz")
    by_key = defaultdict(list)
    for r in predictions:
        by_key[(r["scope"], r["fold"], r["task"], r["model"], r["arm"])].append(r)
    train_by_key = defaultdict(list)
    for r in training:
        train_by_key[(r["scope"], r["fold"], r["task"], r["model"], r["arm"])].append(r)
    counts = defaultdict(int)
    controls = {}
    for log in logs:
        key = (log["scope"], log["fold"], log["task"], log["model"], log["arm"])
        model_path = run_dir / log["path"]  # run-relative (absolute paths from older runs still resolve)
        if not model_path.resolve().is_relative_to(run_dir.resolve()):
            raise StageError(f"Model path points outside this run: {log['path']}")
        if sha256(model_path) != log["sha256"]:
            raise StageError(f"Saved model changed: {log['path']}")
        fitted = joblib.load(model_path)
        real, test = legacy.split(primary, log["held_groups"])
        if [r["observation_id"] for r in real] != log["training_ids"]:
            raise StageError(f"Training IDs differ for {key}")
        if set(log["training_groups"]) & set(log["held_groups"]):
            raise StageError(f"Correlated barrel crosses the boundary in {key}")
        values = fitted.predict(legacy.blind(test))
        own = by_key[key]
        if [r["observation_id"] for r in own] != [r["observation_id"] for r in test]:
            raise StageError(f"Saved predictions do not match held-out IDs for {key}")
        np.testing.assert_array_equal(values, [r["prediction"] for r in own])
        np.testing.assert_array_equal([r["observed"] for r in own], [r[legacy.TARGET] for r in test])
        np.testing.assert_array_equal(values, fitted.predict([dict(r, **{legacy.TARGET: 1000.0}) for r in test]))
        counts["models_reopened"] += 1
        counts["posthoc_poisoned_predictions"] += len(test)
        # 4. Regenerate synthetic descendants and compare with the saved training matrix.
        saved = train_by_key[key]
        if log["model"] in ("M2", "M3", "M4"):
            fit = log["fit"]
            copies, weights, ancestors = legacy.generate(real, log["task"], fit["method"], fit["share"])
            if len(saved) != len(real) + len(copies):
                raise StageError(f"Training-matrix size differs for {key}")
            np.testing.assert_allclose([float(r["target_nmol_kg_s"]) for r in saved],
                                       [r[legacy.TARGET] for r in real + copies], rtol=0, atol=1e-12)
            np.testing.assert_allclose([float(r["sample_weight"]) for r in saved], weights, rtol=0, atol=1e-12)
            if fit["actual_estimator_fit_calls"][-1]["rows"] != len(real) + len(copies) or \
                    not fit["actual_estimator_fit_calls"][-1]["sample_weight_supplied"]:
                raise StageError(f"Estimator did not receive the weighted synthetic matrix for {key}")
            forbidden = {r["observation_id"] for r in test}
            if forbidden & {r["parent_observation_id"] for r in copies} or forbidden & set(ancestors):
                raise StageError(f"Test lineage reached training for {key}")
            counts["synthetic_rows_regenerated"] += len(copies)
            counts["estimator_row_occurrences"] += len(real) + len(copies)
            controls[key] = values
        # 6. Protocol models must ignore every measured-gas field.
        if log["task"] == "protocol":
            gassed = [dict(r, **{k: 999.0 for k in GAS_FIELDS}, gas_scenario="poisoned") for r in legacy.blind(test)]
            try:
                np.testing.assert_array_equal(values, fitted.predict(gassed))
            except AssertionError as error:
                raise StageError(f"Protocol model used measured gas fields: {key}") from error
            counts["protocol_gas_invariance_checks"] += 1
            # 7. Initialized predictions ignore post-window targets.
            for barrel in legacy.group_names(test):
                group = [r for r in test if r["barrel"] == barrel]
                for window in profile["initialization_windows"]:
                    s1, v1, rec = legacy.initialized_prediction(fitted, group, window)
                    if not rec["eligible"]:
                        continue
                    poisoned = [dict(r, **{legacy.TARGET: 1000.0}) if r["storage_day"] > window else r for r in group]
                    s2, v2, _ = legacy.initialized_prediction(fitted, poisoned, window)
                    np.testing.assert_array_equal(v1, v2)
                    counts["initialized_future_target_poisoning_checks"] += 1
    # 8. Copy-control and global-scale equivalences.
    for (scope, fold, task, model, arm), values in controls.items():
        if arm.startswith("S1_") and (scope, fold, task, model, "S0") in controls:
            np.testing.assert_allclose(values, controls[scope, fold, task, model, "S0"], rtol=1e-11, atol=1e-11)
            counts["unchanged_copy_controls"] += 1
        if model == "M3" and (scope, fold, task, "M2", arm) in controls:
            np.testing.assert_allclose(values, controls[scope, fold, task, "M2", arm], rtol=1e-11, atol=1e-11)
            counts["global_scale_equivalences"] += 1
    # 5. Inner manifests.
    with gzip.open(run_dir / "audits" / "inner_training_manifests.json.gz", "rt", encoding="utf-8") as stream:
        inner = json.load(stream)
    outer_held = {(l["scope"], l["fold"], l["task"], l["model"], l["arm"]): l["held_groups"] for l in logs}
    for record in inner:
        held = outer_held[(record["scope"], record["fold"], record["task"], record["model"], record["arm"])]
        allowed = {r["observation_id"] for r in primary if r["barrel"] not in set(held) | {record["inner_held"]}}
        if set(record["training_ids"]) != allowed or not set(record["generator_calibration_ids"]) <= allowed:
            raise StageError("Inner training/calibration used outer-test or inner-validation rows")
        if record["actual_estimator_fit_calls"][-1]["rows"] != record["real_rows"] + record["synthetic_rows"]:
            raise StageError("Inner estimator did not receive its synthetic rows")
        counts["inner_manifests_checked"] += 1
    poison = pretraining_poisoning(primary, logs, by_key, profile)
    from .isolated_fit import isolation_test
    isolation = isolation_test(run_dir, primary, logs, by_key)
    lookahead = replay_lookahead(primary)
    return dict(passed=True, **dict(counts), pretraining_poisoning=poison, process_isolation=isolation,
                replay_lookahead=lookahead,
                interface_check_note=("posthoc_poisoned_predictions and initialized_future_target_poisoning_checks are "
                                      "interface checks: they pass by construction when prediction never reads targets. "
                                      "The substantive isolation evidence is pretraining_poisoning, lineage "
                                      "regeneration, inner-manifest membership and protocol gas invariance."),
                limits=["Same-study development evidence only; the published parameters were source-informed by "
                        "this harvest.", "Post-hoc and pre-training poisoning prove software isolation, not "
                        "biological generalization."])


POISON_CASES = (("protocol", "M1", "S0"), ("protocol", "M2", "S2_inner_selected"), ("protocol", "M4", "S2_inner_selected"),
                ("replay", "M1", "S0"), ("replay", "M2", "S3_share_0.8"), ("replay", "M4", "S2_inner_selected"))


def pretraining_poisoning(primary, logs, by_key, profile) -> dict:
    """Corrupt held-out targets BEFORE the split and refit with caches cleared and loaders disabled."""
    rng = np.random.default_rng(20261115)
    checked, details, patched, global_hits = 0, [], 0, 0
    arms = {a["name"]: a for t in ("protocol", "replay") for a in legacy.options(t)}
    arms["S0"] = dict(name="S0", method="Real only", share=0.0)
    # Coverage: every configuration of the first outer fold, plus the six key cases on every selected fold.
    first_fold = logs[0]["fold"] if logs else None
    for log in logs:
        every_config = log["fold"] == first_fold
        if (log["task"], log["model"], log["arm"]) not in POISON_CASES and not every_config:
            continue
        if profile["leakage_poison_folds"] != "all" and log["fold"] not in profile["leakage_poison_folds"] \
                and not every_config:
            continue
        held = set(log["held_groups"])
        poisoned = copy.deepcopy(primary)
        for r in poisoned:
            if r["barrel"] in held:
                r[legacy.TARGET] = float(rng.uniform(50, 5000))
        legacy.clear_caches()
        global_hits += _scan_globals_for_targets({r["observation_id"] for r in primary if r["barrel"] in held})
        real, test = legacy.split(poisoned, held)
        with _no_full_data_access() as guard_stack:
            patched = max(patched, guard_stack.patched)
            fitted, evidence, copies, weights, _ = legacy.fit(real, log["task"], log["model"], arms[log["arm"]])
        values = fitted.predict(legacy.blind(test))
        saved = [r["prediction"] for r in by_key[(log["scope"], log["fold"], log["task"], log["model"], log["arm"])]]
        np.testing.assert_allclose(values, saved, rtol=0, atol=1e-12)
        if json.dumps(evidence.get("selected"), sort_keys=True, default=str) != \
                json.dumps(log["fit"].get("selected"), sort_keys=True, default=str):
            raise StageError(f"Hyperparameter selection changed under test-target poisoning: {log['fold']}")
        checked += 1
        details.append(dict(scope=log["scope"], fold=log["fold"], task=log["task"], model=log["model"], arm=log["arm"],
                            synthetic_rows=len(copies), identical_predictions=True, identical_selection=True))
    legacy.clear_caches()
    if global_hits:
        raise StageError(f"Held-out target rows found in module-level state ({global_hits} objects)")
    return dict(refits=checked, cases=details, passed=True, loader_bindings_disabled=patched,
                file_open_blocked_during_fit=True, module_global_target_rows_found=global_hits,
                coverage=f"all configurations of fold {first_fold} plus {len(POISON_CASES)} key cases per fold",
                method="Held-out targets replaced by U(50, 5000) before splitting; generation/calibration caches "
                       "cleared; module globals scanned for held-out rows; every binding of every data-loading "
                       "function disabled and all file opening blocked during fitting.",
                limit="Fitting receives only training rows, so this proves the absence of hidden data paths "
                      "(reloads, files, module state, caches); it does not test biological generalization.")


def replay_lookahead(primary) -> dict:
    """Quantify how much the replay mechanism depends on the gas reading AFTER the assay day."""
    histories = legacy.verified_histories()
    full, causal = [], []
    for r in primary:
        full.append(legacy.mechanism_prediction(r, legacy.PUBLISHED, "replay", histories, causal=False))
        causal.append(legacy.mechanism_prediction(r, legacy.PUBLISHED, "replay", histories, causal=True))
    full, causal = np.array(full), np.array(causal)
    observed = np.array([r[legacy.TARGET] for r in primary])
    groups = sorted({r["barrel"] for r in primary})
    mae = lambda v: float(np.mean([np.mean(abs(v[[i for i, r in enumerate(primary) if r["barrel"] == g]] -
                                                observed[[i for i, r in enumerate(primary) if r["barrel"] == g]]))
                                   for g in groups]))
    return dict(max_abs_prediction_difference=float(np.max(abs(full - causal))),
                equal_barrel_mae_full_history=mae(full), equal_barrel_mae_causal_prefix=mae(causal), rows=len(primary),
                interpretation="Replay interpolates linearly to the next measured gas reading; the causal variant holds "
                               "the last reading. Both are retrospective replay, not forecasting.")
