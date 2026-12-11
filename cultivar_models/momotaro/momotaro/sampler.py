"""Affine-invariant ensemble MCMC (Goodman & Weare 2010 stretch move, as in emcee) for the posterior defined by
fit.objective. AI-written (Claude), 2026-12-10. CANDIDATE METHOD, not part of the frozen protocol: proposed because
the Laplace approximation fails at the take-off-threshold kink (non-positive-definite Hessians at genuine optima,
synthetic recovery at Ea 90). Tested on synthetic data only until the fit gate opens.

log posterior = -objective(x) (objective is the negative log posterior up to a constant); -inf outside bounds.
Walkers are split in two halves; each half is updated against the other (parallel-safe), proposals
y = x_j + z (x_i - x_j), z ~ g(z) proportional to 1/sqrt(z) on [1/a, a], accept with prob min(1, z^(d-1) p(y)/p(x)).
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import fit as FT


def _logp(args):
    x, series, spec, lo, hi = args
    if np.any(x <= lo) or np.any(x >= hi):
        return -np.inf
    f = FT.objective(x, series, spec)
    return -f if np.isfinite(f) and f < FT.PENALTY else -np.inf


def run(series, spec, x_mode, n_walkers=32, n_steps=2000, a=2.0, seed=20261211, init_sd=None, workers=8,
        progress=None):
    """Returns chain (n_steps, n_walkers, d), log-prob (n_steps, n_walkers), acceptance fraction, free names."""
    names, free, fixed = FT.layout(series, spec)
    d = len(free)
    lo = np.array([FT.bounds_for(n)[0] for n in free]); hi = np.array([FT.bounds_for(n)[1] for n in free])
    rng = np.random.default_rng(seed)
    sd = np.asarray(init_sd if init_sd is not None else [1.0 if n == "ea" else 0.02 for n in free], float)
    X = np.clip(x_mode + rng.normal(0, 1, (n_walkers, d)) * sd, lo + 1e-6, hi - 1e-6)
    ex = ProcessPoolExecutor(workers) if workers > 1 else None
    mapf = (lambda f, it: list(ex.map(f, it))) if ex else (lambda f, it: [f(i) for i in it])
    try:
        L = np.array(mapf(_logp, [(x, series, spec, lo, hi) for x in X]))
        chain = np.zeros((n_steps, n_walkers, d)); lp = np.zeros((n_steps, n_walkers)); acc = np.zeros(n_walkers)
        half = n_walkers // 2
        sets = [np.arange(half), np.arange(half, n_walkers)]
        for t in range(n_steps):
            for k in (0, 1):
                S, C = sets[k], sets[1 - k]
                z = ((a - 1.0) * rng.random(S.size) + 1.0) ** 2 / a
                partners = X[rng.choice(C, S.size)]
                Y = partners + z[:, None] * (X[S] - partners)
                LY = np.array(mapf(_logp, [(y, series, spec, lo, hi) for y in Y]))
                logr = (d - 1) * np.log(z) + LY - L[S]
                ok = np.log(rng.random(S.size)) < logr
                X[S[ok]] = Y[ok]; L[S[ok]] = LY[ok]; acc[S[ok]] += 1
            chain[t] = X; lp[t] = L
            if progress and (t + 1) % progress == 0:
                print(f"step {t + 1}/{n_steps} acc {acc.mean() / (t + 1):.2f} "
                      f"ea median {np.median(X[:, free.index('ea')]):.1f}", flush=True)
    finally:
        if ex:
            ex.shutdown()
    return chain, lp, acc / n_steps, free


def autocorr_time(x, c=5.0):
    """Integrated autocorrelation time of a 1-D series averaged over walkers (Sokal window; emcee's estimator)."""
    x = np.atleast_2d(x.T)              # walkers x steps
    n = x.shape[1]
    f = np.zeros(n)
    for w in x:
        w = w - w.mean()
        F = np.fft.fft(w, n=2 * n)
        acf = np.fft.ifft(F * np.conjugate(F))[:n].real
        f += acf / acf[0] if acf[0] > 0 else 0
    f /= x.shape[0]
    taus = 2.0 * np.cumsum(f) - 1.0
    m = np.arange(n) < c * taus
    win = int(np.argmin(m)) if np.any(~m) else n - 1
    return float(taus[win])


def summary(chain, free, burn, name="ea"):
    i = free.index(name)
    s = chain[burn:, :, i].ravel()
    return {"median": float(np.median(s)), "q2.5": float(np.quantile(s, 0.025)),
            "q97.5": float(np.quantile(s, 0.975)), "sd": float(s.std()),
            "tau": autocorr_time(chain[burn:, :, i])}
