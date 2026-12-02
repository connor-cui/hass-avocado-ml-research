"""Simulation bank shared by studies 2 (NPE) and 3 (emulator): theta from the protocol prior, a random
barrel design, the exact-ODE log-efflux on that barrel's sampling days (noise added later in training).
python simbank.py -> artifacts/simbank.npz
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import barrels as B

N_SIMS, SEED = 120_000, 20261203
ART = B.HERE / "artifacts"


def prior_draws(n, rng):
    z = np.clip(rng.standard_normal((n, 4)), -3, 3)
    return B.PUBLISHED_THETA[None, :] + 1.0 * z


def work(args):
    thetas, bidx = args
    bars = B.load()
    out = np.full((len(thetas), len(B.GRID_DAYS)), np.nan, np.float32)
    ok = np.zeros(len(thetas), bool)
    for i, (th, b) in enumerate(zip(thetas, bidx)):
        bar = bars[b]
        try:
            e = B.simulate(th, bar)
        except Exception:
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            out[i, np.rint(bar["days"]).astype(int)] = np.log(e + B.OFFSET)
            ok[i] = True
    return out, ok


def main():
    ART.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    thetas = prior_draws(N_SIMS, rng)
    bidx = rng.integers(0, len(B.BARRELS), N_SIMS)
    chunks = [(thetas[i:i + 2000], bidx[i:i + 2000]) for i in range(0, N_SIMS, 2000)]
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 4) - 4)) as ex:
        res = list(ex.map(work, chunks))
    Y = np.vstack([r[0] for r in res])
    ok = np.concatenate([r[1] for r in res])
    np.savez_compressed(ART / "simbank.npz", theta=thetas[ok].astype(np.float32), barrel=bidx[ok], logeff=Y[ok])
    print("simulations ok:", int(ok.sum()), "of", N_SIMS)


if __name__ == "__main__":
    main()
