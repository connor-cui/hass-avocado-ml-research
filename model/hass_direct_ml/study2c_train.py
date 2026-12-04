"""Study 2c step 1 (protocol_2c.json): train the design-conditioned bounded mixture-density NPE on
artifacts/simbank_2c.npz, check SBC on the 2,000 held-out simulations, save and hash the frozen weights.
Does not read any real data.  python study2c_train.py -> results_study2c/{mdn_2c.pt, train.json}
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import torch

import barrels as B
import design_sim as DS
import study2b_mdn as S2B

torch.set_num_threads(6)
OUT = B.HERE / "results_study2c"
SEED, N_TEST, D = 20261205, 2000, 4


class MDN2c(S2B.MDN):
    def __init__(self, width=256):
        super().__init__(width)
        self.body[0] = torch.nn.Linear(DS.N_FEAT, width)


def train(net, theta, design, logeff, epochs=40, batch=512):
    rng = np.random.default_rng(SEED)
    n = len(theta)
    val = rng.permutation(n)[: n // 20]
    tr = np.setdiff1d(np.arange(n), val)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    tz = torch.as_tensor(theta - B.PUBLISHED_THETA, dtype=torch.float32)
    best, best_state, log = np.inf, None, []
    for ep in range(epochs):
        x = torch.as_tensor(DS.features(logeff[tr], design[tr], rng))
        perm = torch.randperm(len(tr))
        ttr = tz[tr]
        net.train()
        for i in range(0, len(tr), batch):
            j = perm[i:i + batch]
            opt.zero_grad()
            loss = net.nll(x[j], ttr[j])
            loss.backward()
            opt.step()
        sched.step()
        net.eval()
        with torch.no_grad():
            v = float(net.nll(torch.as_tensor(DS.features(logeff[val], design[val], rng)), tz[val]))
        log.append(v)
        if v < best:
            best, best_state = v, {k: t.clone() for k, t in net.state_dict().items()}
        print(f"epoch {ep + 1}: val NLL {v:.3f}", flush=True)
    net.load_state_dict(best_state)
    return best, log


def sbc(net, theta, design, logeff):
    rng = np.random.default_rng(SEED + 1)
    x = DS.features(logeff, design, rng)
    s = S2B.samples(net, x, 199, seed=3)
    ranks = (s < theta[:, None, :]).sum(1)
    cover = {}
    for lev in (0.5, 0.8, 0.95):
        lo, hi = np.quantile(s, (1 - lev) / 2, axis=1), np.quantile(s, 1 - (1 - lev) / 2, axis=1)
        cover[str(lev)] = ((lo <= theta) & (theta <= hi)).mean(0).tolist()
    chi = []
    for d in range(D):
        h = np.bincount(ranks[:, d] // 20, minlength=10)[:10]
        e = len(ranks) / 10
        chi.append(float(((h - e) ** 2 / e).sum()))
    return dict(coverage=cover, rank_chi2_10bins=chi, chi2_95pct_critical=16.92,
                criterion_A_ok=bool(all(abs(c - float(l)) <= 0.05 for l, cs in cover.items() for c in cs)))


def main():
    OUT.mkdir(exist_ok=True)
    bank = np.load(B.HERE / "artifacts" / "simbank_2c.npz")
    theta, design, logeff = bank["theta"], bank["design"], bank["logeff"]
    torch.manual_seed(SEED)
    net = MDN2c()
    best, log = train(net, theta[N_TEST:], design[N_TEST:], logeff[N_TEST:])
    path = OUT / "mdn_2c.pt"
    torch.save(net.state_dict(), path)
    net.eval()
    res = dict(n_bank=int(len(theta)), val_nll_best=best, val_nll_by_epoch=log,
               sbc=sbc(net, theta[:N_TEST], design[:N_TEST], logeff[:N_TEST]),
               weights_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (OUT / "train.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["sbc"], indent=1), res["weights_sha256"])


if __name__ == "__main__":
    main()
