"""Draw three small figures from frozen predictions; no fitting happens here."""

import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE
from verify_amplitude import table
import numpy as np


def main():
    destination = HERE / "figures/refinements"
    destination.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=destination) as scratch:
        os.environ["MPLCONFIGDIR"] = scratch
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        scores = {run: table(HERE / "results" / run / "macro.csv")
                  for run in ("time_refinement", "amplitude_refinement", "loss_refinement")}
        alternatives = (
            ("Absolute: ordinary time", "time_refinement", "Absolute Ridge: ordinary quadratic | Real only", "#355c9c"),
            ("Absolute: thermal time", "time_refinement", "Absolute Ridge: thermal quadratic | Real only", "#729dd0"),
            ("Absolute: time interactions", "time_refinement", "Absolute Ridge: time interactions | Real only", "#a0b9dc"),
            ("Shape: fixed amplitude rule", "amplitude_refinement", "B2 shape ridge / Ridge quadratic | Real only | fixed amplitude 10", "#087d65"),
            ("Shape: broader amplitude search", "amplitude_refinement", "B2 shape ridge / Ridge quadratic | Real only | nested amplitude grid", "#7bb7a4"),
            ("Shape: physical-error weights", "loss_refinement", "B2 shape ridge / Ridge quadratic | Real only | physical-error weights", "#c18b40"),
        )
        figure, axes = plt.subplots(1, 2, figsize=(12, 5.3), layout="constrained", sharex=True)
        for axis, task in zip(axes, ("protocol", "replay"), strict=True):
            values = [float(next(r for r in scores[run] if r["task"] == task and r["model"] == name)["macro_mae"])
                      for _, run, name, _ in alternatives]
            axis.barh(range(len(values)), values, color=[color for _, _, _, color in alternatives])
            axis.set(yticks=range(len(values)), yticklabels=[label for label, *_ in alternatives],
                     xlabel="Equal-barrel MAE (nmol/kg/s)", title=task, xlim=(0, .4))
            axis.invert_yaxis()
            for i, value in enumerate(values):
                axis.text(value + .004, i, f"{value:.3f}", va="center", fontsize=9)
        figure.suptitle("Controlled real-only refinements · lower error is better\nSame 30 observations; each model is tuned inside its training barrels")
        figure.savefig(destination / "controlled_refinements.png", dpi=150)
        plt.close(figure)

        rows = table(HERE / "results/capacity_verified/predictions.csv")
        figure, axes = plt.subplots(2, 3, figsize=(11, 7), layout="constrained")
        models = (("Mechanism: published capacity", "Published mechanism · causal gas", "#b5652d", "--"),
                  ("Mechanism: training-only capacity", "Mechanism · fitted capacity", "#087d65", "-"),
                  ("C Ridge: training-only capacity | Mechanistic", "ML · fitted capacity + simulations", "#355c9c", ":"))
        for axis, barrel in zip(axes.flat, ("T02", "T03", "T05", "T06", "T08")):
            actual = sorted((r for r in rows if r["model"] == models[0][0] and r["barrel"] == barrel), key=lambda r: float(r["day"]))
            days = [float(r["day"]) for r in actual]
            axis.scatter(days, [float(r["observed"]) for r in actual], color="black", label="Observed", zorder=5, s=22)
            for name, label, color, style in models:
                selected = sorted((r for r in rows if r["model"] == name and r["barrel"] == barrel), key=lambda r: float(r["day"]))
                assert [float(r["day"]) for r in selected] == days
                axis.plot(days, [float(r["predicted"]) for r in selected], color=color, linestyle=style, label=label)
            axis.set(title=f"{barrel} · {actual[0]['temperature_C']} °C", xlabel="Storage day", ylabel="Ethylene (nmol/kg/s)", ylim=(0, None))
        axes.flat[-1].axis("off")
        axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False, fontsize=9)
        figure.suptitle("Held-out barrels · restricted capacity refinement\nGas readings stop at each assay; the test barrel supplies no fitting outcomes")
        figure.savefig(destination / "capacity_holdouts.png", dpi=150)
        plt.close(figure)

        by_barrel = table(HERE / "results/capacity_verified/per_barrel.csv")
        temperature = table(HERE / "results/final_diagnostics/capacity_temperature_scores.csv")
        figure, axes = plt.subplots(1, 2, figsize=(10.8, 4.8), layout="constrained")
        labels = ("T02", "T03", "T05", "T06", "T08")
        changes = []
        for b in labels:
            values = {r["model"]: float(r["mae"]) for r in by_barrel if r["barrel"] == b}
            changes.append(values["Mechanism: training-only capacity"] - values["Mechanism: published capacity"])
        axes[0].bar(labels, changes, color=["#087d65" if v < 0 else "#b5652d" for v in changes])
        axes[0].axhline(0, color="black", linewidth=.8)
        axes[0].set(title="One barrel held out", xlabel="Held-out barrel", ylabel="MAE change from causal V0 (nmol/kg/s)")
        for name, color, shift in (("Causal V0", "#b5652d", -.18), ("Train-only capacity", "#087d65", .18)):
            values = [float(next(r for r in temperature if r["model"] == name and float(r["held_temperature_C"]) == t)["macro_mae"])
                      for t in (5., 10., 20.)]
            axes[1].bar(np.arange(3) + shift, values, width=.36, color=color, label=name)
        axes[1].set(xticks=range(3), xticklabels=("5 °C", "10 °C", "20 °C"), title="An entire temperature held out",
                    xlabel="Held-out temperature", ylabel="Equal-barrel MAE (nmol/kg/s)")
        axes[1].legend(frameon=False, fontsize=9)
        figure.suptitle("A lower overall MAE does not mean every condition improves\nLeft: below zero helps. Right: shorter bars are better.")
        figure.savefig(destination / "capacity_tradeoffs.png", dpi=150)
        plt.close(figure)
    print(destination)


if __name__ == "__main__":
    main()
