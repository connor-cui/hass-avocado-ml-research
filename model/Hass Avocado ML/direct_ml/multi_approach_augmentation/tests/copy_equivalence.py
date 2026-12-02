"""Test whether repeated targets add information beyond a weighted fitting target."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
from common import TARGET, generate, group_names, load_data, without, write_json, write_rows
from fit_models import fit_approach, specifications
import numpy as np
from threadpoolctl import threadpool_limits


def verify_copies(*, save=False):
    primary, _, _, _, _, config = load_data()
    comparisons, targets = [], []
    with threadpool_limits(limits=1):
        for held in group_names(primary):
            real, test = without(primary, (held,))
            for task in ("protocol", "replay"):
                bank = specifications(config, task, "final")
                methods = ["Real only", "Repeat x8", "Gaussian 5% x8", "Amplitude"]
                methods += ["Timing", "Combined"] if task == "protocol" else ["Mechanistic"]
                for method in methods:
                    copies, weights = generate(real, task, method)
                    for name, spec in bank.items():
                        if spec["family"] not in ("linear", "ridge"):
                            continue
                        for settings in spec["grid"]:
                            full = fit_approach(real, copies, weights, dict(spec, compress_copies=False), settings, config["seed"])
                            compact = fit_approach(real, copies, weights, spec, settings, config["seed"])
                            first, second = full.predict(test)[0], compact.predict(test)[0]
                            np.testing.assert_allclose(first, second, atol=2e-12, rtol=2e-12)
                            comparisons.append({"task": task, "fold": held, "model": name, "method": method,
                                                "max_prediction_difference": float(np.max(abs(first - second)))})
                    if task == "replay" and method == "Mechanistic":
                        for parent, weight in zip(real, weights[:len(real)], strict=True):
                            descendants = [(r, w) for r, w in zip(copies, weights[len(real):], strict=True)
                                           if r["parent_observation_id"] == parent["observation_id"]]
                            total = weight + sum(w for _, w in descendants)
                            target = (weight * parent[TARGET] + sum(r[TARGET] * w for r, w in descendants)) / total
                            teacher = np.mean([r[TARGET] for r, _ in descendants])
                            np.testing.assert_allclose(target, .5 * parent[TARGET] + .5 * teacher, atol=1e-14)
                            targets.append({"fold": held, "observation_id": parent["observation_id"],
                                            "source_barrel": parent["barrel"], "storage_day": parent["storage_day"],
                                            "measured_rate_nmol_kg_s": parent[TARGET],
                                            "mean_simulated_rate_nmol_kg_s": float(teacher),
                                            "equivalent_fitting_target_nmol_kg_s": float(target),
                                            "synthetic_weight_share": .5})
    folder = HERE / "audits"
    result = {"passed": True, "fit_comparisons": len(comparisons),
              "max_prediction_difference": max(r["max_prediction_difference"] for r in comparisons),
              "mechanistic_parent_targets_checked": len(targets),
              "effective_fractional_gaussian_sd_at_5pct_8copies_50pct_share": .5 * .05 / np.sqrt(8)}
    if save:
        write_rows(folder / "copy_equivalence.csv", comparisons)
        write_rows(folder / "mechanistic_blending_targets.csv", targets)
        write_json(folder / "copy_equivalence.json", result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    verify_copies()
