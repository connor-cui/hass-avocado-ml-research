"""Study 2c SECONDARY checks, declared in protocol_2c_amendment_1.json (hashed and pushed before training).
AI-written (Claude).  Run after study2c_test.py:  python study2c_secondary.py -> results_study2c/secondary.json
Nothing here changes the primary endpoint (A, B) of protocol_2c.json.

S1 design-neighbourhood counts   S2 design-stratified SBC at each exact Eaks design
S3 mask-range check (+ forecast from the first 4 readings)   S4 OOD / misspecification scores
S5 C2ST and scaled gaps vs the exact-ODE MCMC reference      S6 failed-simulation causes (incl. work cap)
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import torch

import barrels as B
import design_sim as DS
import simbank_2c as SB
import study2b_mdn as S2B
import study2c_train as T2

OUT = B.HERE / "results_study2c"
SEED = 20261207
NG = DS.NG
LOG_ZERO_GAS = np.log10(0.01) / 2.0


def load_net():
    tr = json.loads((OUT / "train.json").read_text(encoding="utf-8"))
    w = OUT / "mdn_2c.pt"
    assert hashlib.sha256(w.read_bytes()).hexdigest() == tr["weights_sha256"], "weights changed since freeze"
    net = T2.MDN2c()
    net.load_state_dict(torch.load(w))
    net.eval()
    return net


def decode(dv):
    """Inverse of design_sim.design_vector for an (n, NG+4) array."""
    T = dv[:, NG] * 6 + 12
    has = dv[:, NG + 1] > 0.5
    Tpre = np.where(has, dv[:, NG + 2] * 5 + 5, np.nan)
    return dict(zero_gas=np.all(np.isclose(dv[:, :NG], LOG_ZERO_GAS, atol=1e-4), axis=1),
                T=T, has=has, Tpre=Tpre, dpre=dv[:, NG + 3] * 30)


def s1_neighbourhood(train_design, des):
    """Training simulations with zero chamber gas, |T - T*| <= 1.5 C, the same pre-storage indicator and,
    if pre-stored, |Tpre - Tpre*| <= 1.5 C and |dpre - dpre*| <= 4 d."""
    z = decode(train_design)
    has = des["dpre"] > 0
    m = z["zero_gas"] & (np.abs(z["T"] - des["T_C"]) <= 1.5) & (z["has"] == has)
    if has:
        m &= (np.abs(z["Tpre"] - des["Tpre_C"]) <= 1.5) & (np.abs(z["dpre"] - des["dpre"]) <= 4)
    return dict(n_neighbours=int(m.sum()), n_train=int(len(train_design)))


def prior_predictive(des, n, seed):
    rng = np.random.default_rng(seed)
    th = B.PUBLISHED_THETA[None, :] + np.clip(rng.standard_normal((n, 4)), -3, 3)
    keep, Y = [], []
    for i in range(n):
        try:
            e = DS.simulate_design(th[i], des)
        except Exception:
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            keep.append(i)
            Y.append(DS.grid_logeff(des["days"], e))
    return th[keep].astype(np.float32), np.array(Y, np.float32)


def s2_stratified_sbc(net, des, th, Y):
    dv = np.repeat(DS.design_vector(des)[None, :].astype(np.float32), len(th), 0)
    return T2.sbc(net, th, dv, Y)


def s3_mask(des):
    d = np.asarray(des["days"])
    return dict(first_day=float(d.min()), last_day=float(d.max()), n_readings=int(len(d)),
                inside_training_mask=bool(d.min() <= 4 and 5 <= d.max() <= 25 and 4 <= len(d) <= 12),
                first3_forecast_inside_mask=False)          # 3 readings < training minimum of 4


def forecast(net, des, eff, k, seed):
    d = des["days"]
    x = DS.features(DS.grid_logeff(d[:k], eff[:k])[None, :], DS.design_vector(dict(des, days=d[:k]))[None, :],
                    noise=False)
    post = S2B.samples(net, x, 4000, seed=seed)[0]
    rng = np.random.default_rng(5)
    sims = []
    for th in post[rng.choice(len(post), 200, replace=False)]:
        try:
            sims.append(DS.simulate_design(th, des, days=d[k:]))
        except Exception:
            pass
    fc = np.median(np.log(np.array(sims) + B.OFFSET), 0)
    pub = np.log(DS.simulate_design(B.PUBLISHED_THETA, des, days=d[k:]) + B.OFFSET)
    obs = np.log(eff[k:] + B.OFFSET)
    return dict(n_conditioned=k, n_scored=int(len(obs)), npe_mae_log=float(np.mean(np.abs(fc - obs))),
                published_mae_log=float(np.mean(np.abs(pub - obs))))


def s4_ood(des, eff, Y, post, k=10, sigma=0.3, seed=0):
    """(a) prior-predictive kNN percentile at the exact design: observed curve's mean distance to its k nearest
    noisy prior-predictive curves, against the leave-one-out distribution of the same statistic.
    (b) posterior-predictive residual SD (NPE posterior, 200 draws, median prediction) vs the training noise
    range 0.1-0.5; flagged above 0.5."""
    rng = np.random.default_rng(seed)
    idx = np.rint(des["days"]).astype(int)
    P = Y[:, idx] + sigma * rng.standard_normal((len(Y), len(idx)))
    obs = np.log(eff + B.OFFSET)
    D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    loo = np.sort(D, 1)[:, :k].mean(1)
    stat = np.sort(np.sqrt(((P - obs) ** 2).sum(-1)))[:k].mean()
    pct = float((loo < stat).mean())
    sims = []
    for th in post[rng.choice(len(post), 200, replace=False)]:
        try:
            sims.append(DS.simulate_design(th, des))
        except Exception:
            pass
    med = np.median(np.log(np.array(sims) + B.OFFSET), 0)
    rsd = float(np.sqrt(np.mean((obs - med) ** 2)))
    return dict(prior_predictive_knn_percentile=pct, ood_flag=bool(pct > 0.99),
                posterior_predictive_residual_sd=rsd, misfit_flag=bool(rsd > 0.5))


def c2st(a, b, folds=5, seed=0):
    """Classifier two-sample test: 5-fold accuracy of a small MLP separating a from b (0.5 = indistinguishable)."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    X = np.vstack([a, b]).astype(np.float32)
    X = (X - X.mean(0)) / X.std(0)
    y = np.r_[np.zeros(len(a)), np.ones(len(b))].astype(np.float32)
    perm = rng.permutation(len(X))
    accs = []
    for f in range(folds):
        te = perm[f::folds]
        tr = np.setdiff1d(perm, te)
        net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.ReLU(), torch.nn.Linear(64, 64),
                                  torch.nn.ReLU(), torch.nn.Linear(64, 1))
        opt = torch.optim.Adam(net.parameters(), lr=3e-3)
        xt, yt = torch.as_tensor(X[tr]), torch.as_tensor(y[tr])
        for _ in range(300):
            opt.zero_grad()
            loss = torch.nn.functional.binary_cross_entropy_with_logits(net(xt)[:, 0], yt)
            loss.backward()
            opt.step()
        with torch.no_grad():
            p = net(torch.as_tensor(X[te]))[:, 0].numpy() > 0
        accs.append(float((p == (y[te] > 0.5)).mean()))
    return float(np.mean(accs))


def s5_reference(sid, post):
    z = np.load(OUT / "mcmc_draws.npz")
    ref = np.concatenate([z[k].reshape(-1, 5)[:, :4] for k in z.files if k.startswith(sid)])
    rng = np.random.default_rng(SEED)
    ref = ref[rng.choice(len(ref), min(4000, len(ref)), replace=False)]
    npe = post[rng.choice(len(post), len(ref), replace=False)]
    qr, qn = np.quantile(ref, [0.05, 0.5, 0.95], 0), np.quantile(npe, [0.05, 0.5, 0.95], 0)
    return dict(c2st_accuracy=c2st(npe, ref),
                median_gap_over_ref_sd=(np.abs(qn[1] - qr[1]) / ref.std(0)).tolist(),
                width90_ratio_npe_over_ref=((qn[2] - qn[0]) / (qr[2] - qr[0])).tolist())


def s6_failures():
    """Re-generate each chunk's designs (same rng order as simbank_2c.work) and re-run only failed indices."""
    cap = other = nonfinite = 0
    for k in range(SB.N_SIMS // SB.CHUNK):
        ok = np.load(SB.ART / "simbank_2c_chunks" / f"{k:03d}.npz")["ok"]
        rng = np.random.default_rng([SB.SEED, k])
        th = B.PUBLISHED_THETA[None, :] + np.clip(rng.standard_normal((SB.CHUNK, 4)), -3, 3)
        for i in range(SB.CHUNK):
            des = DS.random_design(rng)
            if ok[i]:
                continue
            try:
                e = DS.simulate_design(th[i], des)
                nonfinite += 1 if not (np.all(np.isfinite(e)) and np.all(e >= 0)) else 0
            except DS.SolverBudgetExceeded:
                cap += 1
            except Exception:
                other += 1
    return dict(work_cap=cap, other_solver_failure=other, nonfinite_or_negative=nonfinite,
                total_failed=cap + other + nonfinite)


def main():
    net = load_net()
    bank = np.load(B.HERE / "artifacts" / "simbank_2c.npz")
    train_design = bank["design"][T2.N_TEST:]
    eaks = DS.eaks_designs()
    res = dict(amendment="protocol_2c_amendment_1.json", series={})
    for j, (sid, it) in enumerate(eaks.items()):
        des, eff = it["design"], it["efflux"]
        th, Y = prior_predictive(des, 500, [SEED, j])
        post = S2B.samples(net, DS.features(DS.grid_logeff(des["days"], eff)[None, :],
                                            DS.design_vector(des)[None, :], noise=False), 4000, seed=1)[0]
        r = dict(label=it["label"], S1=s1_neighbourhood(train_design, des), S2=s2_stratified_sbc(net, des, th, Y),
                 S3=s3_mask(des), S4=s4_ood(des, eff, Y, post))
        r["S2"]["n_prior_draws_simulated_ok_of_500"] = int(len(th))
        r["S3"]["forecast_from_4"] = forecast(net, des, eff, 4, seed=2) if len(eff) >= 6 else None
        r["S5"] = s5_reference(sid, post)
        res["series"][sid] = r
        (OUT / "secondary.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(sid, "done", flush=True)
    res["S6_failed_simulations"] = s6_failures()
    (OUT / "secondary.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["S6_failed_simulations"]))


if __name__ == "__main__":
    main()
