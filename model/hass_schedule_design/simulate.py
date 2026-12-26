"""Simulate every batch the study needs: python simulate.py [workers]. Files already present are kept."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import ripening as R

BANK = R.HERE / "bank"
ROLES = {"reference": 200_000, "train": 100_000, "map": 500, "search": 400, "evaluate": 1000, "network_test": 112}
CHUNK = 5000


def simulate(job):
    role, k, sd = job
    name = f"{role}_{k}" + ("" if sd == 1 else f"_sd{sd}")
    path = BANK / f"{name}.npz"
    if path.exists():
        return name
    T_C, supply = R.CONDITIONS[k]
    rng = np.random.default_rng([2027, list(ROLES).index(role), k, int(100 * sd)])
    theta = R.draw_prior(ROLES[role], rng, sd)
    clean = np.concatenate([R.log_reading(R.efflux(part, T_C, supply)).astype(np.float32)
                            for part in np.array_split(theta, max(1, len(theta) // CHUNK))])
    data = dict(theta=theta, clean=clean, published=R.PUBLISHED, condition=k)
    if role not in ("reference", "train"):
        data["readings"] = R.add_noise(clean, rng)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **data)
    tmp.replace(path)
    return name


if __name__ == "__main__":
    BANK.mkdir(exist_ok=True)
    small = ("map", "search", "evaluate", "network_test")
    jobs = [(role, k, 1.0) for role in (*small, "reference", "train") for k in range(9)]
    jobs += [(role, k, 0.5) for role in ("search", "evaluate") for k in (0, 3, 6)]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        for name in pool.map(simulate, jobs):
            print(name, flush=True)
