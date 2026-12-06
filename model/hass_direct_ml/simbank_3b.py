"""Study 3b bank (protocol_study3b.json, hashed in 8a18f66): same theta prior, seed and barrel draws as simbank.py, but
each run is the Eq. 14 mass-balance simulation (study3m.mb_simulate; supply, flow and temperature only).
AI-written (Claude).  python simbank_3b.py -> artifacts/simbank_3b.npz   (resumable chunk cache artifacts/simbank_3b_chunks/)
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import barrels as B
import simbank as SB0

ART = B.HERE / "artifacts"
CH = ART / "simbank_3b_chunks"
CHUNK = 2000


def work(k):
    f = CH / f"{k:03d}.npz"
    if f.exists():
        return k
    import study3m as S
    rng = np.random.default_rng(SB0.SEED)
    thetas = SB0.prior_draws(SB0.N_SIMS, rng)
    bidx = rng.integers(0, len(B.BARRELS), SB0.N_SIMS)          # identical draws to simbank.py
    bars = [S.mb_bar(b) for b in B.load()]
    sl = slice(k * CHUNK, (k + 1) * CHUNK)
    out = np.full((CHUNK, len(B.GRID_DAYS)), np.nan, np.float32)
    ok = np.zeros(CHUNK, bool)
    for i, (th, b) in enumerate(zip(thetas[sl], bidx[sl])):
        bar = bars[b]
        try:
            e = S.mb_simulate(th, bar)
        except Exception:
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            out[i, np.rint(bar["days"]).astype(int)] = np.log(e + B.OFFSET)
            ok[i] = True
    np.savez(f, Y=out, ok=ok)
    print(f"chunk {k} done", flush=True)
    return k


def main():
    CH.mkdir(parents=True, exist_ok=True)
    n = SB0.N_SIMS // CHUNK
    with ProcessPoolExecutor(max_workers=int(os.environ.get("BANK_WORKERS", "3"))) as ex:
        list(ex.map(work, range(n)))
    rng = np.random.default_rng(SB0.SEED)
    thetas = SB0.prior_draws(SB0.N_SIMS, rng)
    bidx = rng.integers(0, len(B.BARRELS), SB0.N_SIMS)
    Y = np.vstack([np.load(CH / f"{k:03d}.npz")["Y"] for k in range(n)])
    ok = np.concatenate([np.load(CH / f"{k:03d}.npz")["ok"] for k in range(n)])
    np.savez_compressed(ART / "simbank_3b.npz", theta=thetas[ok].astype(np.float32), barrel=bidx[ok], logeff=Y[ok])
    print("simulations ok:", int(ok.sum()), "of", SB0.N_SIMS, flush=True)


if __name__ == "__main__":
    main()
