import numpy as np


def gaussian_values(observed, copies, noise_fraction, seed):
    measured = np.tile(np.asarray(observed, dtype=float), copies)
    rng = np.random.default_rng(seed)
    return measured * (1 + rng.normal(0, noise_fraction, len(measured)))
