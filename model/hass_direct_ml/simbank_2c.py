"""Study 2c simulation bank (protocol_2c.json): theta from the prior, a random design, exact-ODE log-efflux
on the design's sampling days.  python simbank_2c.py -> artifacts/simbank_2c.npz
"""
from __future__ import annotations

import os

import numpy as np
from concurrent.futures import ProcessPoolExecutor

import barrels as B
import design_sim as DS

N_SIMS, SEED, CHUNK = 250_000, 20261205, 2500
ART = B.HERE / "artifacts"


def work(k):
    rng = np.random.default_rng([SEED, k])
    th = B.PUBLISHED_THETA[None, :] + np.clip(rng.standard_normal((CHUNK, 4)), -3, 3)
    Y = np.full((CHUNK, DS.NG), np.nan, np.float32)
    Dv = np.zeros((CHUNK, DS.NG + 4), np.float32)
    ok = np.zeros(CHUNK, bool)
    for i in range(CHUNK):
        des = DS.random_design(rng)
        Dv[i] = DS.design_vector(des)
        try:
            e = DS.simulate_design(th[i], des)
        except Exception:
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            Y[i] = DS.grid_logeff(des["days"], e)
            ok[i] = True
    return th.astype(np.float32), Dv, Y, ok


def cached(k):
    """Resource-only change (6 Dec): each chunk is saved as it finishes so an interrupted run resumes.
    Chunks are seeded by [SEED, k] alone, so the assembled bank is identical to an uninterrupted run."""
    f = ART / "simbank_2c_chunks" / f"{k:03d}.npz"
    if f.exists():
        z = np.load(f)
        return z["th"], z["Dv"], z["Y"], z["ok"]
    r = work(k)
    np.savez(f, th=r[0], Dv=r[1], Y=r[2], ok=r[3])
    print(f"chunk {k} done", flush=True)
    return r


def main():
    ART.mkdir(exist_ok=True)
    (ART / "simbank_2c_chunks").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("SIM_WORKERS", "4"))) as ex:
        res = list(ex.map(cached, range(N_SIMS // CHUNK)))
    th = np.vstack([r[0] for r in res]); Dv = np.vstack([r[1] for r in res])
    Y = np.vstack([r[2] for r in res]); ok = np.concatenate([r[3] for r in res])
    np.savez_compressed(ART / "simbank_2c.npz", theta=th[ok], design=Dv[ok], logeff=Y[ok])
    print("simulations ok:", int(ok.sum()), "of", len(ok))


if __name__ == "__main__":
    main()
