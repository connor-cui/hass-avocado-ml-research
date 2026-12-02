"""Audit the qualified protocol-only data extension and its matched copy controls."""

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, without, write_json
from fit_models import specifications
from extend_protocol import augment, tune
from protocol_models import design
from verify_amplitude import table
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify(run="protocol_extension", *, refit=False):
    folder = HERE / "results" / run
    primary, extra, _, _, _, config = load_data()
    all_real = primary + extra
    assert len(all_real) == len({r["observation_id"] for r in all_real}) == 55
    assert len(group_names(all_real)) == 9
    assert all(r["source"] == "https://doi.org/10.1016/j.postharvbio.2017.10.002" for r in all_real)
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == v for p, v in execution["source_hashes"].items())
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    grouped = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        by_barrel = grouped[score["task"], score["model"]]
        assert len(by_barrel) == 5 and sum(map(len, by_barrel.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in by_barrel.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(v))) for v in by_barrel.values()]), rtol=1e-12)
    results = {(r["model"], r["fold"], r["observation_id"]): float(r["predicted"]) for r in rows if r["task"] == "protocol"}
    manifests = []
    repeats = 0
    with threadpool_limits(limits=1):
        for log in logs:
            real, _ = without(all_real if log["extended"] else primary, (log["fold"],))
            _, test = without(primary, (log["fold"],))
            assert group_names(real) == log["training_barrels"]
            assert [r["observation_id"] for r in real] == log["training_ids"]
            assert len(group_names(real)) == (8 if log["extended"] else 4)
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
            actual = model.predict(blind)[0]
            np.testing.assert_allclose(actual, [results[log["model"], log["fold"], r["observation_id"]] for r in test], rtol=1e-12, atol=1e-13)
            selected = [r for r in rows if r["model"] == log["model"] and r["fold"] == log["fold"]]
            assert {r["observation_id"] for r in selected} == {r["observation_id"] for r in test}
            assert all(float(r["observed"]) == next(p[TARGET] for p in test if p["observation_id"] == r["observation_id"]) for r in selected)
            assert log["best"] == min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            for trial in log["trials"]:
                assert set(trial["inner_barrel_mae"]) == set(group_names(real))
                np.testing.assert_allclose(trial["inner_macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), rtol=1e-13)
            copies, weights = augment(real, log["method"])
            assert all(r["parent_barrel"] != log["fold"] and r["parent_observation_id"] in log["training_ids"] for r in copies)
            assert (copies, weights.tolist()) == (augment(real, log["method"])[0], augment(real, log["method"])[1].tolist())
            record = {"outer_test_barrel": log["fold"], "extended": log["extended"], "method": log["method"],
                      "training_barrels": group_names(real), "real_rows": len(real), "synthetic_rows": len(copies),
                      "weight_sum": float(weights.sum()), "parent_ids": sorted({r["parent_observation_id"] for r in copies}),
                      "generated_sha256": hashlib.sha256(str(copies).encode()).hexdigest()}
            if record not in manifests: manifests.append(record)
            if log["method"] == "Repeat x8":
                baseline = log["model"].replace(" | Repeat x8", " | Real only")
                np.testing.assert_allclose(actual, [results[baseline, log["fold"], r["observation_id"]] for r in test], rtol=1e-12, atol=1e-12)
            if refit and log["method"] == "Real only":
                changed = [dict(r, **{TARGET: 500 + i}) if r["barrel"] == log["fold"] else r for i, r in enumerate(all_real)]
                changed_data = changed if log["extended"] else [r for r in changed if r["barrel"] in group_names(primary)]
                training, changed_test = without(changed_data, (log["fold"],))
                assert training == real
                again, trials, best, _, _ = tune(training, log["method"], specifications(config, "protocol", "final")[log["name"]], config["seed"])
                assert trials == log["trials"] and best == log["best"]
                np.testing.assert_array_equal(again.predict(changed_test)[0], actual)
                repeats += 1
    assert manifests == json.loads((folder / "training_manifests.json").read_bytes())
    # The numerical upper-bound proxy and unavailable gas fields must never enter the design.
    poisoned = [dict(r, inlet_numeric_uL_L=999999, outlet_last_uL_L=999999) for r in all_real]
    np.testing.assert_array_equal(design(poisoned, True), design(all_real, True))
    result = {"passed": True, "models_reopened": len(logs), "macro_rows_recomputed": len(macro),
              "source_rows": 55, "source_barrels": 9, "original_test_rows_per_arm": 30,
              "manifests_regenerated": len(manifests), "hidden_target_full_retuning_checks": repeats,
              "unchanged_copy_controls": 40, "upper_bound_not_used_as_measured_concentration": True,
              "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="protocol_extension")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
