"""Run the Gwanpua ripening model for any of the four WT tomato experiments.

The equations are not copied or changed: `fruit_model`, the Arrhenius rule and the
fixed constants all come from the frozen project module `model/ethylene_model_core.py`.
That module only runs the 25 °C cherry control over days 0 to 9. This file adds the two
things the other experiments need:

1. Any storage temperature. The rates are moved to that temperature with the same
   Arrhenius equation (Gwanpua et al. 2018, Eq. 11), and the gas law uses it when
   converting released ethylene to µL/kg/h.
2. Any time span, starting at the experiment's first reading and with a starting
   emission taken from that reading (see `starting_efflux`).

For the cherry control (25 °C, days 0 to 9, first reading 0) these functions make
exactly the same numbers as `model.simulate`.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import qmc

from model import ethylene_model_core as model

# The parameters fitted to each experiment. The hue-enzyme rate (kEHue_ref) is left at the
# cherry fit because it only affects peel colour, never ethylene, and the other experiments
# were fitted to ethylene only.
FIT_NAMES = ["Vmax_C2H4", "kdiff_ref", "kclim_ref", "fclim_0"]
FIT_INDEX = [0, 1, 2, 4]


def kelvin(temperature_C):
    return temperature_C + 273.15


def efflux_to_emission(efflux, temperature_C):
    # nmol/kg/s of ethylene leaving the fruit -> µL/kg/h, using the gas law at the storage
    # temperature (same arithmetic as model.nmol_to_ul, which is fixed at 25 °C).
    return np.asarray(efflux) * 3600 * model.R * kelvin(temperature_C) / model.P_atm


def starting_efflux(first_reading, temperature_C):
    # Day-zero gas release. The model needs some ethylene to start (Gwanpua et al., p. 14),
    # so it uses the measured first reading, or the cherry fit's small seed when that reading
    # is zero. For the cherry control (first reading 0) this is exactly the original seed.
    measured = first_reading / efflux_to_emission(1.0, temperature_C)
    return max(model.phi_eff_0, measured)


def rates_at(parameters, temperature_C):
    # Move the three reference rates (stated at 10 °C) to the storage temperature (Eq. 11).
    return model.arrhenius_rate(np.asarray(parameters)[1:4],
                                np.array([model.Eadiff, model.Eaclim, model.EaEHue]),
                                kelvin(temperature_C))


def simulate_experiment(parameters, days, temperature_C, initial_efflux,
                        rtol=model.RTOL, atol=model.ATOL, method="LSODA"):
    # Solve the five model states from the first to the last requested day and return
    # (states, emission in µL/kg/h). Raises RuntimeError on solver failure or impossible states,
    # with the same checks and messages as model.simulate.
    parameters = np.asarray(parameters, dtype=float)
    days = np.asarray(days, dtype=float)
    if (parameters.shape != (5,) or not np.all(np.isfinite(parameters))
            or np.any(parameters[:4] <= 0) or not 0 < parameters[4] < 1):
        raise ValueError("Expected four positive finite parameters and 0 < fclim_0 < 1.")
    Vmax, _, _, _, fclim_0 = parameters
    kdiff, kclim, kEHue = rates_at(parameters, temperature_C)
    y0 = [model.initial_C2H4_from_efflux(initial_efflux, kdiff), fclim_0,
          model.EHue_0, model.EHue_pre_0, model.Hue_0]
    sol = solve_ivp(model.fruit_model, (days[0], days[-1]), y0, t_eval=days,
                    args=(Vmax, kdiff, kclim, kEHue), method=method, rtol=rtol, atol=atol)
    if not sol.success or not np.array_equal(sol.t, days) or np.shape(sol.y) != (5, len(days)):
        raise RuntimeError(f"Solver failed or returned incomplete/misaligned states: {sol.message}")
    states = sol.y
    if (not np.all(np.isfinite(states)) or np.min(states) < -1e-7
            or np.max(states[1]) > 1 + 1e-7 or np.any(np.diff(states[4]) > 1e-5)
            or np.min(states[4]) < model.Huefix - 1e-7 or np.max(states[4]) > model.Hue_0 + 1e-7
            or not np.allclose(states[2] + states[3], model.EHue_0 + model.EHue_pre_0, atol=1e-5, rtol=0)):
        raise RuntimeError("Nonphysical or nonfinite model trajectory.")
    return states, efflux_to_emission(model.ethylene_efflux(states[0], kdiff), temperature_C)


def fit_experiment(days, emission, temperature_C, seed=20261107, candidates=32, starts=8):
    # Fit Vmax, kdiff, kclim and fclim_0 to one experiment's ethylene readings, the same way the
    # cherry fit was made: score 32 spread-out starting guesses, then run least squares from the
    # best 8 and keep the lowest error. Errors are divided by the highest reading so the fit is
    # in relative terms. Returns the five full parameters and a table of the 8 optimizer runs.
    days, emission = np.asarray(days, float), np.asarray(emission, float)
    initial = starting_efflux(emission[0], temperature_C)
    scale = max(np.max(emission), 1e-12)
    base = model.FITTED_PARAMETERS.copy()

    def full(q):
        parameters = base.copy()
        parameters[FIT_INDEX] = np.r_[np.exp(q[:3]), 1 / (1 + np.exp(-q[3]))]
        return parameters

    def residuals(q):
        try:
            return (simulate_experiment(full(q), days, temperature_C, initial)[1] - emission) / scale
        except (ValueError, RuntimeError):
            return np.full(len(days), 1e6)

    # Same search box as the cherry fit: log rates and logit(fclim_0), ±1.5 around the avocado start.
    lower = model.lower[FIT_INDEX]
    upper = model.upper[FIT_INDEX]
    centre = model.pack_parameters(model.AVOCADO_START)[FIT_INDEX]
    low, high = np.maximum(lower, centre - 1.5), np.minimum(upper, centre + 1.5)
    guesses = np.vstack([centre, qmc.scale(qmc.LatinHypercube(d=4, seed=seed).random(candidates - 1), low, high)])
    costs = np.array([0.5 * np.sum(residuals(q) ** 2) for q in guesses])
    best_guesses = np.argsort(costs, kind="stable")[:starts]

    runs = []
    for index in best_guesses:
        result = least_squares(residuals, guesses[index], bounds=(lower, upper),
                               x_scale="jac", diff_step=1e-4, max_nfev=400)
        runs.append(dict(start=int(index), cost=float(result.cost),
                         converged=bool(result.success and result.cost < 1e10),
                         at_bound=bool(np.any(np.minimum(result.x - lower, upper - result.x) < 1e-3)),
                         **dict(zip(FIT_NAMES, full(result.x)[FIT_INDEX]))))
    import pandas as pd
    runs = pd.DataFrame(runs)
    good = runs[runs.converged]
    if good.empty:
        raise RuntimeError("No fit converged.")
    best = good.loc[good.cost.idxmin()]
    parameters = base.copy()
    parameters[FIT_INDEX] = best[FIT_NAMES].to_numpy(float)
    return parameters, runs
