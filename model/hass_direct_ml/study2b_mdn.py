"""Study 2b (protocol_2b.json, hash in prerun_hashes_2b.json): bounded mixture-density NPE.

Identical to study2_npe.py (inputs, bank, split, noise, optimiser, epochs, seed) except the posterior family:
u = atanh((theta - published)/3.05), posterior over u = mixture of 8 full-covariance Gaussians.
python study2b_mdn.py -> results_study2b/results.json
"""
from __future__ import annotations

import json
import time

import numpy as np
import torch

import barrels as B
import study2_npe as S2

OUT = B.HERE / "results_study2b"
K, BOUND = 8, 3.05
D = S2.D


def to_u(dtheta):
    return torch.atanh(torch.clamp(dtheta / BOUND, -0.999999, 0.999999))


class MDN(torch.nn.Module):
    def __init__(self, width=256):
        super().__init__()
        nin = 2 * S2.NG + 1 + S2.NB
        self.body = torch.nn.Sequential(torch.nn.Linear(nin, width), torch.nn.GELU(),
                                        torch.nn.Linear(width, width), torch.nn.GELU(),
                                        torch.nn.Linear(width, width), torch.nn.GELU())
        self.logit = torch.nn.Linear(width, K)
        self.mu = torch.nn.Linear(width, K * D)
        self.tri = torch.nn.Linear(width, K * D * (D + 1) // 2)
        self.ti = torch.tril_indices(D, D)

    def dist(self, x):
        h = self.body(x)
        n = x.shape[0]
        L = torch.zeros(n, K, D, D)
        L[:, :, self.ti[0], self.ti[1]] = self.tri(h).view(n, K, -1)
        diag = torch.nn.functional.softplus(torch.diagonal(L, dim1=2, dim2=3)) + 1e-3
        L = L.tril(-1) + torch.diag_embed(diag)
        comp = torch.distributions.MultivariateNormal(self.mu(h).view(n, K, D), scale_tril=L)
        return torch.distributions.MixtureSameFamily(torch.distributions.Categorical(logits=self.logit(h)), comp)

    def nll(self, x, dtheta):                 # dtheta = theta - published (S2.standardise); Jacobian is constant
        return -self.dist(x).log_prob(to_u(dtheta)).mean()


def samples(net, x, n, seed=0):
    torch.manual_seed(seed)
    with torch.no_grad():
        u = net.dist(torch.as_tensor(x)).sample((n,))          # (n, B, D)
    return (B.PUBLISHED_THETA + BOUND * np.tanh(u.numpy())).transpose(1, 0, 2)


def sbc(net, theta, logeff, barrel, Tb):
    rng = np.random.default_rng(S2.SEED + 1)
    x = S2.features(logeff, barrel, Tb, rng)
    s = samples(net, x, 199, seed=3)
    ranks = (s < theta[:, None, :]).sum(1)                     # 0..199
    cover = {}
    for lev in (0.5, 0.8, 0.95):
        lo, hi = np.quantile(s, (1 - lev) / 2, axis=1), np.quantile(s, 1 - (1 - lev) / 2, axis=1)
        cover[str(lev)] = ((lo <= theta) & (theta <= hi)).mean(0).tolist()
    chi = []
    for d in range(D):
        h = np.bincount(ranks[:, d] // 20, minlength=10)[:10]
        e = len(ranks) / 10
        chi.append(float(((h - e) ** 2 / e).sum()))
    return dict(coverage=cover, rank_chi2_10bins=chi, chi2_95pct_critical=16.92)


def main():
    OUT.mkdir(exist_ok=True)
    bank = np.load(B.HERE / "artifacts" / "simbank.npz")
    theta, barrel, logeff = bank["theta"], bank["barrel"], bank["logeff"]
    bars = B.load()
    Tb_all = np.array([bars[b]["T_C"] for b in barrel], np.float32)
    n_test = 1000
    torch.manual_seed(S2.SEED)
    net = MDN()
    best = S2.train(net, theta[n_test:], logeff[n_test:], barrel[n_test:], Tb_all[n_test:])
    torch.save(net.state_dict(), OUT / "mdn.pt")
    net.eval()
    res = dict(val_nll_u_space=best, sbc=sbc(net, theta[:n_test], logeff[:n_test], barrel[:n_test], Tb_all[:n_test]))
    xr = S2.real_inputs(bars)
    t0 = time.time()
    post = samples(net, xr, 4000, seed=1)
    res["timing_ms_per_barrel_posterior"] = (time.time() - t0) / len(xr) * 1000
    res["fraction_outside_support"] = float(np.mean(np.abs(post - B.PUBLISHED_THETA) > 3.0 + 1e-9))   # prior +/-3
    res["fraction_outside_transform_bound"] = float(np.mean(np.abs(post - B.PUBLISHED_THETA) >= BOUND))  # 0 by construction
    ref = json.loads((B.HERE / "results_study2" / "posthoc_mcmc.json").read_text(encoding="utf-8"))
    gauss = json.loads((B.HERE / "results_study2" / "results.json").read_text(encoding="utf-8"))
    res["real_barrels"] = {b["barrel"]: np.quantile(post[i], [0.05, 0.5, 0.95], axis=0).tolist() for i, b in enumerate(bars)}
    res["reference_comparison"] = {}
    for i in (1, 4):
        name = bars[i]["barrel"]
        qm = np.array(ref[name]["mcmc_q05_med_q95"])
        qn = np.quantile(post[i], [0.05, 0.5, 0.95], axis=0)
        qg = np.quantile(S2.posterior_samples(_gauss_net(), xr[i:i + 1], n=4000, seed=1)[0], [0.05, 0.5, 0.95], axis=0)
        res["reference_comparison"][name] = dict(
            ref_q05_med_q95=qm.tolist(), mdn_q05_med_q95=qn.tolist(),
            median_abs_diff=np.abs(qm[1] - qn[1]).tolist(),
            gaussian_npe_median_abs_diff=np.abs(qm[1] - qg[1]).tolist(),
            intervals_overlap=[bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(D)])
    cov = res["sbc"]["coverage"]
    sbc_ok = all(abs(c - float(l)) <= 0.05 for l, cs in cov.items() for c in cs)
    ref_ok = all(all(v["intervals_overlap"]) and max(v["median_abs_diff"]) <= 0.3 for v in res["reference_comparison"].values())
    res["success_criterion"] = dict(sbc_coverage_ok=bool(sbc_ok), reference_agreement_ok=bool(ref_ok),
                                    success=bool(sbc_ok and ref_ok),
                                    secondary_rank_chi2_all_below_critical=bool(max(res["sbc"]["rank_chi2_10bins"]) < 16.92))
    res["parameter_names"] = ["log_Vmax", "log_kdiff_ref", "log_kclim_ref", "logit_fclim0"]
    (OUT / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("sbc", "reference_comparison", "success_criterion",
                                         "fraction_outside_support", "timing_ms_per_barrel_posterior")}, indent=1))


_G = None


def _gauss_net():
    global _G
    if _G is None:
        _G = S2.NPE()
        _G.load_state_dict(torch.load(B.HERE / "results_study2" / "npe.pt"))
        _G.eval()
    return _G


if __name__ == "__main__":
    main()
