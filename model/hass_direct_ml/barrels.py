"""Shared Gwanpua-barrel data and exact simulator for studies 2 and 3 (protocol.json).

Equations: model/Hass Avocado ML/step_2/mechanism.py (published eight-state Gwanpua 2018 model), unchanged.
theta = (log Vmax, log kdiff_ref, log kclim_ref, logit fclim0); kEsoft and kEHue published (they do not
affect ethylene). Each barrel is driven by its digitised outlet-gas history (linear between knots).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "model" / "Hass Avocado ML" / "step_2"))
import mechanism as M  # noqa: E402

R_GAS, P_ATM = 8.314, 101325.0
GRID_DAYS = np.arange(0, 26)                       # 0..25 day grid used by the networks
BARRELS = ["GWA18-T01", "GWA18-T02", "GWA18-T03", "GWA18-T04", "GWA18-T05", "GWA18-T06",
           "GWA18-T08", "GWA18-T09", "GWA18-T10", "GWA18-T11"]
PUBLISHED_THETA = np.array([math.log(0.49), math.log(1.36), math.log(0.35), math.log(0.24 / 0.76)])
OFFSET = 0.01                                      # log(efflux + 0.01), efflux in nmol/kg/s


def load(variant_rule="low"):
    """Per barrel: temperature (C), gas knots (days, mol/m3), observed days and efflux (nmol/kg/s)."""
    from scripts.ethylene_dataset import load_master
    h = pd.read_csv(ROOT / "model" / "Hass Avocado ML" / "chamber_ethylene" / "histories.csv")
    _, lab = load_master()
    out = []
    for b in BARRELS:
        hb = h[h.barrel_id == b]
        variants = set(hb.variant)
        v = "measured_trace" if "measured_trace" in variants else f"assumption_{variant_rule}"
        hb = hb[hb.variant == v].sort_values("day")
        sid = hb.series_id.iloc[0]
        T_C = float(hb.storage_temp_C.iloc[0])
        r = lab[lab.series_id == sid].sort_values("time_days")
        conv = 3600 * R_GAS * (T_C + 273.15) / P_ATM          # nmol/kg/s -> uL/kg/h
        eff = r.ethylene_uL_kg_h.astype(float).to_numpy() / conv
        out.append(dict(barrel=b, series_id=sid, variant=v, T_C=T_C,
                        gas_days=hb.day.to_numpy(float), gas_mol=hb.outlet_mol_m3.to_numpy(float),
                        days=r.time_days.astype(float).to_numpy(), efflux=eff))
    return out


def chamber_fn(bar):
    d, g = bar["gas_days"], bar["gas_mol"]
    return lambda t: float(np.interp(t, d, g))


def theta_to_params(theta):
    v, kd, kc, lf = theta
    return (math.exp(v), math.exp(kd), math.exp(kc), M.PUBLISHED[3], M.PUBLISHED[4]), 1 / (1 + math.exp(-lf))


def simulate(theta, bar, days=None):
    """Exact efflux (nmol/kg/s) at `days` (default: the barrel's observed days)."""
    days = bar["days"] if days is None else np.asarray(days, float)
    params, fclim0 = theta_to_params(theta)
    T = bar["T_C"] + 273.15
    rates = M.rates_at(T, params)
    y0 = list(M.initial_state(rates[0]))
    y0[1] = fclim0
    ch = chamber_fn(bar)
    t_end = float(max(days.max(), 1e-3))
    sol = solve_ivp(lambda t, y: M.rhs(y, ch(t), params[0], rates), (0.0, t_end), y0,
                    t_eval=np.unique(np.r_[0.0, days]), method="LSODA", rtol=1e-7, atol=M.STATE_ATOL, max_step=0.25)
    if not sol.success:
        raise RuntimeError(sol.message)
    eff = M.ethylene_efflux(sol.y[0], rates[0])
    return np.interp(days, sol.t, eff)


def on_grid(bar_days, values):
    """Place values observed on integer days onto GRID_DAYS with a mask."""
    x = np.zeros(len(GRID_DAYS), np.float32)
    m = np.zeros(len(GRID_DAYS), np.float32)
    idx = np.rint(bar_days).astype(int)
    x[idx] = values
    m[idx] = 1.0
    return x, m
