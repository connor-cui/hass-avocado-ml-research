"""Compare fixed literature capacity with capacity fitted inside each real training split."""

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
                    load_data, sha256, weights, without, write_json, write_rows)
from fit_models import specifications
from train import prediction_rows, references
from evaluate import summarize
from capacity_models import calibrate, tune_capacity, MechanisticReference
from build_data import verified_histories
from mechanism import PUBLISHED
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="capacity_verified")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh local run name.")
    output.mkdir(exist_ok=True)
    models = HERE / "models" / args.run
    models.mkdir(exist_ok=True)
    if (output / "execution.json").exists():
        raise ValueError("Completed runs cannot be overwritten.")
    started = perf_counter()
    primary, _, _, baseline, inputs, config = load_data()
    locks = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    checkpoint = output / "calibration_checkpoint.json"
    state = {"source_hashes": locks, "fits": {}}
    if checkpoint.exists():
        state = json.loads(checkpoint.read_bytes())
        assert state["source_hashes"] == locks
    histories = verified_histories()
    def obtain(real):
        key = ",".join(group_names(real))
        if key not in state["fits"]:
            state["fits"][key] = calibrate(real, histories)
            write_json(checkpoint, state)
            print(f"Capacity fit {key}: multiplier={state['fits'][key]['best']['multiplier']:.6f}", flush=True)
        record = state["fits"][key]
        assert record["training_ids"] == [r["observation_id"] for r in real]
        return record["parameters"]
    rows, logs = [], []
    spec = specifications(config, "replay", "final")["C mechanistic feature / Ridge"]
    with threadpool_limits(limits=1):
        for held in group_names(primary):
            real, test = without(primary, (held,))
            inner = {h: without(real, (h,)) for h in group_names(real)}
            fitted_parameters = obtain(real)
            fitted_inner = {h: obtain(training) for h, (training, _) in inner.items()}
            for recalibrated in (False, True):
                parameters = fitted_parameters if recalibrated else PUBLISHED
                inner_parameters = fitted_inner if recalibrated else {h: PUBLISHED for h in inner}
                center = "training-only capacity" if recalibrated else "published capacity"
                for method in ("Real only", "Gaussian 5% x8", "Mechanistic"):
                    model, trials, best = tune_capacity(real, inner, method, spec, config["seed"], parameters,
                        inner_parameters, histories, generate, weights)
                    label = f"C Ridge: {center} | {method}"
                    token = hashlib.sha256(label.encode()).hexdigest()[:14]
                    path = models / f"replay_{held}_{token}.joblib"
                    joblib.dump(model, path)
                    blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                    np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(blind)[0])
                    scored = prediction_rows(model, test, real, scope="capacity_refinement", task="replay", name=label,
                                             fold=held, scenario="verified", role="test")
                    for row in scored:
                        for key, value in row.items():
                            if isinstance(value, np.generic):
                                row[key] = value.item()
                    rows.extend(scored)
                    logs.append({"task": "replay", "fold": held, "model": label, "method": method,
                                 "recalibrated": recalibrated, "path": str(path), "sha256": sha256(path),
                                 "parameters": list(parameters), "inner_parameters": {h: list(p) for h, p in inner_parameters.items()},
                                 "training_barrels": group_names(real), "trials": trials, "best": best})
                # Keep the causal mechanism itself as a matched-input reference, without an ML layer.
                reference = MechanisticReference(tuple(parameters), histories)
                compared = prediction_rows(reference, test, real, scope="capacity_reference", task="replay",
                    name=f"Mechanism: {center}", fold=held, scenario="verified", role="test")
                for row in compared:
                    for key, value in row.items():
                        if isinstance(value, np.generic):
                            row[key] = value.item()
                rows.extend(compared)
            print(f"Capacity-assisted ML: held {held} complete", flush=True)
    rows.extend(references(baseline, primary))
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro), ("peaks.csv", peaks)):
        write_rows(output / filename, data)
    write_json(output / "tuning.json", logs)
    assert locks == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"finished_local": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv], "source_hashes": locks,
        "models_saved": len(logs), "capacity_training_subsets": len(state["fits"]), "original_rows_per_arm": 30,
        "protected_files_byte_identical": check_protected(), "role": "Exploratory nested capacity recalibration with causal measured-input replay.",
        "limitation": "All other published terms remain transferred source-informed assumptions from the same study; this is not independent external validation."})
    print(output)


if __name__ == "__main__":
    main()
