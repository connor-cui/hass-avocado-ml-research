"""Hidden multi-state Arrhenius model of Hass ripening with fruit frailty (protocol.json).

True stage s in 1..5 moves forward one step at a time with intensity
    q_k(T, i) = u_i * exp(a_k - (Ea_k / R)(1/T - 1/Tref)),  u_i ~ lognormal(0, s_u^2).
Observed label = true stage, or one stage off with probability e (hidden-Markov emission).
Daily panel data: P = expm(Q * 1 day); the forward algorithm gives the exact likelihood, and right
censoring is automatic. Frailty is integrated with Gauss-Hermite quadrature.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize
from scipy.special import logsumexp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def _load_xavier():
    """Xavier loader (integrity check passed) from model/hass_thermal_time, loaded by file path so its
    folder never shadows this study's own modules (e.g. run.py)."""
    import importlib.util
    tdir = ROOT / "model" / "hass_thermal_time"
    spec_x = importlib.util.spec_from_file_location("xlsx", tdir / "xlsx.py")
    xl = importlib.util.module_from_spec(spec_x)
    spec_x.loader.exec_module(xl)
    sys.modules.setdefault("xlsx", xl)
    spec = importlib.util.spec_from_file_location("xavier_data", tdir / "data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    while str(tdir) in sys.path:          # data.py prepends its own folder; undo that
        sys.path.remove(str(tdir))
    return mod


XD = _load_xavier()

R_GAS, TREF = 8.314, 293.15
K = 5
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(15)           # probabilists' Hermite: N(0,1) nodes
GH_W = GH_W / GH_W.sum()
NAMES = ["a1", "a2", "a3", "a4", "Ea1", "Ea2", "Ea3", "Ea4", "log_su", "logit_e"]
EA_PRIOR_MEAN, EA_PRIOR_SD = 66.7e3, 30e3


# ----------------------------------------------------------------------------- data
def sequences():
    """Per fruit: group, temperature, label sequence (0-based stages) on consecutive days from t = 0."""
    fd = XD.fruit_days()
    out = []
    for f, g in fd.groupby("fruit"):
        g = g.sort_values("day")
        days = g.day.to_numpy() - g.day.min()
        lab = np.full(days.max() + 1, -1, int)
        lab[days] = np.rint(g.score.to_numpy()).astype(int) - 1
        out.append(dict(fruit=f, group=g.group.iloc[0], T_C=XD.TEMP_C[g.group.iloc[0]], y=lab))
    return out


def pad(seqs):
    L = max(len(s["y"]) for s in seqs)
    Y = np.full((len(seqs), L), -1, int)
    for i, s in enumerate(seqs):
        Y[i, :len(s["y"])] = s["y"]
    return Y


# ----------------------------------------------------------------------------- model pieces
class Params:
    def __init__(self, th, shared_ea=False, no_frailty=False, no_miscl=False):
        th = np.asarray(th, float)
        self.a = th[0:4]
        self.Ea = np.repeat(th[4], 4) if shared_ea else th[4:8]
        self.su = 0.0 if no_frailty else math.exp(th[8])
        self.e = 0.0 if no_miscl else 1.0 / (1.0 + math.exp(-th[9]))


def rates(p, T_C):
    T = T_C + 273.15
    return np.exp(p.a - (p.Ea / R_GAS) * (1.0 / T - 1.0 / TREF))


def transition(q, days=1.0):
    Q = np.zeros((K, K))
    for k in range(K - 1):
        Q[k, k], Q[k, k + 1] = -q[k], q[k]
    return expm(Q * days)


def emission(e):
    E = np.eye(K) * (1 - e)
    for k in range(K):
        if k > 0:
            E[k, k - 1] = e / 2
        if k < K - 1:
            E[k, k + 1] = e / 2
    return E / E.sum(1, keepdims=True)


def nodes(p):
    return np.exp(p.su * GH_X) if p.su > 0 else np.ones(1), GH_W if p.su > 0 else np.ones(1)


def forward(Y, P, E, pi0):
    """Log-likelihood of each row of Y (n, L; -1 = missing/end) and the final filtered state (n, K)."""
    n, L = Y.shape
    alpha = np.tile(pi0, (n, 1))
    ll = np.zeros(n)
    for t in range(L):
        if t > 0:
            alpha = alpha @ P
        obs = Y[:, t]
        lik = np.where(obs[:, None] >= 0, E[:, np.clip(obs, 0, K - 1)].T, 1.0)
        alpha = alpha * lik
        c = alpha.sum(1)
        ll += np.log(np.maximum(c, 1e-300))
        alpha = alpha / np.maximum(c, 1e-300)[:, None]
    return ll, alpha


def loglik_groups(th, groups, pi0, **flags):
    """groups: list of (T_C, Y). Frailty integrated per fruit by quadrature."""
    p = Params(th, **flags)
    E = emission(p.e)
    u, w = nodes(p)
    total = 0.0
    for T_C, Y in groups:
        q = rates(p, T_C)
        lls = np.stack([forward(Y, transition(q * uj), E, pi0)[0] for uj in u])      # (nodes, n)
        total += logsumexp(lls + np.log(w)[:, None], axis=0).sum()
    return total


def log_prior(th, shared_ea=False):
    th = np.asarray(th, float)
    lp = -0.5 * np.sum(((th[0:4] - math.log(0.3)) / 2.0) ** 2)
    ea = th[4:5] if shared_ea else th[4:8]
    lp += -0.5 * np.sum(((ea - EA_PRIOR_MEAN) / EA_PRIOR_SD) ** 2)
    lp += -0.5 * ((th[8] - math.log(0.3)) / 1.0) ** 2
    lp += -0.5 * ((th[9] + 3.0) / 1.5) ** 2
    return lp


def initial_distribution(groups):
    first = np.concatenate([Y[:, 0][Y[:, 0] >= 0] for _, Y in groups])
    c = np.bincount(first, minlength=K) + 0.5
    return c / c.sum()


class Model:
    def __init__(self, shared_ea=False, no_frailty=False, no_miscl=False, temperature_free=False):
        self.flags = dict(shared_ea=shared_ea, no_frailty=no_frailty, no_miscl=no_miscl)
        self.temperature_free = temperature_free

    def _clean(self, th):
        th = np.array(th, float)
        if self.temperature_free:
            th[4:8] = 0.0
        return th

    def log_post(self, th, groups):
        th = self._clean(th)
        lp = log_prior(th, self.flags["shared_ea"]) if not self.temperature_free else \
            log_prior(np.r_[th[:4], np.full(4, EA_PRIOR_MEAN), th[8:]])
        return loglik_groups(th, groups, self.pi0, **self.flags) + lp

    def fit(self, groups, starts=4, seed=0):
        self.pi0 = initial_distribution(groups)
        rng = np.random.default_rng(seed)
        best = None
        for s in range(starts):
            x0 = np.r_[np.log(0.3) + rng.normal(0, 0.5, 4), EA_PRIOR_MEAN + rng.normal(0, 1e4, 4),
                       math.log(0.3), -3.0]
            scale = np.r_[np.ones(4), np.full(4, 1e4), 1.0, 1.0]
            f = lambda z: -self.log_post(z * scale, groups)
            res = minimize(f, x0 / scale, method="L-BFGS-B", options=dict(maxiter=500))
            if best is None or res.fun < best[0]:
                best = (res.fun, res.x * scale)
        self.theta = self._clean(best[1])
        self.neg_log_post = best[0]
        return self

    # ------------------------------------------------------------------ forecasting
    def forecast(self, seqs, d, theta=None, horizon=40):
        """Given labels on days 0..d, return per fruit: predictive label probs for days d+1..,
        and the distribution of the first day the TRUE stage reaches 5."""
        th = self.theta if theta is None else theta
        p = Params(th, **self.flags)
        E = emission(p.e)
        u, w = nodes(p)
        out = []
        for s in seqs:
            q = rates(p, s["T_C"])
            y0 = s["y"][: d + 1][None, :]
            logw, alphas, Ps = [], [], []
            for uj, wj in zip(u, w):
                P = transition(q * uj)
                ll, a = forward(y0, P, E, self.pi0)
                logw.append(ll[0] + math.log(wj))
                alphas.append(a[0])
                Ps.append(P)
            post = np.exp(np.array(logw) - logsumexp(logw))
            label_probs, cdf5 = [], []
            states = [a.copy() for a in alphas]
            for h in range(1, horizon + 1):
                states = [st @ P for st, P in zip(states, Ps)]
                mix = sum(pj * st for pj, st in zip(post, states))
                label_probs.append(mix @ E)
                cdf5.append(mix[K - 1])
            out.append(dict(fruit=s["fruit"], label_probs=np.array(label_probs), cdf5=np.array(cdf5),
                            already5=float(sum(pj * a[K - 1] for pj, a in zip(post, alphas)))))
        return out


def stretch_sampler(logp, x0, n_walkers=40, steps=3000, burn=1000, seed=0, scale=None):
    """Affine-invariant ensemble sampler (same algorithm as model/ml_calibration bayes.ensemble_sample)."""
    rng = np.random.default_rng(seed)
    dim = len(x0)
    scale = np.ones(dim) if scale is None else scale
    x = x0 + rng.normal(0, 1e-3, (n_walkers, dim)) * scale
    lp = np.array([logp(xi) for xi in x])
    chain = np.empty((steps - burn, n_walkers, dim))
    acc = 0
    half = [np.arange(n_walkers // 2), np.arange(n_walkers // 2, n_walkers)]
    for step in range(steps):
        for h in (0, 1):
            act, oth = half[h], half[1 - h]
            z = ((2.0 - 1) * rng.random(len(act)) + 1) ** 2 / 2.0
            part = x[oth[rng.integers(0, len(oth), len(act))]]
            prop = part + z[:, None] * (x[act] - part)
            lpn = np.array([logp(xi) for xi in prop])
            ok = np.log(rng.random(len(act))) < (dim - 1) * np.log(z) + lpn - lp[act]
            x[act[ok]], lp[act[ok]] = prop[ok], lpn[ok]
            acc += ok.sum()
        if step >= burn:
            chain[step - burn] = x
    return chain, acc / (steps * n_walkers)


def split_rhat(chain):
    T = chain.shape[0] // 2
    parts = np.concatenate([chain[:T], chain[T:2 * T]], axis=1)
    W = parts.var(0, ddof=1).mean(0)
    B = T * parts.mean(0).var(0, ddof=1)
    return np.sqrt(((T - 1) / T * W + B / T) / W)
