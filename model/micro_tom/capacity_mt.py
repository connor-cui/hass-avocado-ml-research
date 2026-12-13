"""Exploratory repair E1 (not a declared variant; never the verdict): ethylene-production capacity that falls as the
climacteric completes.

Eq. 2 of Gwanpua et al. (2018) becomes dC/dt = Vmax (1 - f)^cap df/dt - kdiff C; Eq. 1 is unchanged. With cap = 0 the
paper's model is recovered. On the log scale the peak still rises at about +kclim but now falls at about
-(1 + cap) kclim, the asymmetry the Phase 7 diagnostics asked for (post-peak decline faster than the rise). The
biological reading is the post-climacteric loss of ACC oxidase activity in tomato (Van de Poel et al. 2012), as an
F-tied capacity term rather than a sixth state. See results/phase7_repair_research.md.
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import odeint

from model.ailsa_craig.simulate_ac import (ATOL, EA_CLIM, EA_DIFF, EA_VMAX, F_TOL, PHI0_NMOL, RHO_TOMATO, RTOL,
                                           arrhenius, efflux_nmol, nmol_s_to_ul_h)
from model.micro_tom import fit_mt as F

CAP_LO, CAP_HI = 1e-3, 30.0
CAP_NESTED = CAP_LO          # start that reproduces the base model to within the bound


def _rhs(t, y, vmax, kdiff, kclim, km, cap):
    c, f = y
    omf = max(1.0 - f, 0.0)
    dfdt = kclim * c / (km + c) * f * omf
    return [vmax * omf ** cap * dfdt - kdiff * c, dfdt]


def qss_c0(vmax, kdiff, kclim, km, f, cap):
    return max(vmax * (1.0 - f) ** cap * kclim * f * (1.0 - f) / kdiff - km, 0.0)


def threshold(vmax, kdiff, kclim, km, cap):
    grid = np.linspace(1e-6, 1 - 1e-6, 200001)
    ok = vmax * kclim * grid * (1 - grid) ** (1.0 + cap) > kdiff * km
    return float(grid[ok][0]) if ok.any() else float("nan")


def simulate_efflux_cap(times, vmax, kdiff_ref, kclim_ref, km_clim, f0, temp_c, cap, ea_clim=EA_CLIM,
                        rho=RHO_TOMATO, phi0=PHI0_NMOL):
    times = np.asarray(times, float)
    if not (0.0 < f0 < 1.0):
        raise ValueError("f0 must be in (0, 1)")
    temp_k = temp_c + 273.15
    kdiff = arrhenius(kdiff_ref, EA_DIFF, temp_k)
    kclim = arrhenius(kclim_ref, ea_clim, temp_k)
    vmax_t = arrhenius(vmax, EA_VMAX, temp_k)
    c0 = max(phi0 * 86400.0 * rho / (kdiff * 1e9), qss_c0(vmax_t, kdiff, kclim, km_clim, f0, cap))
    order = np.argsort(times)
    grid = np.unique(np.r_[0.0, times[order]])
    if grid.size == 1:
        sol = np.array([[c0], [f0]])
    else:
        y, info = odeint(_rhs, [c0, f0], grid, args=(vmax_t, kdiff, kclim, km_clim, cap), tfirst=True,
                         rtol=RTOL, atol=ATOL, full_output=True, mxstep=50000)
        if info.get("message") != "Integration successful.":
            raise RuntimeError(f"ODE solver failed: {info.get('message')}")
        sol = y.T
    c_at = np.interp(times[order], grid, sol[0])
    f_at = np.interp(times[order], grid, sol[1])
    if np.any(c_at < -1e-10) or np.any(f_at < -F_TOL) or np.any(f_at > 1 + F_TOL):
        raise RuntimeError("non-physical trajectory")
    out = np.empty_like(times)
    out[order] = nmol_s_to_ul_h(efflux_nmol(c_at, kdiff, rho), temp_k)
    return out


def logit_fstar(shared, temp_c):
    tk = temp_c + 273.15
    fs = threshold(shared["Vmax"], arrhenius(shared["kdiff_ref"], EA_DIFF, tk),
                   arrhenius(shared["kclim_ref"], shared.get("Ea_clim", F.EA_CLIM_DEFAULT), tk),
                   shared["Km_clim"], shared["cap"])
    return float(np.log(fs / (1 - fs))) if np.isfinite(fs) and 0 < fs < 1 else None


class ProblemCap(F.Problem):
    """F.Problem with one extra free shared parameter, log cap (no prior; bounded)."""

    def __init__(self, series, **kw):
        super().__init__(series, **kw)
        self.free_shared = self.free_shared + ["cap"]

    def bounds(self):
        names = self.free_shared[:-1]
        lo = [F.LOG_LO[F.SHARED_ALL.index(n)] for n in names] + [np.log(CAP_LO)] + [-8.0] * self.ns + [-3.0] * self.nl
        hi = [F.LOG_HI[F.SHARED_ALL.index(n)] for n in names] + [np.log(CAP_HI)] + [6.0] * self.ns + [3.0] * self.nl
        return np.array(lo), np.array(hi)

    @staticmethod
    def _logit_fstar(shared, temp_c):
        return logit_fstar(shared, temp_c)

    def options(self):
        o = super().options()
        o["exploratory"] = "E1 capacity (1 - f)^cap"
        return o

    def predict(self, shared, f0_i, s_lab, ser, times=None):
        t = ser["t"] if times is None else times
        return np.exp(s_lab) * simulate_efflux_cap(t, shared["Vmax"], shared["kdiff_ref"], shared["kclim_ref"],
                                                   shared["Km_clim"], float(f0_i), ser["temp"], shared["cap"],
                                                   ea_clim=shared.get("Ea_clim", F.EA_CLIM_DEFAULT))
