"""Run each approach through the same real-barrel splits and physical-unit evaluator."""

import argparse
from datetime import datetime
import hashlib
from importlib.metadata import version
import json
import shutil
from pathlib import Path
import sys
from time import perf_counter

from common import (AUDIT, HERE, METHODS, TARGET, check_protected, code_hashes, generate,
                    group_names, load_data, sha256, weights, without, write_json, write_rows)
from fit_models import fit_approach, specifications
from evaluate import summarize
from train import prediction_rows, references, split_rows
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def fingerprint(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, allow_nan=False).encode()).hexdigest()


def partitions(real, task, method, share, seed_offset):
    synthetic, sample_weights = generate(real, task, method, share=share, seed_offset=seed_offset)
    inner = {}
    for held in group_names(real):
        training, validation = without(real, (held,))
        copies, inner_weights = generate(training, task, method, share=share, seed_offset=seed_offset)
        inner[held] = training, copies, inner_weights, validation
    return synthetic, sample_weights, inner


def tune(real, synthetic, sample_weights, inner, spec, config):
    trials = []
    for settings in spec["grid"]:
        scores = {}
        for held, (training, copies, inner_weights, validation) in inner.items():
            fitted = fit_approach(training, copies, inner_weights, spec, settings, config["seed"])
            predicted = fitted.predict(validation)[0]
            scores[held] = float(np.mean(np.abs(predicted - [r[TARGET] for r in validation])))
        trials.append({"settings": settings, "inner_barrel_mae": scores,
                       "inner_macro_mae": float(np.mean(list(scores.values())))})
    best = min(trials, key=lambda trial: round(trial["inner_macro_mae"], 12))
    return fit_approach(real, synthetic, sample_weights, spec, best["settings"], config["seed"]), trials, best["inner_macro_mae"]


def manifest(real, synthetic, sample_weights, task, method, share, outer, inner):
    return {"task": task, "method": method, "share": share, "outer_test_barrel": outer,
            "inner_validation_barrel": inner, "training_barrels": group_names(real),
            "real_rows": len(real), "synthetic_rows": len(synthetic), "independent_groups": len(group_names(real)),
            "real_weight": float(sample_weights[:len(real)].sum()),
            "synthetic_weight": float(sample_weights[len(real):].sum()),
            "generated_sha256": fingerprint(synthetic)}


def arms(task, phase):
    if phase == "C":
        return [(m, .5) for m in (("Real only", "Mechanistic") if task == "replay" else ("Real only",))]
    choices = [(m, .5) for m in METHODS[task]]
    if phase in ("C", "final") and task == "replay":
        choices.append(("Mechanistic", .5))
    if phase == "final":
        choices.extend((m, .1) for m in ("Gaussian 5% x8", "Amplitude"))
        if task == "protocol":
            choices.extend((m, .1) for m in ("Timing", "Combined"))
        else:
            choices.append(("Mechanistic", .1))
    return choices


def fold_experiment(primary, config, output, phase, task, held, seed_offset):
    real, test = without(primary, (held,))
    scores, exports, logs, manifests, options = [], [], [], [], []
    bank = specifications(config, task, phase)
    for method, share in arms(task, phase):
        synthetic, sample_weights, inner = partitions(real, task, method, share, seed_offset)
        manifests.append(manifest(real, synthetic, sample_weights, task, method, share, held, ""))
        manifests.extend(manifest(a, b, w, task, method, share, held, ih) for ih, (a, b, w, _) in inner.items())
        exports.extend(dict(r, task=task, outer_test_barrel=held, synthetic_share=share, weight=float(w))
                       for r, w in zip(synthetic, sample_weights[len(real):], strict=True))
        for name, spec in bank.items():
            model, trials, inner_score = tune(real, synthetic, sample_weights, inner, spec, config)
            label = f"{name} | {method} | share={share:g}"
            token = hashlib.sha256(label.encode()).hexdigest()[:14]
            path = HERE / "models" / output.name / f"{task}_{held}_{token}.joblib"
            path.parent.mkdir(exist_ok=True, parents=True)
            joblib.dump(model, path)
            np.testing.assert_array_equal(joblib.load(path).predict(test)[0], model.predict(test)[0])
            scored = prediction_rows(model, test, real, scope=phase, task=task, name=label,
                                     fold=held, scenario="verified", role="test")
            training_scores = prediction_rows(model, real, real, scope=phase, task=task, name=label,
                                             fold=held, scenario="verified", role="fit")
            for group, source in ((scored, test), (training_scores, real)):
                relative, scale = model.components(source)
                for row, shape, amplitude in zip(group, relative, scale, strict=True):
                    # Plain booleans also keep the reused support-count evaluator accurate.
                    for key, value in row.items():
                        if isinstance(value, np.generic):
                            row[key] = value.item()
                    row.update(approach=spec["approach"], family=spec["family"], method=method,
                               synthetic_share=share, relative_prediction=float(shape), predicted_scale=float(amplitude))
            scores.extend(scored + training_scores)
            logs.append({"task": task, "fold": held, "label": label, "model_path": str(path),
                         "model_sha256": sha256(path), "training_barrels": group_names(real),
                         "specification": spec, "selected_settings": model.settings, "trials": trials,
                         "inner_score": inner_score, "global_scale": model.global_scale,
                         "training_window_scales": model.training_scales})
            # Global scaling is an algebraic control, not a distinct shape learner.
            if method != "Repeat x8" and spec["approach"] != "B1 global":
                options.append((inner_score, method, spec["approach"], scored))
    # The outer test errors never participate in choosing the approach or augmentation.
    for scope, allowed in (("all", None), ("A", {"A absolute"}),
                           ("B", {"B1 global", "B2 shape mean", "B2 shape ridge", "B3 thermal shape",
                                  "B2 mean scale", "B2 median amplitude"})):
        candidates = [o for o in options if allowed is None or o[2] in allowed]
        if not candidates:
            continue
        for augmented in (False, True):
            eligible = [o for o in candidates if (o[1] != "Real only") == augmented]
            if not eligible:
                continue
            best = min(eligible, key=lambda o: round(o[0], 12))
            label = f"Inner selected {scope} {'augmented' if augmented else 'real'}"
            scores.extend(dict(r, scope="selection", model=label, chosen_model=r["model"]) for r in best[3])
            logs.append({"task": task, "fold": held, "selection_policy": label,
                         "chosen_model": best[3][0]["model"], "inner_score": best[0]})
    return {"predictions": scores, "synthetic": exports, "manifests": manifests, "tuning": logs}


def run(phase, name, audit=AUDIT, seed_offset=0):
    started = perf_counter()
    start_time = datetime.now().astimezone().isoformat()
    output = (HERE / "results" / name).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Choose a run name inside this experiment's results folder.")
    output.mkdir(exist_ok=True)
    primary, _, _, baseline, inputs, config = load_data(audit)
    locks = {**inputs, **code_hashes()}
    state_path = output / "checkpoint.json"
    state = {"phase": phase, "seed_offset": seed_offset, "source_hashes": locks, "completed_folds": []}
    if state_path.exists():
        prior = json.loads(state_path.read_bytes())
        assert all(prior[k] == state[k] for k in ("phase", "seed_offset", "source_hashes"))
        state = prior
    elif any(output.iterdir()):
        raise ValueError("An existing result folder has no valid resume checkpoint.")
    if (output / "execution.json").exists():
        raise ValueError("Completed runs are immutable. Choose a new run name.")
    check_protected()
    if phase == "final":
        gate = json.loads((HERE / "audits/gates.json").read_bytes())
        assert gate["passed"] == [1, 2, 3] and gate["source_hashes"] == locks
    # Preserve the exact code used by this run, as well as its input fingerprints.
    for source in [*HERE.joinpath("src").glob("*.py"), *HERE.joinpath("tests").glob("*.py")]:
        copied = output / "source_snapshot" / source.relative_to(HERE)
        copied.parent.mkdir(parents=True, exist_ok=True)
        if copied.exists():
            assert sha256(copied) == sha256(source)
        else:
            shutil.copyfile(source, copied)
    with threadpool_limits(limits=1):
        for task in METHODS:
            for held in group_names(primary):
                key = f"{task}_{held}"
                if key in state["completed_folds"]:
                    continue
                payload = fold_experiment(primary, config, output, phase, task, held, seed_offset)
                write_json(output / f"fold_{key}.json", payload)
                state["completed_folds"].append(key)
                write_json(state_path, state)
                print(f"{phase} {key}: {len(payload['tuning'])} fitted models/policies; checkpoint saved", flush=True)
    saved = [json.loads((output / f"fold_{key}.json").read_bytes()) for key in state["completed_folds"]]
    predictions = [r for block in saved for r in block["predictions"]] + references(baseline, primary)
    per_barrel, macro, peaks = summarize(predictions)
    write_rows(output / "predictions.csv", predictions)
    write_rows(output / "per_barrel.csv", per_barrel)
    write_rows(output / "macro.csv", macro)
    write_rows(output / "peaks.csv", peaks)
    write_rows(output / "synthetic_training.csv", [r for block in saved for r in block["synthetic"]])
    write_json(output / "training_manifests.json", [r for block in saved for r in block["manifests"]])
    write_json(output / "tuning.json", [r for block in saved for r in block["tuning"]])
    write_rows(output / "split_manifest.csv", split_rows("primary", primary, {b: (b,) for b in group_names(primary)}))
    write_rows(output / "primary_observations.csv", primary)
    assert {**inputs, **code_hashes()} == locks
    write_json(output / "execution.json", {"phase": phase, "started_local": start_time,
        "ended_local": datetime.now().astimezone().isoformat(), "elapsed_seconds": perf_counter() - started,
        "python_executable": sys.executable, "command": [sys.executable, *sys.argv],
        "versions": {p: version(p) for p in ("numpy", "scipy", "scikit-learn", "xgboost", "joblib")},
        "source_hashes": locks, "protected_files_byte_identical": check_protected(), "real_test_rows": 30,
        "independent_barrels": 5, "harvests": 1,
        "outer_models": sum("model_path" in r for block in saved for r in block["tuning"]),
        "exported_synthetic_rows": sum(len(block["synthetic"]) for block in saved)})
    print(f"Completed {output}", flush=True)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("A", "B", "C", "final"), required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--audit-dir", type=Path, default=AUDIT)
    parser.add_argument("--seed-offset", type=int, default=0)
    args = parser.parse_args()
    run(args.phase, args.run, args.audit_dir, args.seed_offset)
