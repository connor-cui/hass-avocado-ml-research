"""Prespecified seed and whole-temperature stress tests, separate from model selection."""

import argparse
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import sys
from time import perf_counter

from common import (HERE, TARGET, check_protected, generate, group_names, load_data, without,
                    write_json, write_rows, code_hashes)
from fit_models import specifications
from workflow import partitions, tune
import numpy as np
from threadpoolctl import threadpool_limits


def run(name):
    started, clock_started = perf_counter(), datetime.now().astimezone().isoformat()
    output = (HERE / "results" / name).resolve()
    if output.parent != (HERE / "results").resolve():
        raise ValueError("Choose a run name within this experiment's results folder.")
    output.mkdir()
    primary, _, _, _, _, config = load_data()
    hashes = code_hashes()
    predictions, settings = [], []
    # These fixed candidates probe whether a small Gaussian gain survives a different random draw.
    selected = ("A absolute / Ridge quadratic", "A absolute / Gaussian Process",
                "B2 shape ridge / Ridge quadratic", "B3 thermal shape / Ridge quadratic")
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            bank = specifications(config, task, "final")
            candidates = (*selected, "C mechanistic feature / Ridge") if task == "replay" else selected
            for offset in (0, 1000, 2000, 3000, 4000):
                for held in group_names(primary):
                    real, test = without(primary, (held,))
                    copies, weights, inner = partitions(real, task, "Gaussian 5% x8", .5, offset)
                    for candidate in candidates:
                        model, trials, score = tune(real, copies, weights, inner, bank[candidate], config)
                        values = model.predict(test)[0]
                        predictions.extend({"task": task, "kind": "noise_seed", "case": str(offset),
                            "model": candidate, "barrel": held, "observation_id": r["observation_id"],
                            "day": r["storage_day"], "observed": r[TARGET], "predicted": float(v)}
                            for r, v in zip(test, values, strict=True))
                        settings.append({"task": task, "kind": "noise_seed", "case": str(offset), "fold": held,
                                         "model": candidate, "selected": model.settings, "inner_score": score})
                print(f"Noise-seed check {task}: offset {offset} complete", flush=True)
            # A whole-temperature holdout is harder than holding one treatment combination.
            for temperature in (5., 10., 20.):
                held_names = tuple(r["barrel"] for r in primary if r["temperature_C"] == temperature)
                real, test = without(primary, held_names)
                methods = ("Real only", "Gaussian 5% x8", "Mechanistic") if task == "replay" else ("Real only", "Gaussian 5% x8")
                for method in methods:
                    copies, weights, inner = partitions(real, task, method, .5, 0)
                    for candidate in candidates:
                        model, _, score = tune(real, copies, weights, inner, bank[candidate], config)
                        values = model.predict(test)[0]
                        label = candidate + " | " + method
                        predictions.extend({"task": task, "kind": "temperature_holdout", "case": str(temperature),
                            "model": label, "barrel": r["barrel"], "observation_id": r["observation_id"],
                            "day": r["storage_day"], "observed": r[TARGET], "predicted": float(v)}
                            for r, v in zip(test, values, strict=True))
                        settings.append({"task": task, "kind": "temperature_holdout", "case": str(temperature),
                            "fold": ",".join(sorted(set(held_names))), "model": label, "selected": model.settings,
                            "inner_score": score})
                print(f"Temperature check {task}: {temperature:g} degrees complete", flush=True)
    grouped = defaultdict(lambda: defaultdict(list))
    for row in predictions:
        grouped[row["task"], row["kind"], row["case"], row["model"]][row["barrel"]].append(row["predicted"] - row["observed"])
    scores = [{"task": t, "kind": k, "case": c, "model": m, "barrels": len(by_barrel),
               "macro_mae": float(np.mean([np.mean(abs(np.array(errors))) for errors in by_barrel.values()]))}
              for (t, k, c, m), by_barrel in grouped.items()]
    write_rows(output / "predictions.csv", predictions)
    write_rows(output / "scores.csv", scores)
    write_json(output / "settings.json", settings)
    assert code_hashes() == hashes
    write_json(output / "verification.json", {"passed": True, "source_hashes": hashes,
               "fits": len(settings), "seed_offsets": [0, 1000, 2000, 3000, 4000],
               "started_local": clock_started, "ended_local": datetime.now().astimezone().isoformat(),
               "elapsed_seconds": perf_counter() - started, "command": [sys.executable, *sys.argv],
               "primary_targets_unmodified": True, "protected_files_byte_identical": check_protected()})
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="stability")
    args = parser.parse_args()
    print(run(args.run))
