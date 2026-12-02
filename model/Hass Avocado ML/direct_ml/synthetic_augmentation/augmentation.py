"""Generate traceable training copies from a single, already split Hass partition."""

from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np

from build_data import outlet_prefix, verified_histories
from learners import TARGET, group_names, group_weights
from mechanism import PUBLISHED, simulate
from run_step_2 import READY

HERE = Path(__file__).resolve().parent
WT_COPY = HERE / "source_copy/Gaussian_Noise_WT.ipynb"
WT_SHA256 = "4da96e7953a769839c04623345fe738170a462e0a7e16af05f6c71572c2aec45"
BASE_SEED = 2026
TIME_SCALES = (.95, 1.05)
AMPLITUDES = (.90, 1.10)
GAUSSIAN = {"Gaussian 2% x8": (.02, 8), "Gaussian 5% x8": (.05, 8), "Gaussian 5% x32": (.05, 32),
            "Repeat x8": (0., 8)}
COMMON = ("Real only", "Repeat x8", "Gaussian 2% x8", "Gaussian 5% x8", "Gaussian 5% x32", "Amplitude")
METHODS = {"protocol": (*COMMON, "Timing", "Combined"), "replay": (*COMMON, "Mechanistic")}


@lru_cache(maxsize=1)
def wt_kernel():
    raw = WT_COPY.read_bytes()
    if hashlib.sha256(raw).hexdigest() != WT_SHA256:
        raise ValueError("The pinned WT reference copy changed.")
    # Reuse only the two arithmetic lines. The rest of the notebook loads tomato data and exports files.
    code = "\n".join("".join(c["source"]) for c in json.loads(raw)["cells"] if c["cell_type"] == "code")
    lines = [line.strip() for line in code.splitlines()
             if line.strip().startswith(("relative_noise = rng.normal(", "generated = measured *"))]
    if len(lines) != 2:
        raise ValueError("Cannot locate the two pinned WT noise statements.")
    return compile("\n".join(lines), str(WT_COPY), "exec")


def wt_draws(measured, fraction, seed):
    inputs = {"rng": np.random.default_rng(seed), "measured": measured, "NOISE_FRACTION": fraction}
    exec(wt_kernel(), {"__builtins__": {"len": len}}, inputs)
    return inputs["generated"]


def bracketed_peak(days, rates):
    i = int(np.argmax(rates))
    if 0 < i < len(rates) - 1 and np.count_nonzero(rates == rates[i]) == 1:
        return days[i]
    return None


@lru_cache(maxsize=1)
def histories():
    return verified_histories()


@lru_cache(maxsize=256)
def simulated_rate(barrel_id, scenario, temperature, day, parameters):
    days, gas = histories()[barrel_id, scenario]
    known_days, known_gas = outlet_prefix(day, days, gas)
    kelvin = temperature + 273.15
    conversion = 1e-6 * 101325 / (8.314462618 * kelvin)
    chamber = lambda t: float(np.interp(t, known_days, known_gas)) * conversion
    return float(simulate([day], kelvin, chamber, parameters)[1][0])


def synthetic_record(parent, method, replicate, day, value, *, seed=None, fraction=None,
                     amplitude=1., time_scale=1., parameters=None):
    if not np.isfinite(value) or value < 0:
        raise ValueError(f"{method}, {parent['barrel']}: negative or nonfinite draw. No clipping or redraw.")
    changed_time = time_scale != 1.
    return {**parent, "storage_day": float(day), TARGET: float(value),
            "thermal_day_20C": None if changed_time else parent["thermal_day_20C"],
            "data_origin": "mechanistic_simulation" if parameters else "synthetic_training",
            "augmentation_method": method, "replicate": replicate, "seed": seed, "noise_fraction": fraction,
            "amplitude": amplitude, "time_scale": time_scale, "parent_barrel": parent["barrel"],
            "parent_observation_id": parent["observation_id"], "parent_day": parent["storage_day"],
            "parent_emission": parent[TARGET], "vmax": parameters[0] if parameters else None,
            "kclim_ref": parameters[2] if parameters else None,
            "synthetic_id": f"{method}:{parent['barrel']}:{replicate}:{parent['observation_id']}"}


def generate(training, task, method):
    if method not in METHODS[task]:
        raise ValueError(f"{method} is unavailable for {task}.")
    if any(r["barrel"] not in READY or r["unit"] != "nmol/kg/s" or r["figure"] != "3"
           or r["source"] != "https://doi.org/10.1016/j.postharvbio.2017.10.002"
           or "synthetic_id" in r for r in training):
        raise ValueError("Use real, verified Figure 3 Hass rows from the current training split.")
    if method == "Real only":
        return []
    result = []
    for barrel in group_names(training):
        group = sorted((r for r in training if r["barrel"] == barrel), key=lambda r: r["storage_day"])
        days = np.array([r["storage_day"] for r in group])
        rates = np.array([r[TARGET] for r in group])
        if method in GAUSSIAN:
            fraction, replicates = GAUSSIAN[method]
            seed = BASE_SEED + int(barrel.removeprefix("T"))
            values = wt_draws(np.tile(rates, replicates), fraction, seed).reshape(replicates, len(group))
            for rep, curve in enumerate(values, 1):
                result.extend(synthetic_record(row, method, rep, day, y, seed=seed, fraction=fraction)
                              for row, day, y in zip(group, days, curve, strict=True))
        elif method == "Mechanistic":
            # Shift one published rate at a time. These fixed cases are a design range.
            for rep, (index, factor) in enumerate(((0, .9), (0, 1.1), (2, .9), (2, 1.1)), 1):
                parameters = list(PUBLISHED)
                parameters[index] *= factor
                for row in group:
                    day = row["storage_day"]
                    q = simulated_rate(row["barrel_id"], row["gas_scenario"], row["temperature_C"], day, tuple(parameters))
                    result.append(synthetic_record(row, method, rep, day, q, parameters=parameters))
        else:
            scales = (1.,) if method == "Amplitude" else TIME_SCALES
            amplitudes = (1.,) if method == "Timing" else AMPLITUDES
            peak = bracketed_peak(days, rates)
            if method != "Amplitude" and (group[0]["temperature_C"] != 20 or peak is None):
                continue
            rep = 0
            for scale in scales:
                shifted = days * scale
                keep = (days[0] <= shifted) & (shifted <= days[-1])
                if scale != 1. and bracketed_peak(shifted[keep], rates[keep]) != peak * scale:
                    raise ValueError(f"{barrel}: warp would remove the bracketed peak.")
                for amplitude in amplitudes:
                    rep += 1
                    for i in np.flatnonzero(keep):
                        row = synthetic_record(group[i], method, rep, shifted[i], amplitude * rates[i],
                                               amplitude=amplitude, time_scale=scale)
                        if scale != 1.:
                            # Warped days have no paired chamber reading.
                            row.update(dict.fromkeys(("gas_last_source_day", "outlet_last_uL_L",
                                                      "outlet_integral_uL_L_day", "outlet_log1p", "v0_causal_nmol_kg_s")))
                            row["gas_scenario"] = "protocol_only_warp"
                        result.append(row)
    return result


def training_weights(training, synthetic):
    # Give each parent the same total weight it had without copies.
    counts = Counter(row["parent_observation_id"] for row in synthetic)
    base = group_weights(training)
    mass = {row["observation_id"]: weight for row, weight in zip(training, base, strict=True)}
    real = [weight * (.5 if counts[row["observation_id"]] else 1)
            for row, weight in zip(training, base, strict=True)]
    copies = [.5 * mass[row["parent_observation_id"]] / counts[row["parent_observation_id"]] for row in synthetic]
    return np.array(real + copies)
