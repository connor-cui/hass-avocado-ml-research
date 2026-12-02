"""Test the existing extra real Figure 3 barrels without inventing chamber histories."""

import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import (HERE, TARGET, check_protected, code_hashes, group_names, load_data,
                    sha256, weights, without, write_json, write_rows)
from gaussian_kernel import gaussian_values
from augmentation import BASE_SEED, synthetic_record
from fit_models import specifications
from protocol_models import fit_protocol
from train import prediction_rows, references
from evaluate import summarize
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def augment(real, method):
    if method not in ("Real only", "Repeat x8", "Gaussian 5% x8"):
        raise ValueError("Only the predeclared source-preserving copies are allowed.")
    assert real and all(r["unit"] == "nmol/kg/s" and r["figure"] == "3" and "synthetic_id" not in r for r in real)
    output = []
    if method != "Real only":
        fraction = 0. if method == "Repeat x8" else .05
        for barrel in group_names(real):
            group = sorted((r for r in real if r["barrel"] == barrel), key=lambda r: r["storage_day"])
            seed = BASE_SEED + int(barrel[1:])
            values = gaussian_values([r[TARGET] for r in group], 8, fraction, seed).reshape(8, len(group))
            for replicate, curve in enumerate(values, 1):
                output.extend(synthetic_record(r, method, replicate, r["storage_day"], value, seed=seed, fraction=fraction)
                              for r, value in zip(group, curve, strict=True))
    return output, weights(real, output, .5)


def tune(real, method, spec, seed):
    copies, outer_weights = augment(real, method)
    inner = {held: without(real, (held,)) for held in group_names(real)}
    cache = {held: augment(training, method) for held, (training, _) in inner.items()}
    trials = []
    for settings in spec["grid"]:
        errors = {}
        for held, (training, validation) in inner.items():
            synthetic, inner_weights = cache[held]
            fitted = fit_protocol(training, synthetic, inner_weights, spec, settings, seed)
            errors[held] = float(np.mean(abs(fitted.predict(validation)[0] - [r[TARGET] for r in validation])))
        trials.append({"settings": settings, "inner_barrel_mae": errors, "inner_macro_mae": float(np.mean(list(errors.values())))})
    best = min(trials, key=lambda trial: round(trial["inner_macro_mae"], 12))
    model = fit_protocol(real, copies, outer_weights, spec, best["settings"], seed)
    return model, trials, best, copies, outer_weights


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="protocol_extension")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Choose a fresh local run name.")
    output.mkdir()
    models = HERE / "models" / args.run
    models.mkdir()
    primary, extra, _, baseline, inputs, config = load_data()
    all_real = primary + extra
    assert len(all_real) == len({r["observation_id"] for r in all_real}) == 55 and len(group_names(all_real)) == 9
    assert {r["barrel"] for r in extra} == {"T01", "T04", "T07", "T09"}
    assert {r["harvest"] for r in all_real} == {primary[0]["harvest"]}
    locks = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    rows, logs, manifests = [], [], []
    bank = specifications(config, "protocol", "final")
    names = ("A absolute / Linear", "A absolute / Ridge quadratic", "A absolute / XGBoost", "A absolute / Gaussian Process")
    with threadpool_limits(limits=1):
        for extended in (False, True):
            data = all_real if extended else primary
            scope = "nine-barrel training pool" if extended else "five-barrel training pool"
            for held in group_names(primary):
                real, _ = without(data, (held,))
                _, test = without(primary, (held,))
                for method in ("Real only", "Repeat x8", "Gaussian 5% x8"):
                    for name in names:
                        model, trials, best, copies, sample_weights = tune(real, method, bank[name], config["seed"])
                        label = f"{name} | {scope} | {method}"
                        token = hashlib.sha256(label.encode()).hexdigest()[:14]
                        path = models / f"protocol_{held}_{token}.joblib"
                        joblib.dump(model, path)
                        blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                        np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(blind)[0])
                        scored = prediction_rows(model, test, real, scope="protocol_extension", task="protocol", name=label,
                                                 fold=held, scenario="verified", role="test")
                        for row in scored:
                            for key, value in row.items():
                                if isinstance(value, np.generic): row[key] = value.item()
                        rows.extend(scored)
                        logs.append({"fold": held, "model": label, "name": name, "method": method, "extended": extended,
                                     "path": str(path), "sha256": sha256(path), "training_barrels": group_names(real),
                                     "training_ids": [r["observation_id"] for r in real], "trials": trials, "best": best})
                    manifests.append({"outer_test_barrel": held, "extended": extended, "method": method,
                                      "training_barrels": group_names(real), "real_rows": len(real), "synthetic_rows": len(copies),
                                      "weight_sum": float(sample_weights.sum()), "parent_ids": sorted({r["parent_observation_id"] for r in copies}),
                                      "generated_sha256": hashlib.sha256(str(copies).encode()).hexdigest()})
                print(f"Protocol data extension: {scope}, held {held} complete", flush=True)
    rows.extend(references(baseline, primary))
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro), ("peaks.csv", peaks), ("source_rows.csv", all_real)):
        write_rows(output / filename, data)
    write_json(output / "tuning.json", logs)
    write_json(output / "training_manifests.json", manifests)
    assert locks == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"finished_local": datetime.now().astimezone().isoformat(),
        "command": [sys.executable, *sys.argv], "source_hashes": locks, "models_saved": len(logs),
        "real_training_pool_sizes": [30, 55], "primary_evaluation_rows": 30, "primary_evaluation_barrels": 5,
        "protected_files_byte_identical": check_protected(), "protocol_only": True,
        "role": "Exploratory within-harvest training-data extension, using categorical nominal treatments; no fabricated measured exposure."})
    print(output)


if __name__ == "__main__":
    main()
