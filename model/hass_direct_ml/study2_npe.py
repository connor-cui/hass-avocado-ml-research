"""Study 2 (protocol.json): neural posterior estimation (amortised simulation-based inference) for the
Gwanpua ethylene parameters of a Hass barrel.  python study2_npe.py  (needs artifacts/simbank.npz)

Network: (log-efflux on the 0-25 day grid, mask, temperature, barrel one-hot) -> Gaussian posterior over
theta (mean + Cholesky factor), trained by maximum likelihood on simulations with lognormal noise
sigma ~ U(0.1, 0.5) added on the fly. Checks: SBC on 1,000 held-out simulations; exact-ODE MCMC on two
real barrels; posterior predictive for every real barrel.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
import torch

import barrels as B

sys.path.insert(0, str(B.ROOT / "model" / "hass_multistate"))
from ms import stretch_sampler, split_rhat  # noqa: E402  (tested ensemble sampler)

torch.set_num_threads(6)
OUT = B.HERE / "results_study2"
SEED = 20261203
NB, NG, D = len(B.BARRELS), len(B.GRID_DAYS), 4


class NPE(torch.nn.Module):
    def __init__(self, width=256):
        super().__init__()
        self.body = torch.nn.Sequential(torch.nn.Linear(2 * NG + 1 + NB, width), torch.nn.GELU(),
                                        torch.nn.Linear(width, width), torch.nn.GELU(),
                                        torch.nn.Linear(width, width), torch.nn.GELU())
        self.mu = torch.nn.Linear(width, D)
        self.tri = torch.nn.Linear(width, D * (D + 1) // 2)
        self.ti = torch.tril_indices(D, D)

    def forward(self, x):
        h = self.body(x)
        mu = self.mu(h)
        L = torch.zeros(x.shape[0], D, D)
        L[:, self.ti[0], self.ti[1]] = self.tri(h)
        diag = torch.nn.functional.softplus(torch.diagonal(L, dim1=1, dim2=2)) + 1e-3
        L = L.tril(-1) + torch.diag_embed(diag)
        return mu, L                                   # precision-free: covariance = L L^T

    def nll(self, x, theta):
        mu, L = self(x)
        dist = torch.distributions.MultivariateNormal(mu, scale_tril=L)
        return -dist.log_prob(theta).mean()


def features(logeff, barrel, T_C, rng=None, noise=True):
    """logeff: (n, NG) with NaN off-sample; returns network inputs with observation noise added."""
    mask = ~np.isnan(logeff)
    y = np.nan_to_num(logeff)
    if noise:
        sig = rng.uniform(0.1, 0.5, (len(y), 1))
        y = np.where(mask, y + sig * rng.standard_normal(y.shape), 0.0)
    oh = np.eye(NB)[barrel]
    return np.hstack([y, mask, ((T_C - 12.0) / 6.0)[:, None], oh]).astype(np.float32)


def standardise(theta):
    return (theta - B.PUBLISHED_THETA) / 1.0


def train(net, theta, logeff, barrel, Tb, epochs=40, batch=512):
    rng = np.random.default_rng(SEED)
    n = len(theta)
    val = rng.permutation(n)[: n // 20]
    tr = np.setdiff1d(np.arange(n), val)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    tz = torch.as_tensor(standardise(theta), dtype=torch.float32)
    best, best_state = np.inf, None
    for ep in range(epochs):
        x = torch.as_tensor(features(logeff[tr], barrel[tr], Tb[tr], rng))
        perm = torch.randperm(len(tr))
        net.train()
        for i in range(0, len(tr), batch):
            j = perm[i:i + batch]
            opt.zero_grad()
            loss = net.nll(x[j], tz[tr][j])
            loss.backward()
            opt.step()
        sched.step()
        net.eval()
        with torch.no_grad():
            v = float(net.nll(torch.as_tensor(features(logeff[val], barrel[val], Tb[val], rng)), tz[val]))
        if v < best:
            best, best_state = v, {k: t.clone() for k, t in net.state_dict().items()}
        print(f"epoch {ep + 1}: val NLL {v:.3f}", flush=True)
    net.load_state_dict(best_state)
    return best


def posterior_samples(net, x, n=1000, seed=0):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        mu, L = net(torch.as_tensor(x))
        z = torch.randn(x.shape[0], n, D, generator=g)
        s = mu[:, None, :] + torch.einsum("bij,bnj->bni", L, z)
    return s.numpy() + B.PUBLISHED_THETA


def sbc(net, theta, logeff, barrel, Tb, n=1000):
    rng = np.random.default_rng(SEED + 1)
    x = features(logeff, barrel, Tb, rng)
    s = posterior_samples(net, x, n=200)
    ranks = (s < theta[:, None, :]).sum(1)                       # (n, D) in 0..200
    cover = {}
    for lev in (0.5, 0.8, 0.95):
        lo, hi = np.quantile(s, (1 - lev) / 2, axis=1), np.quantile(s, 1 - (1 - lev) / 2, axis=1)
        cover[str(lev)] = ((lo <= theta) & (theta <= hi)).mean(0).tolist()
    # rank uniformity: chi-square over 10 bins
    chi = []
    for d in range(D):
        h, _ = np.histogram(ranks[:, d], bins=10, range=(0, 201))
        e = len(ranks) / 10
        chi.append(float(((h - e) ** 2 / e).sum()))
    return dict(coverage=cover, rank_chi2_10bins=chi, chi2_95pct_critical=16.92)


def real_inputs(bars):
    xs = []
    for i, b in enumerate(bars):
        y, m = B.on_grid(b["days"], np.log(b["efflux"] + B.OFFSET))
        xs.append(np.r_[y, m, (b["T_C"] - 12.0) / 6.0, np.eye(NB)[i]].astype(np.float32))
    return np.vstack(xs)


def mcmc_exact(bar, seed):
    """Exact-ODE posterior: same prior (N(published, 1) truncated at 3 SD), sigma ~ U(0.1, 0.5)."""
    ly = np.log(bar["efflux"] + B.OFFSET)

    def logp(z):
        th, s = z[:4], z[4]
        if np.any(np.abs(th - B.PUBLISHED_THETA) > 3) or not (0.1 < s < 0.5):
            return -np.inf
        try:
            pred = np.log(B.simulate(th, bar) + B.OFFSET)
        except Exception:
            return -np.inf
        return float(-0.5 * np.sum((th - B.PUBLISHED_THETA) ** 2) - len(ly) * math.log(s)
                     - 0.5 * np.sum((ly - pred) ** 2) / s ** 2)

    x0 = np.r_[B.PUBLISHED_THETA, 0.3]
    chain, acc = stretch_sampler(logp, x0, n_walkers=24, steps=2500, burn=1000, seed=seed,
                                 scale=np.r_[np.full(4, 0.3), 0.05])
    flat = chain.reshape(-1, 5)
    return flat[:, :4], float(acc), float(np.nanmax(split_rhat(chain)))


def main():
    OUT.mkdir(exist_ok=True)
    bank = np.load(B.HERE / "artifacts" / "simbank.npz")
    theta, barrel, logeff = bank["theta"], bank["barrel"], bank["logeff"]
    bars = B.load()
    Tb_all = np.array([bars[b]["T_C"] for b in barrel], np.float32)
    n_test = 1000
    torch.manual_seed(SEED)
    net = NPE()
    best = train(net, theta[n_test:], logeff[n_test:], barrel[n_test:], Tb_all[n_test:])
    torch.save(net.state_dict(), OUT / "npe.pt")
    res = dict(val_nll=best, sbc=sbc(net, theta[:n_test], logeff[:n_test], barrel[:n_test], Tb_all[:n_test]))
    xr = real_inputs(bars)
    post = posterior_samples(net, xr, n=4000, seed=1)
    names = ["log_Vmax", "log_kdiff_ref", "log_kclim_ref", "logit_fclim0"]
    res["real_barrels"] = {}
    for i, b in enumerate(bars):
        q = np.quantile(post[i], [0.05, 0.5, 0.95], axis=0)
        draws = post[i][np.random.default_rng(2).choice(4000, 200, replace=False)]
        preds = []
        for th in draws:
            try:
                preds.append(B.simulate(th, b))
            except Exception:
                pass
        preds = np.array(preds)
        res["real_barrels"][b["barrel"]] = dict(
            q05=q[0].tolist(), median=q[1].tolist(), q95=q[2].tolist(),
            post_pred_median=np.median(preds, 0).tolist(), observed=b["efflux"].tolist(),
            post_pred_mae=float(np.mean(np.abs(np.median(preds, 0) - b["efflux"]))),
            published_mae=float(np.mean(np.abs(B.simulate(B.PUBLISHED_THETA, b) - b["efflux"]))))
    import time
    res["timing_ms_per_barrel_posterior"] = None
    t0 = time.time()
    posterior_samples(net, xr, n=4000)
    res["timing_ms_per_barrel_posterior"] = (time.time() - t0) / len(xr) * 1000
    res["mcmc_comparison"] = {}
    for i in (1, 4):                                              # T02 (20 C, 1 uL/L), T05 (10 C, 1 uL/L)
        t0 = time.time()
        flat, acc, rh = mcmc_exact(bars[i], SEED + i)
        qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
        qn = np.quantile(post[i], [0.05, 0.5, 0.95], axis=0)
        overlap = [bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(D)]
        res["mcmc_comparison"][bars[i]["barrel"]] = dict(
            mcmc_q05_med_q95=qm.tolist(), npe_q05_med_q95=qn.tolist(),
            median_abs_diff=np.abs(qm[1] - qn[1]).tolist(), intervals_overlap=overlap,
            mcmc_acceptance=acc, mcmc_rhat_max=rh, mcmc_seconds=time.time() - t0)
    cov = res["sbc"]["coverage"]
    sbc_ok = all(abs(c - float(l)) <= 0.05 for l, cs in cov.items() for c in cs)
    mc_ok = all(all(v["intervals_overlap"]) and max(v["median_abs_diff"]) <= 0.3 for v in res["mcmc_comparison"].values())
    res["success_criterion"] = dict(sbc_coverage_ok=bool(sbc_ok), mcmc_agreement_ok=bool(mc_ok), success=bool(sbc_ok and mc_ok))
    res["parameter_names"] = names
    (OUT / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("sbc", "success_criterion", "timing_ms_per_barrel_posterior")}, indent=1))


if __name__ == "__main__":
    main()
