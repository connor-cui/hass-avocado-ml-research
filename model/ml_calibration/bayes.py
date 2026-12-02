"""Bayesian calibration of the unchanged ODE: single-series, complete pooling, partial pooling.

The neural emulator only evaluates the likelihood inside MCMC. Afterwards every posterior draw
is re-solved with the exact ODE: draws are importance-weighted by exact-ODE likelihood /
emulator likelihood (so emulator error cannot silently shape the answer), and every reported
prediction is an exact-ODE curve.
"""
from __future__ import annotations

import time

import numpy as np
from scipy.optimize import minimize

import common as C

P = C.PROTOCOL
LOG2PI = np.log(2 * np.pi)
SIGMA_SCALE = 0.5        # HalfNormal(0.5) on sigma, protocol "likelihood"


# ----------------------------------------------------------------------------- data views

def observed(series, k=None, drop=None):
    """Readings that enter the likelihood. Index 0 is the initial condition, never a datum.

    k: use readings 1..k-1 (the first k readings in total, counting the initial one).
    drop: leave this single reading index out (within-series interpolation test).
    """
    n = len(series["y"])
    idx = list(range(1, n if k is None else min(k, n)))
    if drop is not None:
        idx = [i for i in idx if i != drop]
    return dict(series=series, idx=np.array(idx, int), t=series["rel_days"][idx],
                ly=C.log_y(series["y"][idx]))


def features(series):
    return np.r_[series["temperature_C"], np.log10(series["initial_efflux"])]


# ----------------------------------------------------------------------------- log densities

def _in_box(q):
    return np.all((q >= C.Q_LOW) & (q <= C.Q_HIGH), axis=-1)


def _flat_logprior(q):
    return -0.5 * np.sum(((q - C.PRIOR_CENTRE) / C.PRIOR_SD) ** 2, axis=-1)


def _sigma_logprior(log_sigma):
    s = np.exp(log_sigma)
    return -0.5 * (s / SIGMA_SCALE) ** 2 + log_sigma  # HalfNormal + Jacobian of log transform


def _gauss_loglik(pred, ly, log_sigma):
    s = np.exp(log_sigma)[:, None]
    r = (ly[None, :] - pred) / s
    return np.sum(-0.5 * r * r - np.log(s) - 0.5 * LOG2PI, axis=1)


class Problem:
    """A calibration problem: which series share which parameters, and with what prior.

    kind = "single" | "pooled" | "hierarchical". `views` are observed() dicts. For the
    hierarchical model every view gets its own parameter vector q_s = mu + tau * z_s.
    """

    def __init__(self, kind, views, tau_scale=1.0, net=None):
        self.kind, self.views, self.tau_scale = kind, views, tau_scale
        self.net = net
        self.S = len(views)
        self.feat = [features(v["series"]) for v in views]
        if kind in ("single", "pooled"):
            self.dim = 5
        elif kind == "hierarchical":
            self.dim = 4 * self.S + 8 + 1
        else:
            raise ValueError(kind)

    # parameter vector helpers -------------------------------------------------
    def q_of(self, theta):
        """(walkers, S, 4) series parameters."""
        theta = np.atleast_2d(theta)
        if self.kind in ("single", "pooled"):
            return np.repeat(theta[:, None, :4], self.S, axis=1)
        z = theta[:, :4 * self.S].reshape(-1, self.S, 4)
        mu = theta[:, 4 * self.S:4 * self.S + 4]
        tau = np.exp(theta[:, 4 * self.S + 4:4 * self.S + 8])
        return mu[:, None, :] + tau[:, None, :] * z

    def log_sigma_of(self, theta):
        return np.atleast_2d(theta)[:, -1]

    def log_prior(self, theta):
        theta = np.atleast_2d(theta)
        ls = self.log_sigma_of(theta)
        lp = _sigma_logprior(ls)
        if self.kind in ("single", "pooled"):
            lp = lp + _flat_logprior(theta[:, :4])
        else:
            z = theta[:, :4 * self.S]
            mu = theta[:, 4 * self.S:4 * self.S + 4]
            log_tau = theta[:, 4 * self.S + 4:4 * self.S + 8]
            tau = np.exp(log_tau)
            lp = lp - 0.5 * np.sum(z * z, axis=1) + _flat_logprior(mu)
            lp = lp + np.sum(-0.5 * (tau / self.tau_scale) ** 2 + log_tau, axis=1)
        q = self.q_of(theta)
        return np.where(_in_box(q).all(axis=1) & (ls > -6) & (ls < 2), lp, -np.inf)

    def predictions(self, q, exact=False):
        """List over series of (walkers, n_obs_s) predicted log(y + c)."""
        out = []
        for s, v in enumerate(self.views):
            if len(v["idx"]) == 0:
                out.append(np.zeros((len(q), 0)))
                continue
            if exact:
                rows = np.full((len(q), len(v["idx"])), np.nan)
                for w in range(len(q)):
                    try:
                        rows[w] = C.log_y(C.ode_emission(q[w, s], np.r_[0.0, v["t"]],
                                                         v["series"]["temperature_C"],
                                                         v["series"]["initial_efflux"])[1:])
                    except (RuntimeError, ValueError):
                        pass
                out.append(rows)
            else:
                x = np.hstack([q[:, s, :], np.repeat(self.feat[s][None, :], len(q), 0)])
                out.append(C.interp_grid(self.net.predict(x), v["t"]))
        return out

    def log_lik(self, theta, exact=False):
        theta = np.atleast_2d(theta)
        q, ls = self.q_of(theta), self.log_sigma_of(theta)
        ll = np.zeros(len(theta))
        for v, pred in zip(self.views, self.predictions(q, exact=exact)):
            if len(v["idx"]):
                ll = ll + _gauss_loglik(pred, v["ly"], ls)
        return np.where(np.isfinite(ll), ll, -np.inf)

    def log_post(self, theta):
        lp = self.log_prior(theta)
        ok = np.isfinite(lp)
        out = np.full(len(np.atleast_2d(theta)), -np.inf)
        if ok.any():
            out[ok] = lp[ok] + self.log_lik(np.atleast_2d(theta)[ok])
        return out


# ----------------------------------------------------------------------------- starting point

def _map_single(problem_like_views, net, seed, starts=24):
    """MAP of a 5-parameter (q, log sigma) problem on the emulator, multistart."""
    prob = Problem("pooled", problem_like_views, net=net)
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(starts):
        x0 = np.r_[rng.uniform(C.Q_LOW + 0.5, C.Q_HIGH - 0.5), np.log(0.3)]
        res = minimize(lambda th: -prob.log_post(th)[0] if np.isfinite(prob.log_post(th)[0]) else 1e10,
                       x0, method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-4, fatol=1e-6))
        if best is None or res.fun < best.fun:
            best = res
    return best.x


def initial_walkers(problem, n_walkers, seed):
    rng = np.random.default_rng(seed)
    inner_low, inner_high = C.Q_LOW + 0.1, C.Q_HIGH - 0.1    # start strictly inside the box
    if problem.kind in ("single", "pooled"):
        centre = _map_single(problem.views, problem.net, seed)
        centre = np.r_[np.clip(centre[:4], inner_low, inner_high), np.clip(centre[4], -5.0, 1.5)]
        base = np.repeat(centre[None, :], n_walkers, 0)
        walkers = base + rng.normal(0, 0.05, base.shape)
    else:
        S = problem.S
        informative = [v for v in problem.views if len(v["idx"]) >= 3] or problem.views
        pooled = _map_single(informative, problem.net, seed)
        q_s = []
        for v in problem.views:
            q_s.append(_map_single([v], problem.net, seed + 7, starts=12)[:4] if len(v["idx"]) >= 3
                       else pooled[:4])
        q_s = np.clip(np.array(q_s), inner_low, inner_high)
        pooled = np.r_[pooled[:4], np.clip(pooled[4], -5.0, 1.5)]
        mu = q_s.mean(0)
        tau = np.maximum(q_s.std(0), 0.3)
        z = (q_s - mu) / tau
        centre = np.r_[z.ravel(), mu, np.log(tau), pooled[4]]
        walkers = centre[None, :] + rng.normal(0, 0.05, (n_walkers, problem.dim))
    # keep only finite starts
    lp = problem.log_post(walkers)
    for attempt in range(50):
        bad = ~np.isfinite(lp)
        if not bad.any():
            break
        if bad.all():   # no valid walker to copy from: shrink the jitter around the centre
            walkers = centre[None, :] + rng.normal(0, 0.05 * 0.5 ** (attempt + 1), walkers.shape)
        else:
            walkers[bad] = walkers[np.flatnonzero(~bad)[rng.integers(0, (~bad).sum(), bad.sum())]] \
                + rng.normal(0, 0.01, (bad.sum(), problem.dim))
        lp = problem.log_post(walkers)
    if not np.isfinite(lp).all():
        raise RuntimeError("Could not find finite starting points for the sampler.")
    return walkers


# ----------------------------------------------------------------------------- sampler

def ensemble_sample(problem, seed, steps=None, burn=None, a=2.0):
    """Goodman-Weare affine-invariant stretch move, vectorised over half-ensembles."""
    m = P["mcmc"]
    steps, burn = steps or m["steps"], burn or m["burn_in"]
    n = max(m["min_walkers"], m["walkers_per_dimension"] * problem.dim)
    n += n % 2
    rng = np.random.default_rng(seed)
    t0 = time.time()
    x = initial_walkers(problem, n, seed)
    lp = problem.log_post(x)
    chain = np.empty((steps - burn, n, problem.dim))
    accepted = 0
    halves = [np.arange(0, n // 2), np.arange(n // 2, n)]
    for step in range(steps):
        for h in (0, 1):
            active, other = halves[h], halves[1 - h]
            zz = ((a - 1) * rng.random(len(active)) + 1) ** 2 / a
            partners = x[other[rng.integers(0, len(other), len(active))]]
            proposal = partners + zz[:, None] * (x[active] - partners)
            lp_new = problem.log_post(proposal)
            log_ratio = (problem.dim - 1) * np.log(zz) + lp_new - lp[active]
            accept = np.log(rng.random(len(active))) < log_ratio
            x[active[accept]] = proposal[accept]
            lp[active[accept]] = lp_new[accept]
            accepted += accept.sum()
        if step >= burn:
            chain[step - burn] = x
    return dict(chain=chain, acceptance=accepted / (steps * n), seconds=time.time() - t0,
                walkers=n, steps=steps, burn=burn)


def split_rhat(chain):
    """Split-R-hat per dimension treating each walker's post-burn trace as a chain."""
    T = chain.shape[0] // 2
    parts = np.concatenate([chain[:T], chain[T:2 * T]], axis=1)  # (T, 2n, d)
    means = parts.mean(0)
    within = parts.var(0, ddof=1).mean(0)
    between = T * means.var(0, ddof=1)
    var = (T - 1) / T * within + between / T
    return np.sqrt(var / within)


# ----------------------------------------------------------------------------- blocked sampler

def _series_loglik(problem, q_s, s, log_sigma):
    """Log-likelihood of series s for rows q_s (n, 4) with per-row log sigma (n,)."""
    v = problem.views[s]
    if len(v["idx"]) == 0:
        return np.zeros(len(q_s)), None
    x = np.hstack([q_s, np.repeat(problem.feat[s][None, :], len(q_s), 0)])
    pred = C.interp_grid(problem.net.predict(x), v["t"])
    return _gauss_loglik(pred, v["ly"], np.broadcast_to(log_sigma, (len(q_s),))), pred


def _all_loglik(problem, q, log_sigma):
    """One emulator call for every chain and series. q: (chains, S, 4) -> ll (chains, S), preds."""
    ch, S = q.shape[:2]
    feats = np.stack(problem.feat)                                   # (S, 2)
    x = np.concatenate([q, np.broadcast_to(feats, (ch, S, 2))], axis=2).reshape(ch * S, 6)
    grid = problem.net.predict(x).reshape(ch, S, -1)
    ll = np.zeros((ch, S))
    preds = {}
    for s, v in enumerate(problem.views):
        if len(v["idx"]) == 0:
            preds[s] = None
            continue
        pr = C.interp_grid(grid[:, s, :], v["t"])
        preds[s] = pr
        ll[:, s] = _gauss_loglik(pr, v["ly"], log_sigma)
    return ll, preds


def _tau_prior(tau, scale):
    """HalfNormal(scale) density of tau, written for log tau (includes Jacobian)."""
    return np.sum(-0.5 * (tau / scale) ** 2 + np.log(tau), axis=-1)


def gibbs_sample(problem, seed, iterations=None, burn=None, chains=None, thin=None):
    """Adaptive Metropolis-within-Gibbs, all chains advanced together (protocol amendment 1).

    Per iteration: (1) every series' 4 parameters, proposed together because the series are
    conditionally independent given (mu, tau, sigma) — random walk with a per-series covariance
    adapted from burn-in history (Haario et al. 2001 scaling); 'single' and 'pooled' have one
    shared block; (2) mu | q, tau as an exact normal draw; (3) log tau_d random walk; (4) a joint
    non-centred move that shifts mu and rescales tau with z = (q - mu) / tau held fixed
    (interweaving, for the hierarchical funnel); (5) log sigma on cached predictions.
    Chains start from jittered MAP values so split R-hat is meaningful.
    """
    m = P["mcmc"]
    iterations = iterations or m["gibbs_iterations"]
    burn = burn or m["gibbs_burn_in"]
    chains = chains or m["chains"]
    thin = thin or m.get("thin", 1)
    rng = np.random.default_rng(seed)
    t0 = time.time()
    hier = problem.kind == "hierarchical"
    S = problem.S
    start = initial_walkers(problem, chains, seed)
    start[1:] += rng.normal(0, m["chain_start_jitter"], start[1:].shape)
    q_all = np.clip(problem.q_of(start), C.Q_LOW + 1e-3, C.Q_HIGH - 1e-3)   # (Ch, S, 4)
    q = q_all.copy() if hier else q_all[:, :1].copy()                         # (Ch, B, 4)
    B = q.shape[1]
    mu = q.mean(1) if hier else None
    tau = np.maximum(q.std(1), 0.3) if hier else None
    ls = np.clip(start[:, -1], -5, 1.5)
    chol = np.tile(np.eye(4) * 0.05, (chains, B, 1, 1))                       # (Ch, B, 4, 4)
    log_scale = np.zeros((chains, B))
    hist = []
    chol_mu = np.tile(np.eye(4) * 0.1, (chains, 1, 1))
    log_scale_mu = np.zeros(chains)
    mu_hist = []

    def expand(qb):
        return qb if hier else np.repeat(qb, S, axis=1)

    def block_ll(ll):
        return ll if hier else ll.sum(1, keepdims=True)

    def block_prior(qb):
        if hier:
            return -0.5 * np.sum(((qb - mu[:, None, :]) / tau[:, None, :]) ** 2, axis=-1)
        return _flat_logprior(qb)

    ll_s, pred_cur = _all_loglik(problem, expand(q), ls)

    def sigma_total(l):
        out = _sigma_logprior(l)
        for s, pr in pred_cur.items():
            if pr is not None:
                out = out + _gauss_loglik(pr, problem.views[s]["ly"], l)
        return out

    n_keep = (iterations - burn) // thin
    keep = np.empty((n_keep, chains, problem.dim))
    accepted = proposed = 0
    for it in range(iterations):
        # 1. all parameter blocks at once
        prop = q + np.exp(log_scale)[..., None] * np.einsum("cbij,cbj->cbi", chol, rng.standard_normal((chains, B, 4)))
        ok = _in_box(prop)                                                     # (Ch, B)
        ll_new, pr_new = _all_loglik(problem, expand(np.where(ok[..., None], prop, q)), ls)
        log_r = block_ll(ll_new) - block_ll(ll_s) + block_prior(prop) - block_prior(q)
        acc = ok & (np.log(rng.random((chains, B))) < log_r)
        acc_block = acc
        proposed += acc.size
        accepted += acc.sum()
        q = np.where(acc[..., None], prop, q)
        acc_s = acc if hier else np.repeat(acc, S, axis=1)                     # (Ch, S)
        ll_s = np.where(acc_s, ll_new, ll_s)
        for s, pr in pr_new.items():
            if pr is not None:
                pred_cur[s] = np.where(acc_s[:, s, None], pr, pred_cur[s])
        if hier:
            # 2. mu | q, tau (conjugate normal; flat prior Normal(centre, PRIOR_SD))
            prec = 1 / C.PRIOR_SD ** 2 + S / tau ** 2
            mean = (C.PRIOR_CENTRE / C.PRIOR_SD ** 2 + q.sum(1) / tau ** 2) / prec
            mu = mean + rng.standard_normal((chains, 4)) / np.sqrt(prec)
            # 3. log tau_d | q, mu
            ss = ((q - mu[:, None, :]) ** 2).sum(1)
            lt = np.log(tau)
            lt_new = lt + 0.3 * rng.standard_normal((chains, 4))
            f = lambda l: (-S * l - ss / (2 * np.exp(2 * l)) - np.exp(2 * l) / (2 * problem.tau_scale ** 2) + l)
            tau = np.where(np.log(rng.random((chains, 4))) < f(lt_new) - f(lt), np.exp(lt_new), tau)
            # 4. non-centred joint move: shift mu, rescale tau, z fixed
            # correlated shift along the population ridge (covariance of mu learned in burn-in)
            mu_new = mu + np.exp(log_scale_mu)[:, None] * np.einsum("cij,cj->ci", chol_mu, rng.standard_normal((chains, 4)))
            tau_new = tau * np.exp(0.1 * rng.standard_normal((chains, 4)))
            q_new = mu_new[:, None, :] + (tau_new / tau)[:, None, :] * (q - mu[:, None, :])
            ok = _in_box(q_new).all(1)
            ll_new, pr_new = _all_loglik(problem, np.where(ok[:, None, None], q_new, q), ls)
            lp_old = _flat_logprior(mu) + _tau_prior(tau, problem.tau_scale)
            lp_new = _flat_logprior(mu_new) + _tau_prior(tau_new, problem.tau_scale)
            acc = ok & (np.log(rng.random(chains)) < ll_new.sum(1) - ll_s.sum(1) + lp_new - lp_old)
            acc_mu = acc
            proposed += chains
            accepted += acc.sum()
            q = np.where(acc[:, None, None], q_new, q)
            mu = np.where(acc[:, None], mu_new, mu)
            tau = np.where(acc[:, None], tau_new, tau)
            ll_s = np.where(acc[:, None], ll_new, ll_s)
            for s, pr in pr_new.items():
                if pr is not None:
                    pred_cur[s] = np.where(acc[:, None], pr, pred_cur[s])
        # 5. log sigma
        ls_new = ls + 0.15 * rng.standard_normal(chains)
        ok = (ls_new > -6) & (ls_new < 2)
        acc = ok & (np.log(rng.random(chains)) < sigma_total(np.where(ok, ls_new, ls)) - sigma_total(ls))
        if acc.any():
            ls = np.where(acc, ls_new, ls)
            for s, pr in pred_cur.items():
                if pr is not None:
                    ll_s[:, s] = _gauss_loglik(pr, problem.views[s]["ly"], ls)
        # adaptation during burn-in only
        if it < burn:
            # per-chain covariance (Haario) and Robbins-Monro scale towards 25% acceptance
            log_scale += (acc_block.astype(float) - 0.25) / np.sqrt(1 + it / 100)
            hist.append(q.copy())
            if hier:
                log_scale_mu += (acc_mu.astype(float) - 0.25) / np.sqrt(1 + it / 100)
                mu_hist.append(mu.copy())
                if it >= 400 and it % 200 == 0:
                    M = np.stack(mu_hist[-2000:])
                    for c in range(chains):
                        chol_mu[c] = np.linalg.cholesky((2.38 ** 2 / 4) * np.cov(M[:, c].T) + 1e-6 * np.eye(4))
            if it >= 400 and it % 200 == 0:
                H = np.stack(hist[-2000:])                                      # (n, Ch, B, 4)
                for c in range(chains):
                    for b in range(B):
                        cov = (2.38 ** 2 / 4) * np.cov(H[:, c, b].T) + 1e-6 * np.eye(4)
                        chol[c, b] = np.linalg.cholesky(cov)
        elif (it - burn) % thin == 0 and (it - burn) // thin < n_keep:
            row = (it - burn) // thin
            if hier:
                z = (q - mu[:, None, :]) / tau[:, None, :]
                keep[row] = np.hstack([z.reshape(chains, -1), mu, np.log(tau), ls[:, None]])
            else:
                keep[row] = np.hstack([q[:, 0], ls[:, None]])
    return dict(chain=keep, acceptance=accepted / max(proposed, 1), seconds=time.time() - t0,
                walkers=chains, steps=iterations, burn=burn)


# ----------------------------------------------------------------------------- full calibration

def calibrate(problem, seed, draws=None, weight_pool=None):
    """MCMC on the emulator, then exact-ODE importance correction of the draws."""
    draws = draws or P["mcmc"]["posterior_draws_for_prediction"]
    weight_pool = weight_pool or 3 * draws
    run = gibbs_sample(problem, seed)
    flat = run["chain"].reshape(-1, problem.dim)
    rng = np.random.default_rng(seed + 1)
    pool = flat[rng.choice(len(flat), size=min(weight_pool, len(flat)), replace=False)]
    t0 = time.time()
    if sum(len(v["idx"]) for v in problem.views):
        log_w = problem.log_lik(pool, exact=True) - problem.log_lik(pool)
    else:
        log_w = np.zeros(len(pool))
    log_w = np.where(np.isfinite(log_w), log_w, -np.inf)
    w = np.exp(log_w - np.max(log_w))
    w /= w.sum()
    ess = float(1.0 / np.sum(w ** 2))
    chosen = pool[rng.choice(len(pool), size=draws, replace=True, p=w)]
    rhat = split_rhat(run["chain"])
    return dict(draws=chosen, raw_pool=pool, weights=w, ess=ess, ess_fraction=ess / len(pool),
                acceptance=float(run["acceptance"]), rhat_max=float(np.nanmax(rhat)), rhat=rhat,
                mcmc_seconds=run["seconds"], correction_seconds=time.time() - t0,
                walkers=run["walkers"])


def predict_series(problem, result, s, rel_days):
    """Exact-ODE posterior predictive for series s at rel_days (log(y + c) scale)."""
    q = problem.q_of(result["draws"])[:, s, :]
    ls = problem.log_sigma_of(result["draws"])
    series = problem.views[s]["series"]
    curves = np.full((len(q), len(rel_days)), np.nan)
    times = np.r_[0.0, np.asarray(rel_days, float)]
    for w in range(len(q)):
        try:
            curves[w] = C.log_y(C.ode_emission(q[w], times, series["temperature_C"],
                                               series["initial_efflux"])[1:])
        except (RuntimeError, ValueError):
            pass
    good = np.isfinite(curves).all(1)
    curves, ls = curves[good], ls[good]
    rng = np.random.default_rng(0)
    noisy = curves + np.exp(ls)[:, None] * rng.standard_normal(curves.shape)
    return dict(median=np.median(curves, 0), lo80=np.quantile(noisy, 0.1, 0),
                hi80=np.quantile(noisy, 0.9, 0), curves=curves, n_good=int(good.sum()))
