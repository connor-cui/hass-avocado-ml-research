
"""Plot measured-input replay fits, held-out curves, and rate profiles."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mechanism import PUBLISHED, simulate
from run_step_2 import HERE, chamber_function


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def show_curves(output, rows, file, title):
    names = list(dict.fromkeys(r["barrel"] for r in rows))
    columns = min(3, len(names))
    lines = (len(names) + columns - 1) // columns
    fig, panels = plt.subplots(lines, columns, figsize=(4.2 * columns, 3.45 * lines), squeeze=False, layout="constrained")
    for axis, name in zip(panels.flat, names):
        selected = [r for r in rows if r["barrel"] == name]
        first = selected[0]
        observed = {float(r["storage_day"]): float(r["observed"]) for r in selected}
        axis.scatter(observed.keys(), observed.values(), color="#252525", label="Observed", zorder=3)
        days = np.linspace(0, max(observed), 180)
        for model, color in (("V0", "#ad5334"), ("V1", "#1e716e")):
            candidates = {(r["forcing_scenario"], float(r["vmax"]), float(r["kclim_ref"]))
                          for r in selected if r["model"] == model and r["solver_status"] == "success"}
            curves = []
            for scenario, capacity, ripening in sorted(candidates):
                chamber = chamber_function(f"GWA18-{name}", None if scenario == "measured_trace" else scenario)
                params = (capacity, PUBLISHED[1], ripening, *PUBLISHED[3:])
                _, emission = simulate(days, float(first["temperature_C"]) + 273.15, chamber, params)
                curves.append(emission)
            if curves:
                label = {"V0": "V0 published", "V1": "V1 refit"}[model]
                low, high = np.min(curves, axis=0), np.max(curves, axis=0)
                axis.plot(days, low, color=color, label=label, linestyle="--" if model == "V0" else "-")
                if len(curves) > 1:
                    axis.plot(days, high, color=color, linewidth=.8)
                    axis.fill_between(days, low, high, color=color, alpha=.16)
        axis.set(title=f"{name} · {float(first['temperature_C']):g} °C · inlet {first['nominal_inlet_uL_L']} µL/L",
                 xlabel="Storage day", ylabel="Ethylene efflux (nmol/kg/s)", ylim=(0, None))
    for axis in list(panels.flat)[len(names):]:
        axis.set_visible(False)
    handles, labels = panels.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3)
    fig.suptitle(title, fontsize=13)
    fig.savefig(output / file, dpi=160)
    plt.close(fig)


def plot_profiles(output):
    profiles = read_csv(output / "two_rate_profiles.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6), layout="constrained")
    for axis, parameter, label in zip(axes, ("Vmax_C2H4", "kclim_ref"),
                                      ("Ethylene capacity (mol/m³)", "Ripening rate at 283 K (day⁻¹)")):
        points = [r for r in profiles if r["parameter"] == parameter]
        values = [float(r["fixed_value"]) for r in points]
        loss = [float(r["loss"]) for r in points]
        axis.plot(values, loss, ".-", color="#1e716e")
        axis.axhline(min(loss) * 1.05, color="#666666", linestyle="--", label="5% above minimum")
        axis.set(xlabel=label, ylabel="Training loss")
        axis.legend(fontsize=8)
    fig.suptitle("Two-rate fit · hold one rate fixed and refit the other")
    fig.savefig(output / "rate_profiles.png", dpi=160)
    plt.close(fig)


def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="results")
    args = parser.parse_args()
    output = (HERE / args.run).resolve()
    if output.parent != HERE or any(output.glob("*.png")):
        parser.error("Use a Step 2 run folder without existing plots.")
    choice = json.loads((output / "locked_protocol.json").read_bytes())["selection"]
    development = read_csv(output / "development_predictions.csv")
    primary = [r for r in development if r["scope"] == "heldout_barrel_primary" and r["family"] == choice]
    show_curves(output, primary, "heldout_barrels.png", "Measured-input replay · each barrel left out of its V1 fit")
    conditional = [r for r in development if r["scope"] == "training_conditional" and r["barrel"] in ("T01", "T04", "T09")]
    show_curves(output, conditional, "conditional_scenarios.png",
                "Conditional training replays · spread across the eight outlet scenarios")
    locked = [r for r in read_csv(output / "locked_predictions.csv") if r["scope"] == "locked_primary"]
    show_curves(output, locked, "locked_same_harvest.png",
                "Locked same-harvest replays · spread across the day-zero outlet bounds")
    plot_profiles(output)


if __name__ == "__main__":
    main()

