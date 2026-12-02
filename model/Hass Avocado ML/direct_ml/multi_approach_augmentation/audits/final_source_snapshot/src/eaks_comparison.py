"""Compare approaches within Eaks, without pooling assays or claiming new-harvest validation."""

import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys
from time import perf_counter

from common import (HERE, TARGET, check_protected, code_hashes, group_names, load_data,
                    sha256, without, write_json, write_rows)
from eaks_study import CONVERSION, load_eaks
from fit_models import specifications
from workflow import manifest, partitions, tune
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def bank(config):
    # All observations here follow transfer to 20 degrees; a thermal-clock copy would be redundant.
    selected = {}
    for name, spec in specifications(config, "protocol", "final").items():
        if spec["approach"] == "B3 thermal shape" or spec["family"] == "linear":
            continue
        selected[name] = dict(spec, extra_columns=("cold_days", "cold_at_10C"),
                              amplitude_columns=("cold_days", "cold_at_10C"))
    return selected


def preflight(config):
    source = load_eaks()
    eligible = [r for r in source if r["include"]]
    from common import generate
    try:
        generate(eligible, "replay", "Gaussian 5% x8")
    except ValueError:
        pass
    else:
        raise AssertionError("An Eaks replay must fail without verified chamber data.")
    checks = 0
    for held in group_names(eligible):
        real, test = without(eligible, (held,))
        for method in ("Real only", "Repeat x8", "Gaussian 5% x8", "Amplitude"):
            copies, weights, inner = partitions(real, "protocol", method, .5, 0)
            assert all(r["parent_barrel"] != held for r in copies)
            assert all(r["time_origin"] == next(p["time_origin"] for p in real
                       if p["observation_id"] == r["parent_observation_id"]) for r in copies)
            assert all(r["cold_days"] == next(p["cold_days"] for p in real
                       if p["observation_id"] == r["parent_observation_id"]) for r in copies)
            np.testing.assert_allclose(sum(weights), len(real), rtol=1e-13)
            for inner_held, (training, descendants, _, validation) in inner.items():
                assert not {held, inner_held} & set(group_names(training))
                assert not {held, inner_held} & {r["parent_barrel"] for r in descendants}
            for candidate in ("A absolute / Ridge quadratic", "B2 shape ridge / Ridge quadratic"):
                model, _, _ = tune(real, copies, weights, inner, bank(config)[candidate], config)
                hidden = [{k: v for k, v in r.items() if k not in (TARGET, "original_rate_uL_kg_h")} for r in test]
                np.testing.assert_array_equal(model.predict(test)[0], model.predict(hidden)[0])
                checks += 1
    return {"passed": True, "source_rows": 69, "eligible_rows": 68, "condition_curves": 7,
            "prediction_without_outcome_checks": checks, "native_units": "µL/kg/h",
            "training_unit_conversion_factor": CONVERSION, "synthetic_only_in_training": True,
            "pooled_with_Gwanpua": False, "new_harvest_validation": False}


def run(name):
    started, stamp = perf_counter(), datetime.now().astimezone().isoformat()
    output = (HERE / "results" / name).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh run name inside this experiment's results folder.")
    output.mkdir()
    _, _, _, _, inputs, config = load_data()
    source = load_eaks()
    primary = [r for r in source if r["include"]]
    hashes = {**inputs, **code_hashes()}
    with threadpool_limits(limits=1):
        checks = preflight(config)
    write_json(output / "preflight.json", checks)
    write_rows(output / "source_rows.csv", source)
    predictions, tuning, manifests, copies_saved = [], [], [], []
    methods = ("Real only", "Repeat x8", "Gaussian 2% x8", "Gaussian 5% x8", "Amplitude")
    fitted_models = HERE / "models" / name
    fitted_models.mkdir()
    with threadpool_limits(limits=1):
        for fold, held in enumerate(group_names(primary), 1):
            real, test = without(primary, (held,))
            choices = []
            for method_number, method in enumerate(methods):
                copies, weights, inner = partitions(real, "protocol", method, .5, 0)
                manifests.append(manifest(real, copies, weights, "protocol", method, .5, held, ""))
                manifests.extend(manifest(a, b, w, "protocol", method, .5, held, h)
                                 for h, (a, b, w, _) in inner.items())
                copies_saved.extend(dict(r, outer_test_condition=held) for r in copies)
                for model_number, (candidate, spec) in enumerate(bank(config).items()):
                    model, trials, score = tune(real, copies, weights, inner, spec, config)
                    label = candidate + " | " + method
                    path = fitted_models / f"{fold}_{method_number}_{model_number}.joblib"
                    joblib.dump(model, path)
                    predicted = model.predict(test)[0]
                    np.testing.assert_array_equal(predicted, joblib.load(path).predict(test)[0])
                    records = [{"model": label, "approach": spec["approach"], "method": method, "fold": held,
                        "source_series": r["series_id"], "observation_id": r["observation_id"],
                        "warm_day": r["storage_day"], "condition": r["condition"], "cold_days": r["cold_days"],
                        "observed": r["original_rate_uL_kg_h"], "predicted": float(y / CONVERSION), "unit": "µL/kg/h",
                        "observed_converted_nmol_kg_s": r[TARGET], "predicted_converted_nmol_kg_s": float(y),
                        "training_series": ",".join(group_names(real))} for r, y in zip(test, predicted, strict=True)]
                    predictions.extend(records)
                    tuning.append({"fold": held, "model": label, "path": str(path), "sha256": sha256(path),
                                   "selected": model.settings, "inner_macro_mae_nmol_kg_s": score, "trials": trials})
                    if method != "Repeat x8" and spec["approach"] != "B1 global":
                        choices.append((score, spec["approach"], method, records))
            for approach in ("A", "B"):
                for augmented in (False, True):
                    options = [x for x in choices if x[1].startswith(approach) and (x[2] != "Real only") == augmented]
                    best = min(options, key=lambda x: round(x[0], 12))
                    label = f"Inner selected {approach} {'augmented' if augmented else 'real'}"
                    predictions.extend(dict(r, model=label, chosen_model=r["model"]) for r in best[3])
            print(f"Eaks condition {fold}/7: native-unit predictions saved in memory", flush=True)
    groups = defaultdict(list)
    for row in predictions:
        groups[row["model"], row["fold"]].append(row["predicted"] - row["observed"])
    by_group = [{"model": model, "condition_series": fold, "points": len(errors), "unit": "µL/kg/h",
                 "mae": float(np.mean(abs(np.array(errors)))), "rmse": float(np.sqrt(np.mean(np.square(errors))))}
                for (model, fold), errors in groups.items()]
    by_model = defaultdict(list)
    for row in by_group:
        by_model[row["model"]].append(row)
    macro = [{"model": model, "condition_curves": len(scores), "points": sum(r["points"] for r in scores),
              "unit": "µL/kg/h", "macro_mae": float(np.mean([r["mae"] for r in scores])),
              "macro_rmse": float(np.mean([r["rmse"] for r in scores]))} for model, scores in by_model.items()]
    assert all(r["points"] == 68 and r["condition_curves"] == 7 for r in macro)
    write_rows(output / "predictions.csv", predictions)
    write_rows(output / "per_condition.csv", by_group)
    write_rows(output / "macro.csv", macro)
    write_rows(output / "synthetic_training.csv", copies_saved)
    write_json(output / "manifests.json", manifests)
    write_json(output / "tuning.json", tuning)
    assert {**inputs, **code_hashes()} == hashes
    write_json(output / "execution.json", {"started_local": stamp, "ended_local": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv], "source_hashes": hashes,
        "eligible_real_means": 68, "condition_curves": 7, "independent_harvest_labels_available": False,
        "source_rows": 69, "flagged_row_excluded": 76, "models_saved": len(tuning),
        "exported_synthetic_rows": len(copies_saved), "protected_files_byte_identical": check_protected()})
    print(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="eaks_separate")
    args = parser.parse_args()
    run(args.run)
