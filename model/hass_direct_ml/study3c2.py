"""Study 3c v2 (protocol_study3c_v2.json; hashed before any validation or real-barrel sampling): the reduced hierarchical
model chosen by the preregistered 3c-D rules, sampled with an ESTABLISHED sampler (Pyro NUTS, dense metric), with
emulator error in the likelihood and multistart initialisation. Study 3b stays FAILED; the drafted 3c (home-made NUTS)
was never hashed or run.  AI-written (Claude).
  python study3c2.py selftest  -> results_study3c2/selftest.json
  python study3c2.py validate  -> results_study3c2/sampler_validation.json
  python study3c2.py lobo      -> results_study3c2/scorecard.json (+ fold_XX.npz)
Model (3c-D rules R1-R4):  log kdiff_ref SHARED (= mu_kd); log V_max and log kclim_ref per barrel, CENTRED;
logit fclim0 per barrel, NON-CENTRED; likelihood sigma_tot^2 = sigma^2 + 0.0168^2 (emulator RMSE); barrier as 3b.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from scipy import stats

import barrels as B
import study3b as S3B

OUT = B.HERE / "results_study3c2"
NB, NG = S3B.NB, S3B.NG
SEED = 20261215
PUB = S3B.PUB
PUB_NP = np.asarray(B.PUBLISHED_THETA, float)
EM_VAR = 0.0168 ** 2
WORKERS = int(os.environ.get("S3C2_WORKERS", "8"))
CHAINS, WARM, SAMP = 4, 1000, 1000
DELTA, MAX_DEPTH = 0.9, 10   # protocol_study3c_v2.json (0.8 was the pilot setting)


# --------------------------------------------------------------------------------------------- reduced model
class Reduced:
    """q = [mu(4: V, kd, kc, f), ltau(3: V, kc, f), lsig, thV(S), thKC(S), zF(S)]  (D = 8 + 3S)."""

    def __init__(self, em, obs):
        self.P = S3B.Posterior(em, obs)
        self.S = self.P.S
        self.D = 8 + 3 * self.S

    def theta(self, q):
        S = self.S
        mu, ltau = q[:, :4], q[:, 4:7]
        thV, thKC, zF = q[:, 8:8 + S], q[:, 8 + S:8 + 2 * S], q[:, 8 + 2 * S:8 + 3 * S]
        thF = mu[:, 3:4] + torch.exp(ltau[:, 2:3]) * zF
        thKD = mu[:, 1:2].expand(-1, S)
        return torch.stack([thV, thKD, thKC, thF], -1)              # (C, S, 4)

    def logp(self, q):
        P, S = self.P, self.S
        C = q.shape[0]
        mu, ltau, lsig = q[:, :4], q[:, 4:7], q[:, 7]
        th = self.theta(q)
        p = P.em(th.reshape(-1, 4), P.onehot.repeat(C, 1)).reshape(C, S, NG)
        var = torch.exp(2 * lsig) + EM_VAR
        ll = -0.5 * (((P.y - p) ** 2) * P.mask).sum((1, 2)) / var - 0.5 * P.n * torch.log(var)
        barrier = -0.5 * ((torch.relu(torch.abs(th - PUB) - 3.0) / 0.05) ** 2).sum((1, 2))
        tau = torch.exp(ltau)
        thV, thKC, zF = q[:, 8:8 + S], q[:, 8 + S:8 + 2 * S], q[:, 8 + 2 * S:]
        cen = (-0.5 * ((thV - mu[:, 0:1]) / tau[:, 0:1]) ** 2 - ltau[:, 0:1]).sum(1) \
            + (-0.5 * ((thKC - mu[:, 2:3]) / tau[:, 1:2]) ** 2 - ltau[:, 1:2]).sum(1)
        prior = (-0.5 * ((mu - PUB) ** 2).sum(1) - 0.5 * (tau ** 2).sum(1) + ltau.sum(1)
                 - 0.5 * (torch.exp(lsig) / 0.5) ** 2 + lsig - 0.5 * (zF ** 2).sum(1))
        return ll + barrier + cen + prior

    def common(self, Q):
        """(N, D) -> dict of mu (4), log tau (3), log sigma, theta_b (N, S, 4)."""
        q = torch.as_tensor(Q, dtype=torch.float64)
        return dict(mu=q[:, :4].numpy(), ltau=q[:, 4:7].numpy(), lsig=q[:, 7].numpy(), theta=self.theta(q).numpy())


# --------------------------------------------------------------------------------------------- multistart init (rule R3)
def multistart(m, seed, n_starts=12, keep=CHAINS):
    """Conditional modes with log tau held at log 0.5 (the joint MAP is degenerate as tau -> 0), from n_starts prior-ish
    starts; keep the `keep` best distinct optima (theta_b differing by > 0.5 somewhere), then set log tau from the
    spread of the per-barrel values. Returns a list of initial q (numpy)."""
    rng = np.random.default_rng(seed)
    S = m.S
    sols = []
    for k in range(n_starts):
        q = np.zeros(m.D)
        q[:4] = PUB_NP + 0.7 * rng.standard_normal(4)
        q[4:7] = math.log(0.5)
        q[7] = math.log(0.3)
        q[8:8 + S] = q[0] + 0.5 * rng.standard_normal(S)
        q[8 + S:8 + 2 * S] = q[2] + 0.5 * rng.standard_normal(S)
        q[8 + 2 * S:] = rng.standard_normal(S)
        qt = torch.tensor(q, dtype=torch.float64, requires_grad=True)
        mask = torch.ones(m.D, dtype=torch.float64)
        mask[4:7] = 0.0
        opt = torch.optim.LBFGS([qt], lr=0.5, max_iter=300, line_search_fn="strong_wolfe")

        def closure():
            opt.zero_grad()
            loss = -m.logp(qt[None])[0]
            loss.backward()
            qt.grad.mul_(mask)
            return loss
        try:
            opt.step(closure)
        except Exception:
            continue
        with torch.no_grad():
            lp = float(m.logp(qt[None])[0])
        if math.isfinite(lp):
            sols.append((lp, qt.detach().numpy().copy()))
    sols.sort(key=lambda t: -t[0])
    chosen = []
    for lp, q in sols:
        th = m.theta(torch.as_tensor(q[None]))[0].numpy()
        if all(np.max(np.abs(th - m.theta(torch.as_tensor(c[None]))[0].numpy())) > 0.5 for c in chosen):
            chosen.append(q)
        if len(chosen) == keep:
            break
    while len(chosen) < keep:                                       # too few distinct optima: jitter the best
        chosen.append(sols[0][1] + 0.05 * rng.standard_normal(m.D))
    out = []
    for q in chosen:
        q = q.copy()
        th = m.theta(torch.as_tensor(q[None]))[0].numpy()
        q[4] = math.log(max(th[:, 0].std(), 0.1))
        q[5] = math.log(max(th[:, 2].std(), 0.1))
        q[6] = math.log(0.5)              # non-centred fclim0: keep the optimisation value so theta_F is unchanged
        out.append(q)
    return out, dict(n_finite=len(sols), n_distinct=int(min(len(sols), sum(1 for _ in chosen))),
                     best_logp=[float(s[0]) for s in sols[:keep]])


# --------------------------------------------------------------------------------------------- Pyro NUTS chain with recording
def run_chain(potential, q0, warm, samp, seed, target=DELTA):
    import pyro
    from pyro.infer.mcmc import MCMC, NUTS

    class RecNUTS(NUTS):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.rec_E, self.rec_n = [], []
            self._cnt = 0
            self._r_unscaled = None

        def _sample_r(self, name):
            r, r_unscaled = super()._sample_r(name)
            self._r_unscaled = r_unscaled
            return r, r_unscaled

        def sample(self, params):
            pe0 = self._potential_energy_last
            c0 = self._cnt
            out = super().sample(params)
            if pe0 is not None and self._r_unscaled is not None:
                self.rec_E.append(float(pe0 + self._kinetic_energy(self._r_unscaled)))
                self.rec_n.append(self._cnt - c0)
            return out

    counter = {"n": 0}

    def pot(p):
        kern._cnt += 1
        return potential(p["q"])

    pyro.set_rng_seed(int(seed) % (2 ** 31))
    kern = RecNUTS(potential_fn=pot, full_mass=True, max_tree_depth=MAX_DEPTH, target_accept_prob=target,
                   adapt_step_size=True, adapt_mass_matrix=True)
    mc = MCMC(kern, num_samples=samp, warmup_steps=warm, initial_params={"q": torch.as_tensor(q0, dtype=torch.float64)},
              num_chains=1, disable_progbar=True)
    mc.run()
    draws = mc.get_samples()["q"].numpy()
    E = np.array(kern.rec_E[-samp:])
    nl = np.array(kern.rec_n[-samp:])
    bfmi = float(np.sum(np.diff(E) ** 2) / np.sum((E - E.mean()) ** 2)) if len(E) > 2 else float("nan")
    diag = mc.diagnostics()
    div = diag.get("divergences", {})
    n_div = sum(len(v) for v in div.values()) if isinstance(div, dict) else 0
    return dict(draws=draws, ebfmi=bfmi, mean_grad_evals=float(nl.mean()) if len(nl) else float("nan"),
                frac_max_depth=float(np.mean(nl >= 2 ** MAX_DEPTH - 1)) if len(nl) else float("nan"),
                n_div=int(n_div), step_size=float(kern.step_size))


# --------------------------------------------------------------------------------------------- data
def synthetic(r, em, exact, tag=4):
    """Truth from the reduced model by rejection on exp(barrier); data at fold-0 training designs from the EMULATOR
    (exact=False) or the EXACT mass-balance ODE (exact=True, rule R4), plus N(0, sigma^2) noise."""
    import study3m as S3M
    rng = np.random.default_rng([SEED, tag, r])
    train = list(range(1, NB))
    bars = B.load()
    S = len(train)
    for tries in range(1, 100001):
        mu = PUB_NP + rng.standard_normal(4)
        tau = np.abs(rng.standard_normal(3))
        sig = abs(0.5 * rng.standard_normal())
        thV = mu[0] + tau[0] * rng.standard_normal(S)
        thKC = mu[2] + tau[1] * rng.standard_normal(S)
        z = rng.standard_normal(S)
        thF = mu[3] + tau[2] * z
        th = np.stack([thV, np.full(S, mu[1]), thKC, thF], -1)
        if rng.random() < math.exp(-0.5 * float(((np.maximum(np.abs(th - PUB_NP) - 3, 0) / 0.05) ** 2).sum())):
            break
    obs = []
    for s, i in enumerate(train):
        idx = np.rint(bars[i]["days"]).astype(int)
        if exact:
            v = S3M.sim_log(th[s], S3M.mb_bar(bars[i]))
            if v is None:
                return None, None
        else:
            with torch.no_grad():
                v = em(torch.as_tensor(th[s][None], dtype=torch.float64),
                       torch.as_tensor(np.eye(NB)[[i]], dtype=torch.float64)).numpy()[0][idx]
        obs.append((i, bars[i]["days"], v + sig * rng.standard_normal(len(idx))))
    return obs, dict(mu=mu, tau=tau, sig=sig, theta=th, tries=tries)


def real(h):
    bars = B.load()
    return [(i, bars[i]["days"], np.log(bars[i]["efflux"] + B.OFFSET)) for i in range(NB) if i != h]


# --------------------------------------------------------------------------------------------- jobs
def _chain_job(job):
    kind, idx, c, q0, warm, samp, seed = job
    torch.set_num_threads(1)
    em = S3B.load_emulator()
    obs = real(idx) if kind == "real" else synthetic(idx, em, exact=(kind == "exact"))[0]
    m = Reduced(em, obs)
    res = run_chain(lambda q: -m.logp(q[None])[0], q0, warm, samp, seed=seed * 10 + c)
    res["job"] = (kind, idx, c)
    return res


def _init_job(job):
    kind, idx, seed = job
    torch.set_num_threads(1)
    em = S3B.load_emulator()
    obs = real(idx) if kind == "real" else synthetic(idx, em, exact=(kind == "exact"))[0]
    if obs is None:
        return job, None, None
    return job, *multistart(Reduced(em, obs), seed)


def diagnose(chains, m):
    """Rank R-hat (bulk and folded) and bulk ESS via ArviZ 1.x for mu, log tau, log sigma and every theta_b."""
    from arviz_stats.base import array_stats as A
    cs = [m.common(c["draws"]) for c in chains]
    cols = [np.stack([c["mu"][:, k] for c in cs]) for k in range(4)]
    cols += [np.stack([c["ltau"][:, k] for c in cs]) for k in range(3)]
    cols += [np.stack([c["lsig"] for c in cs])]
    for s in range(m.S):
        for k in (0, 2, 3):
            cols.append(np.stack([c["theta"][:, s, k] for c in cs]))
    rh = [max(float(A.rhat(x, method="rank")), float(A.rhat(x, method="folded"))) for x in cols]
    es = [float(A.ess(x, method="bulk")) for x in cols]
    n = sum(len(c["draws"]) for c in chains)
    div = sum(c["n_div"] for c in chains)
    return dict(max_rhat=max(rh), min_bulk_ess=min(es), divergence_frac=div / n,
                min_ebfmi=float(np.nanmin([c["ebfmi"] for c in chains])),
                frac_max_depth=[c["frac_max_depth"] for c in chains], mean_grad_evals=[c["mean_grad_evals"] for c in chains],
                step_size=[c["step_size"] for c in chains])


def converged(d):
    return bool(d["max_rhat"] < 1.01 and d["min_bulk_ess"] >= 400 and d["divergence_frac"] < 0.01)




# --------------------------------------------------------------------------------------------- batch-age model (v2 primary)
class BatchAge:
    """Literature-backed add-on #1 (biological-age / batch shift factor; research_notes/Hass small ML addons and fixes):
    log V_max, log kdiff_ref, log kclim_ref SHARED; logit fclim0 per barrel, NON-CENTRED.
    q = [mu(4), log tau_f, log sigma, z(S)]  (D = 6 + S).  Same likelihood (with emulator variance) and barrier."""

    def __init__(self, em, obs):
        self.P = S3B.Posterior(em, obs)
        self.S = self.P.S
        self.D = 6 + self.S

    def theta(self, q):
        S = self.S
        mu, z = q[:, :4], q[:, 6:6 + S]
        thF = mu[:, 3:4] + torch.exp(q[:, 4:5]) * z
        return torch.cat([mu[:, None, :3].expand(-1, S, 3), thF[:, :, None]], -1)

    def logp(self, q):
        P, S = self.P, self.S
        C = q.shape[0]
        mu, ltau, lsig, z = q[:, :4], q[:, 4], q[:, 5], q[:, 6:]
        th = self.theta(q)
        p = P.em(th.reshape(-1, 4), P.onehot.repeat(C, 1)).reshape(C, S, NG)
        var = torch.exp(2 * lsig) + EM_VAR
        ll = -0.5 * (((P.y - p) ** 2) * P.mask).sum((1, 2)) / var - 0.5 * P.n * torch.log(var)
        barrier = -0.5 * ((torch.relu(torch.abs(th - PUB) - 3.0) / 0.05) ** 2).sum((1, 2))
        prior = (-0.5 * ((mu - PUB) ** 2).sum(1) - 0.5 * torch.exp(2 * ltau) + ltau
                 - 0.5 * (torch.exp(lsig) / 0.5) ** 2 + lsig - 0.5 * (z ** 2).sum(1))
        return ll + barrier + prior

    def common(self, Q):
        q = torch.as_tensor(Q, dtype=torch.float64)
        return dict(mu=q[:, :4].numpy(), ltau=q[:, 4:5].numpy(), lsig=q[:, 5].numpy(), theta=self.theta(q).numpy())

    def init_random(self, rng):
        q = np.zeros(self.D)
        q[:4] = PUB_NP + 0.7 * rng.standard_normal(4)
        q[4] = math.log(0.5)
        q[5] = math.log(0.3)
        q[6:] = rng.standard_normal(self.S)
        return q


def multistart_ba(m, seed, n_starts=12, keep=CHAINS):
    """Rule R3 for the batch-age model: posterior modes (non-centred, proper) from n_starts random starts; keep the best
    `keep` distinct ones (theta_b differing by > 0.5 somewhere), jittering the best if fewer exist."""
    rng = np.random.default_rng(seed)
    sols = []
    for k in range(n_starts):
        qt = torch.tensor(m.init_random(rng), dtype=torch.float64, requires_grad=True)
        opt = torch.optim.LBFGS([qt], lr=0.5, max_iter=300, line_search_fn="strong_wolfe")

        def closure():
            opt.zero_grad()
            loss = -m.logp(qt[None])[0]
            loss.backward()
            return loss
        try:
            opt.step(closure)
        except Exception:
            continue
        with torch.no_grad():
            lp = float(m.logp(qt[None])[0])
        if math.isfinite(lp):
            sols.append((lp, qt.detach().numpy().copy()))
    sols.sort(key=lambda t: -t[0])
    chosen = []
    for lp, q in sols:
        th = m.theta(torch.as_tensor(q[None]))[0].numpy()
        if all(np.max(np.abs(th - m.theta(torch.as_tensor(c[None]))[0].numpy())) > 0.5 for c in chosen):
            chosen.append(q)
        if len(chosen) == keep:
            break
    n_distinct = len(chosen)
    while len(chosen) < keep:
        chosen.append(sols[0][1] + 0.05 * rng.standard_normal(m.D))
    return chosen, dict(n_finite=len(sols), n_distinct=n_distinct, best_logp=[float(s[0]) for s in sols[:keep]])


def synthetic_ba(r, em, exact, tag):
    """Truth from the batch-age model by rejection on exp(barrier); data from the emulator or the exact ODE."""
    import study3m as S3M
    rng = np.random.default_rng([SEED, tag, r])
    train = list(range(1, NB))
    bars = B.load()
    S = len(train)
    for tries in range(1, 100001):
        mu = PUB_NP + rng.standard_normal(4)
        tau = abs(rng.standard_normal())
        sig = abs(0.5 * rng.standard_normal())
        z = rng.standard_normal(S)
        th = np.column_stack([np.tile(mu[:3], (S, 1)), mu[3] + tau * z])
        if rng.random() < math.exp(-0.5 * float(((np.maximum(np.abs(th - PUB_NP) - 3, 0) / 0.05) ** 2).sum())):
            break
    obs = []
    for s, i in enumerate(train):
        idx = np.rint(bars[i]["days"]).astype(int)
        if exact:
            v = S3M.sim_log(th[s], S3M.mb_bar(bars[i]))
            if v is None:
                return None, None
        else:
            with torch.no_grad():
                v = em(torch.as_tensor(th[s][None], dtype=torch.float64),
                       torch.as_tensor(np.eye(NB)[[i]], dtype=torch.float64)).numpy()[0][idx]
        obs.append((i, bars[i]["days"], v + sig * rng.standard_normal(len(idx))))
    return obs, dict(mu=mu, tau=tau, sig=sig, theta=th, tries=tries)



# --------------------------------------------------------------------------------------------- v2 phases (batch-age model)
def _ba_model(kind, idx):
    em = S3B.load_emulator()
    if kind == "real":
        obs, truth = real(idx), None
    else:
        obs, truth = synthetic_ba(idx, em, exact=(kind == "exact"), tag={"emu": 4, "exact": 5}[kind])
    return BatchAge(em, obs) if obs is not None else None, truth


def _ba_init(job):
    kind, idx, seed = job
    torch.set_num_threads(1)
    m, _ = _ba_model(kind, idx)
    if m is None:
        return job, None, None
    inits, info = multistart_ba(m, seed)
    return job, inits, info


def _ba_chain(job):
    kind, idx, c, q0, warm, samp, seed = job
    torch.set_num_threads(1)
    m, _ = _ba_model(kind, idx)
    out = run_chain(lambda q: -m.logp(q[None])[0], q0, warm, samp, seed=seed * 10 + c)
    out["job"] = (kind, idx, c)
    return out


def diagnose_ba(chains, m):
    from arviz_stats.base import array_stats as A
    cs = [m.common(c["draws"]) for c in chains]
    cols = [np.stack([c["mu"][:, k] for c in cs]) for k in range(4)]
    cols += [np.stack([c["ltau"][:, 0] for c in cs]), np.stack([c["lsig"] for c in cs])]
    cols += [np.stack([c["theta"][:, s, 3] for c in cs]) for s in range(m.S)]
    rh = [max(float(A.rhat(x, method="rank")), float(A.rhat(x, method="folded"))) for x in cols]
    es = [float(A.ess(x, method="bulk")) for x in cols]
    n = sum(len(c["draws"]) for c in chains)
    return dict(max_rhat=max(rh), min_bulk_ess=min(es), divergence_frac=sum(c["n_div"] for c in chains) / n,
                min_ebfmi=float(np.nanmin([c["ebfmi"] for c in chains])), ebfmi_flag=bool(np.nanmin([c["ebfmi"] for c in chains]) < 0.3),
                frac_max_depth=[c["frac_max_depth"] for c in chains], mean_grad_evals=[c["mean_grad_evals"] for c in chains],
                step_size=[c["step_size"] for c in chains], rhat_each=[round(r, 4) for r in rh])


def _sample_sets(specs, warm=WARM, samp=SAMP):
    """specs: list of (kind, idx, seed). Multistart init then CHAINS Pyro chains per spec, all in worker processes."""
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        inits = {job[:2]: (q, info) for job, q, info in ex.map(_ba_init, specs)}
        jobs = [(k, i, c, inits[(k, i)][0][c], warm, samp, sd) for (k, i, sd) in specs if inits[(k, i)][0] is not None
                for c in range(CHAINS)]
        res = list(ex.map(_ba_chain, jobs))
    out = {}
    for r in res:
        out.setdefault(r["job"][:2], []).append(r)
    return out, {k: v[1] for k, v in inits.items()}


def _target_chain(job):
    name, c, seed = job
    torch.set_num_threads(1)
    if name == "gauss45":
        rng = np.random.default_rng(SEED)
        D = 45
        Qm, _ = np.linalg.qr(rng.standard_normal((D, D)))
        ev = np.logspace(-1.5, 1.5, D)
        Sig = (Qm * ev) @ Qm.T
        Prec = torch.as_tensor(np.linalg.inv(Sig))
        mean = torch.as_tensor(rng.standard_normal(D))
        pot = lambda q: 0.5 * (q - mean) @ Prec @ (q - mean)
        q0 = np.random.default_rng([seed, c]).standard_normal(D)
    else:
        pot = lambda q: 0.5 * q[0] ** 2 + 0.5 * ((q[1] - q[0] ** 2) / 0.5) ** 2
        q0 = np.random.default_rng([seed, c]).standard_normal(2)
    return name, run_chain(pot, q0, WARM, SAMP, seed=seed * 10 + c)


def selftest():
    from arviz_stats.base import array_stats as A
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    D = 45
    Qm, _ = np.linalg.qr(rng.standard_normal((D, D)))
    ev = np.logspace(-1.5, 1.5, D)
    Sig = (Qm * ev) @ Qm.T
    truth = {"gauss45": (rng.standard_normal(D), np.diag(Sig)), "banana": (np.array([0.0, 1.0]), np.array([1.0, 2.25]))}
    jobs = [(n, c, SEED + 7) for n in truth for c in range(CHAINS)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        res = list(ex.map(_target_chain, jobs))
    out = {}
    for n, (tm, tv) in truth.items():
        ch = [r for name, r in res if name == n]
        X = np.stack([c["draws"] for c in ch])                      # (chain, draw, dim)
        rh = [float(A.rhat(X[:, :, k], method="rank")) for k in range(X.shape[2])]
        es = [float(A.ess(X[:, :, k], method="bulk")) for k in range(X.shape[2])]
        F = X.reshape(-1, X.shape[2])
        z = np.abs(F.mean(0) - tm) / np.sqrt(tv / np.array(es))
        out[n] = dict(max_rhat=max(rh), min_ess=min(es), max_z_mean=float(z.max()),
                      max_rel_var_err=float(np.max(np.abs(F.var(0) / tv - 1))), divergences=int(sum(c["n_div"] for c in ch)),
                      mean_grad_evals=[c["mean_grad_evals"] for c in ch], ebfmi=[c["ebfmi"] for c in ch])
    out["PASS"] = bool(all(out[k]["max_rhat"] < 1.01 and out[k]["min_ess"] >= 400 and out[k]["max_z_mean"] < 4.5
                           and out[k]["max_rel_var_err"] < 0.25 for k in truth))
    (OUT / "selftest.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1), flush=True)
    return out["PASS"]


def _cover(samples, truth):
    lo, hi = np.quantile(samples, 0.05, 0), np.quantile(samples, 0.95, 0)
    return ((lo <= truth) & (truth <= hi)).tolist()


def validate():
    if not json.loads((OUT / "selftest.json").read_text(encoding="utf-8"))["PASS"]:
        raise SystemExit("Pyro self-test failed: stop (protocol)")
    specs = [("emu", r, SEED + 5000 + r) for r in range(10)] + [("exact", r, SEED + 6000 + r) for r in range(10)]
    chains, inits = _sample_sets(specs)
    runs = []
    for kind, r, _ in specs:
        m, truth = _ba_model(kind, r)
        if m is None or (kind, r) not in chains:
            runs.append(dict(kind=kind, run=r, converged=False, failed_data=True))
            continue
        ch = chains[(kind, r)]
        d = diagnose_ba(ch, m)
        F = m.common(np.concatenate([c["draws"] for c in ch]))
        runs.append(dict(kind=kind, run=r, converged=converged(d), diag=d, init=inits[(kind, r)],
                         truth=dict(sigma=float(truth["sig"]), tau_f=float(truth["tau"]), tries=truth["tries"]),
                         cover_mu=_cover(F["mu"], truth["mu"]), cover_logtau=_cover(F["ltau"], np.array([np.log(truth["tau"])])),
                         cover_logsig=_cover(F["lsig"][:, None], np.array([np.log(truth["sig"])]))))
    n_conv = sum(r["converged"] for r in runs)
    cm = float(np.mean([c for r in runs if "cover_mu" in r for c in r["cover_mu"]]))
    cs = float(np.mean([c for r in runs if "cover_mu" in r for c in r["cover_logtau"] + r["cover_logsig"]]))
    ok = bool(n_conv >= 18 and 0.80 <= cm <= 0.975 and 0.75 <= cs <= 1.0)
    res = dict(protocol="protocol_study3c_v2.json", n_converged_of_20=n_conv, coverage90_mu=cm,
               coverage90_logtau_logsigma=cs, PASS=ok, runs=runs)
    (OUT / "sampler_validation.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "runs"}), flush=True)
    return ok


def fold(h):
    import study3m as S3M
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    tries = []
    for warm, samp in ((WARM, SAMP), (2 * WARM, 2 * SAMP)):
        chains, inits = _sample_sets([("real", h, SEED + h)], warm, samp)
        ch = chains[("real", h)]
        m, _ = _ba_model("real", h)
        d = diagnose_ba(ch, m)
        tries.append(dict(warm=warm, samp=samp, diag=d, init=inits[("real", h)], converged=converged(d)))
        if tries[-1]["converged"]:
            break
    Q = np.concatenate([c["draws"] for c in ch])
    F = m.common(Q)
    rng = np.random.default_rng(SEED + 100 + h)
    pick = rng.choice(len(Q), 300, replace=False)
    mu, tau, sig = F["mu"][pick], np.exp(F["ltau"][pick, 0]), np.exp(F["lsig"][pick])
    theta_new = np.column_stack([mu[:, :3], mu[:, 3] + tau * rng.standard_normal(len(pick))])
    bars = B.load()
    hb = S3M.mb_bar(bars[h])
    mm, ss, eff = [], [], []
    for j, th in enumerate(theta_new):
        v = S3M.sim_log(th, hb)
        if v is not None:
            mm.append(v)
            ss.append(sig[j])
            eff.append(np.exp(v) - B.OFFSET)
    # emulator check at posterior draws (training designs): RMS(emulator - exact ODE)
    em = S3B.load_emulator()
    train = [i for i in range(NB) if i != h]
    errs = []
    for j in pick[:200]:
        th_b = F["theta"][j]
        for s, i in enumerate(train):
            v = S3M.sim_log(th_b[s], S3M.mb_bar(bars[i]))
            if v is None:
                continue
            with torch.no_grad():
                e = em(torch.as_tensor(th_b[s][None], dtype=torch.float64),
                       torch.as_tensor(np.eye(NB)[[i]], dtype=torch.float64)).numpy()[0][np.rint(bars[i]["days"]).astype(int)]
            errs.append(e - v)
    em_rms = float(np.sqrt(np.mean(np.concatenate(errs) ** 2))) if errs else float("nan")
    np.savez(f, y=np.log(bars[h]["efflux"] + B.OFFSET), m=np.array(mm), s=np.array(ss), eff_median=np.median(np.array(eff), 0),
             tau_f=np.exp(F["ltau"][:, 0]), sigma=np.exp(F["lsig"]), emulator_rms_at_posterior=em_rms, tries=json.dumps(tries, default=float))
    print(f"fold {h} converged={tries[-1]['converged']} rhat={tries[-1]['diag']['max_rhat']:.4f} "
          f"ess={tries[-1]['diag']['min_bulk_ess']:.0f} div={tries[-1]['diag']['divergence_frac']:.4f} em_rms={em_rms:.4f}", flush=True)
    return h


def lobo():
    import p0_scorecard as P
    import posthoc_equivalence as E
    if not json.loads((OUT / "sampler_validation.json").read_text(encoding="utf-8"))["PASS"]:
        raise SystemExit("sampler validation failed: Study 3c v2 stops (protocol)")
    for h in range(NB):
        fold(h)
    s3m = OUT.parent / "results_study3m"
    rng = np.random.default_rng(0)
    rows, mae_h, mae_r, conv, taus = [], {}, {}, {}, []
    for h, b in enumerate(B.BARRELS):
        F = np.load(OUT / f"fold_{h:02d}.npz")
        G = np.load(s3m / f"fold_{h:02d}.npz")
        y = F["y"]
        Sx = (F["m"][None] + F["s"][None, :, None] * rng.standard_normal((10,) + F["m"].shape)).reshape(-1, len(y))
        obs_e = np.exp(y) - B.OFFSET
        mae_h[b] = float(np.mean(np.abs(F["eff_median"] - obs_e)))
        mae_r[b] = float(np.mean(np.abs((np.exp(G["refit_pt"]) - B.OFFSET) - obs_e)))
        conv[b] = dict(json.loads(str(F["tries"]))[-1], emulator_rms_at_posterior=float(F["emulator_rms_at_posterior"]))
        taus.append(F["tau_f"])
        for i in range(len(y)):
            q = np.quantile(Sx[:, i], [0.05, 0.25, 0.75, 0.95])
            lpd = float(np.log(np.mean(stats.norm.pdf(y[i], F["m"][:, i], F["s"]))))
            rows.append(dict(barrel=b, is90=float(P.interval_score(q[0], q[3], y[i], 0.1)),
                             is50=float(P.interval_score(q[1], q[2], y[i], 0.5)), cov90=bool(q[0] <= y[i] <= q[3]),
                             crps=P.crps_samples(Sx[:, i], y[i]), lpd=lpd, pit=float(np.mean(Sx[:, i] <= y[i]))))
    sc3m = json.loads((s3m / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    f1c = {b: float(np.mean([r["is90"] for r in rows if r["barrel"] == b])) for b in B.BARRELS}
    d = np.array([f1c[b] - sc3m["F4_gp_cvconformal"]["per_barrel_is90"][b] for b in B.BARRELS])
    eq = E.analyse(d, sc3m["F4_gp_cvconformal"]["interval_score_90"])
    lab = ("F1c better" if eq["t95"][1] < 0 else "F4 better" if eq["t95"][0] > 0 else
           "equivalent within +/-0.5" if (eq["tost_ci90"][0] > -0.5 and eq["tost_ci90"][1] < 0.5) else "inconclusive")
    dA = np.array([mae_h[b] - mae_r[b] for b in B.BARRELS])
    tau_all = np.concatenate(taus)
    res = dict(protocol="protocol_study3c_v2.json", note="POST HOC with respect to the data; rules fixed in the protocol.",
               convergence=conv, n_folds_converged=int(sum(c["converged"] for c in conv.values())),
               F1c=dict(interval_score_90=float(np.mean([r["is90"] for r in rows])),
                        interval_score_50=float(np.mean([r["is50"] for r in rows])),
                        coverage_90=float(np.mean([r["cov90"] for r in rows])), crps=float(np.mean([r["crps"] for r in rows])),
                        log_predictive_density=float(np.mean([r["lpd"] for r in rows])),
                        pit_counts_5bins=np.histogram([r["pit"] for r in rows], 5, (0, 1))[0].tolist(), per_barrel_is90=f1c),
               primary_A_hier_vs_refit_mae=dict(hier=mae_h, refit=mae_r, mean_diff=float(dA.mean()),
                                                barrels_hier_better=int((dA < 0).sum()),
                                                met=bool(dA.mean() <= -0.01 and (dA < 0).sum() >= 6)),
               primary_B_F1c_minus_F4_is90=dict(eq, verdict=lab),
               named_result_tau_f=dict(median=float(np.median(tau_all)), q05=float(np.quantile(tau_all, 0.05)),
                                       q95=float(np.quantile(tau_all, 0.95)), note="pooled over the 10 fold posteriors"),
               comparators_3m_is90={k: sc3m[k]["interval_score_90"] for k in ("F1m_mech_hier", "F4_gp_cvconformal",
                                                                              "F5m_refit_cvconformal", "F6m_published_cvconformal")})
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("n_folds_converged", "primary_A_hier_vs_refit_mae", "primary_B_F1c_minus_F4_is90",
                                          "named_result_tau_f")}, indent=1, default=float), flush=True)


if __name__ == "__main__":
    {"selftest": selftest, "validate": validate, "lobo": lobo}[sys.argv[1]]()
