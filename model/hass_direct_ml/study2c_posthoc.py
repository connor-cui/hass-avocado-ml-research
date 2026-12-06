"""Study 2c POST-HOC CORRECTIONS after the double independent critique (6 Dec 2026). AI-written (Claude).
python study2c_posthoc.py -> results_study2c/posthoc_corrections.json

Written AFTER the test was scored. Nothing here changes the preregistered verdict in test.json (NOT MET); every
number here is labelled post hoc. The scripts that produced test.json / secondary.json are left exactly as they
ran (provenance); the corrected logic lives only here.

Fixes, each found by both reviewers unless marked:
 F1 stuck MCMC walkers: log-posterior at each walker's last saved draw; a walker is STUCK if it is more than 15 nats
    below the best walker of its series.  Reference quantiles, gaps, ensemble-median spread (adequacy) and S5 are
    recomputed without stuck walkers.  R-hat is recomputed with walkers as chains on the 4 parameters (split R-hat).
 F2 S4(b) residual SD and forecasts: posterior draws whose simulation fails, is non-finite or negative are dropped
    and counted; NaN can no longer pass.  Residual SD also reported with n-4 degrees of freedom (reviewer B).
 F3 C2ST (reviewer B): duplicate rows removed, standardisation inside each fold, and an ensemble-vs-ensemble C2ST
    floor (two halves of the clean reference) so accuracy above 0.5 is not all blamed on the NPE.
 F4 amendment-2 trust radius computed in code (S1 >= 200 and S2 coverage within +/-7 points).
 F5 binomial z of every coverage value (criterion A and S2) next to the tolerance (reviewer B).
 F6 reference posterior of the noise sigma (pile-up at the 0.5 prior bound is a misfit signal; reviewer B).
 F7 fraction of NPE posterior draws that fail to simulate at the observed design (prior truncation; reviewer B).
"""
from __future__ import annotations

import json

import numpy as np
import torch

import barrels as B
import design_sim as DS
import study2b_mdn as S2B
import study2c_secondary as SEC
import study2c_test as T

OUT = SEC.OUT
GAP_NATS = 15.0


def split_rhat_walkers(x):
    """x: (steps, walkers, d). Classic split R-hat treating every walker half as a chain."""
    h = x.shape[0] // 2
    c = np.concatenate([x[:h], x[h:2 * h]], axis=1)
    W = c.var(0, ddof=1).mean(0)
    Bv = h * c.mean(0).var(0, ddof=1)
    return np.sqrt(((h - 1) / h * W + Bv / h) / W)


def c2st_fixed(a, b, folds=5, seed=0):
    a, b = np.unique(a, axis=0), np.unique(b, axis=0)
    n = min(len(a), len(b))
    rng = np.random.default_rng(seed)
    a, b = a[rng.choice(len(a), n, replace=False)], b[rng.choice(len(b), n, replace=False)]
    torch.manual_seed(seed)
    X = np.vstack([a, b]).astype(np.float32)
    y = np.r_[np.zeros(n), np.ones(n)].astype(np.float32)
    perm = rng.permutation(len(X))
    accs = []
    for f in range(folds):
        te = perm[f::folds]
        tr = np.setdiff1d(perm, te)
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-8
        net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.ReLU(), torch.nn.Linear(64, 64),
                                  torch.nn.ReLU(), torch.nn.Linear(64, 1))
        opt = torch.optim.Adam(net.parameters(), lr=3e-3)
        xt, yt = torch.as_tensor((X[tr] - mu) / sd), torch.as_tensor(y[tr])
        for _ in range(300):
            opt.zero_grad()
            torch.nn.functional.binary_cross_entropy_with_logits(net(xt)[:, 0], yt).backward()
            opt.step()
        with torch.no_grad():
            p = net(torch.as_tensor((X[te] - mu) / sd))[:, 0].numpy() > 0
        accs.append(float((p == (y[te] > 0.5)).mean()))
    return float(np.mean(accs)), int(n)


def sims_ok(des, thetas, days=None):
    out, fail = [], 0
    for th in thetas:
        try:
            e = DS.simulate_design(th, des, days=days) if days is not None else DS.simulate_design(th, des)
        except Exception:
            fail += 1
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            out.append(np.log(e + B.OFFSET))
        else:
            fail += 1
    return np.array(out), fail


def forecast_fixed(net, des, eff, k, seed):
    d = des["days"]
    x = DS.features(DS.grid_logeff(d[:k], eff[:k])[None, :], DS.design_vector(dict(des, days=d[:k]))[None, :],
                    noise=False)
    post = S2B.samples(net, x, 4000, seed=seed)[0]
    sims, fail = sims_ok(des, post[np.random.default_rng(5).choice(len(post), 200, replace=False)], days=d[k:])
    obs = np.log(eff[k:] + B.OFFSET)
    pub = np.log(DS.simulate_design(B.PUBLISHED_THETA, des, days=d[k:]) + B.OFFSET)
    return dict(n_conditioned=k, n_scored=int(len(obs)), n_sims_used_of_200=int(len(sims)),
                npe_mae_log=float(np.mean(np.abs(np.median(sims, 0) - obs))),
                published_mae_log=float(np.mean(np.abs(pub - obs))),
                n_scored_readings_that_are_zero=int(np.sum(eff[k:] <= 0)))


def binom_z(cov, n):
    return {lev: [round((c - float(lev)) / np.sqrt(float(lev) * (1 - float(lev)) / n), 2) for c in cs]
            for lev, cs in cov.items()}


def main():
    net = SEC.load_net()
    test = json.loads((OUT / "test.json").read_text(encoding="utf-8"))
    sec = json.loads((OUT / "secondary.json").read_text(encoding="utf-8"))
    tr = json.loads((OUT / "train.json").read_text(encoding="utf-8"))
    draws = np.load(OUT / "mcmc_draws.npz")
    eaks = DS.eaks_designs()
    res = dict(note="POST HOC (after scoring, after critique). Preregistered verdict unchanged: NOT MET.",
               criterion_A_binomial_z_n2000=binom_z(tr["sbc"]["coverage"], 2000), series={})
    n_adequate_clean = 0
    for sid, it in eaks.items():
        des, eff = it["design"], it["efflux"]
        logp = T.logp_factory(des, eff)
        ens = [draws[f"{sid}_e{e}"] for e in range(T.ENSEMBLES)]          # (500, 16, 5) each
        x = np.concatenate(ens, axis=1)                                     # (500, 64, 5)
        lp_last = np.array([logp(x[-1, w]) for w in range(x.shape[1])])
        frozen = np.mean(np.all(np.diff(x, axis=0) == 0, axis=2), axis=0)    # fraction of steps not moved
        good = lp_last >= lp_last.max() - GAP_NATS
        clean = x[:, good, :]
        flat = clean.reshape(-1, 5)
        qm = np.quantile(flat[:, :4], [0.05, 0.5, 0.95], axis=0)
        ens_good = [e[:, good[16 * k:16 * (k + 1)], :] for k, e in enumerate(ens)]
        ens_med = np.array([np.median(e.reshape(-1, 5)[:, :4], 0) for e in ens_good if e.shape[1] > 0])
        spread = ens_med.max(0) - ens_med.min(0)
        adequate = bool(spread.max() <= 0.15)
        n_adequate_clean += adequate
        post = T.npe_posterior(net, des, des["days"], eff)
        qn, gap, ov = T.compare(qm, post)
        # F7: NPE draws that fail to simulate at the observed design
        sims, fail = sims_ok(des, post[np.random.default_rng(0).choice(len(post), 200, replace=False)])
        obs = np.log(eff + B.OFFSET)
        med = np.median(sims, 0)
        ss = float(np.sum((obs - med) ** 2))
        # F3: C2ST vs clean reference, and ensemble-vs-ensemble floor (two halves of the clean walkers)
        rng = np.random.default_rng(SEC.SEED)
        ref = flat[:, :4][rng.choice(len(flat), min(4000, len(flat)), replace=False)]
        npe = post[rng.choice(len(post), len(ref), replace=False)]
        acc, n_used = c2st_fixed(npe, ref)
        gw = np.flatnonzero(good)
        h1, h2 = x[:, gw[0::2], :4].reshape(-1, 4), x[:, gw[1::2], :4].reshape(-1, 4)
        floor, n_floor = c2st_fixed(h1, h2, seed=1)
        s1 = sec["series"][sid]["S1"]["n_neighbours"]
        s2cov = sec["series"][sid]["S2"]["coverage"]
        n2 = sec["series"][sid]["S2"]["n_prior_draws_simulated_ok_of_500"]
        s2_ok7 = bool(all(abs(c - float(l)) <= 0.07 for l, cs in s2cov.items() for c in cs))
        r = dict(label=it["label"],
                 F1=dict(n_walkers=int(x.shape[1]), n_stuck=int((~good).sum()),
                         stuck_lp_last=sorted(np.round(lp_last[~good], 1).tolist()),
                         best_lp_last=float(lp_last.max()),
                         stuck_walkers_frac_steps_not_moved=np.round(frozen[~good], 3).tolist(),
                         ref_q05_med_q95_clean=qm.tolist(), median_abs_diff_clean=gap.tolist(),
                         intervals_overlap_clean=ov, ensemble_median_spread_clean=spread.tolist(),
                         adequate_clean=adequate, agrees_clean=bool(gap.max() <= 0.3 and all(ov)),
                         rhat_walkers_as_chains_all=split_rhat_walkers(x[:, :, :4]).tolist(),
                         rhat_walkers_as_chains_clean=split_rhat_walkers(clean[:, :, :4]).tolist(),
                         preregistered_adequate=test["eaks"][sid]["reference_adequate"],
                         preregistered_agrees=test["eaks"][sid]["agrees"]),
                 F2=dict(residual_sd=float(np.sqrt(ss / len(obs))),
                         residual_sd_dof_corrected=float(np.sqrt(ss / max(len(obs) - 4, 1))),
                         n_readings=int(len(obs)), misfit_flag=bool(np.sqrt(ss / len(obs)) > 0.5),
                         secondary_json_value=sec["series"][sid]["S4"]["posterior_predictive_residual_sd"],
                         forecast_from_4=forecast_fixed(net, des, eff, 4, 2) if len(eff) >= 6 else None,
                         forecast_from_3=forecast_fixed(net, dict(des), eff, 3, 2)),
                 F3=dict(c2st_npe_vs_clean_ref=acc, n_per_class=n_used, c2st_floor_ref_half_vs_half=floor,
                         n_per_class_floor=n_floor, secondary_json_c2st=sec["series"][sid]["S5"]["c2st_accuracy"],
                         median_gap_over_clean_ref_sd=(np.abs(qn[1] - qm[1]) / flat[:, :4].std(0)).tolist(),
                         width90_ratio_npe_over_clean_ref=((qn[2] - qn[0]) / (qm[2] - qm[0])).tolist()),
                 F4=dict(S1_neighbours=s1, S1_ok=bool(s1 >= 200), S2_within_7pts=s2_ok7,
                         inside_trust_radius=bool(s1 >= 200 and s2_ok7)),
                 F5=dict(S2_binomial_z=binom_z(s2cov, n2), n=n2),
                 F6=dict(ref_sigma_q05_med_q95_clean=np.quantile(flat[:, 4], [0.05, 0.5, 0.95]).tolist(),
                         frac_sigma_above_0_48=float(np.mean(flat[:, 4] > 0.48))),
                 F7=dict(npe_draws_failing_to_simulate_of_200=int(fail)))
        res["series"][sid] = r
        (OUT / "posthoc_corrections.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(sid, "done", flush=True)
    res["criterion_B_with_clean_references"] = dict(
        n_adequate=n_adequate_clean,
        all_adequate_agree=[v["F1"]["agrees_clean"] for v in res["series"].values() if v["F1"]["adequate_clean"]],
        note="post hoc; the preregistered B (test.json) stays the verdict")
    (OUT / "posthoc_corrections.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["criterion_B_with_clean_references"]))


if __name__ == "__main__":
    main()
