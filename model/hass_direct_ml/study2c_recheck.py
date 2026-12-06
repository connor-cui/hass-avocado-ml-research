"""Study 2c REFERENCE RECHECK (protocol_2c_recheck.json, hashed and pushed in a04674b before this ran).
AI-written (Claude).  python study2c_recheck.py -> results_study2c/recheck.json (+ recheck_draws.npz)

POST HOC: checks whether the exact-ODE MCMC reference of Study 2c is right, using two methods that share nothing
with the stretch-move sampler: (1) Pareto-smoothed importance sampling from a defensive mixture, (2) multi-start
Nelder-Mead.  The target is the MCMC target with the noise sigma integrated out on a grid.  The 2c verdict
(NOT MET, test.json) cannot change.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import optimize, special, stats

import barrels as B
import design_sim as DS

OUT = B.HERE / "results_study2c"
SEED = 20261208
N_IS = 40_000
CHUNKS = 8
SIG = np.linspace(0.1, 0.5, 400)
LOG_ZBOX = 4 * np.log(stats.norm.cdf(3) - stats.norm.cdf(-3))
_CACHE = {}


def _series(sid):
    if sid not in _CACHE:
        _CACHE[sid] = DS.eaks_designs()[sid]
    return _CACHE[sid]


def log_target(th, sid):
    """sigma-marginal log posterior (up to a constant), same prior/likelihood/failure rule as study2c_test."""
    it = _series(sid)
    if np.any(np.abs(th - B.PUBLISHED_THETA) > 3):
        return -np.inf
    try:
        pred = np.log(DS.simulate_design(th, it["design"]) + B.OFFSET)
    except Exception:
        return -np.inf
    if not np.all(np.isfinite(pred)):
        return -np.inf
    ly = np.log(it["efflux"] + B.OFFSET)
    ss, n = float(np.sum((ly - pred) ** 2)), len(ly)
    ll = special.logsumexp(-n * np.log(SIG) - ss / (2 * SIG ** 2)) + np.log(SIG[1] - SIG[0]) - np.log(0.4)
    return float(-0.5 * np.sum((th - B.PUBLISHED_THETA) ** 2) + ll)


def _eval_chunk(args):
    sid, th = args
    return np.array([log_target(t, sid) for t in th])


def _optimise(args):
    sid, x0 = args
    def f(t):
        v = log_target(t, sid)
        return -v if np.isfinite(v) else 1e10
    r = optimize.minimize(f, x0,
                          method="Nelder-Mead", options=dict(maxfev=600, xatol=1e-4, fatol=1e-4))
    return r.x, -float(r.fun)


# --- proposal ------------------------------------------------------------------------------------------------
def make_proposal(mcmc_clean, npe):
    comps = [(0.4, stats.multivariate_t(loc=mcmc_clean.mean(0), shape=2 * np.cov(mcmc_clean.T), df=5)),
             (0.3, stats.multivariate_t(loc=npe.mean(0), shape=2 * np.cov(npe.T), df=5))]

    def sample(rng, n):
        k = rng.choice(3, n, p=[0.4, 0.3, 0.3])
        x = np.empty((n, 4))
        for j in (0, 1):
            m = int((k == j).sum())
            x[k == j] = comps[j][1].rvs(size=m, random_state=rng).reshape(m, 4)
        m = int((k == 2).sum())
        z = rng.standard_normal((m * 2 + 100, 4))
        z = z[np.all(np.abs(z) <= 3, 1)][:m]
        x[k == 2] = B.PUBLISHED_THETA + z
        return x

    def logq(x):
        lp_prior = np.where(np.all(np.abs(x - B.PUBLISHED_THETA) <= 3, 1),
                            stats.norm.logpdf(x - B.PUBLISHED_THETA).sum(1) - LOG_ZBOX, -np.inf)
        parts = [np.log(w) + c.logpdf(x) for w, c in comps] + [np.log(0.3) + lp_prior]
        return special.logsumexp(np.vstack(parts), axis=0)
    return sample, logq


# --- PSIS (Vehtari, Simpson, Gelman, Yao & Gabry 2024, JMLR 25(72); same steps as arviz.psislw) ---------------
def _gpdfit(x):
    n = len(x)
    m = 30 + int(n ** 0.5)
    b = 1 - np.sqrt(m / (np.arange(1, m + 1) - 0.5))
    b = b / (3 * x[int(n / 4 + 0.5) - 1]) + 1 / x[-1]
    k = np.log1p(-b[:, None] * x).mean(1)
    ls = n * (np.log(-(b / k)) - k - 1)
    w = 1 / np.exp(ls - ls[:, None]).sum(1)
    keep = w >= 10 * np.finfo(float).eps
    w, b = w[keep] / w[keep].sum(), b[keep]
    bp = np.sum(b * w)
    kp = np.log1p(-bp * x).mean()
    kp = (n * kp + 10 * 0.5) / (n + 10)
    return kp, -kp / bp


def psis(lw):
    """Returns smoothed normalised weights and k-hat (finite log weights only)."""
    lw = lw - lw.max()
    S = len(lw)
    M = int(np.ceil(min(0.2 * S, 3 * np.sqrt(S))))
    order = np.argsort(lw)
    cut = lw[order[-M - 1]]
    tail = np.flatnonzero(lw > cut)
    if len(tail) <= 4:
        return np.exp(lw) / np.exp(lw).sum(), np.inf
    ts = tail[np.argsort(lw[tail])]
    x = np.exp(lw[ts]) - np.exp(cut)
    k, sigma = _gpdfit(x)
    p = (np.arange(len(ts)) + 0.5) / len(ts)
    sm = sigma * np.expm1(-k * np.log1p(-p)) / k if abs(k) > 1e-12 else sigma * -np.log1p(-p)
    lw = lw.copy()
    lw[ts] = np.minimum(np.log(sm + np.exp(cut)), 0.0)
    w = np.exp(lw)
    return w / w.sum(), float(k)


def wquantile(x, w, qs):
    out = np.empty((len(qs), x.shape[1]))
    for d in range(x.shape[1]):
        o = np.argsort(x[:, d])
        c = np.cumsum(w[o]) - 0.5 * w[o]
        out[:, d] = np.interp(qs, c / c[-1], x[o, d])
    return out


def clean_mcmc(sid, draws):
    """Stuck-walker rule of study2c_posthoc.py (more than 15 nats below the best walker at the last saved draw)."""
    import study2c_test as T
    it = _series(sid)
    logp = T.logp_factory(it["design"], it["efflux"])
    x = np.concatenate([draws[f"{sid}_e{e}"] for e in range(4)], axis=1)
    lp = np.array([logp(x[-1, w]) for w in range(x.shape[1])])
    return x[:, lp >= lp.max() - 15, :4].reshape(-1, 4)


def main():
    import study2c_secondary as SEC
    import study2c_test as T
    net = SEC.load_net()
    draws = np.load(OUT / "mcmc_draws.npz")
    workers = int(os.environ.get("RECHECK_WORKERS", "3"))
    res = dict(protocol="protocol_2c_recheck.json", note="POST HOC; the 2c verdict (NOT MET) is unchanged.",
               n_is=N_IS, series={})
    saved = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for j, sid in enumerate(DS.EAKS_SERIES):
            it = _series(sid)
            mc = clean_mcmc(sid, draws)
            npe = T.npe_posterior(net, it["design"], it["design"]["days"], it["efflux"])
            sample, logq = make_proposal(mc, npe)
            rng = np.random.default_rng([SEED, j])
            th = sample(rng, N_IS)
            lt = np.concatenate(list(ex.map(_eval_chunk, [(sid, c) for c in np.array_split(th, CHUNKS)])))
            lq = logq(th)
            ok = np.isfinite(lt)
            w, khat = psis(lt[ok] - lq[ok])
            ess = float(1 / np.sum(w ** 2))
            q_is = wquantile(th[ok], w, [0.05, 0.5, 0.95])
            q_mc = np.quantile(mc, [0.05, 0.5, 0.95], axis=0)
            # multi-start optimisation from the 10 best IS draws at least 0.5 apart
            order = np.argsort(-lt)
            starts = []
            for i in order:
                if np.isfinite(lt[i]) and all(np.linalg.norm(th[i] - s) >= 0.5 for s in starts):
                    starts.append(th[i])
                if len(starts) == 10:
                    break
            opts = list(ex.map(_optimise, [(sid, s) for s in starts]))
            sub = mc[np.random.default_rng(0).choice(len(mc), 500, replace=False)]
            lt_mc = np.concatenate(list(ex.map(_eval_chunk, [(sid, c) for c in np.array_split(sub, CHUNKS)])))
            best_mc = float(np.max(lt_mc))
            maxima = []
            for x, f in opts:
                dmin = float(np.min(np.linalg.norm(mc - x, axis=1)))
                maxima.append(dict(theta=x.tolist(), log_density=f, above_best_mcmc=f - best_mc,
                                   dist_to_nearest_mcmc_draw=dmin, missed=bool(f > best_mc + 2 and dmin > 0.5)))
            usable = bool(khat < 0.7 and ess >= 1000)
            med_gap = np.abs(q_is[1] - q_mc[1])
            end_gap = np.abs(q_is[[0, 2]] - q_mc[[0, 2]])
            missed_max = any(m["missed"] for m in maxima)
            if usable and med_gap.max() <= 0.15 and end_gap.max() <= 0.3 and not missed_max:
                verdict = "MCMC_confirmed"
            elif (usable and med_gap.max() > 0.15) or missed_max:
                verdict = "MCMC_missed_mass"
            elif not usable:
                verdict = "inconclusive"
            else:
                verdict = "MCMC_medians_confirmed_interval_endpoints_differ"   # not one of the three named cases
            qn, gap_npe, ov = T.compare(q_is, npe)
            res["series"][sid] = dict(
                label=it["label"], n_finite=int(ok.sum()), khat=khat, ess=ess, usable=usable,
                is_q05_med_q95=q_is.tolist(), mcmc_clean_q05_med_q95=q_mc.tolist(),
                median_gap_is_vs_mcmc=med_gap.tolist(), endpoint_gap_is_vs_mcmc_max=float(end_gap.max()),
                best_log_density_mcmc_sample=best_mc, local_maxima=maxima, verdict=verdict,
                npe_vs_is=dict(median_abs_diff=gap_npe.tolist(), intervals_overlap=ov,
                               agrees=bool(gap_npe.max() <= 0.3 and all(ov)) if usable else None))
            saved[f"{sid}_theta"] = th.astype(np.float32)
            saved[f"{sid}_logtarget"] = lt.astype(np.float32)
            saved[f"{sid}_logq"] = lq.astype(np.float32)
            np.savez_compressed(OUT / "recheck_draws.npz", **saved)
            (OUT / "recheck.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
            print(sid, verdict, f"khat={khat:.2f} ess={ess:.0f}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
