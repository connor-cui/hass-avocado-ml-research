"""Outer grouped evaluation: split -> training-only generation -> nested selection -> fit -> blind predict.

This reproduces the verified Phase 4 campaign (research_phase_4_2026_11_14/src/experiment.py)
with every output redirected into results/RUN_ID. The scientific calls are the original ones:
methods.fit (nested inner grouped validation, training-only calibration and generation, actual
weighted Ridge fits), phase3_methods.initialized_prediction and the unchanged mechanism.
Each outer fold is checkpointed so an interrupted run can resume without refitting finished folds.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from time import perf_counter

from . import model_adapters as legacy  # must precede joblib/threadpoolctl (.deps path)
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from .common import StageError, fingerprint, guard, sha256, write_json, write_rows
from .synthetic_training import lineage_rows, verify_lineage

S0 = dict(name="S0", method="Real only", share=0.0)


def cases_for(task: str, profile: dict):
    cases = [(m, S0) for m in ("M0", "M1") if m in profile["models"]]
    for arm in legacy.options(task):
        if profile["arms"] != "all" and arm["name"] not in profile["arms"]:
            continue
        cases += [(m, arm) for m in ("M2", "M3", "M4") if m in profile["models"]]
    return cases


def _score(fitted, rows, values, task_label, ctx, real, details=None):
    details = details or {}
    components = (None, None)
    if isinstance(fitted, legacy.LearnedModel):
        components = fitted.fitted.components(rows)
    return [dict(scope=ctx["scope"], fold=ctx["fold"], task=task_label, model=ctx["model"], arm=ctx["arm"],
                 barrel=r["barrel"], observation_id=r["observation_id"], day=r["storage_day"],
                 temperature_C=r["temperature_C"], unit="nmol/kg/s", observed=r[legacy.TARGET],
                 prediction=float(value), target_is_real=True,
                 predicted_shape=float(components[0][i]) if components[0] is not None else None,
                 predicted_scale=float(components[1][i]) * details.get("gain", 1.0) if components[1] is not None
                 else None, initialization_gain=details.get("gain"),
                 training_barrels=",".join(legacy.group_names(real)))
            for i, (r, value) in enumerate(zip(rows, values, strict=True))]


def run_fold(primary, scope, fold, held, profile, run_id, model_dir: Path, run_dir: Path):
    real, test = legacy.split(primary, held)
    hidden = legacy.blind(test)
    out = dict(predictions=[], logs=[], manifests=[], training=[], prefixes=[], generation=[])
    for task in profile["tasks"]:
        for model_name, arm in cases_for(task, profile):
            ctx = dict(scope=scope, fold=fold, task=task, model=model_name, arm=arm["name"])
            fitted, evidence, copies, weights, inner = legacy.fit(real, task, model_name, arm)
            ancestors = evidence.get("generator_calibration_ids", [])
            lineage = verify_lineage(real, test, copies, np.asarray(weights), ancestors)
            path = guard(model_dir / f"{scope}_{fold}_{task}_{model_name}_{arm['name']}.joblib")
            joblib.dump(fitted, path)
            values = fitted.predict(hidden)
            np.testing.assert_array_equal(values, joblib.load(path).predict(hidden))
            if not (np.isfinite(values).all() and np.all(values >= 0)):
                raise StageError(f"Nonphysical prediction in {ctx}")
            out["predictions"] += _score(fitted, test, values, task, ctx, real)
            if task == "protocol" and "initialized" in profile["extra_tasks"]:
                for barrel in legacy.group_names(test):
                    own = [r for r in test if r["barrel"] == barrel]
                    for window in profile["initialization_windows"]:
                        suffix, initialized, record = legacy.initialized_prediction(fitted, own, window)
                        out["prefixes"].append(dict(record, **ctx, barrel=barrel, window=window))
                        if record["eligible"]:
                            if not (np.isfinite(initialized).all() and np.all(np.asarray(initialized) >= 0)):
                                raise StageError(f"Nonphysical initialized prediction in {ctx} barrel {barrel}")
                            out["predictions"] += _score(fitted, suffix, fitted.predict(suffix),
                                                         f"protocol_after_{window:g}d", ctx, real)
                            out["predictions"] += _score(fitted, suffix, initialized, f"initialized_{window:g}d",
                                                         ctx, real, record)
            out["manifests"] += [dict(ctx, **m) for m in inner]
            out["training"] += lineage_rows(real, copies, np.asarray(weights), ancestors, ctx, run_id)
            out["generation"].append(dict(ctx, method=evidence.get("method", arm["method"]),
                                          selected=json.dumps(evidence.get("selected"), default=str),
                                          **lineage))
            out["logs"].append(dict(ctx, path=path.relative_to(run_dir).as_posix(), sha256=sha256(path),
                                    training_ids=[r["observation_id"] for r in real],
                                    training_groups=legacy.group_names(real), held_groups=list(held), fit=evidence))
    return out


def run_training(run_dir: Path, primary, profile: dict, run_id: str, code_hash: str) -> dict:
    model_dir = run_dir / "models" / "outer"
    model_dir.mkdir(parents=True, exist_ok=True)
    checkpoints = run_dir / "checkpoints"
    checkpoints.mkdir(exist_ok=True)
    selected = [f for f in legacy.folds(primary) if f[1] in profile["folds"] or profile["folds"] == "all"]
    merged = dict(predictions=[], logs=[], manifests=[], training=[], prefixes=[], generation=[])
    started, resumed = perf_counter(), []
    with threadpool_limits(limits=1):
        for scope, fold, held in selected:
            key = fingerprint([scope, fold, held, profile, code_hash, [(r["observation_id"], r[legacy.TARGET])
                                                                       for r in primary]])
            checkpoint = checkpoints / f"{scope}_{fold}.joblib"
            if checkpoint.exists():
                try:
                    saved = joblib.load(checkpoint)
                except Exception as error:  # truncated by a crash: refit this fold, keep the bad file for audit
                    print(f"  checkpoint {checkpoint.name} unreadable ({type(error).__name__}); refitting", flush=True)
                    checkpoint.rename(checkpoint.with_name(checkpoint.name + f".corrupt-{int(perf_counter() * 1e6)}"))
                    saved = dict(key=None, out=dict(logs=[]))
                if saved["key"] == key and all((run_dir / l["path"]).exists() and sha256(run_dir / l["path"]) == l["sha256"]
                                               for l in saved["out"]["logs"]):
                    resumed.append(f"{scope}/{fold}")
                    for k in merged:
                        merged[k] += saved["out"][k]
                    continue
            out = run_fold(primary, scope, fold, held, profile, run_id, model_dir, run_dir)
            partial = guard(checkpoint.with_name(checkpoint.name + ".partial"))
            joblib.dump(dict(key=key, out=out), partial)
            partial.replace(checkpoint)  # atomic: a crash leaves either the old or the complete new checkpoint
            for k in merged:
                merged[k] += out[k]
            print(f"  fold {scope}/{fold}: {len(out['logs'])} model configurations", flush=True)
    metrics, per_barrel = legacy.calculate(merged["predictions"])
    write_rows(run_dir / "predictions" / "predictions.csv", merged["predictions"])
    write_json(run_dir / "predictions" / "initialization.json", merged["prefixes"] or [{"note": "not run"}])
    write_rows(run_dir / "metrics" / "metrics.csv", metrics)
    write_rows(run_dir / "metrics" / "per_barrel.csv", per_barrel)
    write_rows(run_dir / "synthetic" / "training_rows.csv.gz", merged["training"], compress=True)
    write_rows(run_dir / "synthetic" / "generation_summary.csv", merged["generation"])
    write_json(run_dir / "models" / "outer_models.json", merged["logs"])
    path = guard(run_dir / "audits" / "inner_training_manifests.json.gz")
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        json.dump(merged["manifests"], stream, default=str)
    synthetic = sum(r["training_status"] == "synthetic" for r in merged["training"])
    return dict(model_configurations=len(merged["logs"]), scored_rows=len(merged["predictions"]),
                metric_rows=len(metrics), training_row_occurrences=len(merged["training"]),
                synthetic_training_row_occurrences=synthetic,
                emission_estimator_row_occurrences=sum(l["fit"]["actual_estimator_fit_calls"][-1]["rows"]
                                                       for l in merged["logs"] if l["model"] in ("M2", "M3", "M4")),
                inner_manifests=len(merged["manifests"]), folds=[f"{s}/{f}" for s, f, _ in selected],
                resumed_folds=resumed, elapsed_seconds=perf_counter() - started,
                note="Row counts repeat across folds, tasks, models and arms; synthetic copies add no "
                     "independent barrels or harvests.")
