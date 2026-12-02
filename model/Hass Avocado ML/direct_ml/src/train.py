"""Run grouped direct ML, controls, sensitivity tests and read-only integrity checks."""

import argparse
from itertools import product
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

sys.dont_write_bytecode = True
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
DIRECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIRECT / ".deps"))

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from build_data import HASS, ROOT, build, causal_v0, gas_features, read_csv, sha256, verified_histories, write_csv
from evaluate import leave_one_out_of_score, plot_primary, summarize
from learners import TARGET, fit, group_names
from study_eaks import eaks_baseline

CONFIG_PATH = DIRECT / "experiment_config.json"


def model_specs(config, task, *, ablations=False, expanded=False, exploratory=False):
    columns = list(config["base_features"])
    if task == "replay":
        columns.append(config["replay_feature"])
    if expanded:
        columns.append("inlet_is_upper_bound")
    core = {name: dict(spec, columns=columns) for name, spec in config["core"].items()}
    if expanded:
        return {name: core[name] for name in config["expanded_families"]}
    if not ablations and not exploratory:
        return core
    specs = {}
    for alternate in config["exploratory" if exploratory else "ablations"]:
        if alternate.get("replay_only") and task != "replay":
            continue
        spec = dict(core[alternate["base"]], log_target=alternate.get("log_target", False))
        if alternate.get("extra") == "exposure":
            spec["columns"] = [*columns, config["exposure_feature"]]
        if alternate.get("extra") == "mechanism":
            spec["columns"] = [*columns, "v0_causal_nmol_kg_s"]
        if alternate.get("thermal_clock"):
            spec["columns"] = ["thermal_day_20C", *columns[1:]]
        if alternate.get("log_outlet"):
            spec["columns"] = [*columns[:-1], "outlet_log1p"]
        specs[alternate["name"]] = spec
    return specs


def select(rows, spec, config):
    if len(spec["grid"]) == 1:
        return fit(rows, spec, spec["grid"][0], config), []
    trials = []
    for settings in spec["grid"]:
        errors = {}
        for held in group_names(rows):
            training = [r for r in rows if r["barrel"] != held]
            test = [r for r in rows if r["barrel"] == held]
            model = fit(training, spec, settings, config)
            predicted = model.predict(test)[0]
            errors[held] = float(np.mean(abs(predicted - [r[TARGET] for r in test])))
        trials.append({"settings": settings, "inner_macro_mae": float(np.mean(list(errors.values()))),
                       "inner_heldout_mae": errors})
    # Earlier grid entries are simpler or more regularized, so they win numerical ties.
    best = min(trials, key=lambda trial: round(trial["inner_macro_mae"], 12))
    return fit(rows, spec, best["settings"], config), trials


def without(rows, held):
    return ([r for r in rows if r["barrel"] not in held], [r for r in rows if r["barrel"] in held])


def optional_float(value):
    return float(value) if math.isfinite(value) else None


def prediction_rows(model, target_rows, training, *, scope, task, name, fold, scenario, role):
    estimate, low, high, raw = model.predict(target_rows)
    temps = {r["temperature_C"] for r in training}
    inlets = {r["inlet_label_uL_L"] for r in training}
    pairs = {(r["temperature_C"], r["inlet_label_uL_L"]) for r in training}
    days = [r["storage_day"] for r in training]
    gas = [r["outlet_last_uL_L"] for r in training] if task == "replay" else []
    output = []
    for row, y, lo, hi, original in zip(target_rows, estimate, low, high, raw, strict=True):
        temperature = row["temperature_C"]
        inlet = row["inlet_label_uL_L"]
        day = row["storage_day"]
        output.append({"scope": scope, "task": task, "scenario": scenario, "model": name, "role": role,
                       "fold": fold, "barrel": row["barrel"], "observation_id": row["observation_id"],
                       "day": day, "temperature_C": temperature, "inlet_label": inlet, "unit": "nmol/kg/s",
                       "observed": row[TARGET], "predicted": float(y), "raw_prediction": float(original),
                       "interval_low": optional_float(lo), "interval_high": optional_float(hi),
                       "training_barrels": ",".join(group_names(training)),
                       "temperature_seen": temperature in temps, "inlet_seen": inlet in inlets,
                       "condition_seen": (temperature, inlet) in pairs,
                       "day_in_training_range": min(days) <= day <= max(days),
                       "outlet_in_training_range": (min(gas) <= row["outlet_last_uL_L"] <= max(gas)) if gas else None})
    return output


def audit_hidden_targets(rows, held, model, trials, spec, config):
    # Retain the same features and replace only responses in the outer test groups.
    poisoned = [dict(r, **{TARGET: 100 + i}) if r["barrel"] in held else r for i, r in enumerate(rows)]
    training, test = without(poisoned, held)
    repeated, repeat_trials = select(training, spec, config)
    assert repeat_trials == trials and joblib.hash(model) == joblib.hash(repeated)
    original_test = without(rows, held)[1]
    assert all(a[TARGET] != b[TARGET] for a, b in zip(original_test, test, strict=True))
    for a, b in zip(model.predict(original_test), repeated.predict(test), strict=True):
        np.testing.assert_array_equal(a, b)


def save_model(output, name, model, held):
    path = output / (name.replace(" ", "_") + ".joblib")
    joblib.dump(model, path, compress=3)
    loaded = joblib.load(path)
    for a, b in zip(model.predict(held), loaded.predict(held), strict=True):
        np.testing.assert_array_equal(a, b)


def run_folds(rows, folds, specs, config, *, scope, task, scenario, records, model_folder=None,
              audit=True, include_training=False):
    output = []
    for fold, held in folds.items():
        train, test = without(rows, held)
        assert set(group_names(train)).isdisjoint(group_names(test)) and set(group_names(test)) == set(held)
        for name, spec in specs.items():
            model, trials = select(train, spec, config)
            if audit:
                audit_hidden_targets(rows, held, model, trials, spec, config)
            records.append({"scope": scope, "task": task, "scenario": scenario, "fold": fold, "model": name,
                            "held_out": list(held), "training_barrels": group_names(train),
                            "features": used_features(spec), "settings": model.settings, "inner_trials": trials,
                            "model_fingerprint": joblib.hash(model), "target_perturbation_passed": audit})
            if model_folder is not None:
                save_model(model_folder, f"{task}_{fold}_{name}", model, test)
            labels = dict(scope=scope, task=task, name=name, fold=fold, scenario=scenario)
            output.extend(prediction_rows(model, test, train, role="test", **labels))
            if include_training:
                output.extend(prediction_rows(model, train, train, role="fit", **labels))
    return output


def used_features(spec):
    if spec["family"] in ("mean", "time"):
        return [] if spec["family"] == "mean" else ["storage_day"]
    return [*spec["columns"], *([spec["columns"][0] + "_squared"] if spec.get("quadratic") else [])]


def references(baselines, primary):
    by_id = {r["observation_id"]: r for r in primary}
    result = []
    for row in baselines:
        source = by_id[row["observation_id"]]
        result.append({"scope": "primary", "task": "mechanistic_replay", "scenario": "verified", "model": row["model"],
                       "role": "test", "fold": row["fold"], "barrel": row["barrel"], "observation_id": row["observation_id"],
                       "day": float(row["storage_day"]), "temperature_C": float(row["temperature_C"]),
                       "inlet_label": source["inlet_label_uL_L"], "unit": row["unit"], "observed": float(row["observed"]),
                       "predicted": float(row["predicted"]), "raw_prediction": float(row["predicted"]),
                       "interval_low": None, "interval_high": None, "training_barrels": row["training_barrels"],
                       "temperature_seen": None, "inlet_seen": None, "condition_seen": None,
                       "day_in_training_range": None, "outlet_in_training_range": None})
    return result


def conditional_check(primary, conditional, config, model_folder, records):
    output = []
    for task in ("protocol", "replay"):
        for name, spec in model_specs(config, task).items():
            model, trials = select(primary, spec, config)
            records.append({"scope": "conditional", "task": task, "fold": "primary_fit", "model": name,
                            "training_barrels": group_names(primary), "features": used_features(spec),
                            "settings": model.settings, "inner_trials": trials, "model_fingerprint": joblib.hash(model)})
            save_model(model_folder, f"{task}_all_primary_{name}", model, primary)
            for scenario, test in conditional.items():
                assert set(group_names(primary)).isdisjoint(group_names(test))
                output.extend(prediction_rows(model, test, primary, scope="conditional", task=task, name=name,
                                              fold="primary_fit", scenario=scenario, role="test"))
    return output


def split_rows(scope, rows, folds):
    result = []
    for fold, held in folds.items():
        training = [b for b in group_names(rows) if b not in held]
        for row in rows:
            role = "test" if row["barrel"] in held else "train"
            result.append({"scope": scope, "outer_fold": fold, "observation_id": row["observation_id"],
                           "barrel": row["barrel"], "outer_role": role,
                           "inner_validation_fold": row["barrel"] if role == "train" else "",
                           "inner_training_folds": ",".join(b for b in training if b != row["barrel"]) if role == "train" else ""})
    return result


def audit_future_gas(rows):
    histories = verified_histories()
    for row in rows:
        day = row["storage_day"]
        days, gas = histories[row["barrel_id"], row["gas_scenario"]]
        later = gas.copy()
        later[days > day] += 1000
        before = gas_features(day, days, gas)
        assert before == tuple(row[key] for key in ("gas_last_source_day", "outlet_last_uL_L", "outlet_integral_uL_L_day"))
        assert before == gas_features(day, days, later)
        assert row["v0_causal_nmol_kg_s"] == causal_v0(day, row["temperature_C"] + 273.15, days, later)
        try:
            gas_features(days[-1] + 1, days, gas)
        except ValueError:
            continue
        raise AssertionError("Outlet history was extrapolated.")
    return len(rows)


def scenario_mixtures(barrel_scores, config):
    selected = [r for r in barrel_scores if r["scope"] == "conditional"]
    by_key = {(r["task"], r["model"], r["barrel"], r["scenario"]): r for r in selected}
    results = []
    names = config["conditional"]
    for cases in product(config["conditional_scenarios"], repeat=len(names)):
        choices = dict(zip(names, cases))
        label = "_".join(f"{b}-{s.removeprefix('assumption_')}" for b, s in choices.items())
        for task, model in sorted({(r["task"], r["model"]) for r in selected}):
            scores = [by_key[task, model, b, scenario] for b, scenario in choices.items()]
            results.append({"task": task, "model": model, "case": label, "barrels": len(scores),
                            "points": sum(r["points"] for r in scores),
                            "macro_mae": float(np.mean([r["mae"] for r in scores]))})
    return results


def write_json(path, content):
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def compare_repetition(output, previous):
    # Python model fingerprints travel in the tuning file; compare observable files byte for byte.
    paths = [p.relative_to(output) for p in output.rglob("*")
             if p.suffix in (".csv", ".png") or p.name in ("tuning.json", "experiment_config.json")]
    for relative in paths:
        assert sha256(output / relative) == sha256(previous / relative), relative
    return len(paths)


def main():
    started = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--run", default="verified")
    parser.add_argument("--compare-with")
    args = parser.parse_args()
    parent = DIRECT / "results"
    output = (parent / args.run).resolve()
    if output.parent != parent.resolve() or output.exists():
        parser.error("Choose a fresh run name under direct_ml/results.")
    config = json.loads(CONFIG_PATH.read_bytes())
    primary, extra, conditional, baselines, inputs, response_free = build(args.audit_dir, config)
    protected = {Path(path): value for path, value in inputs.items()}
    protected.update({p: sha256(p) for p in HASS.rglob("*") if p.is_file() and DIRECT not in p.parents})
    original = ROOT / "model/baseline/Model_Final.ipynb"
    protected[original] = sha256(original)
    gas_cases = audit_future_gas(primary + [r for rows in conditional.values() for r in rows])
    expanded = primary + extra
    primary_folds = {b: (b,) for b in group_names(primary)}
    expanded_folds = {b: (b,) for b in group_names(expanded)}
    replay_cohort = primary + next(iter(conditional.values()))
    replay_folds = {b: (b,) for b in group_names(replay_cohort)}
    temperature_folds = {f"{t}C": tuple(b for b in group_names(primary)
                                       if any(r["barrel"] == b and r["temperature_C"] == t for r in primary))
                         for t in (10, 20)}
    for name in ("data", "models", "predictions", "metrics", "figures"):
        (output / name).mkdir(parents=True, exist_ok=True)
    write_csv(output / "data/primary_observations.csv", primary)
    write_csv(output / "data/extra_protocol_observations.csv", extra)
    write_csv(output / "data/conditional_scenarios.csv", [r for rows in conditional.values() for r in rows])
    write_csv(output / "data/split_manifest.csv", split_rows("primary", primary, primary_folds)
              + split_rows("expanded_protocol", expanded, expanded_folds)
              + split_rows("expanded_replay", replay_cohort, replay_folds)
              + split_rows("temperature_stress", primary, temperature_folds))
    records = []
    with threadpool_limits(limits=1):
        core = references(baselines, primary)
        for task in ("protocol", "replay"):
            core.extend(run_folds(primary, primary_folds, model_specs(config, task), config, scope="primary",
                                  task=task, scenario="verified", records=records, model_folder=output / "models",
                                  include_training=True))
            print(f"Trained all core models and verified held-out target isolation for {task}.", flush=True)
        write_csv(output / "predictions/primary.csv", core)
        primary_barrels, primary_macro, _ = summarize(core)
        write_csv(output / "metrics/primary_macro.csv", primary_macro)
        additional = []
        for task in ("protocol", "replay"):
            ablated = run_folds(primary, primary_folds, model_specs(config, task, ablations=True), config,
                                scope="ablation", task=task, scenario="verified", records=records,
                                model_folder=output / "models", include_training=True)
            additional.extend(ablated)
            additional.extend(run_folds(primary, primary_folds, model_specs(config, task, exploratory=True), config,
                                        scope="exploratory", task=task, scenario="verified", records=records,
                                        model_folder=output / "models", include_training=True))
            stress_specs = {k: v for k, v in model_specs(config, task).items() if k in config["expanded_families"]}
            additional.extend(run_folds(primary, temperature_folds, stress_specs, config, scope="temperature_stress",
                                        task=task, scenario="verified", records=records))
        print("Finished time, target, exposure, mechanistic-feature and temperature checks.", flush=True)
        additional.extend(conditional_check(primary, conditional, config, output / "models", records))
        expanded_specs = model_specs(config, "protocol", expanded=True)
        additional.extend(run_folds(expanded, expanded_folds, expanded_specs, config, scope="expanded_protocol",
                                    task="protocol", scenario="verified_protocol", records=records))
        for scenario, test in conditional.items():
            wider = primary + test
            additional.extend(run_folds(wider, replay_folds, model_specs(config, "replay", expanded=True), config,
                                        scope="expanded_replay", task="replay", scenario=scenario, records=records))
        print("Scored conditional cases and grouped expanded cohorts.", flush=True)
        eaks_data, eaks_predictions, eaks_metrics = eaks_baseline(args.audit_dir / "source_check_results.json")

    predictions = core + additional
    per_barrel, macro, peaks = summarize(predictions)
    write_csv(output / "predictions/extended.csv", additional)
    write_csv(output / "metrics/by_barrel.csv", per_barrel)
    write_csv(output / "metrics/macro.csv", macro)
    write_csv(output / "metrics/peaks.csv", peaks)
    write_csv(output / "metrics/conditional_mixtures.csv", scenario_mixtures(per_barrel, config))
    write_csv(output / "data/eaks_observations.csv", eaks_data)
    write_csv(output / "predictions/eaks.csv", eaks_predictions)
    write_csv(output / "metrics/eaks_by_series.csv", eaks_metrics)
    influence_rows = core + [dict(r, scope="primary") for r in additional if r["scope"] in ("ablation", "exploratory")]
    write_csv(output / "metrics/barrel_influence.csv", leave_one_out_of_score(summarize(influence_rows)[0]))
    write_json(output / "tuning.json", records)
    write_json(output / "experiment_config.json", config)
    # Plot the held-out ablations on the same matched axes as the core models.
    with TemporaryDirectory(dir=output) as scratch:
        os.environ["MPLCONFIGDIR"] = scratch
        plot_primary(influence_rows, output / "figures")

    assert all(sha256(path) == value for path, value in protected.items())
    repeated = None
    if args.compare_with:
        repeated = compare_repetition(output, parent / args.compare_with)
    write_json(output / "verification.json", {"primary_observations": len(primary), "primary_barrels": len(primary_folds),
               "expanded_protocol_observations": len(expanded), "expanded_protocol_barrels": len(expanded_folds),
               "distinct_conditional_observations": len(next(iter(conditional.values()))),
               "future_gas_perturbation_checks": gas_cases, "response_free_feature_rows_checked": response_free,
               "mechanistic_rows_matched": len(baselines), "eaks_scored_observations": sum(r["include"] for r in eaks_data),
               "target_perturbation_fit_checks": sum(r.get("target_perturbation_passed", False) for r in records),
               "protected_files_byte_identical": len(protected), "byte_identical_rerun_files": repeated,
               "config_sha256": sha256(CONFIG_PATH), "source_sha256": inputs,
               "versions": {name: version(name) for name in ("numpy", "scipy", "scikit-learn", "xgboost", "matplotlib", "joblib")},
               "python": sys.version.split()[0], "elapsed_seconds": perf_counter() - started})
    print(f"Verified results at {output}")


if __name__ == "__main__":
    main()
