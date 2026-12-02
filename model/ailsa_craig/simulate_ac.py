"""Ethylene-module simulator for fitting Gwanpua, Qian & East (2018) to Ailsa Craig tomato data.

Why this adapter exists
-----------------------
`model/ethylene_model_core.py` (frozen) hard-codes 25 C, days 0-9, rho = 1194.1 kg m-3 and
Km_clim = 0.016 mol m-3 as module constants, so it cannot be fitted to Ailsa Craig series at
20-25 C over up to 20 days with Km_clim estimated. This module restates ONLY the ethylene part
of the same equations (Gwanpua 2018 Eqs. 1, 2, 4 and Arrhenius Eq. 11) with those constants as
arguments. `tests/test_ailsa_craig_simulator.py` checks that, given the frozen constants, it
reproduces the frozen implementation's derivatives and its fitted cherry-tomato efflux exactly.

Units: time d; [C2H4] mol m-3; Vmax mol m-3 d-1; kdiff, kclim d-1; efflux returned in
uL kg-1 h-1 (gas volume at the assay temperature, 101325 Pa).
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

R = 8.314            # J mol-1 K-1, as in the paper and the frozen core
P_ATM = 101325.0     # Pa
T_REF = 283.0        # K, Gwanpua 2018 Eq. 11
EA_DIFF = 19000.0    # J mol-1, Gwanpua 2018 Table 2 (transferred, fixed)
EA_CLIM = 59000.0    # J mol-1, Gwanpua 2018 Table 2 (transferred, fixed)
EA_VMAX = 0.0        # fixed at 0 in the paper
PHI0_NMOL = 2.2e-5   # initial efflux nmol kg-1 s-1, Gwanpua 2018 Table 2
RHO_TOMATO = 1000.0  # kg m-3, measured whole-tomato density (~930-1070)
RTOL, ATOL = 1e-8, 1e-12


def arrhenius(kref, ea, temp_k):
    """Gwanpua 2018 Eq. 11 (same form as ethylene_model_core.arrhenius_rate)."""
    return kref * np.exp(-(ea / R) * (1.0 / temp_k - 1.0 / T_REF))


def ethylene_rhs(t, y, vmax, kdiff, kclim, km_clim, c_out=0.0):
    """Gwanpua 2018 Eq. 1 (climacteric state) and Eq. 2 (endogenous ethylene mass balance)."""
    c, f = y
    dfdt = kclim * c / (km_clim + c) * f * (1.0 - f)          # Eq. 1
    dcdt = vmax * dfdt - kdiff * (c - c_out)                    # Eq. 2
    return [dcdt, dfdt]


def efflux_nmol(c, kdiff, rho):
    """Gwanpua 2018 Eq. 4: phi_eff = kdiff [C2H4] 1e9 / (86400 rho), nmol kg-1 s-1."""
    return kdiff * np.asarray(c) * 1e9 / (86400.0 * rho)


def nmol_s_to_ul_h(phi, temp_k):
    """nmol kg-1 s-1 -> uL kg-1 h-1 using the ideal-gas volume at temp_k and 101325 Pa."""
    return np.asarray(phi) * 3600.0 * R * temp_k / P_ATM


def simulate_efflux(times, vmax, kdiff_ref, kclim_ref, km_clim, f0, temp_c,
                    rho=RHO_TOMATO, phi0=PHI0_NMOL, ea_diff=EA_DIFF, ea_clim=EA_CLIM,
                    assay_temp_c=None, return_states=False):
    """Simulate ethylene efflux (uL kg-1 h-1) at `times` (days, >= 0) for one series.

    vmax, kdiff_ref, kclim_ref are reference-temperature (283 K) values as in the paper;
    Vmax has no temperature dependence (EaC2H4 = 0 in the paper).
    """
    times = np.asarray(times, dtype=float)
    if times.ndim != 1 or times.size == 0 or not np.all(np.isfinite(times)) or times.min() < 0:
        raise ValueError("times must be a non-empty 1-D array of finite days >= 0")
    if not (0.0 < f0 < 1.0):
        raise ValueError("f0 must be in (0, 1)")
    if min(vmax, kdiff_ref, kclim_ref, km_clim, rho) <= 0:
        raise ValueError("rates, Km and rho must be positive")
    temp_k = temp_c + 273.15
    assay_k = temp_k if assay_temp_c is None else assay_temp_c + 273.15
    kdiff = arrhenius(kdiff_ref, ea_diff, temp_k)
    kclim = arrhenius(kclim_ref, ea_clim, temp_k)
    vmax_t = arrhenius(vmax, EA_VMAX, temp_k)
    c0 = phi0 * 86400.0 * rho / (kdiff * 1e9)                   # inverse of Eq. 4 (paper Fig. 1)
    order = np.argsort(times)
    t_sorted = times[order]
    t_end = max(t_sorted[-1], 1e-9)
    sol = solve_ivp(ethylene_rhs, (0.0, t_end), [c0, f0], t_eval=np.unique(np.r_[0.0, t_sorted]),
                    args=(vmax_t, kdiff, kclim, km_clim), method="LSODA", rtol=RTOL, atol=ATOL)
    if not sol.success:
        raise RuntimeError(f"ODE solver failed: {sol.message}")
    c_at = np.interp(t_sorted, sol.t, sol.y[0])
    f_at = np.interp(t_sorted, sol.t, sol.y[1])
    if np.any(c_at < -1e-10) or np.any(f_at < -1e-9) or np.any(f_at > 1 + 1e-9):
        raise RuntimeError("non-physical trajectory")
    out = np.empty_like(times)
    out[order] = nmol_s_to_ul_h(efflux_nmol(c_at, kdiff, rho), assay_k)
    if return_states:
        c_full = np.empty_like(times); f_full = np.empty_like(times)
        c_full[order] = c_at; f_full[order] = f_at
        return out, c_full, f_full
    return out
