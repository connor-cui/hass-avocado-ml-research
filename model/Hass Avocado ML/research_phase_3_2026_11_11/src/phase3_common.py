"""Read verified inputs and keep every Phase 3 output inside this new folder."""

import csv
import hashlib
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
HASS = HERE.parent
ROOT = HASS.parents[1]
PREVIOUS = HASS / "direct_ml/multi_approach_augmentation"
sys.path[:0] = [str(PREVIOUS / "src"), str(PREVIOUS / "src/research"), str(HASS)]
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
from common import load_data, generate, group_names, group_weights, weights, TARGET
from build_data import verified_histories, outlet_prefix
from mechanism import PUBLISHED, simulate, INITIAL_EFFLUX
import numpy as np


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_table(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_table(path, rows):
    if not rows:
        raise ValueError("Record an explicit exclusion rather than writing an empty table.")
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    def scalar(item):
        if isinstance(item, np.generic): return item.item()
        raise TypeError(type(item).__name__)
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False, default=scalar) + "\n", encoding="utf-8")


def check_preservation():
    before = json.loads((HERE / "audits/protected_files.json").read_bytes())
    changed = [p for p, expected in before.items() if not Path(p).is_file() or sha256(p) != expected]
    if changed: raise AssertionError(f"Protected files changed: {changed}")
    return len(before)


def split(rows, held):
    return ([r for r in rows if r["barrel"] not in held], [r for r in rows if r["barrel"] in held])


def mechanism_prediction(row, parameters=PUBLISHED, task="protocol", histories=None, *, causal=False):
    day, temperature = float(row["storage_day"]), float(row["temperature_C"]) + 273.15
    if not np.isfinite([day, temperature]).all() or day < 0 or temperature <= 0:
        raise ValueError("Invalid time or temperature.")
    schedule = row.get("temperature_schedule")
    if schedule and any(float(point[1]) != row["temperature_C"] for point in schedule):
        raise ValueError("This adapter supports the verified constant-temperature experiments only.")
    if day == 0: return INITIAL_EFFLUX
    conversion = 1e-6 * 101325 / (8.314462618 * temperature)
    if task == "protocol":
        # Known inlet is a declared proxy for exposure, not an invented outlet measurement.
        chamber = lambda time: float(row["inlet_numeric_uL_L"]) * conversion
    elif task == "replay":
        if "chamber_days" in row:
            days = np.array(row["chamber_days"], dtype=float)
            gas = np.array(row["chamber_ethylene_uL_L"], dtype=float)
        else:
            if histories is None: raise ValueError("Measured replay requires a verified chamber history.")
            days, gas = histories[row["barrel_id"], row["gas_scenario"]]
        if (days.ndim != 1 or len(days) != len(gas) or not len(days) or days[0] != 0
            or np.any(np.diff(days) <= 0) or np.any(gas < 0) or not np.isfinite(gas).all() or day > days[-1]):
            raise ValueError("Unsupported chamber history or prediction time.")
        if causal: days, gas = outlet_prefix(day, days, gas)
        chamber = lambda time: float(np.interp(time, days, gas)) * conversion
    else:
        raise ValueError("Use protocol or measured-input replay.")
    return float(simulate([day], temperature, chamber, tuple(parameters))[1][0])


def summarize(rows):
    from collections import defaultdict
    grouped = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[row["scope"], row["task"], row["model"], row.get("synthetic_method", "Real only")][row["barrel"]].append(row)
    macro, by_barrel = [], []
    for (scope, task, model, method), groups in grouped.items():
        scores = []
        for barrel, values in sorted(groups.items()):
            valid = [r for r in values if r.get("prediction") is not None and np.isfinite(r["prediction"])]
            complete = len(valid) == len(values)
            error = np.array([r["prediction"] - r["observed"] for r in valid])
            item = {"scope": scope, "task": task, "model": model, "synthetic_method": method, "barrel": barrel,
                    "temperature_C": values[0]["temperature_C"], "points": len(values), "missing": len(values)-len(valid),
                    "mae": float(np.mean(abs(error))) if complete else None,
                    "rmse": float(np.sqrt(np.mean(error ** 2))) if complete else None,
                    "bias": float(np.mean(error)) if complete else None}
            by_barrel.append(item)
            scores.append(item)
        complete = all(s["missing"] == 0 for s in scores)
        macro.append({"scope": scope, "task": task, "model": model, "synthetic_method": method,
                      "barrels": len(scores), "points": sum(s["points"] for s in scores), "missing": sum(s["missing"] for s in scores),
                      **{f"macro_{k}": float(np.mean([s[k] for s in scores])) if complete else None for k in ("mae", "rmse", "bias")},
                      "worst_barrel_mae": max(s["mae"] for s in scores) if complete else None})
    return macro, by_barrel
