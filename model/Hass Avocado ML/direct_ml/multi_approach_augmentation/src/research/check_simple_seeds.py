"""Check the strongest simple real-only families under the existing five noise seeds."""

from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, code_hashes, group_names, load_data, sha256, without, write_json, write_rows
from fit_models import specifications
from workflow import partitions, tune
from verify_amplitude import table
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def main():
    output = HERE / "results/simple_seed_checks"
    output.mkdir()
    models = HERE / "models/simple_seed_checks"
    models.mkdir()
    primary, _, _, _, inputs, config = load_data()
    locks = {**inputs, **code_hashes(), str(Path(__file__)): sha256(Path(__file__))}
    previous = table(HERE / "results/verified/predictions.csv")
    reference = {(r["task"], r["model"], r["observation_id"]): float(r["predicted"])
                 for r in previous if r["role"] == "test" and "Inner selected" not in r["model"]}
    predictions, logs = [], []
    controls = 0
    with threadpool_limits(limits=1):
        for task, name in (("protocol", "A absolute / Linear"), ("replay", "A absolute / Ridge")):
            spec = specifications(config, task, "final")[name]
            for method in ("Gaussian 2% x8", "Gaussian 5% x8"):
                for offset in (0, 1000, 2000, 3000, 4000):
                    for held in group_names(primary):
                        real, test = without(primary, (held,))
                        copies, weights, inner = partitions(real, task, method, .5, offset)
                        model, trials, score = tune(real, copies, weights, inner, spec, config)
                        token = sha256(Path(__file__))[:6]
                        path = models / f"{task}_{int(method.split()[1].rstrip('%'))}_{offset}_{held}_{token}.joblib"
                        joblib.dump(model, path)
                        blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
                        values = model.predict(test)[0]
                        np.testing.assert_array_equal(joblib.load(path).predict(blind)[0], values)
                        if offset == 0:
                            label = f"{name} | {method} | share=0.5"
                            np.testing.assert_array_equal(values, [reference[task, label, r["observation_id"]] for r in test])
                            controls += 1
                        predictions.extend({"task": task, "model": name, "method": method, "offset": offset, "barrel": held,
                                            "observation_id": r["observation_id"], "observed": r[TARGET], "predicted": float(value)}
                                           for r, value in zip(test, values, strict=True))
                        logs.append({"task": task, "model": name, "method": method, "offset": offset, "fold": held,
                                     "path": str(path), "sha256": sha256(path), "settings": model.settings,
                                     "trials": trials, "inner_macro_mae": score})
                    print(f"Simple-seed check: {task}, {method}, offset={offset}", flush=True)
    errors = defaultdict(lambda: defaultdict(list))
    for row in predictions:
        errors[row["task"], row["model"], row["method"], row["offset"]][row["barrel"]].append(row["predicted"] - row["observed"])
    scores = [{"task": t, "model": m, "method": method, "offset": offset, "barrels": len(groups),
               "macro_mae": float(np.mean([np.mean(np.abs(v)) for v in groups.values()]))}
              for (t, m, method, offset), groups in errors.items()]
    assert all(r["barrels"] == 5 for r in scores)
    write_rows(output / "predictions.csv", predictions)
    write_rows(output / "scores.csv", scores)
    write_json(output / "tuning.json", logs)
    assert locks == {**inputs, **code_hashes(), str(Path(__file__)): sha256(Path(__file__))}
    write_json(output / "verification.json", {"passed": True, "timestamp_local": datetime.now().astimezone().isoformat(),
        "source_hashes": locks, "models_saved_and_reopened": len(logs), "matched_original_seed_controls": controls,
        "original_observations_per_seed_arm": 30, "score_rows_recomputed_from_saved_predictions": False,
        "protected_files_byte_identical": check_protected(), "role": "Noise robustness check; no new model selection or biological uncertainty estimate."})
    print(output)


if __name__ == "__main__":
    main()
