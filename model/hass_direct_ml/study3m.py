"""Study 3m (protocol_study3m.json, hashed and pushed in c372f64 before any simulation): leak-free leave-one-barrel-out
forecasts with the paper's own barrel mass balance (Gwanpua 2018 Eq. 14) coupled to the unchanged eight-state model.
AI-written (Claude).  POST HOC with respect to the data (see protocol).
python study3m.py verify   -> results_study3m/verification.json   (must pass before scoring)
python study3m.py          -> results_study3m/scorecard.json       (per-fold caches fold_XX.npz; resumable)
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

import barrels as B
import p0_posthoc as PH
import p0_scorecard as P

M = B.M
OUT = B.HERE / "results_study3m"
NB = P.NB
V, N_FRUIT, V_FRUIT = 0.0095, 20, 1.7e-4
FR_CAL = 0.14
FR_VAL = {"mid": 35e-6 * 1440, "low": 30e-6 * 1440, "high": 40e-6 * 1440}      # mL/min -> m3/d


def mb_bar(b, flow="mid"):
    sup = PH.INLET_PPM[b["barrel"]] * 1e-6 * B.P_ATM / (B.R_GAS * (b["T_C"] + 273.15))
    fr = FR_VAL[flow] if b["barrel"] in ("GWA18-T10", "GWA18-T11", "GWA18-T12") else FR_CAL
    return dict(b, supply_mol=float(sup), FR=float(fr))


def mb_simulate(theta, bar, days=None, return_chamber=False):
    """Eight-state model + Eq. 14 barrel concentration.  Efflux (Eq. 4) in nmol/kg/s at `days`."""
    days = bar["days"] if days is None else np.asarray(days, float)
    params, fclim0 = B.theta_to_params(theta)
    rates = M.rates_at(bar["T_C"] + 273.15, params)
    y0 = list(M.initial_state(rates[0]))
    y0[1] = fclim0
    y0.append(bar["supply_mol"])
    kd, fr, cs = rates[0], bar["FR"], bar["supply_mol"]

    def f(t, y):
        d = list(M.rhs(y[:8], y[8], params[0], rates))
        d.append(fr / V * (cs - y[8]) + N_FRUIT * V_FRUIT / V * kd * (y[0] - y[8]))
        return d
    atol = np.r_[M.STATE_ATOL, 2e-11]
    sol = solve_ivp(f, (0.0, float(max(days.max(), 1e-3))), y0, t_eval=np.unique(np.r_[0.0, days]), method="LSODA",
                    rtol=1e-7, atol=atol, max_step=0.25)
    if not sol.success:
        raise RuntimeError(sol.message)
    eff = np.interp(days, sol.t, M.ethylene_efflux(sol.y[0], kd))
    return (eff, np.interp(days, sol.t, sol.y[8])) if return_chamber else eff


def sim_log(th, bar):
    try:
        v = P.logy(mb_simulate(th, bar))
    except Exception:
        return None
    return v if np.all(np.isfinite(v)) else None


def refit_mb(bars, seed=0):
    """As study3_hier.shared_refit (least squares on log efflux, 4 starts, +/-3 bounds) but with the mass balance."""
    rng = np.random.default_rng(seed)

    def resid(th):
        out = []
        for b in bars:
            v = sim_log(th, b)
            out.append(v - P.logy(b["efflux"]) if v is not None else np.full(len(b["days"]), 10.0))
        return np.concatenate(out)
    best = None
    for k in range(4):
        x0 = B.PUBLISHED_THETA + (rng.normal(0, 0.5, 4) if k else 0)
        r = least_squares(resid, x0, bounds=(B.PUBLISHED_THETA - 3, B.PUBLISHED_THETA + 3), max_nfev=200)
        if best is None or r.cost < best.cost:
            best = r
    return best.x, resid


def verify():
    OUT.mkdir(exist_ok=True)
    bars = B.load()
    res = dict(check1_fast_flow_equals_constant_inlet={}, check2_outlet_rms_log_published={})
    for b in bars:
        fast = dict(mb_bar(b), FR=1e4)      # deviation 1: 1e6 stalls the stiff solver
        e1 = mb_simulate(B.PUBLISHED_THETA, fast)
        e2 = B.simulate(B.PUBLISHED_THETA, PH.inlet_bar(b))
        res["check1_fast_flow_equals_constant_inlet"][b["barrel"]] = float(np.max(np.abs(e1 - e2) / np.maximum(np.abs(e2), 1e-12)))
        gd = b["gas_days"][(b["gas_days"] > 0) & (b["gas_days"] <= b["days"].max())]
        if len(gd):
            _, ch = mb_simulate(B.PUBLISHED_THETA, mb_bar(b), days=gd, return_chamber=True)
            meas = np.interp(gd, b["gas_days"], b["gas_mol"])
            res["check2_outlet_rms_log_published"][b["barrel"]] = dict(
                rms_log=float(np.sqrt(np.mean((np.log(ch + 1e-6) - np.log(meas + 1e-6)) ** 2))),
                sim_mol=ch.tolist(), measured_mol=meas.tolist(), days=gd.tolist(), variant=b["variant"])
    res["check1_pass"] = bool(max(res["check1_fast_flow_equals_constant_inlet"].values()) < 1e-4)
    (OUT / "verification.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("check1 max rel diff", max(res["check1_fast_flow_equals_constant_inlet"].values()), "pass", res["check1_pass"])
    for k, v in res["check2_outlet_rms_log_published"].items():
        print(k, v["variant"], round(v["rms_log"], 3))
    return res["check1_pass"]


def fold(h):
    import torch
    import study3_hier as S3
    f = OUT / f"fold_{h:02d}.npz"
    if f.exists():
        return h
    torch.set_num_threads(1)
    bars = B.load()
    mbs = [mb_bar(b) for b in bars]
    bins = [PH.inlet_bar(b) for b in bars]
    train = [i for i in range(NB) if i != h]
    y = P.logy(bars[h]["efflux"])
    em = S3.Emulator()
    em.load_state_dict(torch.load(S3.OUT / "emulator.pt"))
    em.eval()
    obs = [(i, bars[i]["days"], P.logy(bars[i]["efflux"])) for i in train]
    flat, rhat = S3.gibbs(em, obs, seed=S3.SEED + h)
    rng = np.random.default_rng(S3.SEED + 100 + h)
    draws = flat[rng.choice(len(flat), 300, replace=False)]
    mu, tau, sig = draws[:, :4], np.exp(draws[:, 4:8]), np.exp(draws[:, 8])
    theta_new = mu + tau * rng.standard_normal(mu.shape)
    m1, s1, m1_lo, m1_hi = [], [], [], []
    for j, th in enumerate(theta_new):
        v = sim_log(th, mbs[h])
        if v is not None:
            m1.append(v)
            s1.append(sig[j])
            if bars[h]["barrel"] in ("GWA18-T10", "GWA18-T11"):
                m1_lo.append(sim_log(th, mb_bar(bars[h], "low")))
                m1_hi.append(sim_log(th, mb_bar(bars[h], "high")))
    tb = [mbs[i] for i in train]
    th_ref, resid = refit_mb(tb, seed=h)
    r0 = resid(th_ref)
    J = np.column_stack([(resid(th_ref + 1e-4 * np.eye(4)[k]) - r0) / 1e-4 for k in range(4)])
    s2 = float(r0 @ r0 / (len(r0) - 4))
    C = np.linalg.inv(J.T @ J / s2 + np.eye(4))
    mean2 = th_ref - C @ (J.T @ r0 / s2 + (th_ref - B.PUBLISHED_THETA))
    rng2 = np.random.default_rng(B.BARRELS.index(bars[h]["barrel"]) + 7)
    a2 = [sim_log(t, mbs[h]) for t in rng2.multivariate_normal(mean2, C, 400)]
    a2_m = np.array([v for v in a2 if v is not None])
    tb_in = [bins[i] for i in train]
    gm, gs = P.gp_on(tb_in, bins[h])
    res4, res5, res6 = [], [], []
    for g in range(len(train)):
        inner_in = [tb_in[i] for i in range(len(train)) if i != g]
        inner_mb = [tb[i] for i in range(len(train)) if i != g]
        yg = P.logy(bars[train[g]]["efflux"])
        res4.append(np.abs(P.gp_on(inner_in, tb_in[g])[0] - yg))
        v = sim_log(refit_mb(inner_mb, seed=100 * h + g)[0], tb[g])
        res5.append(np.abs(v - yg) if v is not None else np.full(len(yg), np.inf))
        v6 = sim_log(B.PUBLISHED_THETA, tb[g])
        res6.append(np.abs(v6 - yg) if v6 is not None else np.full(len(yg), np.inf))
    np.savez(f, y=y, rhat=rhat, mae_check=np.nan, a1_m=np.array(m1), a1_s=np.array(s1), a2_m=a2_m, a2_s=np.sqrt(s2),
             gp_m=gm, gp_s=gs, refit_pt=sim_log(th_ref, mbs[h]), pub_pt=sim_log(B.PUBLISHED_THETA, mbs[h]),
             res4=np.concatenate(res4), res5=np.concatenate(res5), res6=np.concatenate(res6),
             a1_m_flow_low=np.array(m1_lo, dtype=float) if m1_lo else np.zeros((0, len(y))),
             a1_m_flow_high=np.array(m1_hi, dtype=float) if m1_hi else np.zeros((0, len(y))))
    print(f"fold {h} done ({len(m1)} F1m draws)", flush=True)
    return h


RENAME = {"A1_mech_hier": "F1m_mech_hier", "A2_mech_shared_laplace": "F2m_laplace", "A3_gp": "F3_gp",
          "A4_gp_conformal": "F4_gp_cvconformal", "A5_refit_conformal": "F5m_refit_cvconformal",
          "A6_published_conformal": "F6m_published_cvconformal"}


def main():
    if not json.loads((OUT / "verification.json").read_text(encoding="utf-8"))["check1_pass"]:
        raise SystemExit("verification (1) failed: kill")
    with ProcessPoolExecutor(max_workers=int(os.environ.get("S3M_WORKERS", "3"))) as ex:
        list(ex.map(fold, range(NB)))
    P.OUT = OUT
    sc = P.score_all()
    fc = {RENAME[k]: v for k, v in sc["forecasters"].items()}
    d = np.array([fc["F1m_mech_hier"]["per_barrel_is90"][b] - fc["F4_gp_cvconformal"]["per_barrel_is90"][b] for b in B.BARRELS])
    half = float(stats.t.ppf(0.975, NB - 1) * d.std(ddof=1) / np.sqrt(NB))
    lo, hi = float(d.mean() - half), float(d.mean() + half)
    s3i = json.loads((B.HERE / "results_study3i" / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    key3i = {"F1m_mech_hier": "F1_mech_hier", "F2m_laplace": "F2_mech_shared_laplace", "F3_gp": "F3_gp",
             "F4_gp_cvconformal": "F4_gp_cvconformal", "F5m_refit_cvconformal": "F5_refit_cvconformal",
             "F6m_published_cvconformal": "F6_published_cvconformal"}
    res = dict(protocol="protocol_study3m.json", note="POST HOC with respect to the data; forecasting mode fixed in the protocol.",
               n_readings=sc["n_readings"], forecasters=fc,
               primary=dict(barrel_weighted_diff_F1m_minus_F4_is90=float(d.mean()), t95=[lo, hi],
                            verdict="F1m better" if hi < 0 else ("F4 better" if lo > 0 else "no difference shown"),
                            ci_half_width=half, per_barrel_diff=dict(zip(B.BARRELS, d.round(3).tolist())),
                            barrels_F1m_better=int((d < 0).sum()),
                            sign_test_p=float(stats.binomtest(int((d < 0).sum()), NB).pvalue),
                            wilcoxon_p=float(stats.wilcoxon(d).pvalue), reading_weighted_bootstrap=sc["primary"]),
               change_vs_study3i_is90={k: fc[k]["interval_score_90"] - s3i[v]["interval_score_90"] for k, v in key3i.items()},
               study3_rhat=sc["study3_rhat"])
    (OUT / "scorecard.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["primary"], indent=1), flush=True)


if __name__ == "__main__":
    verify() if sys.argv[1:] == ["verify"] else main()
