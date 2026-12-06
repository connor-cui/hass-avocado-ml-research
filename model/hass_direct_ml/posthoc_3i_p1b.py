"""POST-HOC corrections for Study 3i and P1b after their double independent critique (6 Dec 2026). AI-written (Claude).
python posthoc_3i_p1b.py -> results_study3i/posthoc.json, results_study2c/p1b_posthoc.json
Preregistered verdicts are unchanged (3i: no difference shown; P1b: failure rule not met).  Everything here is post hoc.

3i (both reviewers): F1/F2/F5 were FITTED on measured outlet but FORECAST at the inlet, a mismatch the GP (inlet
throughout) and published parameters never face.  Here:
  G1 F2i: shared refit + one-step Laplace with training barrels ALSO on inlet (consistent), scored like F2.
  G2 decomposition of the replay-to-forecast change for the refit: true leak = A5i - A5 (both consistent),
     mismatch handicap = F5 - A5i.
  G3 day-0-outlet-as-inlet sensitivity for the consistent forecasters F4 (GP) and F6 (published) (reviewer B: the
     nominal inlet differs from the delivered day-0 gas by up to ~40%).
  G4 Wilcoxon signed-rank on the 10 per-barrel F1 - F4 differences (the field 'detectable_difference' in
     scorecard.json is the CI half-width, not a minimum detectable effect).
  F1 cannot be made consistent without retraining the emulator on inlet designs or adding the Gwanpua Eq. 14
  headspace mass balance: listed as the next step, not done here.
P1b (both reviewers): peak height and timing errors of the 20+25 C shared fit at 30/35/40 C, residual vectors, and
  alternative decision rules (post hoc; the preregistered 2B rule stays the verdict).
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats

import barrels as B
import design_sim as DS
import p0_posthoc as PH
import p0_scorecard as P
import p1b_shared as PB


def day0_inlet_bar(b):
    return dict(b, gas_days=np.array([0.0, max(30.0, float(b["days"].max()) + 1)]), gas_mol=np.full(2, float(b["gas_mol"][0])))


def fold(h):
    import study3_hier as S3
    bars = B.load()
    bins = [PH.inlet_bar(b) for b in bars]
    bd0 = [day0_inlet_bar(b) for b in bars]
    train = [i for i in range(P.NB) if i != h]
    y = P.logy(bars[h]["efflux"])
    tb_in = [bins[i] for i in train]
    th = S3.shared_refit(tb_in, seed=h)

    def resid(t):
        out = []
        for b in tb_in:
            v = P.sim_log(t, b)
            out.append(v - P.logy(b["efflux"]) if v is not None else np.full(len(b["days"]), 10.0))
        return np.concatenate(out)
    r0 = resid(th)
    J = np.column_stack([(resid(th + 1e-4 * np.eye(4)[k]) - r0) / 1e-4 for k in range(4)])
    s2 = float(r0 @ r0 / (len(r0) - 4))
    C = np.linalg.inv(J.T @ J / s2 + np.eye(4))
    mean = th - C @ (J.T @ r0 / s2 + (th - B.PUBLISHED_THETA))
    rng = np.random.default_rng(B.BARRELS.index(bars[h]["barrel"]) + 7)
    m = np.array([v for v in (P.sim_log(t, bins[h]) for t in rng.multivariate_normal(mean, C, 400)) if v is not None])
    S = (m[None] + np.sqrt(s2) * rng.standard_normal((10,) + m.shape)).reshape(-1, len(y))
    q = np.quantile(S, [0.05, 0.95], axis=0)
    f2i = [float(v) for v in P.interval_score(q[0], q[1], y, 0.1)]
    f2i_cov = [bool(q[0, i] <= y[i] <= q[1, i]) for i in range(len(y))]
    # G3: day-0 outlet as the constant inlet, consistent GP and published
    tb0 = [bd0[i] for i in train]
    gm, _ = P.gp_on(tb0, bd0[h])
    r4, r6 = [], []
    for g in range(len(train)):
        inner = [tb0[i] for i in range(len(train)) if i != g]
        yg = P.logy(tb0[g]["efflux"])
        r4.append(np.abs(P.gp_on(inner, tb0[g])[0] - yg))
        r6.append(np.abs(P.sim_log(B.PUBLISHED_THETA, tb0[g]) - yg))
    pub = P.sim_log(B.PUBLISHED_THETA, bd0[h])
    out = {}
    for key, c, r in (("F4_day0", gm, np.concatenate(r4)), ("F6_day0", pub, np.concatenate(r6))):
        q90 = P.conformal_q(r, 0.1)
        out[key] = [float(v) for v in P.interval_score(c - q90, c + q90, y, 0.1)]
    return dict(h=h, f2i=f2i, f2i_cov=f2i_cov, **out)


def main_3i():
    sc = json.loads((B.HERE / "results_study3i" / "scorecard.json").read_text(encoding="utf-8"))
    p0 = json.loads((B.HERE / "results_P0" / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    ph = json.loads((B.HERE / "results_P0" / "posthoc.json").read_text(encoding="utf-8"))["C2_inlet_only"]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("PH_WORKERS", "3"))) as ex:
        folds = list(ex.map(fold, range(P.NB)))
    allv = lambda k: [v for F in folds for v in F[k]]
    d = np.array(list(sc["primary"]["per_barrel_diff"].values()))
    a5, a5i, f5 = p0["A5_refit_conformal"]["interval_score_90"], ph["A5i_refit_conformal_inlet"]["interval_score_90"], \
        sc["forecasters"]["F5_refit_cvconformal"]["interval_score_90"]
    res = dict(note="POST HOC; preregistered verdict (no difference shown) unchanged.",
               G1_F2i_inlet_trained=dict(interval_score_90=float(np.mean(allv("f2i"))), coverage_90=float(np.mean(allv("f2i_cov"))),
                                         F2_mismatched_is90=sc["forecasters"]["F2_mech_shared_laplace"]["interval_score_90"]),
               G2_refit_decomposition=dict(replay_A5=a5, consistent_inlet_A5i=a5i, mismatched_F5=f5,
                                           true_leak=a5i - a5, mismatch_handicap=f5 - a5i),
               G3_day0_outlet_as_inlet=dict(F4_is90=float(np.mean(allv("F4_day0"))), F6_is90=float(np.mean(allv("F6_day0"))),
                                            nominal_inlet_F4=sc["forecasters"]["F4_gp_cvconformal"]["interval_score_90"],
                                            nominal_inlet_F6=sc["forecasters"]["F6_published_cvconformal"]["interval_score_90"]),
               G4_wilcoxon_F1_minus_F4=dict(p=float(stats.wilcoxon(d).pvalue), median=float(np.median(d)),
                                            note="scorecard.json 'detectable_difference_t95_half_width' is the CI half-width, "
                                                 "not a minimum detectable effect (about 2.3 at 80% power, reviewer B)"),
               relabel="scorecard.json 'leak_size_is90_inlet_minus_outlet_replay' = replay-to-forecast change (leak + "
                       "train/forecast gas mismatch for F1/F2/F5 + feature change for F3/F4), not the leak alone.")
    (B.HERE / "results_study3i" / "posthoc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1), flush=True)


def peak(v, days):
    i = int(np.argmax(v))
    return float(days[i]), float(v[i])


def main_p1b():
    pr = json.loads((B.HERE / "results_study2c" / "p1b_shared.json").read_text(encoding="utf-8"))["primary"]
    S = PB.series()
    th = np.array(pr["theta_in_scope_fit"])
    out = {}
    for T in (30, 35, 40):
        it = S[T]
        pred = np.log(DS.simulate_design(th, it["design"]) + B.OFFSET)
        obs = np.log(it["efflux"] + B.OFFSET)
        dp, vp = peak(pred, it["design"]["days"])
        do, vo = peak(obs, it["design"]["days"])
        out[T] = dict(residuals_pred_minus_obs=(pred - obs).round(2).tolist(), pred_peak_day=dp, obs_peak_day=do,
                      peak_log_height_error=vp - vo, peak_ratio_pred_over_obs=float(np.exp(vp - vo)))
    B_max, B_min = pr["benchmark_B_loto_20_25"], min(pr["loto"].values())
    joint = max(pr["in_sample_rms_20_25"].values())
    fc, refit = pr["forecast_rms"], pr["per_series_refit_rms"]
    rules = {"preregistered_2xB_max": 2 * B_max, "2xB_min": 2 * B_min, "2x_joint_in_sample": 2 * joint}
    alt = {name: {T: ("OUT" if fc[str(T)] > thr else "not out") for T in (30, 35, 40)} for name, thr in rules.items()}
    alt["2x_own_refit_rms"] = {T: ("OUT" if fc[str(T)] > 2 * refit[str(T)] else "not out") for T in (30, 35, 40)}
    res = dict(note="POST HOC; the preregistered verdict (failure rule not met) is unchanged.",
               peaks_and_residuals=out, thresholds=rules, alternative_rules=alt,
               wording_correction="'a shared fit does not even transfer 20->25 C' was wrong: the large benchmark comes from "
                                  "SINGLE-temperature fits (4 parameters on 6 points); the joint 20+25 C fit has in-sample RMS "
                                  f"{pr['in_sample_rms_20_25']}.",
               between_day_peaks_dropped="30 C: 101 uL/kg/h at 2.69 d; 35 C: 32.6 at 2.67 d (only daily readings kept).")
    (B.HERE / "results_study2c" / "p1b_posthoc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main_p1b()
    main_3i()
