"""Study 2c step 2 (protocol_2c.json): apply the FROZEN design-conditioned NPE (results_study2c/mdn_2c.pt, hash
in train.json, pushed before this script ran) to Eaks 1983 Hass, compute the exact-ODE MCMC reference and score
the preregistered criteria.  python study2c_test.py -> results_study2c/test.json
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import barrels as B
import design_sim as DS

OUT = B.HERE / "results_study2c"
WALKERS, STEPS, BURN, ENSEMBLES = 16, 10_000, 5_000, 4
NAMES = ["log_Vmax", "log_kdiff_ref", "log_kclim_ref", "logit_fclim0"]


def logp_factory(des, eff):
    ly = np.log(eff + B.OFFSET)

    def logp(z):
        th, s = z[:4], z[4]
        if np.any(np.abs(th - B.PUBLISHED_THETA) > 3) or not (0.1 < s < 0.5):
            return -np.inf
        try:
            pred = np.log(DS.simulate_design(th, des) + B.OFFSET)
        except Exception:
            return -np.inf
        if not np.all(np.isfinite(pred)):
            return -np.inf
        return float(-0.5 * np.sum((th - B.PUBLISHED_THETA) ** 2) - len(ly) * np.log(s)
                     - 0.5 * np.sum((ly - pred) ** 2) / s ** 2)
    return logp


def ensemble(args):
    sid, e = args
    item = DS.eaks_designs()[sid]
    logp = logp_factory(item["design"], item["efflux"])
    rng = np.random.default_rng([20261206, int(sid[4:], 16) % 100000, e])
    draw = lambda m: np.c_[B.PUBLISHED_THETA + np.clip(rng.standard_normal((m, 4)), -3, 3), rng.uniform(0.15, 0.45, m)]
    x = draw(WALKERS)
    lp = np.array([logp(xi) for xi in x])
    while np.any(~np.isfinite(lp)):
        bad = ~np.isfinite(lp)
        x[bad] = draw(bad.sum())
        lp[bad] = [logp(xi) for xi in x[bad]]
    chain = np.empty((STEPS - BURN, WALKERS, 5))
    acc, t0 = 0, time.time()
    half = [np.arange(WALKERS // 2), np.arange(WALKERS // 2, WALKERS)]
    for step in range(STEPS):
        for h in (0, 1):
            act, oth = half[h], half[1 - h]
            z = (rng.random(len(act)) + 1) ** 2 / 2.0
            part = x[oth[rng.integers(0, len(oth), len(act))]]
            prop = part + z[:, None] * (x[act] - part)
            lpn = np.array([logp(xi) for xi in prop])
            ok = np.log(rng.random(len(act))) < 4 * np.log(z) + lpn - lp[act]
            x[act[ok]], lp[act[ok]] = prop[ok], lpn[ok]
            acc += ok.sum()
        if step >= BURN:
            chain[step - BURN] = x
    return sid, e, chain, acc / (STEPS * WALKERS), time.time() - t0


def split_rhat(chain):
    T = chain.shape[0] // 2
    parts = np.concatenate([chain[:T], chain[T:2 * T]], axis=1)
    W = parts.var(0, ddof=1).mean(0)
    Bv = T * parts.mean(0).var(0, ddof=1)
    return np.sqrt(((T - 1) / T * W + Bv / T) / W)


def npe_posterior(net, des, days, eff, n=4000, seed=1):
    import study2b_mdn as S2B
    x = DS.features(DS.grid_logeff(days, eff)[None, :], DS.design_vector(des)[None, :], noise=False)
    return S2B.samples(net, x, n, seed=seed)[0]


def compare(qm, post):
    qn = np.quantile(post, [0.05, 0.5, 0.95], axis=0)
    return qn, np.abs(qm[1] - qn[1]), [bool(qm[0, d] <= qn[2, d] and qn[0, d] <= qm[2, d]) for d in range(4)]


def main():
    import torch
    import study2c_train as T2
    tr = json.loads((OUT / "train.json").read_text(encoding="utf-8"))
    wpath = OUT / "mdn_2c.pt"
    assert hashlib.sha256(wpath.read_bytes()).hexdigest() == tr["weights_sha256"], "weights changed since freeze"
    net = T2.MDN2c()
    net.load_state_dict(torch.load(wpath))
    net.eval()
    eaks = DS.eaks_designs()
    res = dict(weights_sha256=tr["weights_sha256"], criterion_A_sbc=tr["sbc"], eaks={}, gwanpua_secondary={})
    # --- NPE on Eaks (all readings and first 3 readings) -------------------------------------------------
    post_all, t_ms = {}, []
    for sid, it in eaks.items():
        d, e = it["design"], it["efflux"]
        t0 = time.time()
        post_all[sid] = npe_posterior(net, d, d["days"], e)
        t_ms.append((time.time() - t0) * 1000)
        p3 = npe_posterior(net, dict(d, days=d["days"][:3]), d["days"][:3], e[:3], seed=2)
        rng = np.random.default_rng(5)
        rest = d["days"][3:]
        sims = []
        for th in p3[rng.choice(len(p3), 200, replace=False)]:
            try:
                sims.append(DS.simulate_design(th, d, days=rest))
            except Exception:
                pass
        fc = np.median(np.log(np.array(sims) + B.OFFSET), 0)
        pub = np.log(DS.simulate_design(B.PUBLISHED_THETA, d, days=rest) + B.OFFSET)
        obs = np.log(e[3:] + B.OFFSET)
        res["eaks"][sid] = dict(label=it["label"], n_readings=int(len(e)),
                                forecast_from_3_mae_log=float(np.mean(np.abs(fc - obs))),
                                published_mae_log_same_readings=float(np.mean(np.abs(pub - obs))),
                                frac_beyond_3=float(np.mean(np.abs(post_all[sid] - B.PUBLISHED_THETA) > 3 + 1e-9)))
    res["timing_ms_per_posterior"] = float(np.mean(t_ms))
    # --- Gwanpua T02/T05 as designs vs stored post-hoc reference (secondary) ------------------------------
    ref = json.loads((B.HERE / "results_study2" / "posthoc_mcmc.json").read_text(encoding="utf-8"))
    bars = B.load()
    for i in (1, 4):
        b = bars[i]
        qm = np.array(ref[b["barrel"]]["mcmc_q05_med_q95"])
        qn, gap, ov = compare(qm, npe_posterior(net, DS.barrel_design(b), b["days"], b["efflux"]))
        res["gwanpua_secondary"][b["barrel"]] = dict(median_abs_diff=gap.tolist(), intervals_overlap=ov,
                                                     npe_q05_med_q95=qn.tolist(), ok=bool(gap.max() <= 0.3 and all(ov)))
    (OUT / "test.json").write_text(json.dumps(res, indent=2), encoding="utf-8")      # partial save before MCMC
    print("NPE part done", flush=True)
    # --- exact-ODE MCMC reference ------------------------------------------------------------------------
    jobs = [(sid, e) for sid in eaks for e in range(ENSEMBLES)]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("MCMC_WORKERS", "4"))) as ex:
        runs = list(ex.map(ensemble, jobs))
    # amendment 1 (6 Dec, before training): keep thinned draws for the secondary C2ST in study2c_secondary.py
    np.savez_compressed(OUT / "mcmc_draws.npz", **{f"{r[0]}_e{r[1]}": r[2][::10].astype(np.float32) for r in runs})
    adequate, agree = [], []
    for sid in eaks:
        chains = [r[2] for r in runs if r[0] == sid]
        ens_med = np.array([np.median(c.reshape(-1, 5)[:, :4], 0) for c in chains])
        spread = ens_med.max(0) - ens_med.min(0)
        flat = np.concatenate([c.reshape(-1, 5) for c in chains])[:, :4]
        qm = np.quantile(flat, [0.05, 0.5, 0.95], axis=0)
        qn, gap, ov = compare(qm, post_all[sid])
        ade = bool(spread.max() <= 0.15)
        ok = bool(gap.max() <= 0.3 and all(ov))
        res["eaks"][sid].update(
            ref_q05_med_q95=qm.tolist(), npe_q05_med_q95=qn.tolist(), median_abs_diff=gap.tolist(), intervals_overlap=ov,
            ensemble_median_spread=spread.tolist(), reference_adequate=ade, agrees=ok,
            rhat_between_ensembles_max=float(np.nanmax(split_rhat(np.stack([c.mean(1) for c in chains], 1)))),
            acceptance=[float(r[3]) for r in runs if r[0] == sid], seconds=[float(r[4]) for r in runs if r[0] == sid])
        if ade:
            adequate.append(sid)
            agree.append(ok)
    crit_B = bool(len(adequate) >= 3 and all(agree))
    fc_better = sum(v["forecast_from_3_mae_log"] < v["published_mae_log_same_readings"] for v in res["eaks"].values())
    res["success_criterion"] = dict(A_sbc_coverage_ok=tr["sbc"]["criterion_A_ok"], B_n_adequate_references=len(adequate),
                                    B_all_adequate_agree=bool(all(agree)) if agree else None, B_ok=crit_B,
                                    success=bool(tr["sbc"]["criterion_A_ok"] and crit_B),
                                    secondary_rank_chi2_all_below_critical=bool(max(tr["sbc"]["rank_chi2_10bins"]) < 16.92),
                                    secondary_gwanpua_ok=[v["ok"] for v in res["gwanpua_secondary"].values()],
                                    secondary_forecast_better_than_published=f"{fc_better}/{len(eaks)}")
    res["parameter_names"] = NAMES
    (OUT / "test.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["success_criterion"], indent=1))


if __name__ == "__main__":
    main()
