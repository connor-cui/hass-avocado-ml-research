"""POST-HOC (not preregistered), added 2 Dec 2026 after Study 2 results were known.

Study 2's preregistered MCMC reference did not converge (split R-hat 1.84 / 1.39): all walkers started in a
1e-3-wide ball. This reruns the same exact-ODE posterior (same prior, likelihood, sigma range, same barrels
T02 and T05) with 4 independent ensembles per barrel, each started from an overdispersed draw around the
published theta (not from the NPE answer), and reports between-ensemble R-hat. The NPE posterior is
reloaded unchanged from results_study2/npe.pt. The preregistered Study 2 verdict (fail) is NOT changed.
python posthoc_mcmc.py -> results_study2/posthoc_mcmc.json
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import barrels as B

sys.path.insert(0, str(B.ROOT / "model" / "hass_multistate"))
from ms import split_rhat  # noqa: E402

OUT = B.HERE / "results_study2"
WALKERS, STEPS, BURN, ENSEMBLES = 16, 5000, 2500, 4


def logp_factory(bar):
    ly = np.log(bar["efflux"] + B.OFFSET)

    def logp(z):
        th, s = z[:4], z[4]
        if np.any(np.abs(th - B.PUBLISHED_THETA) > 3) or not (0.1 < s < 0.5):
            return -np.inf
        try:
            pred = np.log(B.simulate(th, bar) + B.OFFSET)
        except Exception:
            return -np.inf
        return float(-0.5 * np.sum((th - B.PUBLISHED_THETA) ** 2) - len(ly) * np.log(s)
                     - 0.5 * np.sum((ly - pred) ** 2) / s ** 2)
    return logp


def ensemble(args):
    """Stretch-move ensemble sampler (same moves as ms.stretch_sampler) from an overdispersed start."""
    bidx, e = args
    bar = B.load()[bidx]
    logp = logp_factory(bar)
    rng = np.random.default_rng(1000 * bidx + e)
    x = np.c_[B.PUBLISHED_THETA + rng.normal(0, 0.7, (WALKERS, 4)), rng.uniform(0.15, 0.45, WALKERS)]
    lp = np.array([logp(xi) for xi in x])
    while np.any(~np.isfinite(lp)):                       # redraw starts outside the support
        bad = ~np.isfinite(lp)
        x[bad] = np.c_[B.PUBLISHED_THETA + rng.normal(0, 0.7, (bad.sum(), 4)), rng.uniform(0.15, 0.45, bad.sum())]
        lp[bad] = [logp(xi) for xi in x[bad]]
    chain = np.empty((STEPS - BURN, WALKERS, 5))
    acc = 0
    half = [np.arange(WALKERS // 2), np.arange(WALKERS // 2, WALKERS)]
    t0 = time.time()
    for step in range(STEPS):
        for h in (0, 1):
            act, oth = half[h], half[1 - h]
            z = (rng.random(len(act)) + 1) ** 2 / 2.0
            part = x[oth[rng.integers(0, len(oth), len(act))]]
            prop = part + z[:, None] * (x[act] - part)
            lpn = np.array([logp(xi) for xi in prop])
            ok = np.log(rng.random(len(act))) < 4 * np.log(z) + lpn - lp[act]
            x[act[ok]], lp[act[ok]] = prop[ok], lpn[ok]
            acc += ok.sum()
        if step >= BURN:
            chain[step - BURN] = x
    return bidx, e, chain, acc / (STEPS * WALKERS), time.time() - t0


def main():
    import torch
    sys.path.insert(0, str(B.HERE))
    import study2_npe as S2
    jobs = [(b, e) for b in (1, 4) for e in range(ENSEMBLES)]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("POSTHOC_WORKERS", "4"))) as ex:
        runs = list(ex.map(ensemble, jobs))
    bars = B.load()
    net = S2.NPE()
    net.load_state_dict(torch.load(OUT / "npe.pt"))
    net.eval()
    post = S2.posterior_samples(net, S2.real_inputs(bars), n=4000, seed=1)
    out = {}
    for b in (1, 4):
        chains = [r[2] for r in runs if r[0] == b]
        # between-ensemble R-hat: each ensemble's walker-mean trajectory is one chain (conservative for ensembles)
        per_ens = np.stack([c.mean(1) for c in chains], 1)              # (T, E, 5)
        rhat_between = split_rhat(per_ens)
        rhat_walkers = split_rhat(np.concatenate(chains, 1))
        flat = np.concatenate([c.reshape(-1, 5) for c in chains])[:, :4]
        qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
        qn = np.quantile(post[b], [0.05, 0.5, 0.95], axis=0)
        ens_medians = [np.median(c.reshape(-1, 5)[:, :4], 0).tolist() for c in chains]
        out[bars[b]["barrel"]] = dict(
            mcmc_q05_med_q95=qm.tolist(), npe_q05_med_q95=qn.tolist(),
            median_abs_diff=np.abs(qm[1] - qn[1]).tolist(),
            intervals_overlap=[bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(4)],
            ensemble_medians=ens_medians,
            rhat_between_ensembles_max=float(np.nanmax(rhat_between)), rhat_all_walkers_max=float(np.nanmax(rhat_walkers)),
            acceptance=[float(r[3]) for r in runs if r[0] == b], seconds=[float(r[4]) for r in runs if r[0] == b])
    out["_note"] = ("Post-hoc, not preregistered. Same target posterior as Study 2 mcmc_exact; 4 ensembles x "
                    f"{WALKERS} walkers x {STEPS} steps ({BURN} burn-in), overdispersed starts N(published, 0.7). "
                    "Preregistered Study 2 verdict unchanged.")
    (OUT / "posthoc_mcmc.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
