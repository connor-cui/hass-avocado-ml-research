"""Check the one-parameter objective and compare two independent ODE solvers."""

from datetime import datetime
from pathlib import Path
import json
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, write_json, write_rows
from capacity_models import predicted_rate, with_capacity
from build_data import outlet_prefix, verified_histories
from mechanism import (PUBLISHED, STATE_ATOL, initial_state, rates_at, rhs, ethylene_efflux)
import numpy as np
from scipy.integrate import solve_ivp


def radau_rate(row, parameters, histories):
    days, gas = histories[row["barrel_id"], row["gas_scenario"]]
    days, gas = outlet_prefix(row["storage_day"], days, gas)
    temperature = row["temperature_C"] + 273.15
    conversion = 1e-6 * 101325 / (8.314462618 * temperature)
    rates = rates_at(temperature, parameters)
    def changes(day, state):
        chamber = float(np.interp(day, days, gas)) * conversion
        return rhs(state, chamber, parameters[0], rates)
    # Reuse the verified equations and initial states; change only the numerical integrator.
    solution = solve_ivp(changes, (0., row["storage_day"]), initial_state(rates[0]),
        t_eval=[row["storage_day"]], method="Radau", rtol=2e-10, atol=STATE_ATOL * .01, max_step=.2)
    assert solution.success and solution.y.shape == (8, 1) and np.isfinite(solution.y).all()
    state = solution.y[:, 0]
    assert 0 < state[1] < 1 and state[0] >= 0
    np.testing.assert_allclose([state[2] + state[3], state[5] + state[6]], [100., 100.], atol=1e-7)
    return float(ethylene_efflux(state[0], rates[0]))


def main():
    output = HERE / "results/capacity_numerical_checks"
    output.mkdir()
    primary, _, _, _, inputs, _ = load_data()
    histories = verified_histories()
    checkpoint_path = HERE / "results/capacity_verified/calibration_checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_bytes())
    profiles, summaries, solver_rows = [], [], []
    for key, fit in checkpoint["fits"].items():
        training = [r for r in primary if r["barrel"] in fit["training_barrels"]]
        assert [r["observation_id"] for r in training] == fit["training_ids"]
        grid = sorted(set([*np.geomspace(.5, 2., 49), fit["best"]["multiplier"], 1.]))
        losses = []
        for multiplier in grid:
            parameters = with_capacity(PUBLISHED, multiplier)
            values = [(r, predicted_rate(r, parameters, histories)) for r in training]
            loss = float(np.mean([np.mean([abs(value - row[TARGET]) for row, value in values if row["barrel"] == b])
                                  for b in group_names(training)]))
            profiles.append({"training_barrels": key, "capacity_multiplier": multiplier, "training_macro_mae": loss})
            losses.append(loss)
        best_sampled = min(losses)
        difference = fit["best"]["macro_mae"] - best_sampled
        assert difference < 2e-5, (key, difference)
        near = [value for value, loss in zip(grid, losses, strict=True) if loss <= 1.05 * best_sampled]
        summaries.append({"training_barrels": key, "fit_multiplier": fit["best"]["multiplier"],
                          "fit_loss_minus_sampled_minimum": difference, "sampled_5percent_loss_min": min(near),
                          "sampled_5percent_loss_max": max(near), "sampled_levels": len(grid)})
        print(f"Capacity profile: {key} checked", flush=True)
    for row in primary:
        key = ",".join(group_names([r for r in primary if r["barrel"] != row["barrel"]]))
        fitted = checkpoint["fits"][key]["parameters"]
        scenarios = [("Published", PUBLISHED), ("Training-only capacity", fitted)]
        for index, factor in ((0, .9), (0, 1.1), (2, .9), (2, 1.1)):
            varied = list(fitted)
            varied[index] *= factor
            scenarios.append((f"Teacher parameter {index}, factor {factor}", varied))
        for scenario, parameters in scenarios:
            first = predicted_rate(row, parameters, histories)
            second = radau_rate(row, parameters, histories)
            gap = abs(first - second)
            assert gap < 2e-6
            solver_rows.append({"observation_id": row["observation_id"], "barrel": row["barrel"], "scenario": scenario,
                                "LSODA": first, "Radau": second, "absolute_difference": gap})
    write_rows(output / "profiles.csv", profiles)
    write_rows(output / "profile_summary.csv", summaries)
    write_rows(output / "solver_comparison.csv", solver_rows)
    result = {"passed": True, "timestamp_local": datetime.now().astimezone().isoformat(),
        "source_hashes": {str(p): sha256(p) for p in (Path(__file__), RESEARCH / "capacity_models.py", checkpoint_path)},
        "input_hashes": inputs, "training_subsets": len(summaries), "profile_levels_evaluated": len(profiles),
        "LSODA_vs_Radau_checks": len(solver_rows), "maximum_solver_gap_nmol_kg_s": max(r["absolute_difference"] for r in solver_rows),
        "maximum_training_loss_excess_over_sampled_minimum": max(r["fit_loss_minus_sampled_minimum"] for r in summaries),
        "protected_files_byte_identical": check_protected(),
        "limits": "Sampled five-percent loss ranges are descriptive training sensitivities, not confidence intervals. This check never selects a model from held-out errors."}
    write_json(output / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
