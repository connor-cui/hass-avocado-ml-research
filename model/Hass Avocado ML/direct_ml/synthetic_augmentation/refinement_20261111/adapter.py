"""Apply the shared Gaussian calculation and bounded transforms to Hass training rows."""

from itertools import product

import numpy as np

from augmentation import (AMPLITUDES, BASE_SEED, GAUSSIAN, METHODS, TIME_SCALES,
                          bracketed_peak, generate as previous_generate, synthetic_record)
from gaussian_kernel import gaussian_values
from learners import TARGET, group_names, group_weights
from run_step_2 import READY


def generate(real, task, method):
    if method not in METHODS[task]:
        raise ValueError(f"{method} is unavailable for {task}.")
    if any(r["barrel"] not in READY or r["unit"] != "nmol/kg/s" or r["figure"] != "3"
           or r["source"] != "https://doi.org/10.1016/j.postharvbio.2017.10.002"
           or "synthetic_id" in r for r in real):
        raise ValueError("Use verified real Hass rows from the current training partition.")
    if method in ("Real only", "Mechanistic"):
        return previous_generate(real, task, method)
    output = []
    for barrel in group_names(real):
        group = sorted((r for r in real if r["barrel"] == barrel), key=lambda r: r["storage_day"])
        days = np.array([r["storage_day"] for r in group])
        rates = np.array([r[TARGET] for r in group])
        if method in GAUSSIAN:
            fraction, copies = GAUSSIAN[method]
            seed = BASE_SEED + int(barrel[1:])
            values = gaussian_values(rates, copies, fraction, seed).reshape(copies, len(group))
            for i, curve in enumerate(values, 1):
                output.extend(synthetic_record(parent, method, i, day, value, seed=seed, fraction=fraction)
                              for parent, day, value in zip(group, days, curve, strict=True))
            continue

        if method != "Amplitude" and (group[0]["temperature_C"] != 20 or bracketed_peak(days, rates) is None):
            continue
        times = (1.,) if method == "Amplitude" else TIME_SCALES
        heights = (1.,) if method == "Timing" else AMPLITUDES
        for i, (time_scale, amplitude) in enumerate(product(times, heights), 1):
            shifted_days = time_scale * days
            valid = (days[0] <= shifted_days) & (shifted_days <= days[-1])
            if time_scale != 1 and bracketed_peak(shifted_days[valid], rates[valid]) != time_scale * bracketed_peak(days, rates):
                raise ValueError(f"{barrel}: the transformed curve loses its observed peak.")
            for j in np.flatnonzero(valid):
                row = synthetic_record(group[j], method, i, shifted_days[j], amplitude * rates[j],
                                       amplitude=amplitude, time_scale=time_scale)
                if time_scale != 1:
                    for column in ("gas_last_source_day", "outlet_last_uL_L", "outlet_integral_uL_L_day",
                                   "outlet_log1p", "v0_causal_nmol_kg_s"):
                        row[column] = None
                    row["gas_scenario"] = "protocol_only_warp"
                output.append(row)
    return output


def weights(real, synthetic, synthetic_share):
    parent_weight = {r["observation_id"]: w for r, w in zip(real, group_weights(real), strict=True)}
    parents, counts = np.unique([r["parent_observation_id"] for r in synthetic], return_counts=True)
    copies_per_parent = dict(zip(parents, counts))
    measured = [parent_weight[r["observation_id"]] * (1 - synthetic_share if r["observation_id"] in copies_per_parent else 1)
                for r in real]
    copies = [parent_weight[r["parent_observation_id"]] * synthetic_share / copies_per_parent[r["parent_observation_id"]]
              for r in synthetic]
    return np.array(measured + copies)
