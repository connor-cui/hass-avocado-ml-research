"""Study 3i (protocol_study3i.json, hashed and pushed in 3621458 before this ran): honest inlet-driven forecasts for
Study 3's leave-one-barrel-out units.  AI-written (Claude).  POST HOC with respect to the data (see protocol).
python study3i.py -> results_study3i/scorecard.json   (per-fold caches results_study3i/fold_XX.npz; resumable)

Same forecasters, seeds and scoring code as p0_scorecard.py.  The ONLY change: the held-out barrel (and, for the
conformal residuals, each nested held-out training barrel) is simulated with its constant nominal inlet gas
(p0_posthoc.inlet_bar) instead of its measured outlet.  Training fits keep the measured outlet (observed data).
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

import barrels as B
import p0_posthoc as PH
import p0_scorecard as P

OUT = B.HERE / "results_study3i"
NB = P.NB


def fold(h):
    import torch
    import study3_hier as S3
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    torch.set_num_threads(1)
    bars = B.load()
    bins = [PH.inlet_bar(b) for b in bars]
    train = [i for i in range(NB) if i != h]
    tb, hb_in = [bars[i] for i in train], bins[h]
    y = P.logy(bars[h]["efflux"])
    # F1: Study 3 posterior (training barrels, measured outlet), same seeds and rng order as lobo_fold
    em = S3.Emulator()
    em.load_state_dict(torch.load(S3.OUT / "emulator.pt"))
    em.eval()
    obs = [(i, bars[i]["days"], P.logy(bars[i]["efflux"])) for i in train]
    flat, rhat = S3.gibbs(em, obs, seed=S3.SEED + h)
    rng = np.random.default_rng(S3.SEED + 100 + h)
    draws = flat[rng.choice(len(flat), 300, replace=False)]
    mu, tau, sig = draws[:, :4], np.exp(draws[:, 4:8]), np.exp(draws[:, 8])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    m_in, s_in, m_out = [], [], []
    for j, th in enumerate(theta_new):
        try:
            e_out = B.simulate(th, bars[h])                      # reproduction check only (as Study 3)
        except Exception:
            continue
        m_out.append(e_out)
        v = P.sim_log(th, hb_in)
        if v is not None:
            m_in.append(v)
            s_in.append(sig[j])
    mae_check = float(np.mean(np.abs(np.median(np.array(m_out), 0) - bars[h]["efflux"])))
    # F2: shared refit (outlet) + one-step Laplace, predicted at the inlet design
    th_ref = S3.shared_refit(tb, seed=h)

    def resid(th):
        out = []
        for b in tb:
            v = P.sim_log(th, b)
            out.append(v - P.logy(b["efflux"]) if v is not None else np.full(len(b["days"]), 10.0))
        return np.concatenate(out)
    r0 = resid(th_ref)
    J = np.column_stack([(resid(th_ref + 1e-4 * np.eye(4)[k]) - r0) / 1e-4 for k in range(4)])
    s2 = float(r0 @ r0 / (len(r0) - 4))
    C = np.linalg.inv(J.T @ J / s2 + np.eye(4))
    mean2 = th_ref - C @ (J.T @ r0 / s2 + (th_ref - B.PUBLISHED_THETA))
    rng2 = np.random.default_rng(B.BARRELS.index(bars[h]["barrel"]) + 7)
    a2 = [P.sim_log(t, hb_in) for t in rng2.multivariate_normal(mean2, C, 400)]
    a2_m = np.array([v for v in a2 if v is not None])
    # F3: GP on (day, T, log10 inlet)
    tb_in = [bins[i] for i in train]
    gm, gs = P.gp_on(tb_in, hb_in)
    res4, res5, res6 = [], [], []
    for g in range(len(train)):
        inner_in = [tb_in[i] for i in range(len(train)) if i != g]
        inner_out = [tb[i] for i in range(len(train)) if i != g]
        yg = P.logy(tb[g]["efflux"])
        res4.append(np.abs(P.gp_on(inner_in, tb_in[g])[0] - yg))
        v = P.sim_log(S3.shared_refit(inner_out, seed=100 * h + g), tb_in[g])
        res5.append(np.abs(v - yg) if v is not None else np.full(len(yg), np.inf))
        v6 = P.sim_log(B.PUBLISHED_THETA, tb_in[g])
        res6.append(np.abs(v6 - yg) if v6 is not None else np.full(len(yg), np.inf))
    np.savez(f, y=y, rhat=rhat, mae_check=mae_check, a1_m=np.array(m_in), a1_s=np.array(s_in), a2_m=a2_m,
             a2_s=np.sqrt(s2), gp_m=gm, gp_s=gs, refit_pt=P.sim_log(th_ref, hb_in),
             pub_pt=P.sim_log(B.PUBLISHED_THETA, hb_in), res4=np.concatenate(res4), res5=np.concatenate(res5),
             res6=np.concatenate(res6))
    print(f"fold {h} done (mae check {mae_check:.6f}, inlet draws {len(m_in)})", flush=True)
    return h


RENAME = {"A1_mech_hier": "F1_mech_hier", "A2_mech_shared_laplace": "F2_mech_shared_laplace", "A3_gp": "F3_gp",
          "A4_gp_conformal": "F4_gp_cvconformal", "A5_refit_conformal": "F5_refit_cvconformal",
          "A6_published_conformal": "F6_published_cvconformal"}


def main():
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("S3I_WORKERS", "3"))) as ex:
        list(ex.map(fold, range(NB)))
    P.OUT = OUT                                   # reuse the P0 scoring code unchanged on the new fold files
    sc = P.score_all()
    fc = {RENAME[k]: v for k, v in sc["forecasters"].items()}
    d = np.array([fc["F1_mech_hier"]["per_barrel_is90"][b] - fc["F4_gp_cvconformal"]["per_barrel_is90"][b]
                  for b in B.BARRELS])
    half = float(stats.t.ppf(0.975, NB - 1) * d.std(ddof=1) / np.sqrt(NB))
    lo, hi = float(d.mean() - half), float(d.mean() + half)
    p0 = json.loads((B.HERE / "results_P0" / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    ref = pd.read_csv(B.HERE / "results_study3" / "lobo.csv")
    res = dict(protocol="protocol_study3i.json", note="POST HOC with respect to the data; forecasting rule fixed in the protocol.",
               n_readings=sc["n_readings"], forecasters=fc,
               primary=dict(barrel_weighted_diff_F1_minus_F4_is90=float(d.mean()), t95=[lo, hi],
                            verdict="F1 better" if hi < 0 else ("F4 better" if lo > 0 else "no difference shown"),
                            detectable_difference_t95_half_width=half,
                            per_barrel_diff=dict(zip(B.BARRELS, d.round(3).tolist())),
                            barrels_F1_better=int((d < 0).sum()),
                            sign_test_p=float(stats.binomtest(int((d < 0).sum()), NB).pvalue),
                            reading_weighted_bootstrap=sc["primary"]),
               leak_size_is90_inlet_minus_outlet_replay={RENAME[k]: fc[RENAME[k]]["interval_score_90"] - p0[k]["interval_score_90"]
                                                         for k in RENAME},
               study3_rhat=sc["study3_rhat"],
               study3_mae_reproduction_max_abs_diff=float(np.max(np.abs(ref.mae_hier_pop.to_numpy()
                                                                        - np.array(sc["study3_mae_hier_pop_reproduced"])))))
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["primary"], indent=1), flush=True)


if __name__ == "__main__":
    main()
