"""Shared paths, verified inputs and read-only source protection."""

import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
DIRECT = HERE.parent
HASS = DIRECT.parent
ROOT = HASS.parents[1]
REFINEMENT = DIRECT / "synthetic_augmentation/refinement_20261111"
sys.path[:0] = [str(DIRECT / ".deps"), str(DIRECT / "src"), str(REFINEMENT), str(REFINEMENT.parent)]
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

from build_data import build, sha256
from adapter import generate as original_generate, weights
from learners import TARGET, fit_scale, group_names, group_weights
from train import without
import numpy as np

AUDIT = Path.home() / ".codex/.chatgpt-projects/g-p-69ca83933b508191876a75033a876a49/hass_audit_2026-11-08"
METHODS = {"protocol": ("Real only", "Repeat x8", "Gaussian 2% x8", "Gaussian 5% x8", "Amplitude", "Timing", "Combined"),
           "replay": ("Real only", "Repeat x8", "Gaussian 2% x8", "Gaussian 5% x8", "Amplitude")}


def load_data(audit=AUDIT):
    config = json.loads((DIRECT / "experiment_config.json").read_bytes())
    primary, extra, conditional, baseline, hashes, checked = build(audit, config)
    assert checked == len(primary) == 30
    return primary, extra, conditional, baseline, hashes, config


def check_protected():
    files = json.loads((HERE / "audits/protected_files.json").read_bytes())
    changed = [p for p, digest in files.items() if not Path(p).is_file() or sha256(Path(p)) != digest]
    if changed:
        raise AssertionError(f"Protected source changed: {changed}")
    return len(files)


def code_hashes():
    files = [*HERE.joinpath("src").glob("*.py"), *HERE.joinpath("tests").glob("*.py"),
             *DIRECT.joinpath("src").glob("*.py"), REFINEMENT / "adapter.py", REFINEMENT / "gaussian_kernel.py",
             REFINEMENT.parent / "augmentation.py", DIRECT / "experiment_config.json"]
    return {str(p): sha256(p) for p in sorted(files)}


def generate(real, task, method, *, share=.5, seed_offset=0):
    # Source rows are split before this function. The shared WT arithmetic stays in the Hass adapter.
    if not real or not np.isfinite(share) or not 0 <= share <= 1:
        raise ValueError("Use nonempty real training rows and a synthetic share between zero and one.")
    if not isinstance(seed_offset, int) or isinstance(seed_offset, bool) or seed_offset < 0:
        raise ValueError("The seed offset must be a nonnegative integer.")
    if any(r.get("study_tag") == "Eaks1983" for r in real):
        if task != "protocol":
            raise ValueError("Eaks has no verified chamber histories for measured-input replay.")
        from eaks_study import generate_eaks
        return generate_eaks(real, method, share, seed_offset)
    rows = original_generate(real, task, method)
    if seed_offset and method.startswith("Gaussian"):
        from gaussian_kernel import gaussian_values
        for barrel in group_names(real):
            group = sorted((r for r in real if r["barrel"] == barrel), key=lambda r: r["storage_day"])
            copies = [r for r in rows if r["barrel"] == barrel]
            seed = copies[0]["seed"] + seed_offset
            values = gaussian_values([r[TARGET] for r in group], len(copies) // len(group),
                                     copies[0]["noise_fraction"], seed)
            for row, value in zip(copies, values, strict=True):
                if not 0 <= value < float("inf"):
                    raise ValueError("Invalid Gaussian draw; no clipping or redraw.")
                row[TARGET], row["seed"] = float(value), seed
    return rows, weights(real, rows, share)


def write_rows(path, rows):
    import csv
    if not rows:
        raise ValueError(f"Cannot write an empty result table: {path}")
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, content):
    # Replay support flags can be NumPy booleans. Store plain JSON values in checkpoints.
    def scalar(value):
        if isinstance(value, np.generic):
            return value.item()
        raise TypeError(f"Cannot serialize {type(value).__name__}")
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False, allow_nan=False,
                               default=scalar) + "\n", encoding="utf-8")
