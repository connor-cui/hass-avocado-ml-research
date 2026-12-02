"""Isolate the effect of fitting relative errors versus physical errors in a shape model."""

import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import (HERE, TARGET, check_protected, code_hashes, group_names, load_data,
                    sha256, without, write_json, write_rows)
from fit_models import barrel_scales, specifications
from workflow import partitions
from refine_amplitude import select
from train import prediction_rows
from evaluate import summarize
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def physical_weights(real, copies, weights, spec):
    scales = barrel_scales(real, spec.get("scale_statistic", "max"))
    multiplier = np.array([scales[r["barrel"]] ** 2 for r in real + copies])
    adjusted = weights * multiplier
    adjusted *= len(real) / adjusted.sum()
    # y/scale errors multiplied by scale squared give physical squared errors.
    np.testing.assert_allclose(adjusted.sum(), len(real), rtol=1e-13)
    assert np.all(adjusted > 0) and np.isfinite(adjusted).all()
    return adjusted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="loss_refinement")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Use a fresh local run name.")
    output.mkdir()
    models = HERE / "models" / args.run
    models.mkdir()
    primary, _, _, _, inputs, config = load_data()
    locked = {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    rows, tuning = [], []
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            bank = specifications(config, task, "final")
            methods = ("Real only", "Gaussian 5% x8", "Timing") if task == "protocol" else ("Real only", "Gaussian 5% x8", "Mechanistic")
            for held in group_names(primary):
                real, test = without(primary, (held,))
                for method in methods:
                    copies, weights, inner = partitions(real, task, method, .5, 0)
                    for name in ("B2 shape ridge / Ridge quadratic", "B3 thermal shape / Ridge quadratic"):
                        for physical in (False, True):
                            spec = bank[name]
                            outer_weights = physical_weights(real, copies, weights, spec) if physical else weights
                            training = {h: (a, b, physical_weights(a, b, w, spec) if physical else w, v)
                                        for h, (a, b, w, v) in inner.items()}
                            model, trials, best = select(real, copies, outer_weights, training, spec, config, control=True)
                            label = f"{name} | {method} | {'physical-error weights' if physical else 'relative-error weights'}"
                            token = hashlib.sha256(label.encode()).hexdigest()[:14]
                            path = models / f"{task}_{held}_{token}.joblib"
                            joblib.dump(model, path)
                            hidden = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                            np.testing.assert_array_equal(model.predict(test)[0], joblib.load(path).predict(hidden)[0])
                            scored = prediction_rows(model, test, real, scope="loss_refinement", task=task, name=label,
                                                     fold=held, scenario="verified", role="test")
                            for row in scored:
                                for key, value in row.items():
                                    if isinstance(value, np.generic):
                                        row[key] = value.item()
                            rows.extend(scored)
                            tuning.append({"task": task, "fold": held, "model": label, "path": str(path),
                                "sha256": sha256(path), "best": best, "trials": trials, "training_barrels": group_names(real),
                                "training_weight_sum": float(outer_weights.sum()), "physical_error_weighting": physical})
                print(f"Loss refinement: {task} {held} complete", flush=True)
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro), ("peaks.csv", peaks)):
        write_rows(output / filename, data)
    write_json(output / "tuning.json", tuning)
    assert locked == {**inputs, **code_hashes(), **{str(p): sha256(p) for p in RESEARCH.glob("*.py")}}
    write_json(output / "execution.json", {"finished_local": datetime.now().astimezone().isoformat(),
        "command": [sys.executable, *sys.argv], "source_hashes": locked, "models_saved": len(tuning),
        "observations_per_arm": 30, "test_groups": 5, "protected_files_byte_identical": check_protected(),
        "note": "Physical-error weighting deliberately changes training group influence; synthetic descendants retain their parent's fraction."})
    print(output)


if __name__ == "__main__":
    main()
