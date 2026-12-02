"""Hold out an entire inlet dose; keep this stress test outside model selection."""

import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys
from time import perf_counter

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import (HERE, TARGET, check_protected, code_hashes, generate, group_names,
                    load_data, sha256, without, write_json, write_rows)
from fit_models import fit_approach, specifications
from workflow import manifest
from train import prediction_rows
from evaluate import summarize
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

NAMES = ("A absolute / Ridge quadratic", "A absolute / Gaussian Process",
         "B2 shape ridge / Ridge quadratic", "B3 thermal shape / Ridge quadratic")
SETTINGS = {"ridge": {"alpha": 10.}, "gp": {"length": 1.6, "noise": .20}}


def candidates(task):
    return (*NAMES, "C mechanistic feature / Ridge") if task == "replay" else NAMES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="dose_stress")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh local run name.")
    output.mkdir()
    models = HERE / "models" / args.run
    models.mkdir()
    started = perf_counter()
    primary, _, _, _, inputs, config = load_data()
    locks = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    rows, logs, manifests, exports = [], [], [], []
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            methods = ("Real only", "Gaussian 5% x8", "Timing") if task == "protocol" else ("Real only", "Gaussian 5% x8", "Mechanistic")
            bank = specifications(config, task, "final")
            for dose in (1., 10.):
                held = group_names([r for r in primary if r["inlet_numeric_uL_L"] == dose])
                real, test = without(primary, held)
                assert len({r["inlet_numeric_uL_L"] for r in real}) == 1
                assert all(r["inlet_numeric_uL_L"] == dose for r in test)
                for method in methods:
                    copies, weights = generate(real, task, method)
                    manifests.append(manifest(real, copies, weights, task, method, .5, f"dose={dose:g}", ""))
                    exports.extend(dict(r, task=task, held_dose=dose, weight=float(w))
                                   for r, w in zip(copies, weights[len(real):], strict=True))
                    for name in candidates(task):
                        spec = bank[name]
                        settings = SETTINGS[spec["family"]]
                        model = fit_approach(real, copies, weights, spec, settings, config["seed"])
                        label = f"{name} | {method}"
                        token = hashlib.sha256(label.encode()).hexdigest()[:14]
                        path = models / f"{task}_dose{dose:g}_{token}.joblib"
                        joblib.dump(model, path)
                        hidden = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                        np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(hidden)[0])
                        scored = prediction_rows(model, test, real, scope="dose_stress", task=task, name=label,
                                                 fold=f"dose={dose:g}", scenario="verified", role="test")
                        for row, original in zip(scored, test, strict=True):
                            for key, value in row.items():
                                if isinstance(value, np.generic):
                                    row[key] = value.item()
                            row.update(held_dose=dose, temperature_seen=original["temperature_C"] in {r["temperature_C"] for r in real})
                        rows.extend(scored)
                        logs.append({"task": task, "held_dose": dose, "model": label, "specification": spec,
                                     "settings": settings, "path": str(path), "sha256": sha256(path),
                                     "training_barrels": group_names(real), "held_barrels": held,
                                     "training_dose": sorted({r["inlet_numeric_uL_L"] for r in real})})
                print(f"Whole-dose stress: {task} inlet {dose:g} complete", flush=True)
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro),
                           ("peaks.csv", peaks), ("synthetic_training.csv", exports)):
        write_rows(output / filename, data)
    write_json(output / "settings.json", logs)
    write_json(output / "training_manifests.json", manifests)
    assert locks == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"finished_local": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv],
        "source_hashes": locks, "models_saved": len(logs), "synthetic_training_rows": len(exports),
        "observations_per_arm": 30, "test_groups": 5, "protected_files_byte_identical": check_protected(),
        "role": "Exploratory whole-dose stress with fixed settings, not used to choose the primary winner.",
        "limitation": "Training contains only one dose. Dose response is unidentified. The 1-dose holdout also removes the only 5-C barrel."})
    print(output)


if __name__ == "__main__":
    main()
