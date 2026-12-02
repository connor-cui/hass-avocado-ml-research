"""Check the WT rewrite, Hass adapter, and training pipeline before the full run."""

import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from experiment import (HERE, AUGMENTATION, METHODS, LOW_WEIGHT, check_originals,
                        generate_arm, lock_state, pipeline, training_weights)
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from adapter import generate
from augmentation import (BASE_SEED, GAUSSIAN, METHODS as ORIGINAL_METHODS,
                          bracketed_peak, generate as previous_generate, training_weights as previous_weights)
from build_data import sha256
from gaussian_kernel import gaussian_values
from learners import TARGET, group_names, group_weights
from train import audit_future_gas, without, write_json


def stage_one():
    original = json.loads((HERE / "source_copy/Gaussian_Noise_WT.ipynb").read_bytes())
    refined = json.loads((HERE / "wt/Gaussian_Noise_WT.ipynb").read_bytes())
    assert [c["source"] for c in original["cells"] if c["cell_type"] == "markdown"] == [
        c["source"] for c in refined["cells"] if c["cell_type"] == "markdown"]
    assert all(original["cells"][i]["source"] == refined["cells"][i]["source"] for i in (5, 6, 8, 10))
    reference = {}
    exec((HERE / "source_copy/reference_alternatives.py").read_text(), reference)
    namespaces = []
    for notebook in (original, refined):
        namespace = {"__name__": "__main__"}
        exec("".join(notebook["cells"][1]["source"]), namespace)
        exec("".join(notebook["cells"][3]["source"]), namespace)
        namespace["display"] = lambda *args: None
        exec("".join(notebook["cells"][5]["source"]), namespace)
        namespaces.append(namespace)
    old, new = namespaces
    assert old["synthetic_data"].keys() == new["synthetic_data"].keys()
    for key in old["synthetic_data"]:
        pd.testing.assert_frame_equal(old["synthetic_data"][key], new["synthetic_data"][key], check_exact=True)
    pd.testing.assert_frame_equal(old["source_summary"], new["source_summary"], check_exact=True)
    assert old["datasets"] == new["datasets"]
    assert sum(map(len, new["synthetic_data"].values())) == 54000
    # Identical seed and ordering must give the same draws as reference A's loop.
    for size in (1, 5):
        data = pd.DataFrame({"id": range(size), "group": "test", "value": np.arange(size, dtype=float)})
        result = reference["gaussian_copies"](data, "value", "id", "group", copies=8, noise_fraction=.05, seed=2026)
        np.testing.assert_array_equal(result.value, gaussian_values(data.value, 8, .05, 2026))
        np.testing.assert_array_equal(result.parent_observation_id, np.tile(data.id, 8))
    # A fresh notebook execution was saved by the first refinement pass.
    code_cells = [c for c in refined["cells"] if c["cell_type"] == "code"]
    assert all(c.get("execution_count") is not None for c in code_cells)
    assert not any(o.get("output_type") == "error" for c in code_cells for o in c.get("outputs", []))
    assert sum(o.get("output_type") == "display_data" and "image/png" in o.get("data", {})
               for c in code_cells for o in c.get("outputs", [])) == 2
    return ["Exact equality of 54,000 old/new values and parent order; reference A matches the shared numerical function.",
            "All Markdown and all plotting/export cells are unchanged. The new notebook completed all six code cells in a fresh local kernel.",
            f"All {check_originals()} original files retain their hashes.",
            "Critique: the shared four-line function improves reuse; it does not reduce total WT lines. Source safeguards and metadata remain useful."]


def stage_two(primary):
    assert len(primary) == len({r["observation_id"] for r in primary}) == 30
    assert group_names(primary) == ["T02", "T03", "T05", "T06", "T08"]
    assert len({r["harvest"] for r in primary}) == 1
    assert all(r["source_day"] == r["storage_day"] and r["gas_last_source_day"] <= r["storage_day"] for r in primary)
    reference = {}
    exec((HERE / "source_copy/reference_alternatives.py").read_text(), reference)
    count = 0
    for held in group_names(primary):
        real, _ = without(primary, (held,))
        parents = {r["observation_id"]: r for r in real}
        for task, methods in ORIGINAL_METHODS.items():
            for method in methods:
                copies = generate(real, task, method)
                assert copies == previous_generate(real, task, method)
                np.testing.assert_array_equal(training_weights(real, copies), previous_weights(real, copies))
                assert len({r["synthetic_id"] for r in copies}) == len(copies)
                curves = defaultdict(list)
                for row in copies:
                    parent = parents[row["parent_observation_id"]]
                    assert row["barrel"] == row["parent_barrel"] == parent["barrel"] != held
                    assert all(row[k] == parent[k] for k in
                        ("source", "figure", "unit", "temperature_C", "inlet_label_uL_L", "time_origin"))
                    assert row["unit"] == "nmol/kg/s" and np.isfinite(row[TARGET]) and row[TARGET] >= 0
                    assert row["parent_emission"] == parent[TARGET] and row["parent_day"] == parent["storage_day"]
                    if method in GAUSSIAN:
                        assert row["seed"] == BASE_SEED + int(row["barrel"][1:])
                    if row["time_scale"] != 1:
                        assert task == "protocol" and row["barrel"] in ("T02", "T03")
                        assert row["outlet_last_uL_L"] is None and row["v0_causal_nmol_kg_s"] is None
                    curves[row["barrel"], row["replicate"]].append(row)
                for (barrel, _), curve in curves.items():
                    group = sorted((r for r in real if r["barrel"] == barrel), key=lambda r: r["storage_day"])
                    times = np.array([r["storage_day"] for r in curve])
                    assert np.all(np.diff(times) > 0)
                    assert group[0]["storage_day"] <= times.min() <= times.max() <= group[-1]["storage_day"]
                    if method in ("Amplitude", "Timing", "Combined"):
                        # Reference B agrees after applying our eligibility and observation-window restrictions.
                        data = pd.DataFrame(group).rename(columns={"storage_day": "time_days"})
                        scaled = reference["trajectory_copies"](data, TARGET, "observation_id", "barrel",
                                     settings=((curve[0]["amplitude"], curve[0]["time_scale"]),))
                        scaled = scaled[scaled.time_days.between(group[0]["storage_day"], group[-1]["storage_day"])]
                        np.testing.assert_array_equal(scaled.time_days, times)
                        np.testing.assert_array_equal(scaled[TARGET], [r[TARGET] for r in curve])
                    if method in ("Timing", "Combined"):
                        assert bracketed_peak(times, np.array([r[TARGET] for r in curve])) is not None
                for share in (.1, .5):
                    from adapter import weights
                    mass = defaultdict(float)
                    for row, weight in zip(real + copies, weights(real, copies, share), strict=True):
                        mass[row["observation_id"]] += weight
                    for row, weight in zip(real, group_weights(real), strict=True):
                        np.testing.assert_allclose(mass[row["observation_id"]], weight, rtol=1e-13)
                count += len(copies)
    for bad in (dict(primary[0], unit="uL/kg/h"), dict(primary[0], synthetic_id="copy")):
        try:
            generate([bad], "protocol", "Amplitude")
        except ValueError:
            pass
        else:
            raise AssertionError("An incompatible source passed the adapter.")
    try:
        generate(primary, "replay", "Timing")
    except ValueError:
        pass
    else:
        raise AssertionError("Timing cannot retain untransformed measured forcing.")
    return [f"Checked {count:,} generated rows across every original method/task/outer fold; complete dictionaries equal the prior adapter.",
            "Reference B agrees on values and days after restricting timing to warm peak-bracketed protocol curves and observed windows.",
            "Source identity, native Hass units, actual times, temperature, exposure labels and parent links are preserved. No tomato measurements are pooled.",
            "Every parent's total weight is conserved at both 10% and 50% synthetic shares. Bad units, synthetic parents and replay timing are rejected.",
            f"All {check_originals()} original files retain their hashes.",
            "Critique: generic scaling alone loses exposure compatibility and window limits. Those checks remain in the separate adapter."]


def stage_three(primary, config):
    train, test = without(primary, ("T03",))
    smoke = 0
    with TemporaryDirectory(dir=HERE) as temporary:
        for task in METHODS:
            for name, spec in pipeline.model_bank(config, task).items():
                synthetic, inner = pipeline.augmentation_partitions(train, task, "Gaussian 5% x8" + LOW_WEIGHT)
                model, _, _ = pipeline.tune(train, synthetic, inner, spec, config)
                path = Path(temporary) / f"{task}_{smoke}.joblib"
                joblib.dump(model, path)
                np.testing.assert_array_equal(joblib.load(path).predict(test)[0], model.predict(test)[0])
                smoke += 1
    checks = 0
    for held in group_names(primary):
        real, validation = without(primary, (held,))
        poisoned = [dict(r, **{TARGET: 100 + i}) if r["barrel"] == held else r for i, r in enumerate(primary)]
        second_real, second_validation = without(poisoned, (held,))
        for task, methods in METHODS.items():
            spec = pipeline.model_bank(config, task)["Ridge"]
            for method in methods:
                copies, inner = pipeline.augmentation_partitions(real, task, method)
                repeated, second_inner = pipeline.augmentation_partitions(second_real, task, method)
                assert copies == repeated and inner == second_inner
                for inner_held, (training, synthetic, heldout) in inner.items():
                    assert {r["barrel"] for r in heldout} == {inner_held}
                    assert not {held, inner_held} & set(group_names(training))
                    assert not {held, inner_held} & {r["parent_barrel"] for r in synthetic}
                first, trials, _ = pipeline.tune(real, copies, inner, spec, config)
                second, other_trials, _ = pipeline.tune(second_real, repeated, second_inner, spec, config)
                assert trials == other_trials and joblib.hash(first) == joblib.hash(second)
                np.testing.assert_array_equal(first.predict(validation)[0], second.predict(second_validation)[0])
                checks += 1
    assert audit_future_gas(primary) == 30
    return [f"Completed {smoke} preliminary tuned fits, including forests and boosted trees, and reopened every fitted model.",
            f"Poisoned outer held-out targets in {checks} Ridge method/task/fold experiments. Draws, inner scores, fitted hashes and predictions remain exact.",
            "Each inner partition excludes both outer and inner held-out parents. All 30 replay rows ignore future chamber markers.",
            "Critique: repeating trees' rows can change bootstrap behavior even with equal parent weights. Keep the unchanged-duplicate control and do not call it new evidence.",
            "The 10% share is a prespecified conservative sensitivity test, not a learned biological frequency.",
            f"All {check_originals()} original files retain their hashes."]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    args = parser.parse_args()
    config, primary, _, inputs = pipeline.read_inputs(args.audit_dir)
    lock = lock_state(inputs)
    with threadpool_limits(limits=1):
        for stage, check in ((1, stage_one), (2, lambda: stage_two(primary)),
                             (3, lambda: stage_three(primary, config))):
            findings = check()
            report = "\n".join([f"# Audit {stage}", "", "Passed at " + datetime.now().astimezone().isoformat(),
                                 "", *["- " + item for item in findings]]) + "\n"
            (HERE / f"audit_{stage}.md").write_text(report, encoding="utf-8")
            assert lock_state(inputs) == lock
            write_json(HERE / "gates.json", {"passed": list(range(1, stage + 1)), "locked": lock})
            print(report, flush=True)


if __name__ == "__main__":
    main()
