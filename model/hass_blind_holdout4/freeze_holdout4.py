"""Blind holdout 4 (Hopkirk et al. 1994, 1990 storage series + 1991 storage series): freeze per-draw model shelf-life
days at 20 C (firmness <= 15 N, days from transfer) after storage at 0, 2, 4, 6 or 10 C for 14, 21, 28 or 35 d,
BEFORE the 1990/1991 storage tables are opened. Unchanged blind-holdout-1 machinery (freeze_grid.draws/job,
freeze_holdout.run_tol). AI-written (Claude).
  python freeze_holdout4.py -> frozen_holdout4.npz / .json
"""
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import freeze_grid as G  # noqa: E402
import freeze_holdout as F  # noqa: E402

STORE_T = [0.0, 2.0, 4.0, 6.0, 10.0]
WEEKS = [2, 3, 4, 5]
T_RIP = 20.0


def main():
    dr = G.draws()
    jobs = []
    for T in STORE_T:
        for w in WEEKS:
            for c in F.FP.CHAMBER_UL_L:
                jobs.append((-1, G.CP, G.CE, c, [T_RIP], T, 7.0 * w))
                jobs += [(i, p, E, c, [T_RIP], T, 7.0 * w) for i, (p, E) in enumerate(dr)]
    res = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "8"))) as ex:
        for args, (i, c, arr) in zip(jobs, ex.map(G.job, jobs, chunksize=8)):
            res[(args[5], args[6], i, c)] = arr[0, 2]
    payload = {"store_T": np.array(STORE_T), "weeks": np.array(WEEKS)}
    for c in F.FP.CHAMBER_UL_L:
        payload[f"central_c{c}"] = np.array([[res[(T, 7.0 * w, -1, c)] for w in WEEKS] for T in STORE_T])
        payload[f"draws_c{c}"] = np.array([[[res[(T, 7.0 * w, i, c)] for i in range(G.N_DRAWS)] for w in WEEKS] for T in STORE_T])
    np.savez_compressed(HERE / "frozen_holdout4.npz", **payload)
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), store_T_C=STORE_T, weeks=WEEKS, ripening_T_C=T_RIP,
                n_draws=G.N_DRAWS, seed=G.SEED, milestone="firmness_below_15N_day (days from transfer)",
                model_sha256=hashlib.sha256((F.ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
                note="Frozen BEFORE the 1990 and 1991 storage-series results were opened.",
                npz_sha256=hashlib.sha256((HERE / "frozen_holdout4.npz").read_bytes()).hexdigest(),
                central_days_c0={f"{T:g}C": dict(zip([f"{w}wk" for w in WEEKS], payload["central_c0.0"][k].tolist())) for k, T in enumerate(STORE_T)},
                failed={f"c{c}": int(np.isnan(payload[f"draws_c{c}"]).sum()) for c in F.FP.CHAMBER_UL_L})
    (HERE / "frozen_holdout4.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=1), flush=True)


if __name__ == "__main__":
    main()
