"""Side-effect-free simulation snapshot for the synthetic-method notebooks.

Scientific definitions copied verbatim from tagged cells of Synthetic_Data_Tomato.ipynb.
The authoritative notebook remains the editing source. This small module never fits,
plots or writes files on import. Regenerate and verify parity if that model changes.
Fitted parameters are the verified existing real-data fit, not newly estimated here.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import expit, logit

RTOL, ATOL = 1e-8, 1e-10

t_obs = np.array([0.,3.,5.,7.,9.])

ethylene_obs = np.array([0.,1.,11.,29.,10.])

hue_obs = np.array([65.38,51.56,33.72,23.38,14.12])

T, HUE_UNIT = 298.15, "degrees"

R, P_atm, Tref = 8.314, 101325., 283.

Eadiff, Eaclim, EaEHue = 19000.,59000.,275000.

Km_clim, Km_EHue = .016,.00047

kHue_ref, kEHue_deg = .0021,0.

EHue_0, EHue_pre_0, phi_eff_0 = 1.4,98.6,2.2e-5

rho, C2H4out, Huefix, Hue_0 = 1194.1,0.,0.,float(hue_obs[0])

PARAMETER_NAMES = ["Vmax_C2H4","kdiff_ref","kclim_ref","kEHue_ref","fclim_0"]

AVOCADO_START = np.array([.49,1.36,.35,.10,.24])

def arrhenius_rate(kref, Ea, temperature):
    return kref * np.exp(-(Ea / R) * (1 / temperature - 1 / Tref))

def ethylene_efflux(C2H4, kdiff):
    return kdiff * C2H4 * 1e9 / (86400 * rho)

def nmol_to_ul(rate):
    return np.asarray(rate) * 3600 * R * T / P_atm

def initial_C2H4_from_efflux(phi0, kdiff):
    return phi0 * 86400 * rho / (kdiff * 1e9)

def fruit_model(t, y, Vmax_C2H4, kdiff, kclim, kEHue):
    C2H4, fclim, EHue, EHue_pre, Hue = y
    dfclim = kclim * C2H4 / (Km_clim + C2H4) * fclim * (1 - fclim)  # Eq. 1
    dC2H4 = Vmax_C2H4 * dfclim - kdiff * (C2H4 - C2H4out)  # Eq. 2
    activation = kEHue * EHue_pre * C2H4 / (Km_EHue + C2H4)
    dEHue = activation - kEHue_deg * EHue  # Eq. 9
    dEHue_pre = -activation  # Eq. 10
    dHue = -kHue_ref * EHue * (Hue - Huefix)  # Eq. 8
    return [dC2H4, dfclim, dEHue, dEHue_pre, dHue]

def effective_rates(p):
    return arrhenius_rate(np.asarray(p)[1:4], np.array([Eadiff, Eaclim, EaEHue]), T)

def pack_parameters(p):
    return np.r_[np.log(p[:4]), logit(p[4])]

def unpack_parameters(q):
    return np.r_[np.exp(q[:4]), expit(q[4])]

lower = np.r_[np.log([1e-6,1e-4,1e-4,1e-4]),-10.]

upper = np.r_[np.log([20.,20.,20.,20.]),4.]

def simulate(p, times, rtol=RTOL, atol=ATOL, method="LSODA"):
    if np.iscomplexobj(p):
        raise ValueError("Model parameters must be real; complex parts cannot be discarded.")
    p = np.asarray(p, dtype=float)
    if p.shape != (5,) or not np.all(np.isfinite(p)) or np.any(p[:4] <= 0) or not 0 < p[4] < 1:
        raise ValueError("Expected four positive finite parameters and 0 < fclim_0 < 1.")
    if T != 298.15 or C2H4out != 0:
        raise ValueError("This calibration supports only 25 C control fruit in air.")
    if np.iscomplexobj(times):
        raise ValueError("Observation times must be real; complex parts cannot be discarded.")
    if np.asarray(times).dtype.kind in "bMm":
        raise ValueError("Simulation times must be numeric days, not booleans, dates or durations.")
    times = np.asarray(times, dtype=float)
    if times.ndim != 1 or len(times) == 0 or not np.all(np.isfinite(times)):
        raise ValueError("Provide a nonempty, finite time array.")
    if times[0] < 0 or times[-1] > t_obs[-1] or np.any(np.diff(times) <= 0):
        raise ValueError("Times must increase within the observed 0-9 day interval.")
    Vmax, kd_ref, kc_ref, ke_ref, f0 = p
    kdiff, kclim, kEHue = effective_rates(p)
    y0 = [initial_C2H4_from_efflux(phi_eff_0, kdiff), f0, EHue_0, EHue_pre_0, Hue_0]
    if times[-1] == 0:
        states = np.array(y0)[:, None]
    else:
        sol = solve_ivp(fruit_model, (0, times[-1]), y0, t_eval=times,
                        args=(Vmax, kdiff, kclim, kEHue), method=method, rtol=rtol, atol=atol)
        if (not sol.success or not np.array_equal(sol.t, times)
                or np.shape(sol.y) != (5, len(times))):
            raise RuntimeError(f"Solver failed or returned incomplete/misaligned states: {sol.message}")
        states = sol.y
    if (not np.all(np.isfinite(states)) or np.min(states) < -1e-7
            or np.max(states[1]) > 1 + 1e-7 or np.any(np.diff(states[4]) > 1e-5)
            or np.min(states[4]) < Huefix - 1e-7 or np.max(states[4]) > Hue_0 + 1e-7
            or not np.allclose(states[2] + states[3], EHue_0 + EHue_pre_0, atol=1e-5, rtol=0)):
        raise RuntimeError("Nonphysical or nonfinite model trajectory.")
    return states, nmol_to_ul(ethylene_efflux(states[0], kdiff))

CANONICAL_DEFINITION_SHA256 = 'a7a1cfdc6716771ac95177f472c98dc96aebe97672966f08f67540db15a7bb15'
FITTED_PARAMETERS = np.array([0.17244130091368196, 0.986480123350099, 0.4559654873803424, 0.029369647942660185, 0.2544463696574489])
FIT_PROVENANCE = "Existing real-data fit; 25 C; days 0,3,5,7,9; 32 candidates screened, 8 starts optimized."
