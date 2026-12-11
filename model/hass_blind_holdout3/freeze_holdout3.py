"""Blind holdout 3 (Hopkirk et al. 1994, 1992 storage x ripening experiment): freeze per-draw model shelf-life days
(firmness <= 15 N, days from transfer) for every hold x ripening cell in the Methods, BEFORE the 1992 table is opened.
Reuses the unchanged blind-holdout-1 machinery (freeze_holdout.run_tol, freeze_grid.draws/job). AI-written (Claude).
  python freeze_holdout3.py -> frozen_holdout3.npz / .json (+ sha256 in the json)
Design (Methods, p. 306): 4 x 22 fruit held 10 d at 6, 15, 20 or 25 C, then ripened at 15 (after 6 and 15 C only),
18 (after 6 C only), 20 or 25 C.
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

D_PRE = 10.0
CELLS = {6.0: [15.0, 18.0, 20.0, 25.0], 15.0: [15.0, 20.0, 25.0], 20.0: [20.0, 25.0], 25.0: [20.0, 25.0]}


def main():
    dr = G.draws()
    jobs = []
    for hold, temps in CELLS.items():
        for c in F.FP.CHAMBER_UL_L:
            jobs.append((-1, G.CP, G.CE, c, temps, hold, D_PRE))
            jobs += [(i, p, E, c, temps, hold, D_PRE) for i, (p, E) in enumerate(dr)]
    res = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "10"))) as ex:
        for args, (i, c, arr) in zip(jobs, ex.map(G.job, jobs, chunksize=4)):
            res[(args[5], i, c)] = arr
    payload = {"keys": np.array(G.KEYS)}
    for hold, temps in CELLS.items():
        tag = f"hold{hold:g}"
        payload[f"{tag}_temps"] = np.array(temps)
        for c in F.FP.CHAMBER_UL_L:
            payload[f"{tag}_central_c{c}"] = res[(hold, -1, c)]
            payload[f"{tag}_draws_c{c}"] = np.stack([res[(hold, i, c)] for i in range(G.N_DRAWS)])
    np.savez_compressed(HERE / "frozen_holdout3.npz", **payload)
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), cells={f"{k:g}": v for k, v in CELLS.items()}, hold_days=D_PRE,
                keys=G.KEYS, n_draws=G.N_DRAWS, seed=G.SEED,
                model_sha256=hashlib.sha256((F.ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
                note="Per-draw milestone DAYS from transfer; 0 means already at/below 15 N at transfer. Frozen BEFORE the 1992 table was opened.",
                npz_sha256=hashlib.sha256((HERE / "frozen_holdout3.npz").read_bytes()).hexdigest(),
                central_firmness15_days={f"hold{h:g}_c{c}": dict(zip([f"{t:g}" for t in CELLS[h]], payload[f"hold{h:g}_central_c{c}"][:, 2].tolist()))
                                         for h in CELLS for c in F.FP.CHAMBER_UL_L},
                failed_cells={f"hold{h:g}_c{c}": int(np.isnan(payload[f"hold{h:g}_draws_c{c}"][:, :, 2]).sum()) for h in CELLS for c in F.FP.CHAMBER_UL_L})
    (HERE / "frozen_holdout3.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=1), flush=True)


if __name__ == "__main__":
    main()
