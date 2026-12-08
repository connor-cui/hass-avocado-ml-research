"""Amendment 1 (protocol_blind_holdout_amendment_1.json): freeze per-draw model milestone days on a temperature GRID
(D1, whose exact temperature list is only in its results) or at exact temperatures after a cold hold (D2), saving every
Monte Carlo draw so any ratio (any reference) can be computed exactly at scoring. Uses freeze_holdout.run_tol unchanged.
AI-written (Claude).
  python freeze_grid.py D1   -> frozen_grid_D1.npz/.json (+ .sha256)   grid 6-39 C in 0.5 C steps, constant temperature
  python freeze_grid.py D2   -> frozen_grid_D2.npz/.json (+ .sha256)   15/20/25/30 C after 10 d at 6 C
"""
import hashlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import freeze_holdout as F  # noqa: E402

KEYS = ("hue_half_day", "firmness_half_day", "firmness_below_15N_day")
CP, CE = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
N_DRAWS, SEED = 400, 20261208


def draws():
    rng = np.random.default_rng(SEED)
    T2 = F.FP.TABLE2
    d = lambda k: max(rng.normal(*T2[k]), 0.05 * T2[k][0])
    out = []
    for _ in range(N_DRAWS):
        p = (d("Vmax"), d("kdiff"), d("kclim"), d("kEsoft"), d("kEHue"))
        E = (d("Eadiff"), d("Eaclim"), d("EaEsoft"), d("EaEHue"))
        out.append((p, E))
    return out


def job(args):
    """args = (draw_index or -1 for central, p, E, chamber, temps, T_pre, d_pre) -> (index, chamber, array temps x keys)."""
    i, p, E, c, temps, T_pre, d_pre = args
    arr = np.full((len(temps), len(KEYS)), np.nan)
    for j, t in enumerate(temps):
        try:
            m = F.run_tol(p, E, t if T_pre is None else T_pre, d_pre, t, c)
            arr[j] = [m[k] for k in KEYS]
        except RuntimeError:
            pass
    return i, c, arr


def main(tag):
    if tag == "D1":
        temps, T_pre, d_pre = [round(6.0 + 0.5 * k, 1) for k in range(67)], None, 0.0
    else:
        temps, T_pre, d_pre = [15.0, 20.0, 25.0, 30.0], 6.0, 10.0
    dr = draws()
    jobs = [(-1, CP, CE, c, temps, T_pre, d_pre) for c in F.FP.CHAMBER_UL_L]
    jobs += [(i, p, E, c, temps, T_pre, d_pre) for c in F.FP.CHAMBER_UL_L for i, (p, E) in enumerate(dr)]
    res = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "10"))) as ex:
        for i, c, arr in ex.map(job, jobs, chunksize=4):
            res[(i, c)] = arr
    payload = {"temps": np.array(temps), "keys": np.array(KEYS)}
    for c in F.FP.CHAMBER_UL_L:
        payload[f"central_c{c}"] = res[(-1, c)]
        payload[f"draws_c{c}"] = np.stack([res[(i, c)] for i in range(N_DRAWS)])      # (draw, temp, key)
    np.savez_compressed(HERE / f"frozen_grid_{tag}.npz", **payload)
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), tag=tag, temps_C=temps,
                hold=None if T_pre is None else dict(T_C=T_pre, days=d_pre), keys=KEYS, n_draws=N_DRAWS, seed=SEED,
                model_sha256=hashlib.sha256((F.ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
                note="Per-draw milestone DAYS (from transfer for D2), frozen BEFORE any D1/D2 result was opened.",
                npz_sha256=hashlib.sha256((HERE / f"frozen_grid_{tag}.npz").read_bytes()).hexdigest(),
                failed_draw_temp_cells={f"c{c}": int(np.isnan(payload[f'draws_c{c}'][:, :, 2]).sum()) for c in F.FP.CHAMBER_UL_L})
    (HERE / f"frozen_grid_{tag}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=1), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
