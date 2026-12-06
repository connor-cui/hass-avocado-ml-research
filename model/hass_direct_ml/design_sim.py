"""Study 2c (protocol_2c.json): design-conditioned simulator and features.

A study 'design' replaces the barrel identity of Studies 2/2b, so a trained network can take a study it has
never seen:  T_C (measurement temperature), optional pre-storage (Tpre_C for dpre days, in air, before day 0),
chamber ethylene history gas_ppm on days 0..25 (linear between days), and the sampling days (integers 0..25).
Equations: the published 8-state Gwanpua model (model/Hass Avocado ML/step_2/mechanism.py), unchanged;
theta = (log Vmax, log kdiff_ref, log kclim_ref, logit fclim0) as in barrels.py.
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

import barrels as B

M = B.M
GRID = B.GRID_DAYS.astype(float)            # 0..25
NG = len(GRID)
N_FEAT = 3 * NG + 4


def ppm_to_mol(ppm, T_C):
    return np.asarray(ppm, float) * 1e-6 * B.P_ATM / (B.R_GAS * (T_C + 273.15))


MAX_RHS_EVALS = 50_000   # 6 Dec deviation: deterministic work cap; normal runs use <= ~2,100 evaluations


class SolverBudgetExceeded(RuntimeError):
    pass


def simulate_design(theta, des, days=None):
    """Exact efflux (nmol/kg/s) at the design's sampling days.  A run that needs more than MAX_RHS_EVALS
    right-hand-side evaluations (both phases together) raises SolverBudgetExceeded and is treated like any
    other failed simulation (6 Dec: one in chunk 0 of the bank otherwise ran for 15+ min without finishing)."""
    days = np.asarray(des["days"] if days is None else days, float)
    count = [0]

    def f(y, gas, cap, r):
        count[0] += 1
        if count[0] > MAX_RHS_EVALS:
            raise SolverBudgetExceeded("rhs evaluation budget exceeded")
        return M.rhs(y, gas, cap, r)
    params, fclim0 = B.theta_to_params(theta)
    if des["dpre"] > 0:
        rp = M.rates_at(des["Tpre_C"] + 273.15, params)
        y0 = list(M.initial_state(rp[0]))
        y0[1] = fclim0
        s1 = solve_ivp(lambda t, y: f(y, 0.0, params[0], rp), (0.0, des["dpre"]), y0, method="LSODA",
                       rtol=1e-7, atol=M.STATE_ATOL, max_step=1.0)
        if not s1.success:
            raise RuntimeError(s1.message)
        y0 = s1.y[:, -1]
    rates = M.rates_at(des["T_C"] + 273.15, params)
    if des["dpre"] <= 0:
        y0 = list(M.initial_state(rates[0]))
        y0[1] = fclim0
    gas = ppm_to_mol(des["gas_ppm"], des["T_C"])
    ch = lambda t: float(np.interp(t, GRID, gas))
    t_end = float(max(days.max(), 1e-3))
    sol = solve_ivp(lambda t, y: f(y, ch(t), params[0], rates), (0.0, t_end), y0,
                    t_eval=np.unique(np.r_[0.0, days]), method="LSODA", rtol=1e-7, atol=M.STATE_ATOL, max_step=0.25)
    if not sol.success:
        raise RuntimeError(sol.message)
    return np.interp(days, sol.t, M.ethylene_efflux(sol.y[0], rates[0]))


def design_vector(des):
    """Design part of the network input (length 2*NG... see features): gas history + 4 scalars."""
    has = float(des["dpre"] > 0)
    return np.r_[np.log10(np.asarray(des["gas_ppm"], float) + 0.01) / 2.0,
                 (des["T_C"] - 12.0) / 6.0, has, has * (des["Tpre_C"] - 5.0) / 5.0, des["dpre"] / 30.0]


def features(logeff_grid, design_vecs, rng=None, noise=True):
    """logeff_grid (n, NG) with NaN off-sample; design_vecs (n, NG+4). Returns (n, N_FEAT) float32."""
    mask = ~np.isnan(logeff_grid)
    y = np.nan_to_num(logeff_grid)
    if noise:
        sig = rng.uniform(0.1, 0.5, (len(y), 1))
        y = np.where(mask, y + sig * rng.standard_normal(y.shape), 0.0)
    return np.hstack([y, mask, design_vecs]).astype(np.float32)


def random_design(rng):
    """Training design distribution (protocol_2c.json)."""
    T = rng.uniform(4.0, 25.0)
    if rng.random() < 0.4:
        Tpre, dpre = rng.uniform(0.0, 12.0), rng.uniform(7.0, 45.0)
    else:
        Tpre, dpre = 0.0, 0.0
    u = rng.random()
    if u < 0.35:
        gas = np.zeros(NG)
    elif u < 0.60:
        gas = np.full(NG, 10 ** rng.uniform(-2, 2))
    else:
        k = rng.integers(3, 8)
        kd = np.unique(np.r_[0, np.sort(rng.choice(np.arange(1, 25), k - 2, replace=False)), 25])
        lv = np.clip(rng.uniform(-2, 1) + np.cumsum(np.r_[0, rng.normal(0, 0.6, len(kd) - 1)]), -2, 2)
        gas = 10 ** np.interp(GRID, kd, lv)
    L = int(rng.integers(5, 26))
    first = int(rng.integers(0, min(4, L - 3) + 1))
    n = int(rng.integers(4, min(12, L - first + 1) + 1))
    days = np.sort(rng.choice(np.arange(first, L + 1), n, replace=False)).astype(float)
    return dict(T_C=T, Tpre_C=Tpre, dpre=dpre, gas_ppm=gas, days=days)


def barrel_design(bar):
    """A Gwanpua barrel expressed as a design (gas history sampled on integer days)."""
    ppm = np.interp(GRID, bar["gas_days"], bar["gas_mol"]) / ppm_to_mol(1.0, bar["T_C"])
    return dict(T_C=bar["T_C"], Tpre_C=0.0, dpre=0.0, gas_ppm=ppm, days=bar["days"])


EAKS_SERIES = {   # Eaks 1983 Hass (master dataset), eligible series; chilling-injured 0 C 4/6 wk excluded
    "SER-e0617df3d355": dict(label="direct 20C control", Tpre_C=0.0, dpre=0.0),
    "SER-ee51f676f1e6": dict(label="2 wk 0C then 20C", Tpre_C=0.0, dpre=14.0),
    "SER-b4e9b067f4b1": dict(label="2 wk 10C then 20C", Tpre_C=10.0, dpre=14.0),
    "SER-4d6a62b732af": dict(label="4 wk 10C then 20C", Tpre_C=10.0, dpre=28.0),
    "SER-e3ba0b7cae88": dict(label="6 wk 10C then 20C", Tpre_C=10.0, dpre=42.0),
}


def eaks_designs():
    """Eaks 1983 series as (design, efflux nmol/kg/s). Flow-through assay in air -> chamber 0 ppm at 20 C."""
    from scripts.ethylene_dataset import load_master
    _, lab = load_master()
    out = {}
    for sid, meta in EAKS_SERIES.items():
        r = lab[lab.series_id == sid].sort_values("time_days")
        conv = 3600 * B.R_GAS * (20.0 + 273.15) / B.P_ATM
        des = dict(T_C=20.0, Tpre_C=meta["Tpre_C"], dpre=meta["dpre"], gas_ppm=np.zeros(NG),
                   days=r.time_days.astype(float).to_numpy())
        out[sid] = dict(label=meta["label"], design=des, efflux=r.ethylene_uL_kg_h.astype(float).to_numpy() / conv)
    return out


def grid_logeff(days, efflux):
    y = np.full(NG, np.nan, np.float32)
    y[np.rint(days).astype(int)] = np.log(np.asarray(efflux) + B.OFFSET)
    return y
