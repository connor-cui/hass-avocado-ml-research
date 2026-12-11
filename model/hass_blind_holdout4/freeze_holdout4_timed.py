"""Holdout-4 freeze with a per-job wall-clock limit (deviation 2). Imports freeze_holdout4 unchanged; only adds a
deadline check inside the model right-hand side so a hung LSODA call becomes an undefined (NaN) draw. AI-written (Claude).
  python freeze_holdout4_timed.py -> frozen_holdout4.npz / .json (+ timed_out count)
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import freeze_holdout4 as H  # noqa: E402

LIMIT_S = 120.0
_state = {"patched": False, "deadline": None}


def _patch():
    if _state["patched"]:
        return
    M = H.F.FP.M
    orig = M.rhs

    def rhs(*a, **k):
        if _state["deadline"] is not None and time.perf_counter() > _state["deadline"]:
            raise RuntimeError("wall-clock limit (deviation 2)")
        return orig(*a, **k)
    M.rhs = rhs
    _state["patched"] = True


def job_timed(args):
    _patch()
    _state["deadline"] = time.perf_counter() + LIMIT_S
    t0 = time.perf_counter()
    i, c, arr = H.G.job(args)
    timed_out = time.perf_counter() - t0 > LIMIT_S
    _state["deadline"] = None
    return i, c, arr, timed_out


def main():
    import numpy as np
    dr = H.G.draws()
    jobs = []
    for T in H.STORE_T:
        for w in H.WEEKS:
            for c in H.F.FP.CHAMBER_UL_L:
                jobs.append((-1, H.G.CP, H.G.CE, c, [H.T_RIP], T, 7.0 * w))
                jobs += [(i, p, E, c, [H.T_RIP], T, 7.0 * w) for i, (p, E) in enumerate(dr)]
    res, timed = {}, []
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "8"))) as ex:
        for n, (args, (i, c, arr, to)) in enumerate(zip(jobs, ex.map(job_timed, jobs, chunksize=4))):
            res[(args[5], args[6], i, c)] = arr[0, 2]
            if to:
                timed.append(dict(T=args[5], days=args[6], draw=i, chamber=c))
            if n % 1000 == 0:
                print(f"{n}/{len(jobs)} {time.strftime('%H:%M:%S')}", flush=True)
    # identical payload/meta construction to freeze_holdout4.main, plus timed_out
    payload = {"store_T": np.array(H.STORE_T), "weeks": np.array(H.WEEKS)}
    for c in H.F.FP.CHAMBER_UL_L:
        payload[f"central_c{c}"] = np.array([[res[(T, 7.0 * w, -1, c)] for w in H.WEEKS] for T in H.STORE_T])
        payload[f"draws_c{c}"] = np.array([[[res[(T, 7.0 * w, i, c)] for i in range(H.G.N_DRAWS)] for w in H.WEEKS] for T in H.STORE_T])
    np.savez_compressed(H.HERE / "frozen_holdout4.npz", **payload)
    import hashlib
    from datetime import datetime, timezone
    meta = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), store_T_C=H.STORE_T, weeks=H.WEEKS, ripening_T_C=H.T_RIP,
                n_draws=H.G.N_DRAWS, seed=H.G.SEED, milestone="firmness_below_15N_day (days from transfer)",
                model_sha256=hashlib.sha256((H.F.ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
                note="Frozen BEFORE the 1990 and 1991 storage-series results were opened. Run via freeze_holdout4_timed.py (deviation 2).",
                npz_sha256=hashlib.sha256((H.HERE / "frozen_holdout4.npz").read_bytes()).hexdigest(),
                central_days_c0={f"{T:g}C": dict(zip([f"{w}wk" for w in H.WEEKS], payload["central_c0.0"][k].tolist())) for k, T in enumerate(H.STORE_T)},
                failed={f"c{c}": int(np.isnan(payload[f"draws_c{c}"]).sum()) for c in H.F.FP.CHAMBER_UL_L},
                timed_out_limit_s=LIMIT_S, timed_out=timed)
    (H.HERE / "frozen_holdout4.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in meta.items() if k != "timed_out"}, indent=1), f"timed_out={len(timed)}", flush=True)


if __name__ == "__main__":
    main()
