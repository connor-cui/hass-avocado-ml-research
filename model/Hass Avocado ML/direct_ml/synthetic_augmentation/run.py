"""Train and evaluate Hass augmentation after all three local validation gates."""

import argparse
from collections import defaultdict
from datetime import datetime
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DIRECT = HERE.parent
sys.path[:0] = [str(DIRECT / ".deps"), str(DIRECT / "src")]
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from augmentation import METHODS, generate, training_weights
from build_data import HASS, ROOT, build, sha256, write_csv
from evaluate import summarize
from inventory import copy_provenance, inventory
from learners import TARGET, DirectFit, design, fit, fit_scale, group_names, group_weights, make_estimator
from train import model_specs, prediction_rows, references, save_model, split_rows, without, write_json

CONFIG = DIRECT / "experiment_config.json"
GATES = HERE / "audits/gates.json"
ALGORITHMS = ("Linear", "Ridge", "Ridge quadratic", "Random Forest", "XGBoost")


def read_inputs(audit):
    config = json.loads(CONFIG.read_bytes())
    primary, _, _, baseline, hashes, _ = build(audit, config)
    return config, primary, baseline, hashes


def lock_state(inputs):
    code = sorted(HERE.glob("*.py"))
    dependencies = sorted((DIRECT / "src").glob("*.py"))
    sources = sorted((HERE / "source_copy").glob("*.ipynb"))
    study = [ROOT / "papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf",
             ROOT / "papers/synthetic_data_methods/Mehreen_2026_Data_Augmentation_Guide.pdf"]
    return {**inputs, **{str(p): sha256(p) for p in [*code, *dependencies, *sources, *study, CONFIG]}}


def model_bank(config, task):
    specs = model_specs(config, task)
    result = {name: specs[name] for name in ALGORITHMS}
    if task == "replay":
        result["Ridge plus V0"] = model_specs(config, task, ablations=True)["Ridge plus V0"]
    return result


def fit_augmented(real, synthetic, spec, settings, config):
    if not synthetic:
        return fit(real, spec, settings, config)
    rows = real + synthetic
    family = spec["family"]
    x = design(rows, spec["columns"], spec.get("quadratic"))
    y = np.array([r[TARGET] for r in rows])
    weights = training_weights(real, synthetic)
    scale = None
    if family in ("linear", "ridge"):
        # Keep the feature scale fixed on real training rows across augmentation arms.
        scale = fit_scale(x[:len(real)], group_weights(real))
        x = scale.transform(x)
    estimator = make_estimator(family, settings, config["seed"])
    estimator.fit(x, y, sample_weight=weights)
    return DirectFit(spec, settings, config["target_scale_nmol_kg_s"], scale, estimator)


def parent_manifest(real, synthetic, task, method, outer, inner):
    weights = training_weights(real, synthetic)
    payload = json.dumps(synthetic, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    return {"task": task, "method": method, "outer_test_barrel": outer, "inner_validation_barrel": inner,
            "real_barrels": ",".join(group_names(real)), "independent_training_barrels": len(group_names(real)),
            "source_harvests": len({r["harvest"] for r in real}), "real_training_rows": len(real),
            "synthetic_training_rows": len(synthetic), "total_training_rows": len(weights),
            "real_weight": float(weights[:len(real)].sum()), "synthetic_weight": float(weights[len(real):].sum()),
            "synthetic_sha256": hashlib.sha256(payload).hexdigest()}


def augmentation_partitions(train, task, method):
    outer = generate(train, task, method)
    inner = {}
    for barrel in group_names(train):
        real, validation = without(train, (barrel,))
        inner[barrel] = real, generate(real, task, method), validation
    return outer, inner


def tune(train, synthetic, inner, spec, config):
    trials = []
    for settings in spec["grid"]:
        errors = {}
        for held, (real, augmented, validation) in inner.items():
            model = fit_augmented(real, augmented, spec, settings, config)
            prediction = model.predict(validation)[0]
            errors[held] = float(np.mean(abs(prediction - [r[TARGET] for r in validation])))
        trials.append({"settings": settings, "inner_barrel_mae": errors, "macro_mae": float(np.mean(list(errors.values())))})
    selected = min(trials, key=lambda trial: round(trial["macro_mae"], 12))
    return fit_augmented(train, synthetic, spec, selected["settings"], config), trials, selected["macro_mae"]


def slug(name):
    return name.lower().replace(" ", "_").replace("%", "pct")


def run_experiments(primary, config, model_folder):
    rows, exports, manifests, tuning = [], [], [], []
    for task in METHODS:
        for held in group_names(primary):
            train, test = without(primary, (held,))
            options = []
            for method in METHODS[task]:
                synthetic, inner = augmentation_partitions(train, task, method)
                manifests.append(parent_manifest(train, synthetic, task, method, held, ""))
                for inner_held, (real, augmented, _) in inner.items():
                    manifests.append(parent_manifest(real, augmented, task, method, held, inner_held))
                weights = training_weights(train, synthetic)[len(train):]
                exports.extend(dict(r, task=task, outer_test_barrel=held, training_weight=float(w))
                               for r, w in zip(synthetic, weights, strict=True))
                for name, spec in model_bank(config, task).items():
                    model, trials, score = tune(train, synthetic, inner, spec, config)
                    label = f"{name} | {method}"
                    save_model(model_folder, f"{task}_{held}_{slug(name)}_{slug(method)}", model, test)
                    tuning.append({"task": task, "outer_test_barrel": held, "model": name, "method": method,
                                   "training_barrels": group_names(train), "features": spec["columns"],
                                   "quadratic_time": spec.get("quadratic", False), "selected": model.settings,
                                   "inner_trials": trials, "inner_selected_mae": score,
                                   "fitted_state_sha1": joblib.hash(model)})
                    kwargs = dict(scope="experiment", task=task, name=label, fold=held, scenario="verified")
                    scored = prediction_rows(model, test, train, role="test", **kwargs)
                    rows.extend(scored)
                    rows.extend(prediction_rows(model, train, train, role="fit", **kwargs))
                    if name != "Ridge plus V0" and method != "Repeat x8":
                        options.append((score, method, scored))
            # Choose the family and method inside the outer fold. These are selection-policy scores.
            for label, use_aug in (("Inner-selected real", False), ("Inner-selected augmented", True)):
                choice = min((o for o in options if (o[1] != "Real only") == use_aug), key=lambda o: o[0])
                rows.extend(dict(r, scope="selection", model=label, scenario="verified") for r in choice[2])
                tuning.append({"task": task, "outer_test_barrel": held, "selection_policy": label,
                               "chosen_arm": choice[2][0]["model"], "inner_selected_mae": choice[0]})
            print(f"{task} {held}: fitted and scored {len(METHODS[task])} training arms", flush=True)
    return rows, exports, manifests, tuning


def matched_deltas(barrels):
    real = {(r["task"], r["model"].split(" | ")[0], r["barrel"]): r["mae"] for r in barrels
            if r["scope"] == "experiment" and r["role"] == "test" and r["model"].endswith(" | Real only")}
    v0 = {r["barrel"]: r["mae"] for r in barrels if r["model"] == "V0"}
    output = []
    for r in barrels:
        if r["scope"] != "experiment" or r["role"] != "test":
            continue
        model, method = r["model"].split(" | ")
        baseline = real[r["task"], model, r["barrel"]]
        output.append({"task": r["task"], "model": model, "method": method, "barrel": r["barrel"],
                       "mae": r["mae"], "real_only_mae": baseline, "change_vs_real_only": r["mae"] - baseline,
                       "change_vs_V0_replay": r["mae"] - v0[r["barrel"]]})
    return output


def rise_and_peak(rows, peaks):
    by_arm = defaultdict(list)
    for row in rows:
        if row["role"] == "test":
            by_arm[row["task"], row["model"], row["barrel"]].append(row)
    result = []
    for peak in peaks:
        curve = by_arm[peak["task"], peak["model"], peak["barrel"]]
        day = peak["observed_high_day"]
        bracketed = peak["observed_peak_bracketed"] and curve[0]["temperature_C"] == 20
        at_peak = next(r for r in curve if r["day"] == day)
        error = lambda points: float(np.mean([abs(r["predicted"] - r["observed"]) for r in points]))
        result.append(dict(peak, observed_peak_bracketed=bracketed,
                           signed_peak_day_error=peak["signed_peak_day_error"] if bracketed else None,
                           signed_peak_magnitude_error=peak["signed_peak_magnitude_error"] if bracketed else None,
                           predicted_at_observed_peak=at_peak["predicted"] if bracketed else None,
                           rise_window_mae=error([r for r in curve if r["day"] <= day]) if bracketed else None,
                           decline_window_mae=error([r for r in curve if r["day"] > day]) if bracketed else None))
    return result


def check_gate(audit_hashes):
    if not GATES.is_file():
        raise SystemExit("Run validate.py stages 1, 2 and 3 before launching the full experiment.")
    gate = json.loads(GATES.read_bytes())
    if gate["passed"] != [1, 2, 3] or gate["locked"] != lock_state(audit_hashes):
        raise SystemExit("The three-stage gate is incomplete or sources changed. Re-run validation.")


def main():
    started = datetime.now().astimezone().isoformat()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    parent = HERE / "results"
    output = (parent / args.run).resolve()
    if output.parent != parent.resolve() or output.exists():
        parser.error("Choose a fresh run name inside synthetic_augmentation/results.")
    config, primary, baseline, hashes = read_inputs(args.audit_dir)
    check_gate(hashes)
    copies = copy_provenance(HERE)
    catalog = inventory()
    prior = {p: sha256(p) for p in HASS.rglob("*") if p.is_file() and HERE not in p.parents}
    prior.update({Path(p): h for p, h in hashes.items()})
    prior.update({Path(r["original"]): r["sha256"] for r in copies})
    for name in ("data", "metrics", "models", "figures"):
        (output / name).mkdir(parents=True)
    write_csv(output / "data/inventory.csv", catalog)
    write_json(output / "data/source_copies.json", copies)
    write_csv(output / "data/primary_real.csv", primary)
    write_csv(output / "data/split_manifest.csv", split_rows("primary", primary, {b: (b,) for b in group_names(primary)}))
    with threadpool_limits(limits=1):
        rows, synthetic, manifests, tuning = run_experiments(primary, config, output / "models")
    rows.extend(references(baseline, primary))
    per_barrel, macro, peaks = summarize(rows)
    deltas = matched_deltas(per_barrel)
    write_csv(output / "data/synthetic_training.csv", synthetic)
    write_csv(output / "data/parent_manifest.csv", manifests)
    write_csv(output / "predictions.csv", rows)
    write_csv(output / "metrics/per_barrel.csv", per_barrel)
    write_csv(output / "metrics/macro.csv", macro)
    write_csv(output / "metrics/matched_deltas.csv", deltas)
    write_csv(output / "metrics/rise_peaks.csv", rise_and_peak(rows, peaks))
    write_json(output / "tuning.json", tuning)
    from plots import render
    with TemporaryDirectory(dir=output) as scratch:
        os.environ["MPLCONFIGDIR"] = scratch
        render(output)
    assert all(sha256(p) == h for p, h in prior.items())
    write_json(output / "execution.json", {"started_local": started, "ended_local": datetime.now().astimezone().isoformat(),
               "python_executable": sys.executable, "python": sys.version.split()[0], "command": [sys.executable, *sys.argv],
               "packages": {p: version(p) for p in ("numpy", "scipy", "scikit-learn", "xgboost", "matplotlib")},
               "validation_gate_sha256": sha256(GATES), "prior_files_byte_identical": len(prior),
               "real_scored_rows": len(primary), "real_barrels": len(group_names(primary)), "harvests": 1,
               "saved_synthetic_rows_across_outer_folds": len(synthetic), "saved_models": len(list((output / "models").glob("*.joblib"))),
               "run_path": str(output), "errors": []})
    print(f"Finished full gated execution. Saved {len(synthetic):,} synthetic training rows to {output}")


if __name__ == "__main__":
    main()
