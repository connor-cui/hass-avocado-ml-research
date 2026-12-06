"""P0 scorecard on Study 3's leave-one-barrel-out forecasts (protocol_P0_scorecard.json, hashed and pushed in e7f93e7
before this ran).  AI-written (Claude).  POST HOC: Study 3's point MAEs were already known.
python p0_scorecard.py -> results_P0/scorecard.json  (per-fold caches in results_P0/fold_XX.npz; resumable)
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import optimize, special, stats

import barrels as B

OUT = B.HERE / "results_P0"
NB = len(B.BARRELS)
BOOT_SEED = 20261209


# --- shared helpers --------------------------------------------------------------------------------------------
def logy(e):
    return np.log(np.asarray(e) + B.OFFSET)


def features(bar):
    ch = B.chamber_fn(bar)
    return np.c_[bar["days"], np.full(len(bar["days"]), bar["T_C"]),
                 np.log10(np.array([ch(t) for t in bar["days"]]) + 1e-5)]


def gp_fit(X, y, seed=0):
    mx, sx, my = X.mean(0), X.std(0) + 1e-9, y.mean()
    Z, t = (X - mx) / sx, y - my

    def nll(p):
        ell, sf, sn = np.exp(p[:3]), np.exp(p[3]), np.exp(p[4])
        d = ((Z[:, None, :] - Z[None, :, :]) / ell) ** 2
        K = sf ** 2 * np.exp(-0.5 * d.sum(-1)) + (sn ** 2 + 1e-8) * np.eye(len(Z))
        try:
            L = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(L.T, np.linalg.solve(L, t))
        return float(0.5 * t @ a + np.log(np.diag(L)).sum())

    rng = np.random.default_rng(seed)
    best = None
    for k in range(3):
        p0 = np.r_[np.zeros(3), np.log(t.std() + 1e-3), np.log(0.3)] + (rng.normal(0, 0.7, 5) if k else 0)
        r = optimize.minimize(nll, p0, method="L-BFGS-B", bounds=[(-4, 4)] * 3 + [(-5, 3), (-6, 1)])
        if best is None or r.fun < best.fun:
            best = r
    return dict(p=best.x, mx=mx, sx=sx, my=my, Z=Z, t=t)


def gp_predict(g, Xs):
    ell, sf, sn = np.exp(g["p"][:3]), np.exp(g["p"][3]), np.exp(g["p"][4])
    k = lambda A, C: sf ** 2 * np.exp(-0.5 * (((A[:, None, :] - C[None, :, :]) / ell) ** 2).sum(-1))
    Zs = (Xs - g["mx"]) / g["sx"]
    K = k(g["Z"], g["Z"]) + (sn ** 2 + 1e-8) * np.eye(len(g["Z"]))
    Ks = k(Zs, g["Z"])
    mean = g["my"] + Ks @ np.linalg.solve(K, g["t"])
    var = sf ** 2 - np.einsum("ij,ji->i", Ks, np.linalg.solve(K, Ks.T)) + sn ** 2
    return mean, np.sqrt(np.maximum(var, 1e-12))


def gp_on(bars_train, bar_test):
    X = np.vstack([features(b) for b in bars_train])
    y = np.concatenate([logy(b["efflux"]) for b in bars_train])
    return gp_predict(gp_fit(X, y), features(bar_test))


def sim_log(th, bar):
    try:
        e = B.simulate(th, bar)
    except Exception:
        return None
    v = logy(e)
    return v if np.all(np.isfinite(v)) else None


# --- one fold --------------------------------------------------------------------------------------------------
def fold(h):
    import torch
    import study3_hier as S3
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    torch.set_num_threads(1)
    bars = B.load()
    train = [i for i in range(NB) if i != h]
    hb, tb = bars[h], [bars[i] for i in train]
    y = logy(hb["efflux"])
    # A1: Study 3 hierarchical population predictive (same seeds and rng order as study3_hier.lobo_fold)
    em = S3.Emulator()
    em.load_state_dict(torch.load(S3.OUT / "emulator.pt"))
    em.eval()
    obs = [(i, bars[i]["days"], logy(bars[i]["efflux"])) for i in train]
    flat, rhat = S3.gibbs(em, obs, seed=S3.SEED + h)
    rng = np.random.default_rng(S3.SEED + 100 + h)
    draws = flat[rng.choice(len(flat), 300, replace=False)]
    mu, tau, sig = draws[:, :4], np.exp(draws[:, 4:8]), np.exp(draws[:, 8])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    sims_e, keep = [], []
    for j, th in enumerate(theta_new):
        try:
            sims_e.append(B.simulate(th, hb))
            keep.append(j)
        except Exception:
            pass
    sims_e = np.array(sims_e)
    mae_check = float(np.mean(np.abs(np.median(sims_e, 0) - hb["efflux"])))
    m1 = logy(sims_e)
    ok1 = np.all(np.isfinite(m1), 1)
    a1_m, a1_s = m1[ok1], sig[np.array(keep)][ok1]
    # A2: shared refit + Laplace
    th_ref = S3.shared_refit(tb, seed=h)

    def resid(th):
        out = []
        for b in tb:
            v = sim_log(th, b)
            out.append(v - logy(b["efflux"]) if v is not None else np.full(len(b["days"]), 10.0))
        return np.concatenate(out)
    r0 = resid(th_ref)
    J = np.column_stack([(resid(th_ref + 1e-4 * np.eye(4)[k]) - r0) / 1e-4 for k in range(4)])
    s2 = float(r0 @ r0 / (len(r0) - 4))
    P = J.T @ J / s2 + np.eye(4)
    C = np.linalg.inv(P)
    mean2 = th_ref - C @ (J.T @ r0 / s2 + (th_ref - B.PUBLISHED_THETA))
    rng2 = np.random.default_rng(B.BARRELS.index(hb["barrel"]) + 7)
    a2 = [sim_log(t, hb) for t in rng2.multivariate_normal(mean2, C, 400)]
    a2_m = np.array([v for v in a2 if v is not None])
    # A3: GP
    gm, gs = gp_on(tb, hb)
    # nested leave-one-group-out residuals for A4 (GP) and A5 (refit); A6 (published) needs no fitting
    res4, res5, res6 = [], [], []
    for g in range(len(tb)):
        inner = [tb[i] for i in range(len(tb)) if i != g]
        yg = logy(tb[g]["efflux"])
        res4.append(np.abs(gp_on(inner, tb[g])[0] - yg))
        v = sim_log(S3.shared_refit(inner, seed=100 * h + g), tb[g])
        res5.append(np.abs(v - yg) if v is not None else np.full(len(yg), np.inf))
        res6.append(np.abs(sim_log(B.PUBLISHED_THETA, tb[g]) - yg))
    np.savez(f, y=y, rhat=rhat, mae_check=mae_check, a1_m=a1_m, a1_s=a1_s, a2_m=a2_m, a2_s=np.sqrt(s2),
             gp_m=gm, gp_s=gs, refit_pt=sim_log(th_ref, hb), pub_pt=sim_log(B.PUBLISHED_THETA, hb),
             res4=np.concatenate(res4), res5=np.concatenate(res5), res6=np.concatenate(res6))
    print(f"fold {h} done (mae check {mae_check:.6f})", flush=True)
    return h


# --- scoring ---------------------------------------------------------------------------------------------------
def interval_score(l, u, y, a):
    return (u - l) + 2 / a * np.maximum(l - y, 0) + 2 / a * np.maximum(y - u, 0)


def conformal_q(res, a):
    r = np.sort(res)
    k = int(np.ceil((1 - a) * (len(r) + 1)))
    return float(r[min(k, len(r)) - 1]) if k <= len(r) else np.inf


def crps_samples(x, y):
    x = np.sort(x)
    m = len(x)
    return float(np.mean(np.abs(x - y)) - np.sum((2 * np.arange(1, m + 1) - m - 1) * x) / m ** 2)


def crps_gauss(mu, s, y):
    z = (y - mu) / s
    return float(s * (z * (2 * stats.norm.cdf(z) - 1) + 2 * stats.norm.pdf(z) - 1 / np.sqrt(np.pi)))


def wilson(k, n):
    if n == 0:
        return [np.nan, np.nan]
    p, z = k / n, 1.96
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    w = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(c - w), float(c + w)]


def score_all():
    folds = [dict(np.load(OUT / f"fold_{h:02d}.npz")) for h in range(NB)]
    rng = np.random.default_rng(0)
    rows = {k: [] for k in ("A1_mech_hier", "A2_mech_shared_laplace", "A3_gp", "A4_gp_conformal",
                            "A5_refit_conformal", "A6_published_conformal")}
    for h, F in enumerate(folds):
        y = F["y"]
        # predictive samples for A1, A2 (each mean draw x 10 noise replicates)
        s1 = (F["a1_m"][None] + F["a1_s"][None, :, None] * rng.standard_normal((10,) + F["a1_m"].shape)).reshape(-1, len(y))
        s2 = (F["a2_m"][None] + F["a2_s"] * rng.standard_normal((10,) + F["a2_m"].shape)).reshape(-1, len(y))
        for i in range(len(y)):
            base = dict(barrel=B.BARRELS[h], i=i, y=float(y[i]))
            for key, S, mix in (("A1_mech_hier", s1[:, i], (F["a1_m"][:, i], F["a1_s"])),
                                ("A2_mech_shared_laplace", s2[:, i], (F["a2_m"][:, i], np.full(len(F["a2_m"]), F["a2_s"])))):
                q = np.quantile(S, [0.05, 0.25, 0.75, 0.95])
                lpd = float(special.logsumexp(stats.norm.logpdf(y[i], mix[0], mix[1])) - np.log(len(mix[0])))
                rows[key].append(dict(base, l90=q[0], u90=q[3], l50=q[1], u50=q[2], crps=crps_samples(S, y[i]),
                                      lpd=lpd, pit=float(np.mean(S <= y[i]))))
            m, s = F["gp_m"][i], F["gp_s"][i]
            rows["A3_gp"].append(dict(base, l90=m - 1.645 * s, u90=m + 1.645 * s, l50=m - 0.674 * s, u50=m + 0.674 * s,
                                      crps=crps_gauss(m, s, y[i]), lpd=float(stats.norm.logpdf(y[i], m, s)),
                                      pit=float(stats.norm.cdf((y[i] - m) / s))))
            for key, c, res in (("A4_gp_conformal", m, F["res4"]), ("A5_refit_conformal", F["refit_pt"][i], F["res5"]),
                                ("A6_published_conformal", F["pub_pt"][i], F["res6"])):
                q90, q50 = conformal_q(res, 0.1), conformal_q(res, 0.5)
                rows[key].append(dict(base, l90=c - q90, u90=c + q90, l50=c - q50, u50=c + q50))
    out = {}
    for key, R in rows.items():
        y = np.array([r["y"] for r in R])
        d = {}
        for lev, a in (("90", 0.1), ("50", 0.5)):
            l, u = np.array([r["l" + lev] for r in R]), np.array([r["u" + lev] for r in R])
            n, below, above = len(y), int(np.sum(y < l)), int(np.sum(y > u))
            d[f"interval_score_{lev}"] = float(np.mean(interval_score(l, u, y, a)))
            d[f"coverage_{lev}"] = (n - below - above) / n
            d[f"coverage_{lev}_wilson95"] = wilson(n - below - above, n)
            d[f"miss_below_{lev}"], d[f"miss_above_{lev}"] = below, above
            d[f"mean_width_{lev}"] = float(np.mean(u - l))
            for r, v in zip(R, interval_score(l, u, y, a)):
                r[f"is{lev}"] = float(v)
        if "crps" in R[0]:
            d["crps"] = float(np.mean([r["crps"] for r in R]))
            d["log_predictive_density"] = float(np.mean([r["lpd"] for r in R]))
            d["pit_counts_5bins"] = np.histogram([r["pit"] for r in R], bins=5, range=(0, 1))[0].tolist()
        d["per_barrel_is90"] = {b: float(np.mean([r["is90"] for r in R if r["barrel"] == b])) for b in B.BARRELS}
        out[key] = d
    # primary: A1 - A4 mean IS90, paired cluster bootstrap over barrels
    s_a1 = np.array([sum(r["is90"] for r in rows["A1_mech_hier"] if r["barrel"] == b) for b in B.BARRELS])
    s_a4 = np.array([sum(r["is90"] for r in rows["A4_gp_conformal"] if r["barrel"] == b) for b in B.BARRELS])
    cnt = np.array([sum(1 for r in rows["A1_mech_hier"] if r["barrel"] == b) for b in B.BARRELS])
    br = np.random.default_rng(BOOT_SEED)
    boot = []
    for _ in range(5000):
        idx = br.integers(0, NB, NB)
        boot.append((s_a1[idx].sum() - s_a4[idx].sum()) / cnt[idx].sum())
    diff = float((s_a1.sum() - s_a4.sum()) / cnt.sum())
    lo, hi = np.quantile(boot, [0.025, 0.975])
    verdict = "A1 better" if hi < 0 else ("A4 better" if lo > 0 else "no difference shown")
    return dict(protocol="protocol_P0_scorecard.json", note="POST HOC (Study 3 point MAEs were already known).",
                n_readings=int(cnt.sum()), forecasters=out,
                primary=dict(diff_A1_minus_A4_is90=diff, boot95=[float(lo), float(hi)], verdict=verdict),
                study3_mae_hier_pop_reproduced=[float(F["mae_check"]) for F in folds],
                study3_rhat=[float(F["rhat"]) for F in folds])


def main():
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("P0_WORKERS", "3"))) as ex:
        list(ex.map(fold, range(NB)))
    res = score_all()
    import pandas as pd
    ref = pd.read_csv(B.HERE / "results_study3" / "lobo.csv")
    res["study3_reproduction_max_abs_diff"] = float(np.max(np.abs(ref.mae_hier_pop.to_numpy()
                                                                  - np.array(res["study3_mae_hier_pop_reproduced"]))))
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["primary"]), "repro diff", res["study3_reproduction_max_abs_diff"], flush=True)


if __name__ == "__main__":
    main()
