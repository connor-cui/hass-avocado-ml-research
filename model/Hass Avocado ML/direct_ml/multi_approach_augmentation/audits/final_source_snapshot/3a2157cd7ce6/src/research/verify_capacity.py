"""Check nested capacity fits, saved C controls and causal chamber-input handling."""

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, generate, group_names, load_data, sha256, weights, without, write_json, write_rows
from build_data import verified_histories
from fit_models import specifications
from mechanism import PUBLISHED
from capacity_models import calibrate, predicted_rate, prepare, tune_capacity
from verify_amplitude import table
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify(run="capacity_verified", *, refit=False):
    folder = HERE / "results" / run
    primary, _, _, _, _, config = load_data()
    histories = verified_histories()
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    checkpoint = json.loads((folder / "calibration_checkpoint.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == v for p, v in execution["source_hashes"].items())
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        by_barrel = groups[score["task"], score["model"]]
        assert len(by_barrel) == 5 and sum(map(len, by_barrel.values())) == 30
        for name, function in (("mae", lambda x: np.mean(np.abs(x))), ("rmse", lambda x: np.sqrt(np.mean(np.square(x)))),
                               ("bias", lambda x: np.mean(x))):
            np.testing.assert_allclose(float(score[f"macro_{name}"]), np.mean([function(v) for v in by_barrel.values()]), rtol=1e-12)
    prior = table(HERE / "results/verified/predictions.csv")
    reference = {(r["task"], r["model"], r["fold"], r["observation_id"]): float(r["predicted"])
                 for r in prior if r["role"] == "test"}
    matched = repeated = calibration_repeats = future_checks = 0
    with threadpool_limits(limits=1):
        for key, record in checkpoint["fits"].items():
            real = [r for r in primary if r["barrel"] in key.split(",")]
            assert group_names(real) == record["training_barrels"]
            assert [r["observation_id"] for r in real] == record["training_ids"]
            signature = hashlib.sha256(json.dumps([(r["observation_id"], r[TARGET]) for r in real]).encode()).hexdigest()
            assert signature == record["training_response_sha256"]
            assert record["parameters"][1:] == list(PUBLISHED[1:])
            assert .5 <= record["best"]["multiplier"] <= 2 and record["solver_success"]
            assert record["best"] == min(record["trials"], key=lambda r: round(r["macro_mae"], 12))
            independent = {b: np.mean([abs(predicted_rate(r, record["parameters"], histories) - r[TARGET])
                                      for r in real if r["barrel"] == b]) for b in group_names(real)}
            np.testing.assert_allclose(record["best"]["macro_mae"], np.mean(list(independent.values())), rtol=1e-13)
            if refit:
                # Re-extract after changing every outcome outside this calibration subset.
                changed = [dict(r, **{TARGET: 100 + i}) if r["barrel"] not in record["training_barrels"] else r
                           for i, r in enumerate(primary)]
                training = [r for r in changed if r["barrel"] in record["training_barrels"]]
                again = calibrate(training, histories)
                assert again == record
                calibration_repeats += 1
        for log in logs:
            real, test = without(primary, (log["fold"],))
            assert group_names(real) == log["training_barrels"]
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            saved = {r["observation_id"]: r for r in rows
                     if (r["task"], r["model"], r["fold"]) == (log["task"], log["model"], log["fold"])}
            blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
            prediction = model.predict(blind)[0]
            np.testing.assert_allclose(prediction, [float(saved[r["observation_id"]]["predicted"]) for r in test], rtol=1e-12, atol=1e-13)
            assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in test)
            assert log["best"] == min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            if log["recalibrated"]:
                assert log["parameters"] == checkpoint["fits"][",".join(group_names(real))]["parameters"]
                for held, parameters in log["inner_parameters"].items():
                    inner_real, _ = without(real, (held,))
                    record = checkpoint["fits"][",".join(group_names(inner_real))]
                    assert parameters == record["parameters"]
                    assert {held, log["fold"]}.isdisjoint(record["training_barrels"])
            else:
                label = f"C mechanistic feature / Ridge | {log['method']} | share=0.5"
                np.testing.assert_allclose(prediction, [reference["replay", label, log["fold"], r["observation_id"]] for r in test], rtol=1e-12, atol=1e-13)
                matched += 1
            measured, copies, w = prepare(real, log["method"], log["parameters"], histories, generate, weights)
            assert {r["parent_observation_id"] for r in copies}.issubset({r["observation_id"] for r in real})
            assert all(r["parent_barrel"] != log["fold"] for r in copies)
            if refit and log["recalibrated"] and log["method"] == "Real only":
                changed_test = [dict(r, **{TARGET: 9999}) for r in test]
                inner = {h: without(real, (h,)) for h in group_names(real)}
                spec = specifications(config, "replay", "final")["C mechanistic feature / Ridge"]
                again, trials, best = tune_capacity(real, inner, log["method"], spec, config["seed"], log["parameters"],
                    log["inner_parameters"], histories, generate, weights)
                assert trials == log["trials"] and best == log["best"]
                np.testing.assert_array_equal(again.predict(changed_test)[0], prediction)
                repeated += 1
        for row in primary:
            altered = {key: (days.copy(), gas.copy()) for key, (days, gas) in histories.items()}
            days, gas = altered[row["barrel_id"], row["gas_scenario"]]
            gas[days > row["storage_day"]] += 1000
            value = predicted_rate(row, PUBLISHED, altered)
            assert value == row["v0_causal_nmol_kg_s"]
            future_checks += 1
        # Also recalculate the mechanism-only reference rows from the verified solver.
        for label, fitted in (("Mechanism: published capacity", False), ("Mechanism: training-only capacity", True)):
            for held in group_names(primary):
                real, test = without(primary, (held,))
                parameters = checkpoint["fits"][",".join(group_names(real))]["parameters"] if fitted else PUBLISHED
                saved = {r["observation_id"]: r for r in rows if r["model"] == label and r["fold"] == held}
                np.testing.assert_array_equal([predicted_rate(r, parameters, histories) for r in test],
                                              [float(saved[r["observation_id"]]["predicted"]) for r in test])
    detail = []
    for model in ("Mechanism: published capacity", "Mechanism: training-only capacity",
                  "C Ridge: published capacity | Mechanistic", "C Ridge: training-only capacity | Mechanistic"):
        for omitted in ("none", *group_names(primary)):
            actual = {b: float(np.mean(np.abs(e))) for b, e in groups["replay", model].items() if b != omitted}
            fixed = groups["replay", "Mechanism: published capacity"]
            detail.append({"model": model, "omitted_barrel": omitted, "barrels": len(actual),
                           "macro_mae": float(np.mean(list(actual.values()))),
                           "change_vs_causal_V0": float(np.mean([actual[b] - np.mean(np.abs(fixed[b])) for b in actual]))})
    path = folder / "influence.csv"
    if not path.exists():
        write_rows(path, detail)
    result = {"passed": True, "models_reopened": len(logs), "matched_published_controls": matched,
              "macro_rows_recomputed": len(macro), "calibration_subsets_checked": len(checkpoint["fits"]),
              "capacity_full_recalibrations_with_hidden_targets_changed": calibration_repeats,
              "hidden_target_full_ML_retuning_checks": repeated, "future_gas_perturbations": future_checks,
              "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="capacity_verified")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
