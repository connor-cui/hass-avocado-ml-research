
"""The original eight-state Hass mechanism with a time-varying chamber input."""

import math

import numpy as np
from scipy.integrate import solve_ivp

PUBLISHED = (0.49, 1.36, 0.35, 0.09, 0.10)
NAMES = ("Vmax_C2H4", "kdiff_ref", "kclim_ref", "kEsoft_ref", "kEHue_ref")
REFERENCE_K = 283.0
GAS_CONSTANT = 8.314
DENSITY = 956.0
INITIAL_EFFLUX = 2.2e-5
FIRMNESS_FLOOR = 5.0
HUE_FLOOR = 29.5
# Make the gas state more precise than states measured in percentages or degrees.
STATE_ATOL = np.array([2e-11, 2e-10, 2e-8, 2e-8, 2e-8, 2e-8, 2e-8, 2e-8])
RTOL = 2e-8


def rates_at(temperature, parameters):
    """Convert the four Table 2 reference rates to this storage temperature."""
    inverse_difference = 1 / REFERENCE_K - 1 / temperature
    activation_energies = (19000, 59000, 136000, 275000)
    return tuple(rate * math.exp(energy * inverse_difference / GAS_CONSTANT)
                 for rate, energy in zip(parameters[1:], activation_energies))


def initial_state(diffusion):
    # Reverse Eq. 4 to obtain the small initial amount of gas inside the fruit.
    gas = INITIAL_EFFLUX * 86400 * DENSITY / (diffusion * 1e9)
    return [gas, 0.24, 0.50, 99.50, 64.3, 1.4, 98.6, 109.4]


def rhs(state, chamber_gas, capacity, rates):
    """Rates of change per day, with fruit and chamber gas in mol/m³."""
    gas, ripening, soft, soft_precursor, firmness, color, color_precursor, hue = state
    diffusion, ripening_rate, softening_rate, color_rate = rates

    # Ethylene speeds the ripening switch. Progress through that switch makes ethylene.
    ripening_change = ripening_rate * gas / (0.016 + gas) * ripening * (1 - ripening)
    gas_change = capacity * ripening_change - diffusion * (gas - chamber_gas)

    # Ethylene activates each enzyme pool. The published fit sets enzyme loss to zero.
    soft_activation = softening_rate * soft_precursor * gas / (0.0019 + gas)
    color_activation = color_rate * color_precursor * gas / (0.00047 + gas)
    firmness_change = -0.0045 * soft * (firmness - FIRMNESS_FLOOR)
    hue_change = -0.0021 * color * (hue - HUE_FLOOR)
    return (gas_change, ripening_change, soft_activation, -soft_activation,
            firmness_change, color_activation, -color_activation, hue_change)


def ethylene_efflux(gas, diffusion):
    """Apply the paper's Eq. 4 jar approximation in nmol/kg/s."""
    return diffusion * gas * 1e9 / (86400 * DENSITY)


def simulate(days, temperature, chamber, parameters=PUBLISHED, *, tighter=False):
    """Solve from barrel-assignment day zero and return states at requested days."""
    days = np.asarray(days, dtype=float)
    parameters = tuple(parameters)
    if (days.ndim != 1 or not len(days) or not np.isfinite(days).all() or days[0] < 0
            or days[-1] <= 0 or np.any(np.diff(days) <= 0)):
        raise ValueError("Use increasing finite storage days ending after day zero.")
    if not np.isfinite(temperature) or temperature <= 0:
        raise ValueError("Use a positive temperature in kelvin.")
    if len(parameters) != 5 or not np.isfinite(parameters).all() or min(parameters) <= 0:
        raise ValueError("Use five finite positive Table 2 parameters.")
    # A verified chamber function raises at either endpoint if the window is unsupported.
    for day in (0, days[-1]):
        value = chamber(day)
        if not np.isfinite(value) or value < 0:
            raise ValueError("Chamber gas must be finite and nonnegative.")

    rates = rates_at(temperature, parameters)
    starting_state = initial_state(rates[0])

    def changes(time, state):
        return rhs(state, chamber(time), parameters[0], rates)

    factor = .01 if tighter else 1.0
    result = solve_ivp(changes, (0, days[-1]), starting_state, method="LSODA", t_eval=days,
                       rtol=RTOL * factor, atol=STATE_ATOL * factor, max_step=.25 if tighter else .5)
    states = result.y
    if not result.success or not np.array_equal(result.t, days) or states.shape != (8, len(days)):
        raise RuntimeError(f"The solver missed requested days: {result.message}")
    if not np.isfinite(states).all() or np.any(states[:2] < 0) or np.any(states[1] > 1):
        raise RuntimeError("The solver returned invalid gas or ripening states.")
    if (np.min(states[[2, 3, 5, 6]]) < -1e-6 or np.min(states[4]) < FIRMNESS_FLOOR - 1e-6
            or np.min(states[7]) < HUE_FLOOR - 1e-6
            or not np.allclose(states[2] + states[3], 100, rtol=0, atol=1e-6)
            or not np.allclose(states[5] + states[6], 100, rtol=0, atol=1e-6)):
        raise RuntimeError("The solver returned invalid enzyme pools, firmness, or hue.")
    return states, ethylene_efflux(states[0], rates[0])

