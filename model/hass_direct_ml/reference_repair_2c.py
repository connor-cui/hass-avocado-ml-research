"""Reference repair for Study 2c (protocol_reference_repair.json). AI-written (Claude), 12 Dec 2026.
Longer exact-ODE MCMC on the 3 inadequate Eaks 1983 series with study2c_test.ensemble (same sampler/posterior),
then the FROZEN 2c posteriors stored in results_study2c/test.json are compared unchanged. The 2 references that
were already adequate are kept from test.json.
  python reference_repair_2c.py -> results_reference_repair/repair_2c.json (+ draws npz)
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "results_reference_repair"
WALKERS, STEPS, BURN, ENSEMBLES, SEED_OFFSET = 32, 30_000, 15_000, 4, 100


def _init():
    import study2c_test as T
    T.WALKERS, T.STEPS, T.BURN = WALKERS, STEPS, BURN


def job(args):
    import study2c_test as T
    sid, e = args
    r = T.ensemble((sid, e + SEED_OFFSET))
    return r


def stuck_mask(chain, logp, tol=15.0):
    """F1 rule (study2c_posthoc.py): a walker is stuck if its last draw is > tol nats below the best walker."""
    last = np.array([logp(chain[-1, w]) for w in range(chain.shape[1])])
    return last >= np.nanmax(last) - tol


def main():
    import design_sim as DS
    import study2c_test as T
    OUT.mkdir(exist_ok=True)
    test = json.loads((HERE / "results_study2c" / "test.json").read_text(encoding="utf-8"))
    eaks = DS.eaks_designs()
    redo = [sid for sid, v in test["eaks"].items() if not v["reference_adequate"]]
    jobs = [(sid, e) for sid in redo for e in range(ENSEMBLES)]
    runs = []
    with ProcessPoolExecutor(max_workers=int(os.environ.get("REPAIR_WORKERS", "6")), initializer=_init) as ex:
        for r in ex.map(job, jobs):
            runs.append(r)
            print(f"done {r[0]} ens {r[1]} acc {r[3]:.2f} {r[4]:.0f}s", flush=True)
    np.savez_compressed(OUT / "repair_2c_draws.npz", **{f"{r[0]}_e{r[1]}": r[2][::10].astype(np.float32) for r in runs})
    out, adequate, agree = {}, [], []
    for sid, v in test["eaks"].items():
        qn = np.array(v["npe_q05_med_q95"])
        if sid not in redo:
            out[sid] = dict(label=v["label"], source="kept from test.json", median_adequate=True,
                            median_abs_diff=v["median_abs_diff"], intervals_overlap=v["intervals_overlap"], agrees=v["agrees"])
            adequate.append(sid); agree.append(v["agrees"]); continue
        chains = [r[2] for r in runs if r[0] == sid]
        logp = T.logp_factory(eaks[sid]["design"], eaks[sid]["efflux"])
        res = {}
        for tag, cl in (("raw", chains), ("stuck_removed", [c[:, stuck_mask(c, logp)] for c in chains])):
            ens_med = np.array([np.median(c.reshape(-1, 5)[:, :4], 0) for c in cl])
            spread = ens_med.max(0) - ens_med.min(0)
            flat = np.concatenate([c.reshape(-1, 5) for c in cl])[:, :4]
            qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
            gap = np.abs(qm[1] - qn[1])
            ov = [bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(4)]
            res[tag] = dict(ref_q05_med_q95=qm.tolist(), ensemble_median_spread=spread.tolist(),
                            median_adequate=bool(spread.max() <= 0.15), median_abs_diff=gap.tolist(),
                            intervals_overlap=ov, agrees=bool(gap.max() <= 0.3 and all(ov)),
                            rhat_between_max=float(np.nanmax(T.split_rhat(np.stack([c.mean(1) for c in cl], 1))[:4])),
                            walkers_kept=[int(c.shape[1]) for c in cl])
        out[sid] = dict(label=v["label"], source="repaired (32 walkers x 30,000 steps)", **res,
                        seconds=[float(r[4]) for r in runs if r[0] == sid])
        if res["raw"]["median_adequate"]:
            adequate.append(sid); agree.append(res["raw"]["agrees"])
    out["_summary"] = dict(n_series=len(test["eaks"]), n_adequate_primary_raw=len(adequate),
                           n_adequate_that_agree=int(sum(agree)), all_adequate_agree=bool(all(agree)) if agree else None,
                           note="Reference repair; frozen 2c posteriors compared unchanged; the 2c verdict (NOT MET) is not changed.")
    (OUT / "repair_2c.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out["_summary"], indent=1), flush=True)


if __name__ == "__main__":
    main()
