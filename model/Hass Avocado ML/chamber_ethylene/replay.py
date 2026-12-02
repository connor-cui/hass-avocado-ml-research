
"""Load one checked outlet history for a measured-input replay."""

from pathlib import Path
import csv

import numpy as np


def load_history(barrel_id, *, scenario=None):
    """Return a function of storage day giving chamber ethylene in mol/m³.

    Use the default only for a ready barrel. Conditional barrels require
    scenario="assumption_low" or scenario="assumption_high". The function
    raises outside the plotted interval.
    """
    folder = Path(__file__).resolve().parent
    with (folder / "coverage.csv").open(encoding="utf-8", newline="") as file:
        coverage = next((row for row in csv.DictReader(file) if row["barrel_id"] == barrel_id), None)
    if coverage is None:
        raise ValueError(f"Unknown barrel {barrel_id}. See coverage.csv.")
    if coverage["readiness"] == "not_ready":
        raise ValueError(f"{barrel_id} has no full measured-input history. {coverage['decision']}")
    if coverage["readiness"] == "assumptions_required" and scenario is None:
        raise ValueError(f"{barrel_id} requires an explicit scenario. {coverage['decision']}")

    variant = "measured_trace" if scenario is None else scenario
    with (folder / "histories.csv").open(encoding="utf-8", newline="") as file:
        knots = [row for row in csv.DictReader(file) if row["barrel_id"] == barrel_id and row["variant"] == variant]
    if not knots:
        raise ValueError(f"{barrel_id} has no history for {variant}.")
    days = np.array([float(row["day"]) for row in knots])
    concentrations = np.array([float(row["outlet_mol_m3"]) for row in knots])
    if (len(days) < 2 or not np.isfinite(days).all() or np.any(np.diff(days) <= 0)
            or not np.isfinite(concentrations).all() or np.any(concentrations < 0)):
        raise ValueError(f"Invalid chamber knots for {barrel_id}.")

    def chamber_at(day):
        query = np.asarray(day, dtype=float)
        if not np.isfinite(query).all() or np.any(query < days[0]) or np.any(query > days[-1]):
            raise ValueError(f"{barrel_id} has chamber support only from day {days[0]:g} to {days[-1]:g}.")
        return np.interp(query, days, concentrations)

    return chamber_at

