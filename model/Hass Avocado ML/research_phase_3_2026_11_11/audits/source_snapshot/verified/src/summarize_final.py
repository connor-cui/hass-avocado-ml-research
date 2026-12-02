"""Summarize completed experiments without fitting or choosing another model."""

import json
from pathlib import Path
import numpy as np

from phase3_common import HERE, read_table, write_table, write_json, sha256


def main():
    files = ("predictions.csv", "macro.csv", "per_barrel.csv", "synthetic_training_rows.csv",
             "calibration_cache.json", "generation_manifests.json", "initialization.json")
    comparisons = {name: {"preliminary": sha256(HERE / "results/preliminary" / name),
                           "final": sha256(HERE / "results/final" / name)} for name in files}
    assert all(row["preliminary"] == row["final"] for row in comparisons.values())
    write_json(HERE / "audits/final_repeatability.json", {"passed": True, "files": comparisons,
        "meaning": "The final run independently reproduced the seven scientific result files byte for byte."})
    folder = HERE / "results/final"
    macro = read_table(folder / "macro.csv")
    selected = [r for r in macro if r["scope"] == "barrel_holdout" and r["synthetic_method"] == "Real only"]
    write_table(folder / "summary_real_only.csv", selected)
    predictions = read_table(folder / "predictions.csv")
    # Only the two warm barrels have an observed interior maximum and a declining limb.
    # These scores inspect saved predictions; the observed maximum never changes a prediction.
    diagnostics = []
    for task in ("protocol", "replay"):
        for model in ("M0", "M1", "M2", "M3", "N0", "N1", "N2"):
            for barrel in ("T02", "T03"):
                rows = sorted([r for r in predictions if
                    (r["scope"], r["task"], r["model"], r["synthetic_method"], r["barrel"]) ==
                    ("barrel_holdout", task, model, "Real only", barrel)], key=lambda r: float(r["day"]))
                days = np.array([float(r["day"]) for r in rows])
                actual = np.array([float(r["observed"]) for r in rows])
                predicted = np.array([float(r["prediction"]) for r in rows])
                peak, predicted_peak = int(actual.argmax()), int(predicted.argmax())
                assert 0 < peak < len(days)-1
                diagnostics.append(dict(task=task, model=model, barrel=barrel,
                    observed_sampled_peak_day=days[peak], predicted_sampled_peak_day=days[predicted_peak],
                    sampled_peak_day_error=days[predicted_peak]-days[peak],
                    sampled_peak_height_error=predicted[predicted_peak]-actual[peak],
                    rise_through_peak_mae=float(abs(predicted[:peak+1]-actual[:peak+1]).mean()),
                    post_peak_mae=float(abs(predicted[peak+1:]-actual[peak+1:]).mean()),
                    limitation="Sampled-day maximum, not an estimate of the unsampled continuous peak"))
    write_table(folder / "warm_shape_diagnostics.csv", diagnostics)
    manifest = json.loads((HERE / "frozen/manifest.json").read_bytes())
    parameters = []
    for identifier, entry in manifest["models"].items():
        fit = entry["fit"]
        parameters.append(dict(model=identifier, selected=str(fit["selected"]),
            capacity_multiplier=(fit.get("calibration", {}).get("multiplier", 1.)
                                 if identifier.split("_")[1] in ("M0", "M1") else "See saved fit and model"),
            training_observations=len(entry["training_ids"]), model_sha256=entry["sha256"], path=entry["path"]))
    write_table(HERE / "frozen/parameter_index.csv", parameters)
    lines = ["# Final comparison tables", "", "All errors below are in nmol/kg/s. Each barrel has equal weight.", "",
             "## Whole-barrel holdouts, real-only fitting", "",
             "| Task | Model | Barrels | Rows | MAE | Mean barrel RMSE | Mean barrel bias | Worst barrel MAE |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in selected:
        lines.append("| " + " | ".join([r["task"],r["model"],r["barrels"],r["points"],
            *[f"{float(r[k]):.6f}" for k in ("macro_mae","macro_rmse","macro_bias","worst_barrel_mae")]]) + " |")
    lines += ["", "## Temperature-held-out stress tests, real-only fitting", "",
              "| Task | Model | Held temperature | Barrels | MAE |", "|---|---|---:|---:|---:|"]
    bars = read_table(folder / "per_barrel.csv")
    for task in ("protocol","replay"):
        for model in ("M0","M1","M2","M3","N0","N1","N2"):
            for temperature in (5.,10.,20.):
                rows = [r for r in bars if (r["scope"],r["task"],r["model"],r["synthetic_method"]) ==
                        ("temperature_holdout",task,model,"Real only") and float(r["temperature_C"]) == temperature]
                lines.append(f"| {task} | {model} | {temperature:g} | {len(rows)} | {np.mean([float(r['mae']) for r in rows]):.6f} |")
    (HERE / "results/final/SUMMARY_TABLES.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"repeatability":True,"summary_rows":len(selected),"sampled_peak_rows":len(diagnostics),"frozen_interfaces":len(parameters)}))


if __name__ == "__main__":
    main()
