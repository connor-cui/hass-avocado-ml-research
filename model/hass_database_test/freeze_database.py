"""Database test: freeze per-draw model days for every (storage T, storage days, ripening T) condition in the
value-free design file lot_assignment_task.csv, BEFORE scoring. Unchanged blind-holdout machinery
(freeze_grid.draws / freeze_grid.job -> freeze_holdout.run_tol), with the holdout-4 per-job wall-clock limit built in
from the start (a hung solver call becomes an undefined draw and is counted). AI-written (Claude).
  python freeze_database.py -> frozen_database.npz / frozen_database.json
"""
import csv
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import freeze_grid as G  # noqa: E402
import freeze_holdout as F  # noqa: E402

LIMIT_S = 120.0
_state = {"patched": False, "deadline": None}


def conditions():
    rows = list(csv.DictReader(open(HERE / "lot_assignment_task.csv", encoding="utf-8")))
    out = set()
    for r in rows:
        sd = float(r["storage_days"] or 0)
        sT = float(r["storage_T_C"]) if (r["storage_T_C"] and sd > 0) else None
        out.add((sT, sd if sT is not None else 0.0, float(r["ripening_T_C"])))
    return sorted(out, key=lambda c: (-1 if c[0] is None else c[0], c[1], c[2]))


def key(c):
    sT, sd, rT = c
    return f"none_0_{rT:g}" if sT is None else f"{sT:g}_{sd:g}_{rT:g}"


def _patch():
    if _state["patched"]:
        return
    M = F.FP.M
    orig = M.rhs

    def rhs(*a, **k):
        if _state["deadline"] is not None and time.perf_counter() > _state["deadline"]:
            raise RuntimeError("wall-clock limit")
        return orig(*a, **k)
    M.rhs = rhs
    _state["patched"] = True


def job(args):
    _patch()
    _state["deadline"] = time.perf_counter() + LIMIT_S
    t0 = time.perf_counter()
    i, c, arr = G.job(args)
    to = time.perf_counter() - t0 > LIMIT_S
    _state["deadline"] = None
    return i, c, float(arr[0, 2]), to


def main():
    conds = conditions()
    dr = G.draws()
    jobs = []
    for cond in conds:
        sT, sd, rT = cond
        for ch in F.FP.CHAMBER_UL_L:
            jobs.append((-1, G.CP, G.CE, ch, [rT], sT, sd))
            jobs += [(i, p, E, ch, [rT], sT, sd) for i, (p, E) in enumerate(dr)]
    res, timed = {}, []
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "8"))) as ex:
        for n, (args, (i, ch, v, to)) in enumerate(zip(jobs, ex.map(job, jobs, chunksize=8))):
            res[(args[5], args[6], args[4][0], i, ch)] = v
            if to:
                timed.append(dict(storage_T=args[5], storage_days=args[6], ripening_T=args[4][0], draw=i, chamber=ch))
            if n % 5000 == 0:
                print(f"{n}/{len(jobs)} {time.strftime('%H:%M:%S')}", flush=True)
    keys = [key(c) for c in conds]
    payload = {"keys": np.array(keys)}
    for ch in F.FP.CHAMBER_UL_L:
        payload[f"central_c{ch}"] = np.array([res[(c[0], c[1], c[2], -1, ch)] for c in conds])
        payload[f"draws_c{ch}"] = np.array([[res[(c[0], c[1], c[2], i, ch)] for i in range(G.N_DRAWS)] for c in conds])
    np.savez_compressed(HERE / "frozen_database.npz", **payload)
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), n_conditions=len(conds), n_draws=G.N_DRAWS, seed=G.SEED,
                milestone="firmness_below_15N_day (days from transfer to ripening temperature)",
                model_sha256=hashlib.sha256((F.ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
                design_sha256=hashlib.sha256((HERE / "lot_assignment_task.csv").read_bytes()).hexdigest(),
                npz_sha256=hashlib.sha256((HERE / "frozen_database.npz").read_bytes()).hexdigest(),
                note="Frozen from the value-free design file only, before scoring.",
                central_c0={k: v for k, v in zip(keys, payload["central_c0.0"].tolist())},
                failed={f"c{ch}": int(np.isnan(payload[f"draws_c{ch}"]).sum()) for ch in F.FP.CHAMBER_UL_L},
                timed_out_limit_s=LIMIT_S, timed_out=timed)
    (HERE / "frozen_database.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in meta.items() if k not in ("timed_out", "central_c0")}, indent=1), f"timed_out={len(timed)}", flush=True)


if __name__ == "__main__":
    main()
