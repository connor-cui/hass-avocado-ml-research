"""Execute the three scientific checks and record their passed gates."""

import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
from common import (AUDIT, METHODS, TARGET, check_protected, code_hashes, generate, group_names,
                    group_weights, load_data, sha256, without, write_json)
from fit_models import (barrel_scales, compress_locations, features, fit_approach, specifications)
from workflow import arms, partitions, tune
from train import audit_future_gas
import joblib
import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from threadpoolctl import threadpool_limits


def data_checks(primary):
    assert len(primary) == len({r["observation_id"] for r in primary}) == 30
    assert {b: sum(r["barrel"] == b for r in primary) for b in group_names(primary)} == {
        "T02": 6, "T03": 6, "T05": 6, "T06": 5, "T08": 7}
    assert len({r["harvest"] for r in primary}) == 1
    assert all(r["unit"] == "nmol/kg/s" and r["figure"] == "3" and r[TARGET] >= 0 and
               r["source_day"] == r["storage_day"] and r["gas_last_source_day"] <= r["storage_day"] for r in primary)
    count = 0
    for held in group_names(primary):
        real, _ = without(primary, (held,))
        parents = {r["observation_id"]: r for r in real}
        for task in METHODS:
            for method, share in arms(task, "final"):
                copies, weights, inner = partitions(real, task, method, share, 0)
                assert (copies, weights.tolist()) == (generate(real, task, method, share=share)[0],
                                                     generate(real, task, method, share=share)[1].tolist())
                mass = defaultdict(float)
                for row, weight in zip(real + copies, weights, strict=True):
                    mass[row["observation_id"]] += weight
                for parent, original_weight in zip(real, group_weights(real), strict=True):
                    np.testing.assert_allclose(mass[parent["observation_id"]], original_weight, rtol=1e-13)
                for row in copies:
                    parent = parents[row["parent_observation_id"]]
                    assert row["parent_barrel"] == parent["barrel"] != held
                    assert row["data_origin"] in ("synthetic_training", "mechanistic_simulation")
                    assert all(row[k] == parent[k] for k in ("unit", "source", "temperature_C", "time_origin", "inlet_label_uL_L"))
                    assert np.isfinite(row[TARGET]) and row[TARGET] >= 0
                    if row["time_scale"] != 1:
                        assert task == "protocol" and row["barrel"] in ("T02", "T03")
                        assert row["outlet_last_uL_L"] is None and row["v0_causal_nmol_kg_s"] is None
                for inner_held, (training, synthetic, _, validation) in inner.items():
                    assert {r["barrel"] for r in validation} == {inner_held}
                    assert not {held, inner_held} & set(group_names(training))
                    assert not {held, inner_held} & {r["parent_barrel"] for r in synthetic}
                count += len(copies)
    assert audit_future_gas(primary) == 30
    with TemporaryDirectory(dir=HERE) as scratch:
        path = Path(scratch) / "scalars.json"
        write_json(path, {"flag": np.bool_(False), "count": np.int64(30), "rate": np.float64(.2)})
        assert json.loads(path.read_bytes()) == {"flag": False, "count": 30, "rate": .2}
    return [f"Checked all {count:,} generated outer-training rows and their inner partitions for source identity, units and parent exclusion.",
            "Original timestamps and chamber prefixes match the frozen audit. Future chamber markers do not change the 30 replay feature rows.",
            "Each parent's total weight stays fixed at both tested shares. Timing retains its protocol-only support restrictions.",
            f"All {check_protected()} protected source/result files remain byte-identical.",
            "Critique: synthetic row counts do not increase the five-barrel sample size. Different assay studies remain outside this benchmark."]


def normalization_checks(primary, config):
    checks = 0
    for held in group_names(primary):
        real, test = without(primary, (held,))
        poisoned = [dict(r, **{TARGET: 999 + i}) for i, r in enumerate(test)]
        input_only = [{k: v for k, v in r.items() if k != TARGET} for r in test]
        for task in METHODS:
            for name, spec in specifications(config, task, "final").items():
                method = "Gaussian 5% x8"
                copies, weights, inner = partitions(real, task, method, .5, 0)
                model, trials, _ = tune(real, copies, weights, inner, spec, config)
                first = model.predict(test)[0]
                np.testing.assert_array_equal(first, model.predict(poisoned)[0])
                np.testing.assert_array_equal(first, model.predict(input_only)[0])
                second, other_trials, _ = tune(real, copies, weights, inner, spec, config)
                assert trials == other_trials
                np.testing.assert_array_equal(first, second.predict(poisoned)[0])
                shape, scale = model.components(test)
                np.testing.assert_array_equal(first, np.maximum(0, shape * scale))
                if model.training_scales:
                    assert model.training_scales == barrel_scales(real, spec.get("scale_statistic", "max"))
                    assert held not in model.training_scales
                    assert np.all(scale > 0) and np.ptp(scale) == 0
                checks += 1
            # Scaling all training targets by one number cannot improve a homogeneous Ridge model.
            bank = specifications(config, task, "B")
            a = bank["A absolute / Ridge quadratic"]
            b = bank["B1 global / Ridge quadratic"]
            copies, weights = generate(real, task, "Real only")
            one = fit_approach(real, copies, weights, a, {"alpha": 10}, config["seed"])
            two = fit_approach(real, copies, weights, b, {"alpha": 10}, config["seed"])
            np.testing.assert_allclose(one.predict(test)[0], two.predict(test)[0], atol=1e-12, rtol=1e-12)
            repeated, repeated_weights = generate(real, task, "Repeat x8")
            control = fit_approach(real, repeated, repeated_weights, a, {"alpha": 10}, config["seed"])
            np.testing.assert_allclose(one.predict(test)[0], control.predict(test)[0], atol=1e-12, rtol=1e-12)

    # Weighted duplicate compression must agree with the full GP posterior at identical locations.
    x = np.array([[0.], [0.], [1.], [1.], [2.]])
    y = np.array([1., 1.2, 2., 1.8, .5])
    w = np.array([.5, .5, .2, .8, 1.])
    locations, average, mass = compress_locations(x, y, w)
    kernel = Matern(length_scale=1.6, length_scale_bounds="fixed", nu=2.5)
    full = GaussianProcessRegressor(kernel=kernel, alpha=.2 / w, normalize_y=False, optimizer=None).fit(x, y)
    compressed = GaussianProcessRegressor(kernel=kernel, alpha=.2 / mass, normalize_y=False, optimizer=None).fit(locations, average)
    query = np.array([[.2], [.8], [1.5]])
    np.testing.assert_allclose(full.predict(query), compressed.predict(query), atol=1e-12, rtol=1e-12)
    np.testing.assert_allclose(full.predict(query, return_std=True)[1], compressed.predict(query, return_std=True)[1], atol=1e-12, rtol=1e-12)
    return [f"Executed {checks} tuned approach/task/fold checks. Changing or removing every held-out response leaves predictions unchanged.",
            "Repeated seeded fits and inner scores match. Every normalized prediction reconstructs as shape times training-predicted scale in physical units.",
            "Shape models have no held-out barrel in their stored window scales. Predicted scale is positive and constant within each new protocol group.",
            "Global scaling matches absolute Ridge to numerical precision. GP compression matches both the full posterior mean and standard deviation.",
            "Critique: a training-window maximum is not a proven biological peak; scale prediction has only three or four training groups. Scores must stay in physical units."]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycle", choices=(1, 2, 3), type=int, required=True)
    parser.add_argument("--audit-dir", type=Path, default=AUDIT)
    args = parser.parse_args()
    primary, _, _, _, inputs, config = load_data(args.audit_dir)
    gate_path = HERE / "audits/gates.json"
    locks = {**inputs, **code_hashes()}
    if args.cycle > 1:
        state = json.loads(gate_path.read_bytes())
        if state["source_hashes"] != locks or state["passed"] != list(range(1, args.cycle)):
            raise SystemExit("Run the audit cycles in order after any code/input change, starting with cycle 1.")
    with threadpool_limits(limits=1):
        if args.cycle == 1:
            lines = data_checks(primary)
        elif args.cycle == 2:
            lines = normalization_checks(primary, config)
        else:
            from verify_saved import verify
            from copy_equivalence import verify_copies
            results = [verify(HERE / "results" / name, args.audit_dir) for name in ("absolute_A", "initial_B", "simulation_C")]
            from verify_eaks import verify as verify_other_study
            other_study = verify_other_study()
            equivalence = verify_copies()
            lines = [f"Independently verified {len(results)} preliminary runs, saved predictions, models and physical-unit scores.",
                     f"Checked {equivalence['fit_comparisons']} compact/full weighted fits; maximum prediction gap {equivalence['max_prediction_difference']:.3g} nmol/kg/s.",
                     f"Separately checked {other_study['models_reopened']} Eaks condition models in native units; no studies were pooled.",
                     "All test comparisons retain the same 30 real IDs. Study-window scales and per-barrel influence are saved for error analysis.",
                     "Critique: these barrels and their outcomes have been viewed during earlier development. Any apparent gain is exploratory, not external validation."]
    report = "\n".join([f"# Validation cycle {args.cycle}", "", datetime.now().astimezone().isoformat(), "", *["- " + line for line in lines]]) + "\n"
    (HERE / f"audits/cycle_{args.cycle}.md").write_text(report, encoding="utf-8")
    write_json(gate_path, {"passed": list(range(1, args.cycle + 1)), "source_hashes": locks})
    print(report, flush=True)


if __name__ == "__main__":
    main()
