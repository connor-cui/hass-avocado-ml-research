"""Study 3c (protocol_study3c.json; hashed and pushed before any Study 3c sampling): the same hierarchical model and
Eq. 14 mass-balance emulator as Study 3b, sampled with a stronger, Stan-style sampler (multinomial NUTS, dense metric,
max tree depth 10). POST HOC after the Study 3b sampler-validation failure; Study 3b stays FAILED.  AI-written (Claude).

  python study3c.py selftest   -> results_study3c/selftest.json      (known targets; must pass before dev)
  python study3c.py dev        -> results_study3c/dev_selection.json (synthetic DEV data only; picks the configuration)
  python study3c.py validate   -> results_study3c/sampler_validation.json (20 fresh synthetic data sets; must pass)
  python study3c.py lobo       -> results_study3c/scorecard.json (+ fold_XX.npz; resumable)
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

OUT = B.HERE / "results_study3c"
NB, NG = S3B.NB, S3B.NG
SEED = 20261213
PUB = S3B.PUB
PUB_NP = np.asarray(B.PUBLISHED_THETA, dtype=float)
WORKERS = int(os.environ.get("S3C_WORKERS", "10"))
CHAINS = 4
MAX_DEPTH = 10
MAX_DH = 1000.0
# Candidates fixed in the protocol, tried in this order on DEV data; the first that passes the dev rule is frozen.
CANDIDATES = [dict(name="C1", param="noncentred", delta=0.80), dict(name="C2", param="centred", delta=0.80),
              dict(name="C3", param="noncentred", delta=0.95), dict(name="C4", param="centred", delta=0.95)]
N_DEV, DEV_NEED = 6, 5


# --------------------------------------------------------------------------------------------- model (both parameterisations)
class Model:
    """Study 3b's model. noncentred: q = (mu, log tau, log sigma, z); centred: q = (mu, log tau, log sigma, theta).
    Both define the same posterior over (mu, tau, sigma, theta_b); the barrier keeps |theta - published| <= 3."""

    def __init__(self, em, obs, param):
        self.P = S3B.Posterior(em, obs)            # reuse the emulator, one-hots, mask and data
        self.param, self.S, self.D = param, self.P.S, self.P.D

    def theta(self, q):
        mu, ltau = q[:, :4], q[:, 4:8]
        r = q[:, 9:].reshape(-1, self.S, 4)
        return r if self.param == "centred" else mu[:, None, :] + torch.exp(ltau)[:, None, :] * r

    def logp(self, q):
        P = self.P
        if self.param == "noncentred":
            return P.logp(q)
        mu, ltau, lsig = q[:, :4], q[:, 4:8], q[:, 8]
        th = q[:, 9:].reshape(-1, self.S, 4)
        C = q.shape[0]
        p = P.em(th.reshape(-1, 4), P.onehot.repeat(C, 1)).reshape(C, self.S, NG)
        sig, tau = torch.exp(lsig), torch.exp(ltau)
        ll = -0.5 * (((P.y - p) ** 2) * P.mask).sum((1, 2)) / sig ** 2 - P.n * lsig
        barrier = -0.5 * ((torch.relu(torch.abs(th - PUB) - 3.0) / 0.05) ** 2).sum((1, 2))
        hier = (-0.5 * ((th - mu[:, None, :]) / tau[:, None, :]) ** 2 - ltau[:, None, :]).sum((1, 2))
        prior = (-0.5 * ((mu - PUB) ** 2).sum(1) - 0.5 * (tau ** 2).sum(1) + ltau.sum(1)
                 - 0.5 * (sig / 0.5) ** 2 + lsig)
        return ll + barrier + hier + prior

    def grad1(self, qn):
        q = torch.as_tensor(qn[None], dtype=torch.float64).requires_grad_(True)
        lp = self.logp(q)
        g, = torch.autograd.grad(lp.sum(), q)
        v = float(lp.detach())
        return (v if math.isfinite(v) else -math.inf), g[0].numpy()

    def common(self, Q):
        """(N, D) -> (N, 9 + 4S): mu, log tau, log sigma, theta_b (identical meaning in both parameterisations)."""
        q = torch.as_tensor(Q, dtype=torch.float64)
        return torch.cat([q[:, :9], self.theta(q).reshape(len(Q), -1)], 1).numpy()

    def init(self, rng):
        """As Study 3b: mu near published, tau near 0.5, sigma 0.3, z ~ 0.5 N(0, 1)."""
        q = np.zeros(self.D)
        q[:4] = PUB_NP + 0.3 * rng.standard_normal(4)
        q[4:8] = math.log(0.5) + 0.3 * rng.standard_normal(4)
        q[8] = math.log(0.3)
        z = 0.5 * rng.standard_normal(self.D - 9)
        q[9:] = z if self.param == "noncentred" else (np.tile(q[:4], self.S) + np.tile(np.exp(q[4:8]), self.S) * z)
        return q


# --------------------------------------------------------------------------------------------- NUTS (Stan's multinomial NUTS)
class _Nuts:
    def __init__(self, grad1, D, rng):
        self.grad1, self.D, self.rng = grad1, D, rng
        self.set_metric(np.eye(D))
        self.eps = 0.1

    def set_metric(self, Minv):
        self.Minv = Minv
        self.Lm = np.linalg.cholesky(np.linalg.inv(Minv))

    def H(self, lp, p):
        return -lp + 0.5 * p @ (self.Minv @ p)

    def leap(self, q, p, g, eps):
        p = p + 0.5 * eps * g
        q = q + eps * (self.Minv @ p)
        lp, g = self.grad1(q)
        p = p + 0.5 * eps * g
        return q, p, g, lp

    def init_stepsize(self, q, lp, g):
        """Stan's heuristic: double/halve eps until one leapfrog's acceptance crosses 0.8."""
        p = self.Lm @ self.rng.standard_normal(self.D)
        H0 = self.H(lp, p)
        _, p1, _, lp1 = self.leap(q, p, g, self.eps)
        dH = H0 - self.H(lp1, p1) if math.isfinite(lp1) else -math.inf
        direction = 1 if dH > math.log(0.8) else -1
        for _ in range(60):
            p = self.Lm @ self.rng.standard_normal(self.D)
            H0 = self.H(lp, p)
            _, p1, _, lp1 = self.leap(q, p, g, self.eps)
            dH = H0 - self.H(lp1, p1) if math.isfinite(lp1) else -math.inf
            if (direction == 1 and not dH > math.log(0.8)) or (direction == -1 and not dH < math.log(0.8)):
                break
            self.eps = self.eps * 2.0 if direction == 1 else self.eps / 2.0
            if self.eps > 1e7 or self.eps < 1e-10:
                break

    def _crit(self, ps_minus, ps_plus, rho):
        return ps_plus @ rho > 0 and ps_minus @ rho > 0

    def _build(self, depth, z, sign, H0, st):
        """Returns (valid, z_propose, ps_beg, ps_end, rho, p_beg, p_end, lsw). z = [q, p, g, lp] is advanced in place."""
        if depth == 0:
            q, p, g, lp = self.leap(z[0], z[1], z[2], sign * self.eps)
            z[:] = [q, p, g, lp]
            st["n"] += 1
            h = self.H(lp, p) if math.isfinite(lp) else math.inf
            if not math.isfinite(h):
                h = math.inf
            div = (h - H0) > MAX_DH
            st["div"] |= div
            lw = H0 - h
            st["metro"] += 1.0 if lw > 0 else math.exp(lw)
            ps = self.Minv @ p
            return (not div, list(z), ps, ps, p.copy(), p, p, lw)
        v1, zp1, psb, ps_ie, rho1, pb, p_ie, lsw1 = self._build(depth - 1, z, sign, H0, st)
        if not v1:
            return (False, None, None, None, None, None, None, -math.inf)
        v2, zp2, ps_fb, pse, rho2, p_fb, pe, lsw2 = self._build(depth - 1, z, sign, H0, st)
        if not v2:
            return (False, None, None, None, None, None, None, -math.inf)
        lsw = np.logaddexp(lsw1, lsw2)
        zp = zp2 if self.rng.random() < math.exp(lsw2 - lsw) else zp1
        rho = rho1 + rho2
        ok = self._crit(psb, pse, rho)
        ok = ok and self._crit(psb, ps_fb, rho1 + p_fb)
        ok = ok and self._crit(ps_ie, pse, rho2 + p_ie)
        return (ok, zp, psb, pse, rho, pb, pe, lsw)

    def transition(self, q, lp, g):
        p0 = self.Lm @ self.rng.standard_normal(self.D)
        H0 = self.H(lp, p0)
        st = dict(n=0, div=False, metro=0.0)
        z_fwd, z_bck, z_sample = [q, p0, g, lp], [q, p0, g, lp], [q, p0, g, lp]
        ps0 = self.Minv @ p0
        ps_ff = ps_fb = ps_bf = ps_bb = ps0
        p_ff = p_fb = p_bf = p_bb = p0
        rho, lsw, depth = p0.copy(), 0.0, 0
        while depth < MAX_DEPTH:
            if self.rng.random() > 0.5:
                ps_bf, p_bf = ps_ff, p_ff            # old tree's forward end becomes the back subtree's forward end
                z = list(z_fwd)
                v, zp, ps_fb, ps_ff, rho_new, p_fb, p_ff, lsw_sub = self._build(depth, z, +1, H0, st)
                z_fwd = z
                rho_f, rho_b = rho_new, rho
            else:
                ps_fb, p_fb = ps_bb, p_bb            # old tree's back end becomes the forward subtree's back end
                z = list(z_bck)
                v, zp, ps_bf, ps_bb, rho_new, p_bf, p_bb, lsw_sub = self._build(depth, z, -1, H0, st)
                z_bck = z
                rho_f, rho_b = rho, rho_new
            if not v:
                break
            depth += 1
            if lsw_sub > lsw or self.rng.random() < math.exp(lsw_sub - lsw):
                z_sample = zp
            lsw = np.logaddexp(lsw, lsw_sub)
            rho = rho_b + rho_f
            # Stan base_nuts: back subtree [bb .. bf] adjacent to forward subtree [fb .. ff]
            persist = self._crit(ps_bb, ps_ff, rho)
            persist = persist and self._crit(ps_bb, ps_fb, rho_b + p_fb)
            persist = persist and self._crit(ps_bf, ps_ff, rho_f + p_bf)
            if not persist:
                break
        acc = st["metro"] / max(st["n"], 1)
        return z_sample[0], z_sample[3], z_sample[2], dict(accept=acc, n=st["n"], depth=depth, div=st["div"])


def _windows(warm):
    """Stan's default adaptation windows: init buffer 75, term buffer 50, base window 25 doubling."""
    ends, start, size = [], 75, 25
    while True:
        end = start + size
        if end + 2 * size > warm - 50:
            ends.append(warm - 50)
            return ends
        ends.append(end)
        start, size = end, size * 2


def nuts_chain(grad1, D, q0, warm, samp, delta, seed):
    """One chain of adaptive multinomial NUTS with a dense metric (Stan's warm-up scheme)."""
    rng = np.random.default_rng(seed)
    S = _Nuts(grad1, D, rng)
    q = np.array(q0, dtype=float)
    lp, g = grad1(q)
    S.init_stepsize(q, lp, g)
    ends, window = _windows(warm), []

    def da_reset():
        return dict(mu=math.log(10 * S.eps), sbar=0.0, xbar=0.0, t=0)
    da = da_reset()
    draws, lps, infos = [], [], []
    for it in range(warm + samp):
        q, lp, g, info = S.transition(q, lp, g)
        if it < warm:
            da["t"] += 1
            t = da["t"]
            da["sbar"] = (1 - 1 / (t + 10)) * da["sbar"] + (delta - info["accept"]) / (t + 10)
            x = da["mu"] - math.sqrt(t) / 0.05 * da["sbar"]
            w = t ** -0.75
            da["xbar"] = w * x + (1 - w) * da["xbar"]
            S.eps = math.exp(x)
            if it >= 75 and it < warm - 50:
                window.append(q.copy())
            if (it + 1) in ends and window:
                W = np.array(window)
                n = len(W)
                cov = np.cov(W, rowvar=False)
                S.set_metric((n / (n + 5.0)) * cov + 1e-3 * (5.0 / (n + 5.0)) * np.eye(D))
                window = []
                S.init_stepsize(q, lp, g)
                da = da_reset()
            if it == warm - 1:
                S.eps = math.exp(da["xbar"])
        else:
            draws.append(q.copy())
        if os.environ.get("S3C_PROGRESS") and (it + 1) % 25 == 0:
            print(f"it {it + 1} depth {info['depth']} n {info['n']} eps {S.eps:.4g} acc {info['accept']:.2f}", flush=True)
            lps.append(lp)
            infos.append(info)
    return dict(draws=np.array(draws), lp=np.array(lps), eps=S.eps,
                n_div=int(sum(i["div"] for i in infos)), accept=float(np.mean([i["accept"] for i in infos])),
                mean_leapfrog=float(np.mean([i["n"] for i in infos])),
                frac_max_depth=float(np.mean([i["depth"] >= MAX_DEPTH for i in infos])))


# --------------------------------------------------------------------------------------------- diagnostics
def run_diag(chains, model):
    """chains: list of nuts_chain outputs. Diagnostics on mu, log tau, log sigma and every theta_b (as Study 3b)."""
    X = np.stack([model.common(c["draws"]) for c in chains], 1)          # (T, C, K)
    rh, es = zip(*[S3B.diagnose(X[:, :, k]) for k in range(X.shape[2])])
    th = X[:, :, 9:].reshape(X.shape[0], X.shape[1], -1, 4)
    n = sum(len(c["draws"]) for c in chains)
    diag = dict(max_rhat=float(max(rh)), min_bulk_ess=float(min(es)), rhat_each=[round(float(r), 4) for r in rh],
                frac_theta_beyond_3=float((np.abs(th - PUB_NP) > 3).mean()))
    info = dict(divergences=int(sum(c["n_div"] for c in chains)),
                divergence_frac=sum(c["n_div"] for c in chains) / n,
                accept=[c["accept"] for c in chains], mean_leapfrog=[c["mean_leapfrog"] for c in chains],
                frac_max_depth=[c["frac_max_depth"] for c in chains], step_size=[c["eps"] for c in chains],
                chain_mean_lp=[float(c["lp"].mean()) for c in chains])
    return X, diag, info


def converged(diag, info):
    return bool(diag["max_rhat"] < 1.01 and diag["min_bulk_ess"] >= 400 and info["divergence_frac"] < 0.01)


# --------------------------------------------------------------------------------------------- data sets
def synthetic(tag, r, em):
    """Truths drawn EXACTLY from the model by rejection: (mu, tau, sigma, theta_b) from the priors / hierarchy, accepted
    with probability exp(barrier) (the barrier is a factor <= 1 of the joint density). Fold 0 designs (T01 held out)."""
    rng = np.random.default_rng([SEED, tag, r])
    train = list(range(1, NB))
    bars = B.load()
    for tries in range(1, 100001):
        mu = PUB_NP + rng.standard_normal(4)
        tau = np.abs(rng.standard_normal(4))
        sig = abs(0.5 * rng.standard_normal())
        th = mu + tau * rng.standard_normal((len(train), 4))
        bar = -0.5 * float(((np.maximum(np.abs(th - PUB_NP) - 3.0, 0) / 0.05) ** 2).sum())
        if rng.random() < math.exp(bar):
            break
    obs = []
    with torch.no_grad():
        for s, i in enumerate(train):
            pr = em(torch.as_tensor(th[s][None], dtype=torch.float64),
                    torch.as_tensor(np.eye(NB)[[i]], dtype=torch.float64)).numpy()[0]
            idx = np.rint(bars[i]["days"]).astype(int)
            obs.append((i, bars[i]["days"], pr[idx] + sig * rng.standard_normal(len(idx))))
    return obs, dict(mu=mu, tau=tau, sig=sig, theta=th, rejection_tries=tries)


def real(h):
    bars = B.load()
    return [(i, bars[i]["days"], np.log(bars[i]["efflux"] + B.OFFSET)) for i in range(NB) if i != h]


def _chain_job(job):
    """job = (kind, idx, param, delta, warm, samp, seed, chain) -> nuts_chain output."""
    kind, idx, param, delta, warm, samp, seed, c = job
    torch.set_num_threads(1)
    em = S3B.load_emulator()
    obs = real(idx) if kind == "real" else synthetic({"dev": 3, "val": 4}[kind], idx, em)[0]
    m = Model(em, obs, param)
    q0 = m.init(np.random.default_rng([seed, c, 1]))
    out = nuts_chain(m.grad1, m.D, q0, warm, samp, delta, seed=[seed, c])
    out["job"] = job
    return out


def _run_many(specs, warm=1500, samp=2000):
    """specs: list of (kind, idx, param, delta, seed). Runs CHAINS chains per spec in parallel; returns {spec_i: [chains]}."""
    jobs = [(k, i, p, d, warm, samp, s, c) for (k, i, p, d, s) in specs for c in range(CHAINS)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        res = list(ex.map(_chain_job, jobs))
    return [res[j * CHAINS:(j + 1) * CHAINS] for j in range(len(specs))]


def _cover(samples, truth):
    lo, hi = np.quantile(samples, 0.05, 0), np.quantile(samples, 0.95, 0)
    return ((lo <= truth) & (truth <= hi)).tolist()


def _synthetic_report(kind, r, chains, param):
    em = S3B.load_emulator()
    obs, truth = synthetic({"dev": 3, "val": 4}[kind], r, em)
    m = Model(em, obs, param)
    X, diag, info = run_diag(chains, m)
    F = X.reshape(-1, X.shape[2])
    return dict(run=r, converged=converged(diag, info), diag=diag, info=info,
                truth=dict(sigma=float(truth["sig"]), tau=truth["tau"].tolist(), rejection_tries=truth["rejection_tries"]),
                cover_mu=_cover(F[:, :4], truth["mu"]), cover_logtau=_cover(F[:, 4:8], np.log(truth["tau"])),
                cover_logsig=_cover(F[:, 8:9], np.array([np.log(truth["sig"])])))


# --------------------------------------------------------------------------------------------- phases
def selftest():
    """Known targets: (a) 45-D Gaussian with a dense covariance (condition number 1e3); (b) 2-D banana
    x1 ~ N(0, 1), x2 | x1 ~ N(x1^2, 0.5^2) (E x2 = 1, Var x2 = 2.25). Pass rules fixed in the protocol."""
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    D = 45
    Qm, _ = np.linalg.qr(rng.standard_normal((D, D)))
    ev = np.logspace(-1.5, 1.5, D)
    Sig = (Qm * ev) @ Qm.T
    Prec = np.linalg.inv(Sig)
    mean = rng.standard_normal(D)

    def g_gauss(q):
        d = q - mean
        return float(-0.5 * d @ Prec @ d), -Prec @ d

    def g_banana(q):
        r = (q[1] - q[0] ** 2) / 0.5
        lp = -0.5 * q[0] ** 2 - 0.5 * r ** 2
        return float(lp), np.array([-q[0] + r / 0.5 * 2 * q[0], -r / 0.5])

    out = {}
    for name, g, d, truth_m, truth_v in (("gauss45", g_gauss, D, mean, np.diag(Sig)),
                                          ("banana", g_banana, 2, np.array([0.0, 1.0]), np.array([1.0, 2.25]))):
        chains = [nuts_chain(g, d, rng.standard_normal(d), 1500, 2000, 0.8, seed=[SEED, 7, c]) for c in range(4)]
        X = np.stack([c["draws"] for c in chains], 1)
        rh, es = zip(*[S3B.diagnose(X[:, :, k]) for k in range(d)])
        F = X.reshape(-1, d)
        zmean = np.abs(F.mean(0) - truth_m) / np.sqrt(truth_v / np.array(es))
        vrel = np.abs(F.var(0) / truth_v - 1)
        out[name] = dict(max_rhat=float(max(rh)), min_ess=float(min(es)), max_z_mean=float(zmean.max()),
                         max_rel_var_err=float(vrel.max()), divergences=int(sum(c["n_div"] for c in chains)),
                         mean_leapfrog=[c["mean_leapfrog"] for c in chains], step=[c["eps"] for c in chains])
    out["PASS"] = bool(all(out[k]["max_rhat"] < 1.01 and out[k]["min_ess"] >= 400 and out[k]["max_z_mean"] < 4.5
                           and out[k]["max_rel_var_err"] < 0.25 for k in ("gauss45", "banana")))
    (OUT / "selftest.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1), flush=True)
    return out["PASS"]


def dev():
    if not json.loads((OUT / "selftest.json").read_text(encoding="utf-8"))["PASS"]:
        raise SystemExit("NUTS self-test failed: stop (protocol)")
    tried = []
    for cand in CANDIDATES:
        specs = [("dev", r, cand["param"], cand["delta"], SEED + 2000 + r) for r in range(N_DEV)]
        res = _run_many(specs)
        reps = [_synthetic_report("dev", r, ch, cand["param"]) for r, ch in enumerate(res)]
        n = sum(x["converged"] for x in reps)
        tried.append(dict(candidate=cand, n_converged=n, of=N_DEV, runs=reps))
        print(f"dev {cand['name']}: {n}/{N_DEV} converged", flush=True)
        (OUT / "dev_selection.json").write_text(json.dumps(dict(selected=None, tried=tried), indent=2), encoding="utf-8")
        if n >= DEV_NEED:
            (OUT / "dev_selection.json").write_text(json.dumps(dict(selected=cand, tried=tried), indent=2), encoding="utf-8")
            return cand
    raise SystemExit("no candidate passed the dev rule: Study 3c stops (protocol)")


def _selected():
    sel = json.loads((OUT / "dev_selection.json").read_text(encoding="utf-8"))["selected"]
    if sel is None:
        raise SystemExit("no configuration selected on dev data: stop (protocol)")
    return sel


def validate():
    cand = _selected()
    specs = [("val", r, cand["param"], cand["delta"], SEED + 5000 + r) for r in range(20)]
    res = _run_many(specs)
    runs = [_synthetic_report("val", r, ch, cand["param"]) for r, ch in enumerate(res)]
    n_conv = sum(r["converged"] for r in runs)
    cm = float(np.mean([c for r in runs for c in r["cover_mu"]]))
    cs = float(np.mean([c for r in runs for c in r["cover_logtau"] + r["cover_logsig"]]))
    ok = bool(n_conv >= 18 and 0.80 <= cm <= 0.975 and 0.82 <= cs <= 0.97)
    res = dict(configuration=cand, n_converged_of_20=n_conv, coverage90_mu=cm, coverage90_logtau_logsigma=cs, PASS=ok,
               runs=runs)
    (OUT / "sampler_validation.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "runs"}), flush=True)
    return ok


def fold(h):
    import study3m as S
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    cand = _selected()
    tries = []
    for warm, samp in ((1500, 2000), (3000, 4000)):
        chains = _run_many([("real", h, cand["param"], cand["delta"], SEED + h)], warm, samp)[0]
        m = Model(S3B.load_emulator(), real(h), cand["param"])
        X, diag, info = run_diag(chains, m)
        tries.append(dict(warm=warm, samp=samp, diag=diag, info=info, converged=converged(diag, info)))
        if tries[-1]["converged"]:
            break
    F = X.reshape(-1, X.shape[2])
    rng = np.random.default_rng(SEED + 100 + h)
    pick = rng.choice(len(F), 300, replace=False)
    mu, tau, sig = F[pick, :4], np.exp(F[pick, 4:8]), np.exp(F[pick, 8])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    bars = B.load()
    hb = S.mb_bar(bars[h])
    mm, ss, eff = [], [], []
    for j, th in enumerate(theta_new):
        try:
            e = S.mb_simulate(th, hb)
        except Exception:
            continue
        v = np.log(e + B.OFFSET)
        if np.all(np.isfinite(v)):
            mm.append(v)
            ss.append(sig[j])
            eff.append(e)
    np.savez(f, y=np.log(bars[h]["efflux"] + B.OFFSET), m=np.array(mm), s=np.array(ss),
             eff_median=np.median(np.array(eff), 0), n_forecast_draws=len(mm), tries=json.dumps(tries))
    print(f"fold {h} converged={tries[-1]['converged']} rhat={tries[-1]['diag']['max_rhat']:.4f} "
          f"ess={tries[-1]['diag']['min_bulk_ess']:.0f} div={tries[-1]['info']['divergence_frac']:.4f}", flush=True)
    return h


def lobo():
    import p0_scorecard as P
    if not json.loads((OUT / "sampler_validation.json").read_text(encoding="utf-8"))["PASS"]:
        raise SystemExit("sampler validation failed: Study 3c stops (protocol)")
    for h in range(NB):                       # folds run one after another; each fold's 4 chains run in parallel
        fold(h)
    s3m = OUT.parent / "results_study3m"
    rng = np.random.default_rng(0)
    rows, mae_h, mae_r, conv = [], {}, {}, {}
    for h, b in enumerate(B.BARRELS):
        F = np.load(OUT / f"fold_{h:02d}.npz")
        G = np.load(s3m / f"fold_{h:02d}.npz")
        y = F["y"]
        Sx = (F["m"][None] + F["s"][None, :, None] * rng.standard_normal((10,) + F["m"].shape)).reshape(-1, len(y))
        obs_e = np.exp(y) - B.OFFSET
        mae_h[b] = float(np.mean(np.abs(F["eff_median"] - obs_e)))
        mae_r[b] = float(np.mean(np.abs((np.exp(G["refit_pt"]) - B.OFFSET) - obs_e)))
        conv[b] = json.loads(str(F["tries"]))[-1]
        for i in range(len(y)):
            q = np.quantile(Sx[:, i], [0.05, 0.25, 0.75, 0.95])
            lpd = float(np.log(np.mean(stats.norm.pdf(y[i], F["m"][:, i], F["s"]))))
            rows.append(dict(barrel=b, y=float(y[i]), is90=float(P.interval_score(q[0], q[3], y[i], 0.1)),
                             is50=float(P.interval_score(q[1], q[2], y[i], 0.5)), cov90=bool(q[0] <= y[i] <= q[3]),
                             crps=P.crps_samples(Sx[:, i], y[i]), lpd=lpd, pit=float(np.mean(Sx[:, i] <= y[i]))))
    sc3m = json.loads((s3m / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    f1c = {b: float(np.mean([r["is90"] for r in rows if r["barrel"] == b])) for b in B.BARRELS}
    d = np.array([f1c[b] - sc3m["F4_gp_cvconformal"]["per_barrel_is90"][b] for b in B.BARRELS])
    half = float(stats.t.ppf(0.975, NB - 1) * d.std(ddof=1) / np.sqrt(NB))
    dA = np.array([mae_h[b] - mae_r[b] for b in B.BARRELS])
    res = dict(protocol="protocol_study3c.json", note="POST HOC with respect to the data; rules fixed in the protocol.",
               configuration=_selected(), convergence=conv,
               n_folds_converged=int(sum(c["converged"] for c in conv.values())),
               F1c=dict(interval_score_90=float(np.mean([r["is90"] for r in rows])),
                        interval_score_50=float(np.mean([r["is50"] for r in rows])),
                        coverage_90=float(np.mean([r["cov90"] for r in rows])), crps=float(np.mean([r["crps"] for r in rows])),
                        log_predictive_density=float(np.mean([r["lpd"] for r in rows])),
                        pit_counts_5bins=np.histogram([r["pit"] for r in rows], 5, (0, 1))[0].tolist(), per_barrel_is90=f1c),
               primary_A_hier_vs_refit_mae=dict(hier=mae_h, refit=mae_r, mean_hier=float(np.mean(list(mae_h.values()))),
                                                mean_refit=float(np.mean(list(mae_r.values()))), mean_diff=float(dA.mean()),
                                                barrels_hier_better=int((dA < 0).sum()),
                                                met=bool(dA.mean() <= -0.01 and (dA < 0).sum() >= 6)),
               primary_B_F1c_minus_F4_is90=dict(mean=float(d.mean()), t95=[float(d.mean() - half), float(d.mean() + half)],
                                                verdict="F1c better" if d.mean() + half < 0 else ("F4 better" if d.mean() - half > 0 else "no difference shown"),
                                                barrels_F1c_better=int((d < 0).sum()), wilcoxon_p=float(stats.wilcoxon(d).pvalue)),
               comparators_3m_is90={k: sc3m[k]["interval_score_90"] for k in ("F1m_mech_hier", "F4_gp_cvconformal",
                                                                              "F5m_refit_cvconformal", "F6m_published_cvconformal")})
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("n_folds_converged", "primary_A_hier_vs_refit_mae", "primary_B_F1c_minus_F4_is90")},
                     indent=1, default=str), flush=True)


if __name__ == "__main__":
    {"selftest": selftest, "dev": dev, "validate": validate, "lobo": lobo}[sys.argv[1]]()
