"""Run the existing grouped experiment with the simpler generator and bounded weights."""

import argparse
from datetime import datetime
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
AUGMENTATION = HERE.parent
DIRECT = AUGMENTATION.parent
sys.path[:0] = [str(DIRECT / ".deps"), str(DIRECT / "src"), str(AUGMENTATION)]
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import run as pipeline
from threadpoolctl import threadpool_limits
from adapter import generate, weights
from augmentation import METHODS as ORIGINAL_METHODS
from build_data import sha256, write_csv
from evaluate import summarize
from inventory import inventory
from train import references, split_rows, write_json
from learners import group_names

LOW_WEIGHT = " (10% weight)"
METHODS = {task: (*methods, *(m + LOW_WEIGHT for m in methods
            if m in ("Gaussian 5% x8", "Amplitude", "Timing", "Combined", "Mechanistic")))
           for task, methods in ORIGINAL_METHODS.items()}


def generate_arm(real, task, method):
    # Keep the draw identical while changing how much weight its copies receive.
    base_method = method.removesuffix(LOW_WEIGHT)
    rows = generate(real, task, base_method)
    if method.endswith(LOW_WEIGHT):
        rows = [dict(r, synthetic_weight_share=.1, synthetic_id=r["synthetic_id"] + LOW_WEIGHT) for r in rows]
    return rows


def training_weights(real, synthetic):
    share = synthetic[0].get("synthetic_weight_share", .5) if synthetic else .5
    if any(r.get("synthetic_weight_share", .5) != share for r in synthetic):
        raise ValueError("One training arm must use a single synthetic weight share.")
    return weights(real, synthetic, share)


def configure():
    # Reuse tuning, preprocessing, prediction, and metrics without editing the verified pipeline.
    pipeline.METHODS = METHODS
    pipeline.generate = generate_arm
    pipeline.training_weights = training_weights


configure()


def protected_files():
    return json.loads((HERE / "source_copy/before_hashes.json").read_bytes())


def check_originals():
    original = protected_files()
    changed = [p for p, checksum in original.items() if not Path(p).is_file() or sha256(Path(p)) != checksum]
    if changed:
        raise AssertionError(f"Protected files changed: {changed}")
    return len(original)


def lock_state(inputs):
    files = [*HERE.glob("*.py"), HERE / "wt/Gaussian_Noise_WT.ipynb",
             *AUGMENTATION.glob("*.py"), * (DIRECT / "src").glob("*.py"),
             DIRECT / "experiment_config.json", HERE / "source_copy/reference_alternatives.py"]
    return {**inputs, **{str(p): sha256(p) for p in files}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    output = (HERE / "results" / args.run).resolve()
    if output.parent != (HERE / "results").resolve() or output.exists():
        parser.error("Choose a fresh run name inside this refinement's results folder.")
    started = datetime.now().astimezone().isoformat()
    config, primary, baselines, inputs = pipeline.read_inputs(args.audit_dir)
    gate = json.loads((HERE / "gates.json").read_bytes())
    if gate["passed"] != [1, 2, 3] or gate["locked"] != lock_state(inputs):
        raise SystemExit("Run validate_refinement.py before the final full experiment.")
    check_originals()
    for name in ("data", "models", "metrics", "figures"):
        (output / name).mkdir(parents=True)
    write_csv(output / "data/inventory.csv", inventory())
    write_csv(output / "data/primary_real.csv", primary)
    write_csv(output / "data/split_manifest.csv", split_rows("primary", primary, {b: (b,) for b in group_names(primary)}))
    with threadpool_limits(limits=1):
        predictions, synthetic, manifests, tuning = pipeline.run_experiments(primary, config, output / "models")
    predictions.extend(references(baselines, primary))
    barrels, macro, peaks = summarize(predictions)
    write_csv(output / "predictions.csv", predictions)
    # Keep the original plot's examples unchanged; store the extra weighting arms separately.
    write_csv(output / "data/synthetic_training.csv", [r for r in synthetic if "synthetic_weight_share" not in r])
    write_csv(output / "data/low_weight_training.csv", [r for r in synthetic if "synthetic_weight_share" in r])
    write_csv(output / "data/parent_manifest.csv", manifests)
    write_csv(output / "metrics/per_barrel.csv", barrels)
    write_csv(output / "metrics/macro.csv", macro)
    write_csv(output / "metrics/matched_deltas.csv", pipeline.matched_deltas(barrels))
    write_csv(output / "metrics/rise_peaks.csv", pipeline.rise_and_peak(predictions, peaks))
    write_json(output / "tuning.json", tuning)
    from plots import render
    with TemporaryDirectory(dir=output) as temporary:
        os.environ["MPLCONFIGDIR"] = temporary
        render(output)
    write_json(output / "execution.json", {
        "started_local": started, "ended_local": datetime.now().astimezone().isoformat(),
        "command": [sys.executable, *sys.argv], "python_executable": sys.executable,
        "python": sys.version.split()[0], "packages": {p: version(p) for p in
            ("numpy", "scipy", "pandas", "scikit-learn", "xgboost", "matplotlib")},
        "input_and_code_hashes": lock_state(inputs), "protected_files_byte_identical": check_originals(),
        "real_rows": len(primary), "independent_barrels": 5, "harvests": 1,
        "saved_synthetic_rows_across_outer_folds": len(synthetic),
        "saved_models": len(list((output / "models").glob("*.joblib"))), "errors": []})
    print(f"Saved the verified experiment to {output}", flush=True)


if __name__ == "__main__":
    main()
