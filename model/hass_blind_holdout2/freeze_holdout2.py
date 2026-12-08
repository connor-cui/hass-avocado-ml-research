"""Freeze ORIGINAL and CAPPED (T_cap = 20.5 C) predictions for Nthai 2017 (protocol_holdout2.json) before its results
are opened: 28 d at 5.5 C, then ripening at 16, 21, 25 C; per-draw milestone days saved. AI-written (Claude).
  python freeze_holdout2.py -> frozen_holdout2.npz/.json (+ .sha256)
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
import freeze_holdout as F  # noqa: E402
import freeze_grid as G  # noqa: E402  (same draws(): 400 draws, seed 20261208)

TEMPS = [16.0, 21.0, 25.0]
T_PRE, D_PRE = 5.5, 28.0
T_CAP = json.loads((HERE.parent / "hass_blind_holdout" / "dev_warm_cap.json").read_text(encoding="utf-8"))["T_cap_C"]
KEYS = G.KEYS


def job(args):
    i, p, E, c = args
    out = {}
    for model, cap in (("ORIGINAL", None), ("CAPPED", T_CAP)):
        arr = np.full((len(TEMPS), len(KEYS)), np.nan)
        for j, t in enumerate(TEMPS):
            te = t if cap is None else min(t, cap)
            try:
                m = F.run_tol(p, E, T_PRE, D_PRE, te, c)
                arr[j] = [m[k] for k in KEYS]
            except RuntimeError:
                pass
        out[model] = arr
    return i, c, out


def main():
    dr = G.draws()
    jobs = [(-1, G.CP, G.CE, c) for c in F.FP.CHAMBER_UL_L] + [(i, p, E, c) for c in F.FP.CHAMBER_UL_L for i, (p, E) in enumerate(dr)]
    res = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "10"))) as ex:
        for i, c, out in ex.map(job, jobs, chunksize=4):
            res[(i, c)] = out
    payload = {"temps": np.array(TEMPS), "keys": np.array(KEYS)}
    for model in ("ORIGINAL", "CAPPED"):
        for c in F.FP.CHAMBER_UL_L:
            payload[f"{model}_central_c{c}"] = res[(-1, c)][model]
            payload[f"{model}_draws_c{c}"] = np.stack([res[(i, c)][model] for i in range(G.N_DRAWS)])
    np.savez_compressed(HERE / "frozen_holdout2.npz", **payload)
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), temps_C=TEMPS, hold=dict(T_C=T_PRE, days=D_PRE),
                T_cap_C=T_CAP, keys=KEYS, n_draws=G.N_DRAWS,
                npz_sha256=hashlib.sha256((HERE / "frozen_holdout2.npz").read_bytes()).hexdigest(),
                central_ratio_to_21={m: {f"T{t:g}": float(payload[f"{m}_central_c0.0"][j, 2] / payload[f"{m}_central_c0.0"][1, 2])
                                         for j, t in enumerate(TEMPS)} for m in ("ORIGINAL", "CAPPED")},
                note="Frozen BEFORE any Nthai 2017 result was opened.")
    (HERE / "frozen_holdout2.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
