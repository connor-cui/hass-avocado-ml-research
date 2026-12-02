
"""Check V0 against the saved notebook and test the solve under measured forcing."""

import ast
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from mechanism import PUBLISHED, NAMES, INITIAL_EFFLUX, ethylene_efflux, initial_state, rates_at, rhs, simulate

NOTEBOOK = Path(__file__).resolve().parents[2] / "baseline/Model_Final.ipynb"


def parity():
    book = json.loads(NOTEBOOK.read_bytes())
    code = "\n".join("".join(c["source"]) for c in book["cells"] if c["cell_type"] == "code")
    prefix, marker, _ = code.partition("\nresult = least_squares")
    if not marker:
        raise ValueError("Cannot locate the notebook's example. Review its source first.")
    tree = ast.parse(prefix)
    tree.body = [node for node in tree.body if not isinstance(node, (ast.Import, ast.ImportFrom))]
    reference = {"np": np, "solve_ivp": solve_ivp}
    exec(compile(tree, str(NOTEBOOK), "exec"), reference)

    np.testing.assert_array_equal(PUBLISHED, reference["p0"])
    np.testing.assert_allclose(rates_at(283, PUBLISHED), PUBLISHED[1:], rtol=0, atol=0)
    state = [0.01, .24, 17, 83, 65, 27, 73, 100]
    for temperature in (278.15, 283, 283.15, 293, 293.15):
        rates = rates_at(temperature, PUBLISHED)
        for gas in (0, .01, .02):
            old = reference["fruit_model"](0, state, temperature, gas, *PUBLISHED)
            np.testing.assert_allclose(rhs(state, gas, PUBLISHED[0], rates), old, rtol=2e-14, atol=2e-15)
        np.testing.assert_allclose(ethylene_efflux(initial_state(rates[0])[0], rates[0]), INITIAL_EFFLUX, rtol=1e-14)
    # With no ripening source and no chamber gas, internal gas falls at the diffusion rate.
    rates = rates_at(293, PUBLISHED)
    np.testing.assert_allclose(rhs(state, 0, 0, rates)[0], -rates[0] * state[0])
    zero_gas_state = initial_state(rates[0])
    zero_gas_state[0] = 0
    np.testing.assert_array_equal(rhs(zero_gas_state, 0, PUBLISHED[0], rates)[:2], [0, 0])
    # The rates in the two quality branches cannot change the upstream derivatives.
    np.testing.assert_array_equal(rhs(state, .001, PUBLISHED[0], rates)[:2],
                                  rhs(state, .001, PUBLISHED[0], (*rates[:2], 0, 0))[:2])

    days = np.linspace(0, 8, 400)
    gas = reference["ethylene_microliter_per_L_to_molm3"](1, 293)
    initial = initial_state(rates[0])
    supplied = solve_ivp(reference["fruit_model"], (0, 8), initial, t_eval=days, args=(293, gas, *PUBLISHED))
    new_default = solve_ivp(lambda _, values: rhs(values, gas, PUBLISHED[0], rates), (0, 8), initial, t_eval=days)
    if not supplied.success or not new_default.success:
        raise RuntimeError("Fixed-input parity solve failed.")
    np.testing.assert_allclose(new_default.y, supplied.y, rtol=1e-11, atol=1e-11)
    _, production_efflux = simulate(days, 293, lambda _: gas, tighter=True)
    from_notebook = reference["ethylene_efflux"](supplied.y[0], rates[0])
    # The notebook defaults are loose. Record the change due to the tighter production solve.
    notebook_change = float(np.max(np.abs(from_notebook - production_efflux)))
    reference_tight = solve_ivp(reference["fruit_model"], (0, 8), initial, t_eval=days,
                                args=(293, gas, *PUBLISHED), rtol=2e-10, atol=1e-12)
    if not reference_tight.success:
        raise RuntimeError("Tight reference solve failed.")
    np.testing.assert_allclose(production_efflux, reference["ethylene_efflux"](reference_tight.y[0], rates[0]),
                               rtol=2e-7, atol=2e-9)
    return {"fixed_input_temperature_K": 293, "fixed_input_outlet_uL_L": 1, "right_hand_side_cases": 15,
            "same_solver_max_state_difference": float(np.max(np.abs(new_default.y - supplied.y))),
            "notebook_default_to_tight_max_efflux_difference": notebook_change,
            "table_2_parameters": dict(zip(NAMES, PUBLISHED)), "status": "passed"}

