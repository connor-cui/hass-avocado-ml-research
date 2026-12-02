"""Compare absolute-emission time bases through the same nested barrel splits."""

import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys
from time import perf_counter

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import (HERE, TARGET, check_protected, code_hashes, group_names,
                    load_data, sha256, without, write_json, write_rows)
from fit_models import specifications
from workflow import manifest, partitions
from train import prediction_rows, references
from evaluate import summarize
from time_models import tune_time
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

BASES = ("ordinary quadratic", "thermal quadratic", "time interactions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="time_refinement")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh local run name.")
    output.mkdir()
    models = HERE / "models" / args.run
    models.mkdir()
    started = perf_counter()
    primary, _, _, baseline, inputs, config = load_data()
    locks = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    rows, logs, manifests = [], [], []
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            methods = ("Real only", "Gaussian 5% x8", "Timing") if task == "protocol" else ("Real only", "Gaussian 5% x8", "Mechanistic")
            spec = specifications(config, task, "final")["A absolute / Ridge quadratic"]
            for held in group_names(primary):
                real, test = without(primary, (held,))
                options = []
                for method in methods:
                    copies, weights, inner = partitions(real, task, method, .5, 0)
                    manifests.append(manifest(real, copies, weights, task, method, .5, held, ""))
                    manifests.extend(manifest(a, b, w, task, method, .5, held, h) for h, (a, b, w, _) in inner.items())
                    for basis in BASES:
                        model, trials, best = tune_time(real, copies, weights, inner, spec, config["seed"], basis)
                        label = f"Absolute Ridge: {basis} | {method}"
                        token = hashlib.sha256(label.encode()).hexdigest()[:14]
                        path = models / f"{task}_{held}_{token}.joblib"
                        joblib.dump(model, path)
                        blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                        np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(blind)[0])
                        scored = prediction_rows(model, test, real, scope="time_refinement", task=task, name=label,
                                                 fold=held, scenario="verified", role="test")
                        for row in scored:
                            for key, value in row.items():
                                if isinstance(value, np.generic):
                                    row[key] = value.item()
                        rows.extend(scored)
                        options.append((best["inner_macro_mae"], method, scored))
                        logs.append({"task": task, "fold": held, "model": label, "basis": basis, "method": method,
                                     "path": str(path), "sha256": sha256(path), "training_barrels": group_names(real),
                                     "trials": trials, "best": best})
                for augmented in (False, True):
                    eligible = [o for o in options if (o[1] != "Real only") == augmented]
                    chosen = min(eligible, key=lambda o: round(o[0], 12))
                    label = f"Inner selected absolute time basis {'augmented' if augmented else 'real'}"
                    rows.extend(dict(r, scope="time_selection", model=label, chosen_model=r["model"]) for r in chosen[2])
                print(f"Absolute time-basis refinement: {task} {held} complete", flush=True)
    rows.extend(references(baseline, primary))
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro), ("peaks.csv", peaks)):
        write_rows(output / filename, data)
    write_json(output / "tuning.json", logs)
    write_json(output / "training_manifests.json", manifests)
    assert locks == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"finished_local": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv], "source_hashes": locks,
        "models_saved": len(logs), "original_rows_per_arm": 30, "outer_groups": 5,
        "protected_files_byte_identical": check_protected(), "role": "Exploratory matched time-basis ablation; original benchmarks frozen."})
    print(output)


if __name__ == "__main__":
    main()
