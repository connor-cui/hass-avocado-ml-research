"""Study 3 (protocol.json): neural emulator + hierarchical Bayesian calibration of the Gwanpua ethylene
model across Hass barrels, leave-one-barrel-out (LOBO).  python study3_hier.py  (needs artifacts/simbank.npz)
"""
from __future__ import annotations

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from scipy.optimize import least_squares

import barrels as B

OUT = B.HERE / "results_study3"
SEED = 20261204
NB, NG = len(B.BARRELS), len(B.GRID_DAYS)


class Emulator(torch.nn.Module):
    def __init__(self, width=256):
        super().__init__()
        self.f = torch.nn.Sequential(torch.nn.Linear(4 + NB, width), torch.nn.GELU(), torch.nn.Linear(width, width),
                                     torch.nn.GELU(), torch.nn.Linear(width, width), torch.nn.GELU(),
                                     torch.nn.Linear(width, NG))

    def forward(self, theta, onehot):
        return self.f(torch.cat([theta - torch.as_tensor(B.PUBLISHED_THETA, dtype=torch.float32), onehot], -1))


def train_emulator(reuse=True):
    """Train (or, after the 2 Dec resource-only rerun, reload the already-trained weights) and test."""
    torch.manual_seed(SEED)
    bank = np.load(B.HERE / "artifacts" / "simbank.npz")
    th, bi, y = bank["theta"], bank["barrel"], bank["logeff"]
    mask = ~np.isnan(y)
    n = len(th)
    test = np.arange(n) < 5000
    em = Emulator()
    if reuse and (OUT / "emulator.pt").exists():
        em.load_state_dict(torch.load(OUT / "emulator.pt"))
        em.eval()
        return em, _test_report(em, th, bi, y, mask, test, reused=True)
    opt = torch.optim.Adam(em.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, 60)
    T = torch.as_tensor(th)
    O = torch.as_tensor(np.eye(NB, dtype=np.float32)[bi])
    Y = torch.as_tensor(np.nan_to_num(y))
    Mk = torch.as_tensor(mask.astype(np.float32))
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
    return em, _test_report(em, th, bi, y, mask, test, reused=False)


def _test_report(em, th, bi, y, mask, test, reused):
    T = torch.as_tensor(th)
    O = torch.as_tensor(np.eye(NB, dtype=np.float32)[bi])
    with torch.no_grad():
        te = np.flatnonzero(test)
        pred = em(T[te], O[te]).numpy()
    err = (pred - np.nan_to_num(y[te]))[mask[te]]
    peak = np.exp(np.nanmax(y[te], 1)) - B.OFFSET
    real = (peak >= 0.01) & (peak <= 2.0)
    err_real = (pred - np.nan_to_num(y[te]))[real][mask[te][real]]
    rep = dict(rmse_all=float(np.sqrt(np.mean(err ** 2))), rmse_realistic=float(np.sqrt(np.mean(err_real ** 2))),
               n_test=int(len(te)), n_realistic=int(real.sum()), passes=bool(np.sqrt(np.mean(err_real ** 2)) < 0.05),
               reused_saved_weights=reused)
    return rep


def gibbs(em, obs, iters=20000, burn=5000, chains=4, seed=0, thin=10):
    """Hierarchical posterior over (theta_b, mu, tau, sigma) for the barrels in `obs` (list of (idx, days, logy))."""
    rng = np.random.default_rng(seed)
    S = len(obs)
    onehot = torch.as_tensor(np.eye(NB, dtype=np.float32)[[o[0] for o in obs]])
    days_idx = [np.rint(o[1]).astype(int) for o in obs]
    ly = [o[2] for o in obs]

    def loglik(theta, sigma):            # theta: (C, S, 4); sigma: (C,)
        with torch.no_grad():
            p = em(torch.as_tensor(theta.reshape(-1, 4), dtype=torch.float32),
                   onehot.repeat(theta.shape[0], 1)).numpy().reshape(theta.shape[0], S, NG)
        ll = np.zeros((theta.shape[0], S))
        for s in range(S):
            r = ly[s][None, :] - p[:, s, days_idx[s]]
            ll[:, s] = -0.5 * np.sum(r ** 2, 1) / sigma[:, None][:, 0] ** 2 - len(ly[s]) * np.log(sigma)
        return ll

    th = np.repeat(B.PUBLISHED_THETA[None, None, :], chains, 0).repeat(S, 1) + rng.normal(0, 0.3, (chains, S, 4))
    mu = th.mean(1)
    tau = np.full((chains, 4), 0.5)
    sigma = np.full(chains, 0.3)
    ll = loglik(th, sigma)
    step = np.full((chains, S), 0.2)
    keep = []
    for it in range(iters):
        prop = th + step[..., None] * rng.standard_normal(th.shape)
        ok = np.all(np.abs(prop - B.PUBLISHED_THETA) <= 4, -1)
        lln = loglik(np.where(ok[..., None], prop, th), sigma)
        lp = -0.5 * np.sum(((prop - mu[:, None]) / tau[:, None]) ** 2, -1)
        lo = -0.5 * np.sum(((th - mu[:, None]) / tau[:, None]) ** 2, -1)
        acc = ok & (np.log(rng.random((chains, S))) < lln + lp - ll - lo)
        th = np.where(acc[..., None], prop, th)
        ll = np.where(acc, lln, ll)
        if it < burn:
            step *= np.exp((acc - 0.3) / math.sqrt(1 + it / 50))
        prec = 1.0 + S / tau ** 2
        mean = (B.PUBLISHED_THETA + th.sum(1) / tau ** 2) / prec
        mu = mean + rng.standard_normal((chains, 4)) / np.sqrt(prec)
        ss = ((th - mu[:, None]) ** 2).sum(1)
        lt = np.log(tau)
        ltn = lt + 0.3 * rng.standard_normal((chains, 4))
        f = lambda l: -S * l - ss / (2 * np.exp(2 * l)) - np.exp(2 * l) / 2 + l
        tau = np.where(np.log(rng.random((chains, 4))) < f(ltn) - f(lt), np.exp(ltn), tau)
        sn = sigma * np.exp(0.1 * rng.standard_normal(chains))
        lls = loglik(th, sn)
        lpri = lambda s: -0.5 * (s / 0.5) ** 2 + np.log(s)
        a2 = np.log(rng.random(chains)) < lls.sum(1) + lpri(sn) - ll.sum(1) - lpri(sigma)
        sigma = np.where(a2, sn, sigma)
        ll = np.where(a2[:, None], lls, ll)
        if it >= burn and (it - burn) % thin == 0:
            keep.append(np.concatenate([mu, np.log(tau), np.log(sigma)[:, None]], 1))
    chain = np.array(keep)                                     # (T, C, 9)
    Tn = chain.shape[0] // 2
    parts = np.concatenate([chain[:Tn], chain[Tn:2 * Tn]], 1)
    W = parts.var(0, ddof=1).mean(0)
    Bv = Tn * parts.mean(0).var(0, ddof=1)
    rhat = np.sqrt(((Tn - 1) / Tn * W + Bv / Tn) / W)
    return chain.reshape(-1, 9), float(np.max(rhat))


def shared_refit(train_bars, seed=0):
    """Fair baseline: one theta for all training barrels, least squares on log efflux, exact ODE, 4 starts."""
    rng = np.random.default_rng(seed)

    def resid(th):
        out = []
        for b in train_bars:
            try:
                out.append(np.log(B.simulate(th, b) + B.OFFSET) - np.log(b["efflux"] + B.OFFSET))
            except Exception:
                out.append(np.full(len(b["days"]), 10.0))
        return np.concatenate(out)

    best = None
    for k in range(4):
        x0 = B.PUBLISHED_THETA + (rng.normal(0, 0.5, 4) if k else 0)
        r = least_squares(resid, x0, bounds=(B.PUBLISHED_THETA - 3, B.PUBLISHED_THETA + 3), max_nfev=200)
        if best is None or r.cost < best.cost:
            best = r
    return best.x


def lobo_fold(h):
    torch.set_num_threads(1)
    bars = B.load()
    em = Emulator()
    em.load_state_dict(torch.load(OUT / "emulator.pt"))
    em.eval()
    train = [i for i in range(NB) if i != h]
    obs = [(i, bars[i]["days"], np.log(bars[i]["efflux"] + B.OFFSET)) for i in train]
    t0 = time.time()
    flat, rhat = gibbs(em, obs, seed=SEED + h)
    rng = np.random.default_rng(SEED + 100 + h)
    draws = flat[rng.choice(len(flat), 300, replace=False)]
    mu, tau, sig = draws[:, :4], np.exp(draws[:, 4:8]), np.exp(draws[:, 8])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    hb = bars[h]
    sims, keep = [], []
    for j, th in enumerate(theta_new):
        try:
            sims.append(B.simulate(th, hb))
            keep.append(j)
        except Exception:
            pass
    sims = np.array(sims)
    obs_h = hb["efflux"]
    pop_pred = np.median(sims, 0)
    # secondary: condition on the first 2 readings by importance weights (exact ODE, sigma per draw)
    ly2 = np.log(obs_h[:2] + B.OFFSET)
    lw = np.array([-0.5 * np.sum((ly2 - np.log(s[:2] + B.OFFSET)) ** 2) / sig[k] ** 2 - 2 * np.log(sig[k])
                   for s, k in zip(sims, keep)])
    w = np.exp(lw - lw.max())
    w /= w.sum()
    order = np.argsort(sims[:, 2:], axis=0)
    k2_pred = np.array([np.interp(0.5, np.cumsum(w[order[:, c]]), sims[order[:, c], 2 + c]) for c in range(sims.shape[1] - 2)])
    th_ref = shared_refit([bars[i] for i in train], seed=h)
    ref_pred = B.simulate(th_ref, hb)
    pub_pred = B.simulate(B.PUBLISHED_THETA, hb)
    return dict(barrel=hb["barrel"], rhat=rhat, seconds=time.time() - t0, ess_k2=float(1 / np.sum(w ** 2)),
                mae_hier_pop=float(np.mean(np.abs(pop_pred - obs_h))),
                mae_refit=float(np.mean(np.abs(ref_pred - obs_h))),
                mae_published=float(np.mean(np.abs(pub_pred - obs_h))),
                mae_hier_k2=float(np.mean(np.abs(k2_pred - obs_h[2:]))),
                mae_refit_after2=float(np.mean(np.abs(ref_pred[2:] - obs_h[2:]))),
                theta_refit=th_ref.tolist())


def main():
    OUT.mkdir(exist_ok=True)
    em, rep = train_emulator()
    print("emulator", rep, flush=True)
    del em                                           # workers reload the weights; free memory first
    import gc, os
    gc.collect()
    with ProcessPoolExecutor(max_workers=int(os.environ.get("STUDY3_WORKERS", "2"))) as ex:
        folds = list(ex.map(lobo_fold, range(NB)))
    import pandas as pd
    df = pd.DataFrame(folds)
    df.to_csv(OUT / "lobo.csv", index=False)
    d = df.mae_hier_pop - df.mae_refit
    res = dict(emulator=rep, lobo_mean={c: float(df[c].mean()) for c in df.columns if c.startswith("mae")},
               rhat_max=float(df.rhat.max()), hier_minus_refit=float(d.mean()), barrels_hier_better=int((d < 0).sum()),
               success=bool(d.mean() <= -0.01 and (d < 0).sum() > len(d) / 2))
    (OUT / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
