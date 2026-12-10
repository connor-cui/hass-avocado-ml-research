"""Gwanpua 2018 Eqs. 1, 2, 4, 11 in the frozen protocol's parameterisation (section 7).

AI-written (Claude), 2026-12-10. Wraps `model/ailsa_craig/simulate_ac.py` (imported unchanged).

Parameterisation (frozen protocol section 7, revision 6-9):
  shared: theta25 = kdiff(25 C) Km_clim / Vmax, kclim25 = kclim at 25 C, Ea_clim (J/mol);
  fixed:  Km_clim = Ailsa Craig value, kdiff(25 C) = 15 d-1 (sensitivities 10, 25), Ea_diff 19 kJ/mol, Ea_Vmax 0,
          rho 1000 kg m-3, quasi-steady-state start (c0_mode="qss");
  derived: Vmax = kdiff(25 C) Km_clim / theta25 (mol m-3, Ea 0);
  per batch: absolute f0 (A3 lot shared; one per A1 trace); one log lab scale.
Reference conversion to simulate_ac's 283 K: k_ref = k_25 exp((Ea/R)(1/298.15 - 1/283)).
"""
from __future__ import annotations

import json
import hashlib

import numpy as np
from scipy.integrate import odeint

from . import ROOT
from model.ailsa_craig import simulate_ac as S

T25 = 298.15
AC_FIT = ROOT / "results" / "ailsa_craig_fit" / "fit_qss_k15_lw_x4.json"
AC_FIT_SHA256 = "afdc298bf2f8229c53059462b38b2b22990dded9e7034672f9960101ef0eae09"
KDIFF25 = 15.0
EA_CLIM_AVOCADO = 59000.0


def _load_ac():
    raw = AC_FIT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != AC_FIT_SHA256:
        raise RuntimeError("Ailsa Craig frozen fit changed; hash mismatch")
    sh = json.loads(raw)["shared"]
    km = sh["Km_clim"]
    kdiff25_ac = sh["kdiff_ref"] * np.exp(-(S.EA_DIFF / S.R) * (1 / T25 - 1 / S.T_REF))
    kclim25_ac = sh["kclim_ref"] * np.exp(-(sh["Ea_clim"] / S.R) * (1 / T25 - 1 / S.T_REF))
    theta25_ac = kdiff25_ac * km / sh["Vmax"]
    return {"Km_clim": km, "theta25": theta25_ac, "kclim25": kclim25_ac, "kdiff25": kdiff25_ac}


AC = _load_ac()
KM_CLIM = AC["Km_clim"]


def to_ref(k25, ea):
    """Rate at 25 C -> rate at simulate_ac's T_REF (283 K)."""
    return k25 * np.exp((ea / S.R) * (1 / T25 - 1 / S.T_REF))


def rates_at(temp_c, theta25, kclim25, ea_clim, kdiff25=KDIFF25, km=KM_CLIM):
    """kdiff(T), kclim(T), Vmax and theta(T) at temperature temp_c."""
    tk = temp_c + 273.15
    vmax = kdiff25 * km / theta25
    kdiff = S.arrhenius(to_ref(kdiff25, S.EA_DIFF), S.EA_DIFF, tk)
    kclim = S.arrhenius(to_ref(kclim25, ea_clim), ea_clim, tk)
    return {"vmax": vmax, "kdiff": kdiff, "kclim": kclim, "theta": kdiff * km / vmax}


def fstar(temp_c, theta25, kclim25, ea_clim, kdiff25=KDIFF25, km=KM_CLIM):
    """Take-off threshold f*(T); nan when 4 theta(T)/kclim(T) >= 1 (no take-off possible)."""
    r = rates_at(temp_c, theta25, kclim25, ea_clim, kdiff25, km)
    return S.take_off_threshold(r["vmax"], r["kdiff"], r["kclim"], km)


def efflux(times, theta25, kclim25, ea_clim, f0, temp_c, log_scale=0.0, kdiff25=KDIFF25, km=KM_CLIM,
           return_states=False):
    """Predicted efflux (uL kg-1 h-1) from mature-green day 0 with absolute f0, QSS start, times lab-scaled."""
    vmax = kdiff25 * km / theta25
    out = S.simulate_efflux(np.asarray(times, float), vmax, to_ref(kdiff25, S.EA_DIFF), to_ref(kclim25, ea_clim),
                            km, f0, temp_c, ea_clim=ea_clim, c0_mode="qss", return_states=return_states)
    if return_states:
        y, c, f = out
        return y * np.exp(log_scale), c, f
    return out * np.exp(log_scale)


def state_at(t, theta25, kclim25, ea_clim, f0, temp_c, kdiff25=KDIFF25, km=KM_CLIM):
    """(f, C) of the development trajectory at time t (days) at temperature temp_c (section 8)."""
    _, c, f = efflux(np.array([t]), theta25, kclim25, ea_clim, f0, temp_c, kdiff25=kdiff25, km=km,
                     return_states=True)
    return float(f[0]), float(c[0])


def efflux_from_state(times, f_start, c_start, theta25, kclim25, ea_clim, temp_c, log_scale=0.0,
                      kdiff25=KDIFF25, km=KM_CLIM):
    """Efflux at `times` (days from the external day 0) starting from state (f_start, c_start) (section 8)."""
    r = rates_at(temp_c, theta25, kclim25, ea_clim, kdiff25, km)
    times = np.asarray(times, float)
    order = np.argsort(times)
    grid = np.unique(np.r_[0.0, times[order]])
    if grid.size == 1:
        c_at = np.full(times.shape, c_start)
    else:
        y, info = odeint(S.ethylene_rhs, [c_start, f_start], grid, args=(r["vmax"], r["kdiff"], r["kclim"], km),
                         tfirst=True, rtol=S.RTOL, atol=S.ATOL, full_output=True, mxstep=50000)
        if info.get("message") != "Integration successful.":
            raise RuntimeError(f"ODE solver failed: {info.get('message')}")
        c_at = np.interp(times, grid, y[:, 0])
    out = S.nmol_s_to_ul_h(S.efflux_nmol(c_at, r["kdiff"], S.RHO_TOMATO), temp_c + 273.15)
    return out * np.exp(log_scale)


def qss_c(f, temp_c, theta25, kclim25, ea_clim, kdiff25=KDIFF25, km=KM_CLIM):
    """Quasi-steady-state internal ethylene at climacteric state f (floored at the gas seed), as simulate_ac."""
    r = rates_at(temp_c, theta25, kclim25, ea_clim, kdiff25, km)
    c_seed = S.PHI0_NMOL * 86400.0 * S.RHO_TOMATO / (r["kdiff"] * 1e9)
    return max(c_seed, S.qss_c0(r["vmax"], r["kdiff"], r["kclim"], km, f))
