"""Test the amplitude constraint using nested groups and cached relative-curve fits."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import (HERE, TARGET, check_protected, code_hashes, generate, group_names,
                    load_data, sha256, without, write_json, write_rows)
from fit_models import fit_approach, specifications
from workflow import manifest, partitions
from train import prediction_rows, references
from evaluate import summarize
from amplitude_models import fit_amplitude
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

PENALTIES = (100., 10., 1., .1, .01)
NAMES = ("B2 shape ridge / Ridge quadratic", "B2 mean scale / Ridge quadratic", "B3 thermal shape / Ridge quadratic")


def select(real, copies, weights, inner, specification, config, *, control=False):
    cache = {}
    for held, (training, synthetic, inner_weights, validation) in inner.items():
        for settings in specification["grid"]:
            cache[held, settings["alpha"]] = fit_approach(training, synthetic, inner_weights,
                                                         specification, settings, config["seed"])
    trials = []
    choices = ((True, 10.),) if control else tuple((dose, p) for dose in (False, True) for p in PENALTIES)
    for shape_settings in specification["grid"]:
        for include_dose, penalty in choices:
            errors = {}
            for held, (training, _, _, validation) in inner.items():
                model = fit_amplitude(cache[held, shape_settings["alpha"]], training, include_dose, penalty)
                errors[held] = float(np.mean(abs(model.predict(validation)[0] - [r[TARGET] for r in validation])))
            trials.append({"shape_alpha": shape_settings["alpha"], "include_dose": include_dose,
                           "amplitude_alpha": penalty, "inner_barrel_mae": errors,
                           "inner_macro_mae": float(np.mean(list(errors.values())))})
    best = min(trials, key=lambda r: round(r["inner_macro_mae"], 12))
    relative = fit_approach(real, copies, weights, specification, {"alpha": best["shape_alpha"]}, config["seed"])
    return fit_amplitude(relative, real, best["include_dose"], best["amplitude_alpha"]), trials, best


def main():
    started, stamp = perf_counter(), datetime.now().astimezone().isoformat()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="amplitude_refinement")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh local run name.")
    output.mkdir()
    folder = HERE / "models" / args.run
    folder.mkdir()
    primary, _, _, baseline, inputs, config = load_data()
    locks = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    rows, tuning, manifests, checks = [], [], [], []
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            methods = ("Real only", "Gaussian 5% x8", "Timing") if task == "protocol" else ("Real only", "Gaussian 5% x8", "Mechanistic")
            bank = specifications(config, task, "final")
            for held in group_names(primary):
                real, test = without(primary, (held,))
                hidden = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                for method in methods:
                    copies, weights, inner = partitions(real, task, method, .5, 0)
                    manifests.append(manifest(real, copies, weights, task, method, .5, held, ""))
                    manifests.extend(manifest(a, b, w, task, method, .5, held, h) for h, (a, b, w, _) in inner.items())
                    for name in NAMES:
                        for control in (True, False):
                            model, trials, best = select(real, copies, weights, inner, bank[name], config, control=control)
                            label = f"{name} | {method} | {'fixed amplitude 10' if control else 'nested amplitude grid'}"
                            token = hashlib.sha256(label.encode()).hexdigest()[:14]
                            path = folder / f"{task}_{held}_{token}.joblib"
                            joblib.dump(model, path)
                            np.testing.assert_array_equal(model.predict(test)[0], model.predict(hidden)[0])
                            np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(hidden)[0])
                            assert held not in model.relative_model.training_scales
                            rows.extend(prediction_rows(model, test, real, scope="amplitude_refinement", task=task,
                                        name=label, fold=held, scenario="verified", role="test"))
                            relative, scale = model.components(test)
                            for row, shape, amplitude in zip(rows[-len(test):], relative, scale, strict=True):
                                for key, value in row.items():
                                    if isinstance(value, np.generic):
                                        row[key] = value.item()
                                row.update(relative_prediction=float(shape), predicted_scale=float(amplitude))
                            tuning.append({"task": task, "fold": held, "model": label, "path": str(path),
                                           "sha256": sha256(path), "best": best, "trials": trials,
                                           "training_barrels": group_names(real)})
                            checks.append({"task": task, "fold": held, "model": label,
                                           "prediction_without_response_passed": True, "saved_model_prediction_passed": True})
                print(f"Amplitude refinement: {task} {held} complete", flush=True)
    rows.extend(references(baseline, primary))
    per_barrel, macro, peaks = summarize(rows)
    write_rows(output / "predictions.csv", rows)
    write_rows(output / "per_barrel.csv", per_barrel)
    write_rows(output / "macro.csv", macro)
    write_rows(output / "peaks.csv", peaks)
    write_json(output / "tuning.json", tuning)
    write_json(output / "training_manifests.json", manifests)
    write_json(output / "checks.json", checks)
    assert locks == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"started_local": stamp, "ended_local": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv], "source_hashes": locks,
        "models_saved": len(tuning), "heldout_target_removal_checks": len(checks), "primary_real_rows_per_arm": 30,
        "protected_files_byte_identical": check_protected(), "exploratory_refinement": True})
    print(output)


if __name__ == "__main__":
    main()
