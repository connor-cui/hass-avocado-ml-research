"""Reference repair for Study 2b (protocol_reference_repair.json). AI-written (Claude), 12 Dec 2026.
Longer exact-ODE MCMC on all 10 Gwanpua barrels with posthoc_mcmc.ensemble (same sampler/posterior), then the
FROZEN 2b posteriors (results_study2b/results.json real_barrels) are compared unchanged.
  python reference_repair_2b.py -> results_reference_repair/repair_2b.json (+ draws npz)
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
WALKERS, STEPS, BURN, ENSEMBLES, SEED_OFFSET = 16, 12_000, 6_000, 4, 100


def _init():
    import posthoc_mcmc as P
    P.WALKERS, P.STEPS, P.BURN = WALKERS, STEPS, BURN


def job(args):
    import posthoc_mcmc as P
    b, e = args
    return P.ensemble((b, e + SEED_OFFSET))


def main():
    import barrels as B
    sys.path.insert(0, str(B.ROOT / "model" / "hass_multistate"))
    from ms import split_rhat
    OUT.mkdir(exist_ok=True)
    bars = B.load()
    jobs = [(b, e) for b in range(len(bars)) for e in range(ENSEMBLES)]
    runs = []
    with ProcessPoolExecutor(max_workers=int(os.environ.get("REPAIR_WORKERS", "8")), initializer=_init) as ex:
        for r in ex.map(job, jobs):
            runs.append(r)
            print(f"done barrel {r[0]} ens {r[1]} acc {r[3]:.2f} {r[4]:.0f}s", flush=True)
    np.savez_compressed(OUT / "repair_2b_draws.npz", **{f"b{r[0]}_e{r[1]}": r[2][::10].astype(np.float32) for r in runs})
    frozen = json.loads((HERE / "results_study2b" / "results.json").read_text(encoding="utf-8"))["real_barrels"]
    out, n_adeq, n025, n_rule, n_strict = {}, 0, 0, 0, 0
    for b, bar in enumerate(bars):
        chains = [r[2] for r in runs if r[0] == b]
        ens_med = np.array([np.median(c.reshape(-1, 5)[:, :4], 0) for c in chains])
        spread = ens_med.max(0) - ens_med.min(0)
        rhat = float(np.nanmax(split_rhat(np.stack([c.mean(1) for c in chains], 1))[:4]))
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
        out[bar["barrel"]] = rec
        if ade:
            n_adeq += 1; n025 += rec["within_025"]; n_rule += rec["rule_2b_ok"]
        n_strict += rec["strict_adequate"]
    out["_summary"] = dict(n_barrels=len(bars), n_median_adequate=n_adeq, n_strict_adequate=n_strict,
                           adequate_within_025=n025, adequate_meeting_2b_rule=n_rule,
                           note="Reference repair; frozen 2b posteriors compared unchanged; 2b verdict not changed.")
    (OUT / "repair_2b.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out["_summary"], indent=1), flush=True)


if __name__ == "__main__":
    main()
