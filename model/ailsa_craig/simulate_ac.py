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
from scipy.integrate import odeint

R = 8.314            # J mol-1 K-1, as in the paper and the frozen core
P_ATM = 101325.0     # Pa
T_REF = 283.0        # K, Gwanpua 2018 Eq. 11
EA_DIFF = 19000.0    # J mol-1, Gwanpua 2018 Table 2 (transferred, fixed)
EA_CLIM = 59000.0    # J mol-1, Gwanpua 2018 Table 2 (transferred, fixed)
EA_VMAX = 0.0        # fixed at 0 in the paper
PHI0_NMOL = 2.2e-5   # initial efflux nmol kg-1 s-1, Gwanpua 2018 Table 2
RHO_TOMATO = 1000.0  # kg m-3, measured whole-tomato density (~930-1070)
RTOL, ATOL = 1e-8, 1e-12
F_TOL = 100 * RTOL   # allowed solver round-off outside 0 <= f <= 1


def arrhenius(kref, ea, temp_k):
    """Gwanpua 2018 Eq. 11 (same form as ethylene_model_core.arrhenius_rate)."""
    return kref * np.exp(-(ea / R) * (1.0 / temp_k - 1.0 / T_REF))


def _omf(f, b_tail, lo=0.0):
    """(1 - f) ** b_tail. Fix 2026-12-06 (code audit item 9): for a non-integer exponent, f a round-off above 1
    (allowed by F_TOL) gave NaN and the solver failed; 1 - f is clipped at `lo` when b_tail != 1. b_tail = 1 (the
    paper's Eq. 1) is left exactly as before."""
    if b_tail == 1.0:
        return 1.0 - f
    return np.clip(1.0 - f, lo, None) ** b_tail


def ethylene_rhs(t, y, vmax, kdiff, kclim, km_clim, c_out=0.0, p_ripe=0.0, b_tail=1.0, p_basal=0.0):
    """Gwanpua 2018 Eq. 1 (climacteric state) and Eq. 2 (endogenous ethylene mass balance).

    Labelled tomato extensions (both OFF by default, so defaults reproduce the paper exactly):
      p_ripe (mol m-3 d-1): sustained ethylene production by ripe tissue, + p_ripe * f in Eq. 2;
      b_tail (-): Eq. 1 uses (1 - f)**b_tail; b_tail > 1 slows the approach to f = 1 (slower decline).
    """
    c, f = y
    dfdt = kclim * c / (km_clim + c) * f * _omf(f, b_tail)  # Eq. 1 (b_tail = 1 in the paper)
    dcdt = vmax * dfdt + p_ripe * f + p_basal - kdiff * (c - c_out)   # Eq. 2 (p_ripe = p_basal = 0 in the paper)
    return [dcdt, dfdt]


def ethylene_rhs_lag(t, y, vmax, kdiff, kclim, km_clim, c_out=0.0, p_ripe=0.0, b_tail=1.0, p_basal=0.0,
                     k_lag=1.0):
    """Labelled tomato extension (critique 32, 2026-12-04; not in Gwanpua 2018): ethylene-forming capacity A
    follows the production demand Vmax*df/dt with a first-order lag, dA/dt = k_lag (Vmax df/dt - A), and
    Eq. 2 becomes dC/dt = A + p_ripe f + p_basal - kdiff (C - C_out). As k_lag -> infinity, A = Vmax df/dt
    and the paper's model is recovered. k_lag has no temperature dependence (assumption; data are 20-25 C)."""
    c, f, a = y
    dfdt = kclim * c / (km_clim + c) * f * _omf(f, b_tail)
    dcdt = a + p_ripe * f + p_basal - kdiff * (c - c_out)
    dadt = k_lag * (vmax * dfdt - a)
    return [dcdt, dfdt, dadt]


def qss_c0(vmax, kdiff, kclim, km_clim, f, p_ripe=0.0, b_tail=1.0, p_basal=0.0):
    """Exact positive fixed point of Eq. 2 (dC/dt = 0) at climacteric state f.

    kdiff*C*(Km + C) = Vmax*kclim*g*C + P*f*(Km + C), with g = f(1-f)^b, is the quadratic
    kdiff*C^2 + B*C - P*f*Km = 0 with B = kdiff*Km - Vmax*kclim*g - P*f. Its non-negative root is
    returned; with P = 0 this equals max(Vmax*kclim*g/kdiff - Km, 0) (the earlier formula).
    """
    g = f * _omf(f, b_tail)
    p = p_ripe * f + p_basal                       # constant production terms (p_basal: critique 31)
    b = kdiff * km_clim - vmax * kclim * g - p
    disc = b * b + 4.0 * kdiff * p * km_clim
    return (-b + np.sqrt(disc)) / (2.0 * kdiff)


def take_off_threshold(vmax, kdiff, kclim, km_clim, b_tail=1.0):
    """Smallest f at which the autocatalytic loop can start (P = 0, b = 1):
    kclim*f(1-f) = kdiff*Km/Vmax  ->  f* = (1 - sqrt(1 - 4*theta/kclim)) / 2, theta = kdiff*Km/Vmax.
    Returns nan if no f in (0, 1) satisfies it (the loop can never start)."""
    if b_tail != 1.0:
        grid = np.linspace(1e-6, 1 - 1e-6, 200001)
        ok = vmax * kclim * grid * (1 - grid) ** b_tail > kdiff * km_clim
        return float(grid[ok][0]) if ok.any() else float("nan")
    theta = kdiff * km_clim / vmax
    disc = 1.0 - 4.0 * theta / kclim
    return float((1.0 - np.sqrt(disc)) / 2.0) if disc > 0 else float("nan")


def efflux_nmol(c, kdiff, rho):
    """Gwanpua 2018 Eq. 4: phi_eff = kdiff [C2H4] 1e9 / (86400 rho), nmol kg-1 s-1."""
    return kdiff * np.asarray(c) * 1e9 / (86400.0 * rho)


def nmol_s_to_ul_h(phi, temp_k):
    """nmol kg-1 s-1 -> uL kg-1 h-1 using the ideal-gas volume at temp_k and 101325 Pa."""
    return np.asarray(phi) * 3600.0 * R * temp_k / P_ATM


def simulate_efflux(times, vmax, kdiff_ref, kclim_ref, km_clim, f0, temp_c,
                    rho=RHO_TOMATO, phi0=PHI0_NMOL, ea_diff=EA_DIFF, ea_clim=EA_CLIM,
                    assay_temp_c=None, return_states=False, c0_mode="phi0", p_ripe=0.0, b_tail=1.0,
                    p_basal=0.0, k_lag=None):
    """Simulate ethylene efflux (uL kg-1 h-1) at `times` (days, >= 0) for one series.

    vmax, kdiff_ref, kclim_ref are reference-temperature (283 K) values as in the paper;
    Vmax has no temperature dependence (EaC2H4 = 0 in the paper).

    c0_mode: "phi0" (paper: initial ethylene from a small initial efflux phi0) or "qss"
    (tomato choice: internal ethylene starts at the non-trivial fixed point of Eq. 2 for the
    starting climacteric state, C0 = Vmax*kclim*f0(1-f0)/kdiff - Km, floored at the phi0 value;
    justified because tomato exchanges ethylene within hours, so C is near balance at harvest).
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
    if c0_mode == "qss":
        c0 = max(c0, qss_c0(vmax_t, kdiff, kclim, km_clim, f0, p_ripe, b_tail, p_basal))
    elif c0_mode != "phi0":
        raise ValueError("c0_mode must be 'phi0' or 'qss'")
    order = np.argsort(times)
    t_sorted = times[order]
    grid = np.unique(np.r_[0.0, t_sorted])
    if grid.size == 1:
        sol_y = np.array([[c0], [f0]])
    else:
        # Fortran LSODA (same method as the frozen core's solve_ivp "LSODA"), far less overhead.
        if k_lag is None:
            y, info = odeint(ethylene_rhs, [c0, f0], grid,
                             args=(vmax_t, kdiff, kclim, km_clim, 0.0, p_ripe, b_tail, p_basal),
                             tfirst=True, rtol=RTOL, atol=ATOL, full_output=True, mxstep=50000)
        else:
            # A starts in balance with the production demand at (C0, f0), so the start is a steady state too.
            a0 = vmax_t * kclim * c0 / (km_clim + c0) * f0 * _omf(f0, b_tail)
            y, info = odeint(ethylene_rhs_lag, [c0, f0, a0], grid,
                             args=(vmax_t, kdiff, kclim, km_clim, 0.0, p_ripe, b_tail, p_basal, k_lag),
                             tfirst=True, rtol=RTOL, atol=ATOL, full_output=True, mxstep=50000)
        if info.get("message") != "Integration successful.":
            raise RuntimeError(f"ODE solver failed: {info.get('message')}")
        sol_y = y.T
    c_at = np.interp(t_sorted, grid, sol_y[0])
    f_at = np.interp(t_sorted, grid, sol_y[1])
    # Fix (2026-12-05): the f bounds were checked to 1e-9, tighter than the solver's own relative error
    # (RTOL = 1e-8), so f = 1.0000000014 near full ripeness raised an error (4-lab ripe LOLO, GAM20 fold).
    # F_TOL is 100x RTOL: it still catches real escapes from [0, 1] but not solver round-off.
    if np.any(c_at < -1e-10) or np.any(f_at < -F_TOL) or np.any(f_at > 1 + F_TOL):
        raise RuntimeError("non-physical trajectory")
    out = np.empty_like(times)
    out[order] = nmol_s_to_ul_h(efflux_nmol(c_at, kdiff, rho), assay_k)
    if return_states:
        c_full = np.empty_like(times); f_full = np.empty_like(times)
        c_full[order] = c_at; f_full[order] = f_at
        return out, c_full, f_full
    return out


def _rhs_multi(t, y, vmax, kdiff, kclim, km_clim, p_ripe, b_tail, p_basal):
    n = y.size // 2
    c, f = y[:n], y[n:]
    dfdt = kclim * c / (km_clim + c) * f * _omf(f, b_tail)
    return np.concatenate([vmax * dfdt + p_ripe * f + p_basal - kdiff * c, dfdt])


def _jac_multi(t, y, vmax, kdiff, kclim, km_clim, p_ripe, b_tail, p_basal):
    """Analytic Jacobian of _rhs_multi (each fruit couples only its own c and f)."""
    n = y.size // 2
    c, f = y[:n], y[n:]
    g = f * _omf(f, b_tail)
    dg = _omf(f, b_tail) - (b_tail * f * _omf(f, b_tail - 1.0, lo=1e-12) if b_tail != 1.0 else f)
    h = kclim * c / (km_clim + c)
    dh = kclim * km_clim / (km_clim + c) ** 2
    i = np.arange(n)
    J = np.zeros((2 * n, 2 * n))
    J[i, i] = vmax * dh * g - kdiff
    J[i, n + i] = vmax * h * dg + p_ripe
    J[n + i, i] = dh * g
    J[n + i, n + i] = h * dg
    return J


def simulate_efflux_multi(times, vmax, kdiff_ref, kclim_ref, km_clim, f0s, temp_c,
                          rho=RHO_TOMATO, phi0=PHI0_NMOL, ea_diff=EA_DIFF, ea_clim=EA_CLIM,
                          c0_mode="qss", p_ripe=0.0, b_tail=1.0, p_basal=0.0):
    """Many independent fruit (one f0 each) solved as one stacked ODE system; returns (len(f0s), len(times)).
    Same equations, start and units as simulate_efflux (no lag state). Used by the fruit-spread extension
    (critique fix, 2026-12-04) so an accurate many-node quadrature stays affordable. AI-written (Claude)."""
    times = np.asarray(times, dtype=float)
    f0s = np.asarray(f0s, dtype=float)
    if times.ndim != 1 or times.size == 0 or not np.all(np.isfinite(times)) or times.min() < 0:
        raise ValueError("times must be a non-empty 1-D array of finite days >= 0")
    if np.any(f0s <= 0) or np.any(f0s >= 1):
        raise ValueError("f0 must be in (0, 1)")
    temp_k = temp_c + 273.15
    kdiff = arrhenius(kdiff_ref, ea_diff, temp_k)
    kclim = arrhenius(kclim_ref, ea_clim, temp_k)
    vmax_t = arrhenius(vmax, EA_VMAX, temp_k)
    cfloor = phi0 * 86400.0 * rho / (kdiff * 1e9)
    if c0_mode == "qss":
        c0 = np.array([max(cfloor, qss_c0(vmax_t, kdiff, kclim, km_clim, f, p_ripe, b_tail, p_basal)) for f in f0s])
    else:
        c0 = np.full(f0s.size, cfloor)
    order = np.argsort(times)
    t_sorted = times[order]
    grid = np.unique(np.r_[0.0, t_sorted])
    n = f0s.size
    if grid.size == 1:
        sol = np.r_[c0, f0s][None, :]
    else:
        sol, info = odeint(_rhs_multi, np.r_[c0, f0s], grid, Dfun=_jac_multi,
                           args=(vmax_t, kdiff, kclim, km_clim, p_ripe, b_tail, p_basal),
                           tfirst=True, rtol=RTOL, atol=ATOL, full_output=True, mxstep=50000)
        if info.get("message") != "Integration successful.":
            raise RuntimeError(f"ODE solver failed: {info.get('message')}")
    c_at = np.array([np.interp(t_sorted, grid, sol[:, j]) for j in range(n)])
    f_at = np.array([np.interp(t_sorted, grid, sol[:, n + j]) for j in range(n)])
    if np.any(c_at < -1e-10) or np.any(f_at < -F_TOL) or np.any(f_at > 1 + F_TOL):   # see simulate_efflux
        raise RuntimeError("non-physical trajectory")
    out = np.empty((n, times.size))
    out[:, order] = nmol_s_to_ul_h(efflux_nmol(c_at, kdiff, rho), temp_k)
    return out
