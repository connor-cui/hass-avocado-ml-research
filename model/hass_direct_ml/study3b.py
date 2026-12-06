"""Study 3b (protocol_study3b.json, hashed and pushed in 8a18f66 before any computation): consistent (Eq. 14 mass-balance
emulator) and converged (validated adaptive HMC) hierarchical forecaster, leave-one-barrel-out.  AI-written (Claude).
  python study3b.py emulator   -> results_study3b/emulator.pt, emulator.json   (needs artifacts/simbank_3b.npz)
  python study3b.py validate   -> results_study3b/sampler_validation.json        (20 synthetic data sets; must pass)
  python study3b.py lobo       -> results_study3b/scorecard.json (+ fold_XX.npz) (resumable)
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

OUT = B.HERE / "results_study3b"
NB, NG = len(B.BARRELS), len(B.GRID_DAYS)
SEED = 20261211
PUB = torch.as_tensor(B.PUBLISHED_THETA, dtype=torch.float64)


# --------------------------------------------------------------------------------------------- emulator
def train_emulator():
    import study3_hier as S3
    OUT.mkdir(exist_ok=True)
    torch.manual_seed(S3.SEED)
    bank = np.load(B.HERE / "artifacts" / "simbank_3b.npz")
    th, bi, y = bank["theta"], bank["barrel"], bank["logeff"]
    mask = ~np.isnan(y)
    test = np.arange(len(th)) < 5000
    em = S3.Emulator()
    opt = torch.optim.Adam(em.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, 60)
    T, O = torch.as_tensor(th), torch.as_tensor(np.eye(NB, dtype=np.float32)[bi])
    Y, Mk = torch.as_tensor(np.nan_to_num(y)), torch.as_tensor(mask.astype(np.float32))
    tr = np.flatnonzero(~test)
    for ep in range(60):
        perm = np.random.default_rng(ep).permutation(tr)
        for i in range(0, len(perm), 1024):
            j = torch.as_tensor(perm[i:i + 1024])
            opt.zero_grad()
            loss = (((em(T[j], O[j]) - Y[j]) ** 2) * Mk[j]).sum() / Mk[j].sum()
            loss.backward()
            opt.step()
        sched.step()
    torch.save(em.state_dict(), OUT / "emulator.pt")
    rep = S3._test_report(em, th, bi, y, mask, test, reused=False)
    rep["n_bank_ok"] = int(len(th))
    (OUT / "emulator.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(rep, flush=True)
    return rep


class EmulatorV2(torch.nn.Module):
    """Amendment 1: width 512, 4 hidden layers (same inputs/outputs as study3_hier.Emulator)."""
    def __init__(self, width=512):
        super().__init__()
        layers, n = [], 4 + NB
        for _ in range(4):
            layers += [torch.nn.Linear(n, width), torch.nn.GELU()]
            n = width
        self.f = torch.nn.Sequential(*layers, torch.nn.Linear(width, NG))

    def forward(self, theta, onehot):
        return self.f(torch.cat([theta - torch.as_tensor(B.PUBLISHED_THETA, dtype=theta.dtype), onehot], -1))


def train_emulator_v2():
    import study3_hier as S3
    torch.manual_seed(S3.SEED)
    bank = np.load(B.HERE / "artifacts" / "simbank_3b.npz")
    th, bi, y = bank["theta"], bank["barrel"], bank["logeff"]
    mask = ~np.isnan(y)
    test = np.arange(len(th)) < 5000
    em = EmulatorV2()
    opt = torch.optim.Adam(em.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, 150)
    T, O = torch.as_tensor(th), torch.as_tensor(np.eye(NB, dtype=np.float32)[bi])
    Y, Mk = torch.as_tensor(np.nan_to_num(y)), torch.as_tensor(mask.astype(np.float32))
    tr = np.flatnonzero(~test)
    for ep in range(150):
        perm = np.random.default_rng(ep).permutation(tr)
        for i in range(0, len(perm), 1024):
            j = torch.as_tensor(perm[i:i + 1024])
            opt.zero_grad()
            loss = (((em(T[j], O[j]) - Y[j]) ** 2) * Mk[j]).sum() / Mk[j].sum()
            loss.backward()
            opt.step()
        sched.step()
        if ep % 25 == 0:
            print("epoch", ep, float(loss), flush=True)
    em.eval()
    torch.save(em.state_dict(), OUT / "emulator_v2.pt")
    rep = S3._test_report(em, th, bi, y, mask, test, reused=False)
    rep.update(n_bank_ok=int(len(th)), amendment="protocol_study3b_amendment_1.json")
    (OUT / "emulator_v2.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(rep, flush=True)
    return rep


def load_emulator():
    """Amendment 1: v2 if it exists and passed, else the original v1."""
    if (OUT / "emulator_v2.json").exists() and json.loads((OUT / "emulator_v2.json").read_text(encoding="utf-8"))["passes"]:
        em = EmulatorV2()
        em.load_state_dict(torch.load(OUT / "emulator_v2.pt"))
        em.eval()
        return em.double()
    import study3_hier as S3
    em = S3.Emulator()
    em.load_state_dict(torch.load(OUT / "emulator.pt"))
    em.eval()
    return em.double()


# --------------------------------------------------------------------------------------------- model
class Posterior:
    """theta_b = mu + tau * z_b; mu ~ N(pub, I); tau ~ HN(1); sigma ~ HN(0.5); barrier keeps |theta - pub| <= 3."""

    def __init__(self, em, obs):
        self.em, self.S = em, len(obs)
        self.onehot = torch.as_tensor(np.eye(NB)[[o[0] for o in obs]], dtype=torch.float64)
        self.mask = torch.zeros(self.S, NG, dtype=torch.float64)
        self.y = torch.zeros(self.S, NG, dtype=torch.float64)
        for s, (_, days, ly) in enumerate(obs):
            idx = np.rint(days).astype(int)
            self.mask[s, idx] = 1.0
            self.y[s, idx] = torch.as_tensor(ly, dtype=torch.float64)
        self.n = self.mask.sum()
        self.D = 9 + 4 * self.S

    def unpack(self, q):
        mu, ltau, lsig = q[:, :4], q[:, 4:8], q[:, 8]
        z = q[:, 9:].reshape(-1, self.S, 4)
        return mu, ltau, lsig, z, mu[:, None, :] + torch.exp(ltau)[:, None, :] * z

    def logp(self, q):
        mu, ltau, lsig, z, th = self.unpack(q)
        C = q.shape[0]
        p = self.em(th.reshape(-1, 4), self.onehot.repeat(C, 1)).reshape(C, self.S, NG)
        sig = torch.exp(lsig)
        ll = -0.5 * (((self.y - p) ** 2) * self.mask).sum((1, 2)) / sig ** 2 - self.n * lsig
        out = torch.relu(torch.abs(th - PUB) - 3.0)
        barrier = -0.5 * ((out / 0.05) ** 2).sum((1, 2))
        tau = torch.exp(ltau)
        prior = (-0.5 * ((mu - PUB) ** 2).sum(1) - 0.5 * (tau ** 2).sum(1) + ltau.sum(1)
                 - 0.5 * (sig / 0.5) ** 2 + lsig - 0.5 * (z ** 2).sum((1, 2)))
        return ll + barrier + prior

    def grad(self, q):
        q = q.detach().requires_grad_(True)
        lp = self.logp(q)
        g, = torch.autograd.grad(lp.sum(), q)
        return lp.detach(), g


# --------------------------------------------------------------------------------------------- HMC
def hmc(post, warm=1500, samp=2000, chains=4, seed=0, T_int=1.5, max_L=64):
    gen = torch.Generator().manual_seed(seed)
    rng = np.random.default_rng(seed)
    C, D = chains, post.D
    q = torch.zeros(C, D, dtype=torch.float64)
    q[:, :4] = PUB + 0.3 * torch.randn(C, 4, generator=gen, dtype=torch.float64)
    q[:, 4:8] = math.log(0.5) + 0.3 * torch.randn(C, 4, generator=gen, dtype=torch.float64)
    q[:, 8] = math.log(0.3)
    q[:, 9:] = 0.5 * torch.randn(C, D - 9, generator=gen, dtype=torch.float64)
    lp, g = post.grad(q)
    minv = torch.ones(C, D, dtype=torch.float64)
    eps = torch.full((C,), 0.05, dtype=torch.float64)
    win_ends = [100, 150, 250, 450, 850, warm - 50]
    da = dict(mu=torch.log(10 * eps), hbar=torch.zeros(C, dtype=torch.float64), lbar=torch.zeros(C, dtype=torch.float64), t=0)
    window, draws, div, accs, nleap = [], [], 0, [], []
    for it in range(warm + samp):
        jit = rng.uniform(0.5, 1.5)
        L = int(min(max_L, max(1, math.ceil(jit * T_int / float(eps.median())))))
        p0 = torch.randn(C, D, generator=gen, dtype=torch.float64) / torch.sqrt(minv)
        H0 = -lp + 0.5 * (p0 ** 2 * minv).sum(1)
        qn, pn, gn = q.clone(), p0 + 0.5 * eps[:, None] * g, g
        for l in range(L):
            qn = qn + eps[:, None] * minv * pn
            lpn, gn = post.grad(qn)
            if l < L - 1:
                pn = pn + eps[:, None] * gn
        pn = pn + 0.5 * eps[:, None] * gn
        H1 = -lpn + 0.5 * (pn ** 2 * minv).sum(1)
        dH = H1 - H0
        bad = ~torch.isfinite(dH) | (dH > 1000)
        alpha = torch.where(bad, torch.zeros_like(dH), torch.clamp(torch.exp(-dH), max=1.0))
        acc = torch.as_tensor(rng.random(C)) < alpha
        q = torch.where(acc[:, None], qn, q)
        lp = torch.where(acc, lpn, lp)
        g = torch.where(acc[:, None], gn, g)
        if it < warm:
            da["t"] += 1
            t = da["t"]
            da["hbar"] = (1 - 1 / (t + 10)) * da["hbar"] + (0.8 - alpha) / (t + 10)
            leps = da["mu"] - math.sqrt(t) / 0.05 * da["hbar"]
            w = t ** -0.75
            da["lbar"] = w * leps + (1 - w) * da["lbar"]
            eps = torch.exp(leps)
            if it >= 75:
                window.append(q.clone())
            if it + 1 in win_ends and window:
                Wn = torch.stack(window)
                n = Wn.shape[0]
                minv = (n / (n + 5.0)) * Wn.var(0) + 1e-3 * (5.0 / (n + 5.0))
                window = []
                da = dict(mu=torch.log(10 * eps), hbar=torch.zeros(C, dtype=torch.float64),
                          lbar=torch.zeros(C, dtype=torch.float64), t=0)
            if it == warm - 1:
                eps = torch.exp(da["lbar"])
        else:
            div += int(bad.sum())
            accs.append(float(alpha.mean()))
            nleap.append(L)
            draws.append(q.clone())
    return torch.stack(draws).numpy(), dict(divergences=div, divergence_frac=div / (samp * C),
                                            mean_accept=float(np.mean(accs)), mean_leapfrog=float(np.mean(nleap)),
                                            step_size=eps.tolist())


# --------------------------------------------------------------------------------------------- diagnostics (Vehtari et al. 2021)
def _z(x):
    r = stats.rankdata(x.ravel()).reshape(x.shape)
    return stats.norm.ppf((r - 0.375) / (x.size + 0.25))


def _split(x):
    n = x.shape[0] // 2
    return np.concatenate([x[:n], x[n:2 * n]], 1)


def _rhat(x):
    n = x.shape[0]
    W = x.var(0, ddof=1).mean()
    Bv = n * x.mean(0).var(ddof=1)
    return math.sqrt(((n - 1) / n * W + Bv / n) / W)


def _ess(x):
    n, m = x.shape
    xc = x - x.mean(0)
    f = np.fft.rfft(xc, 2 * n, axis=0)
    acov = np.fft.irfft(f * np.conj(f), axis=0)[:n] / n
    W = x.var(0, ddof=1).mean()
    var_plus = (n - 1) / n * W + x.mean(0).var(ddof=1)
    rho = 1 - (W - acov.mean(1)) / var_plus
    rho[0] = 1.0
    s, k, prev = 0.0, 0, np.inf
    while 2 * k + 1 < n:
        pair = rho[2 * k] + rho[2 * k + 1]
        if pair < 0:
            break
        pair = min(pair, prev)
        s += pair
        prev = pair
        k += 1
    tau = -1 + 2 * s
    return n * m / max(tau, 1e-12)


def diagnose(x):
    """x: (draws, chains). Rank-normalised split R-hat (max of bulk and folded) and bulk ESS."""
    sx = _split(x)
    zb = _z(sx)
    zf = _z(np.abs(sx - np.median(sx)))
    return max(_rhat(zb), _rhat(zf)), _ess(zb)


def summarise(draws, post):
    """draws: (T, C, D) unconstrained. Diagnostics on mu, log tau, log sigma and every theta_b."""
    T, C, D = draws.shape
    q = torch.as_tensor(draws.reshape(-1, D))
    mu, ltau, lsig, z, th = post.unpack(q)
    cols = [mu, ltau, lsig[:, None], th.reshape(T * C, -1)]
    X = torch.cat(cols, 1).numpy().reshape(T, C, -1)
    rh, es = zip(*[diagnose(X[:, :, k]) for k in range(X.shape[2])])
    return dict(max_rhat=float(max(rh)), min_bulk_ess=float(min(es)),
                frac_theta_beyond_3=float((torch.abs(th - PUB) > 3).double().mean()))


def converged(diag, info):
    return bool(diag["max_rhat"] < 1.01 and diag["min_bulk_ess"] >= 400 and info["divergence_frac"] < 0.01)


# --------------------------------------------------------------------------------------------- sampler validation
def _val_one(r):
    torch.set_num_threads(1)
    em = load_emulator()
    rng = np.random.default_rng([SEED, 999, r])
    train = list(range(1, NB))
    bars = B.load()
    mu = B.PUBLISHED_THETA + rng.standard_normal(4)
    tau = np.abs(rng.standard_normal(4))
    sig = abs(0.5 * rng.standard_normal())
    th = np.clip(mu + tau * rng.standard_normal((len(train), 4)), B.PUBLISHED_THETA - 3, B.PUBLISHED_THETA + 3)
    obs = []
    with torch.no_grad():
        for s, i in enumerate(train):
            pr = em(torch.as_tensor(th[s][None], dtype=torch.float64),
                    torch.as_tensor(np.eye(NB)[[i]], dtype=torch.float64)).numpy()[0]
            idx = np.rint(bars[i]["days"]).astype(int)
            obs.append((i, bars[i]["days"], pr[idx] + sig * rng.standard_normal(len(idx))))
    post = Posterior(em, obs)
    draws, info = hmc(post, seed=SEED + 1000 + r)
    diag = summarise(draws, post)
    q = torch.as_tensor(draws.reshape(-1, post.D))
    m, lt, ls, _, _ = post.unpack(q)
    def cov(samples, truth):
        lo, hi = np.quantile(samples, 0.05, 0), np.quantile(samples, 0.95, 0)
        return ((lo <= truth) & (truth <= hi)).tolist()
    return dict(run=r, converged=converged(diag, info), diag=diag, info=info,
                cover_mu=cov(m.numpy(), mu), cover_logtau=cov(lt.numpy(), np.log(tau)),
                cover_logsig=cov(ls.numpy()[:, None], np.array([np.log(sig)])))


def validate():
    v2 = OUT / "emulator_v2.json"
    if not json.loads((v2 if v2.exists() else OUT / "emulator.json").read_text(encoding="utf-8"))["passes"]:
        raise SystemExit("emulator failed its accuracy rule: kill (protocol)")
    with ProcessPoolExecutor(max_workers=int(os.environ.get("S3B_WORKERS", "3"))) as ex:
        runs = list(ex.map(_val_one, range(20)))
    n_conv = sum(r["converged"] for r in runs)
    cm = float(np.mean([c for r in runs for c in r["cover_mu"]]))
    cs = float(np.mean([c for r in runs for c in r["cover_logtau"] + r["cover_logsig"]]))
    ok = bool(n_conv >= 18 and 0.80 <= cm <= 0.975 and 0.82 <= cs <= 0.97)
    res = dict(n_converged_of_20=n_conv, coverage90_mu=cm, coverage90_logtau_logsigma=cs, PASS=ok, runs=runs)
    (OUT / "sampler_validation.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "runs"}), flush=True)
    return ok


# --------------------------------------------------------------------------------------------- LOBO
def fold(h):
    import study3m as S
    torch.set_num_threads(1)
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    em = load_emulator()
    bars = B.load()
    train = [i for i in range(NB) if i != h]
    obs = [(i, bars[i]["days"], np.log(bars[i]["efflux"] + B.OFFSET)) for i in train]
    post = Posterior(em, obs)
    tries = []
    for warm, samp in ((1500, 2000), (3000, 4000)):
        draws, info = hmc(post, warm=warm, samp=samp, seed=SEED + h)
        diag = summarise(draws, post)
        tries.append(dict(warm=warm, samp=samp, diag=diag, info=info, converged=converged(diag, info)))
        if tries[-1]["converged"]:
            break
    q = torch.as_tensor(draws.reshape(-1, post.D))
    mu, ltau, lsig, _, _ = post.unpack(q)
    rng = np.random.default_rng(SEED + 100 + h)
    pick = rng.choice(q.shape[0], 300, replace=False)
    mu, tau, sig = mu.numpy()[pick], np.exp(ltau.numpy()[pick]), np.exp(lsig.numpy()[pick])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    hb = S.mb_bar(bars[h])
    m, s, eff = [], [], []
    for j, th in enumerate(theta_new):
        try:
            e = S.mb_simulate(th, hb)
        except Exception:
            continue
        v = np.log(e + B.OFFSET)
        if np.all(np.isfinite(v)):
            m.append(v)
            s.append(sig[j])
            eff.append(e)
    np.savez(f, y=np.log(bars[h]["efflux"] + B.OFFSET), m=np.array(m), s=np.array(s), eff_median=np.median(np.array(eff), 0),
             tries=json.dumps(tries))
    print(f"fold {h} done converged={tries[-1]['converged']} rhat={tries[-1]['diag']['max_rhat']:.4f} "
          f"ess={tries[-1]['diag']['min_bulk_ess']:.0f} div={tries[-1]['info']['divergence_frac']:.4f}", flush=True)
    return h


def lobo():
    import p0_scorecard as P
    if not json.loads((OUT / "sampler_validation.json").read_text(encoding="utf-8"))["PASS"]:
        raise SystemExit("sampler validation failed: kill (protocol)")
    with ProcessPoolExecutor(max_workers=int(os.environ.get("S3B_WORKERS", "3"))) as ex:
        list(ex.map(fold, range(NB)))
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
    f1b = {b: float(np.mean([r["is90"] for r in rows if r["barrel"] == b])) for b in B.BARRELS}
    d = np.array([f1b[b] - sc3m["F4_gp_cvconformal"]["per_barrel_is90"][b] for b in B.BARRELS])
    half = float(stats.t.ppf(0.975, NB - 1) * d.std(ddof=1) / np.sqrt(NB))
    dA = np.array([mae_h[b] - mae_r[b] for b in B.BARRELS])
    res = dict(protocol="protocol_study3b.json", note="POST HOC with respect to the data; rules fixed in the protocol.",
               convergence=conv, n_folds_converged=int(sum(c["converged"] for c in conv.values())),
               F1b=dict(interval_score_90=float(np.mean([r["is90"] for r in rows])),
                        interval_score_50=float(np.mean([r["is50"] for r in rows])),
                        coverage_90=float(np.mean([r["cov90"] for r in rows])), crps=float(np.mean([r["crps"] for r in rows])),
                        log_predictive_density=float(np.mean([r["lpd"] for r in rows])),
                        pit_counts_5bins=np.histogram([r["pit"] for r in rows], 5, (0, 1))[0].tolist(), per_barrel_is90=f1b),
               primary_A_hier_vs_refit_mae=dict(hier=mae_h, refit=mae_r, mean_hier=float(np.mean(list(mae_h.values()))),
                                                mean_refit=float(np.mean(list(mae_r.values()))), mean_diff=float(dA.mean()),
                                                barrels_hier_better=int((dA < 0).sum()),
                                                met=bool(dA.mean() <= -0.01 and (dA < 0).sum() >= 6)),
               primary_B_F1b_minus_F4_is90=dict(mean=float(d.mean()), t95=[float(d.mean() - half), float(d.mean() + half)],
                                                verdict="F1b better" if d.mean() + half < 0 else ("F4 better" if d.mean() - half > 0 else "no difference shown"),
                                                barrels_F1b_better=int((d < 0).sum()), wilcoxon_p=float(stats.wilcoxon(d).pvalue)),
               comparators_3m_is90={k: sc3m[k]["interval_score_90"] for k in ("F1m_mech_hier", "F4_gp_cvconformal",
                                                                              "F5m_refit_cvconformal", "F6m_published_cvconformal")})
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("n_folds_converged", "primary_A_hier_vs_refit_mae", "primary_B_F1b_minus_F4_is90")},
                     indent=1, default=str), flush=True)


if __name__ == "__main__":
    {"emulator": train_emulator, "emulator_v2": train_emulator_v2, "validate": validate, "lobo": lobo}[sys.argv[1]]()
