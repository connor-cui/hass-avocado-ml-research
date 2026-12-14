"""Resumable batch runner for the reference repair (Amendment 3). AI-written (Claude), 13 Dec 2026.

Identical to reference_repair_batch.py (Amendment 2) except that each 2c job (series, ensemble) is saved to
results_reference_repair/chunks_<TAG>/<sid>_e<ens>.npz as soon as it finishes and is skipped if that file exists, so a
stopped batch resumes per job. Seeds depend only on series id and ensemble, so resumed draws equal uninterrupted ones.

One batch = a few 2b barrels (4 ensembles each) or one 2c Eaks series (4 ensembles). The sampler call, run length,
walkers, ensembles and seed offset are imported unchanged from the hashed scripts reference_repair_2b.py and
reference_repair_2c.py (job, _init, constants, stuck_mask). Seeds do not depend on the batching: 2b seeds are
1000*barrel_index + ensemble + 100 with the barrel's index in the full list; 2c seeds come from the series id and
ensemble + 100. The per-barrel / per-series comparison blocks are copied line for line from the hashed scripts.
Each batch writes its own results_reference_repair/repair_<TAG>.json and repair_<TAG>_draws.npz.

  python reference_repair_batch.py 2b B2 GWA18-T01 GWA18-T03
  python reference_repair_batch.py 2c C1 SER-b4e9b067f4b1
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference_repair_2b as R2B  # noqa: E402  (hashed; not edited)
import reference_repair_2c as R2C  # noqa: E402  (hashed; not edited)

OUT = R2B.OUT


def run_2b(tag, names):
    import barrels as B
    sys.path.insert(0, str(B.ROOT / "model" / "hass_multistate"))
    from ms import split_rhat
    OUT.mkdir(exist_ok=True)
    bars = B.load()
    idx = {bar["barrel"]: i for i, bar in enumerate(bars)}
    subset = [idx[n] for n in names]
    jobs = [(b, e) for b in subset for e in range(R2B.ENSEMBLES)]
    runs = []
    with ProcessPoolExecutor(max_workers=int(os.environ.get("REPAIR_WORKERS", "8")), initializer=R2B._init) as ex:
        for r in ex.map(R2B.job, jobs):
            runs.append(r)
            print(f"done barrel {r[0]} ens {r[1]} acc {r[3]:.2f} {r[4]:.0f}s", flush=True)
    np.savez_compressed(OUT / f"repair_{tag}_draws.npz",
                        **{f"b{r[0]}_e{r[1]}": r[2][::10].astype(np.float32) for r in runs})
    frozen = json.loads((HERE / "results_study2b" / "results.json").read_text(encoding="utf-8"))["real_barrels"]
    out = {}
    for b, bar in enumerate(bars):
        if b not in subset:
            continue
        chains = [r[2] for r in runs if r[0] == b]
        ens_med = np.array([np.median(c.reshape(-1, 5)[:, :4], 0) for c in chains])
        spread = ens_med.max(0) - ens_med.min(0)
        rhat_all = split_rhat(np.stack([c.mean(1) for c in chains], 1))[:4]
        rhat = float(np.nanmax(rhat_all))
        flat = np.concatenate([c.reshape(-1, 5) for c in chains])[:, :4]
        qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
        qn = np.array(frozen[bar["barrel"]])
        gap = np.abs(qm[1] - qn[1])
        ov = [bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(4)]
        ade = bool(spread.max() <= 0.15)
        rec = dict(ref_q05_med_q95=qm.tolist(), mdn_q05_med_q95=qn.tolist(), median_abs_diff=gap.tolist(),
                   max_gap=float(gap.max()), intervals_overlap=ov, ensemble_median_spread=spread.tolist(),
                   median_adequate=ade, rhat_between_max=rhat, strict_adequate=bool(rhat < 1.1),
                   within_025=bool(gap.max() <= 0.25), rule_2b_ok=bool(gap.max() <= 0.3 and all(ov)),
                   acceptance=[float(r[3]) for r in runs if r[0] == b], seconds=[float(r[4]) for r in runs if r[0] == b])
        rec["rhat_between_per_param"] = [float(v) for v in rhat_all]
        out[bar["barrel"]] = rec
    out["_batch"] = dict(study="2b", tag=tag, barrels=list(names),
                         note="Reference repair batch (Amendment 2); frozen 2b posteriors compared unchanged; "
                              "2b verdict not changed. Pooled counts only in reference_repair_combine.py.")
    (OUT / f"repair_{tag}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: (v["median_adequate"], round(v["max_gap"], 3), v["rule_2b_ok"]) for k, v in out.items()
                      if not k.startswith("_")}), flush=True)


def run_2c(tag, sids):
    import design_sim as DS
    import study2c_test as T
    OUT.mkdir(exist_ok=True)
    test = json.loads((HERE / "results_study2c" / "test.json").read_text(encoding="utf-8"))
    eaks = DS.eaks_designs()
    redo = [sid for sid, v in test["eaks"].items() if not v["reference_adequate"]]
    for sid in sids:
        assert sid in redo, f"{sid} is not one of the inadequate references {redo}"
    jobs = [(sid, e) for sid in sids for e in range(R2C.ENSEMBLES)]
    ck = OUT / f"chunks_{tag}"
    ck.mkdir(parents=True, exist_ok=True)
    def path(j):
        return ck / f"{j[0]}_e{j[1]}.npz"
    def load(j):
        z = np.load(path(j))
        return (j[0], j[1], z["chain"], float(z["acc"]), float(z["secs"]))
    todo = [j for j in jobs if not path(j).exists()]
    print(f"{len(jobs) - len(todo)} of {len(jobs)} jobs already saved; running {len(todo)}", flush=True)
    if todo:
        with ProcessPoolExecutor(max_workers=int(os.environ.get("REPAIR_WORKERS", "4")), initializer=R2C._init) as ex:
            futs = {ex.submit(R2C.job, j): j for j in todo}
            for f in as_completed(futs):
                r = f.result()
                np.savez(path(futs[f]), chain=r[2], acc=r[3], secs=r[4])
                print(f"done {r[0]} ens {r[1]} acc {r[3]:.2f} {r[4]:.0f}s (saved)", flush=True)
    runs = [load(j) for j in jobs]
    np.savez_compressed(OUT / f"repair_{tag}_draws.npz",
                        **{f"{r[0]}_e{r[1]}": r[2][::10].astype(np.float32) for r in runs})
    out = {}
    for sid, v in test["eaks"].items():
        if sid not in sids:
            continue
        qn = np.array(v["npe_q05_med_q95"])
        chains = [r[2] for r in runs if r[0] == sid]
        logp = T.logp_factory(eaks[sid]["design"], eaks[sid]["efflux"])
        res = {}
        for name, cl in (("raw", chains), ("stuck_removed", [c[:, R2C.stuck_mask(c, logp)] for c in chains])):
            ens_med = np.array([np.median(c.reshape(-1, 5)[:, :4], 0) for c in cl])
            spread = ens_med.max(0) - ens_med.min(0)
            flat = np.concatenate([c.reshape(-1, 5) for c in cl])[:, :4]
            qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
            gap = np.abs(qm[1] - qn[1])
            ov = [bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(4)]
            rhat_all = T.split_rhat(np.stack([c.mean(1) for c in cl], 1))[:4]
            res[name] = dict(ref_q05_med_q95=qm.tolist(), ensemble_median_spread=spread.tolist(),
                             median_adequate=bool(spread.max() <= 0.15), median_abs_diff=gap.tolist(),
                             intervals_overlap=ov, agrees=bool(gap.max() <= 0.3 and all(ov)),
                             rhat_between_max=float(np.nanmax(rhat_all)),
                             rhat_between_per_param=[float(x) for x in rhat_all],
                             walkers_kept=[int(c.shape[1]) for c in cl])
        out[sid] = dict(label=v["label"], source="repaired (32 walkers x 30,000 steps)", **res,
                        seconds=[float(r[4]) for r in runs if r[0] == sid])
    out["_batch"] = dict(study="2c", tag=tag, series=list(sids),
                         note="Reference repair batch (Amendment 2); frozen 2c posteriors compared unchanged; "
                              "2c verdict not changed. Pooled counts only in reference_repair_combine.py.")
    (OUT / f"repair_{tag}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: (v["label"], v["raw"]["median_adequate"], v["raw"]["agrees"]) for k, v in out.items()
                      if not k.startswith("_")}), flush=True)


if __name__ == "__main__":
    study, tag, *ids = sys.argv[1:]
    {"2b": run_2b, "2c": run_2c}[study](tag, ids)
