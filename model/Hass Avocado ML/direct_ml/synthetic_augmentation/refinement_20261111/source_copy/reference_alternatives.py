import numpy as np
import pandas as pd

def gaussian_copies(
    data, value_col, id_col, group_col,
    copies=3, noise_fraction=0.02, seed=42
):
    rng = np.random.default_rng(seed)
    results = []

    for i in range(1, copies + 1):
        new = data.copy()
        original = new[value_col].to_numpy(float)

        noise = rng.normal(0, noise_fraction, len(new))
        new[value_col] = original * (1 + noise)

        if not np.isfinite(new[value_col]).all():
            raise ValueError("Non-finite synthetic value")
        if (new[value_col] < 0).any():
            raise ValueError("Negative synthetic emission")

        new["parent_observation_id"] = new[id_col]
        new["source_group_id"] = new[group_col]
        new["replicate_id"] = i
        new["original_value"] = original

        results.append(new)

    return pd.concat(results, ignore_index=True)


def trajectory_copies(
    data, value_col, id_col, group_col,
    settings=((0.95, 1.0), (1.05, 1.0),
              (1.0, 0.9), (1.0, 1.1))
):
    results = []

    for i, (amplitude, timing) in enumerate(settings, 1):
        new = data.copy()

        new["parent_observation_id"] = new[id_col]
        new["source_group_id"] = new[group_col]
        new["replicate_id"] = i

        new["amplitude_scale"] = amplitude
        new["time_scale"] = timing

        new[value_col] *= amplitude
        new["time_days"] *= timing

        results.append(new)

    return pd.concat(results, ignore_index=True)
