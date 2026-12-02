"""Check the time-basis controls, nested selections and hidden-response separation."""

from collections import defaultdict
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, without, write_json
from fit_models import features, specifications
from workflow import partitions
from time_models import INTERACTIONS, time_inputs, tune_time
from verify_amplitude import table
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify(run="time_refinement", *, refit=False):
    folder = HERE / "results" / run
    primary, _, _, _, _, config = load_data()
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == v for p, v in execution["source_hashes"].items())
    by_model = defaultdict(lambda: defaultdict(list))
    for row in rows:
        by_model[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        groups = by_model[score["task"], score["model"]]
        assert len(groups) == 5 and sum(map(len, groups.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in groups.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(v))) for v in groups.values()]), rtol=1e-12)
    prior = table(HERE / "results/verified/predictions.csv")
    reference = {(r["task"], r["model"], r["fold"], r["observation_id"]): float(r["predicted"])
                 for r in prior if r["role"] == "test"}
    controls = repeated = selections = 0
    with threadpool_limits(limits=1):
        for log in logs:
            real, test = without(primary, (log["fold"],))
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            assert group_names(real) == log["training_barrels"]
            saved = {r["observation_id"]: r for r in rows
                     if (r["task"], r["model"], r["fold"]) == (log["task"], log["model"], log["fold"])}
            blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
            prediction = model.predict(blind)[0]
            np.testing.assert_allclose(prediction, [float(saved[r["observation_id"]]["predicted"]) for r in test], rtol=1e-12, atol=1e-13)
            assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in test)
            assert log["best"] == min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            for trial in log["trials"]:
                assert set(trial["inner_barrel_mae"]) == set(group_names(real))
                np.testing.assert_allclose(trial["inner_macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), rtol=1e-13)
            assert model.fitted.amplitude is None and model.fitted.global_scale == 1
            if log["basis"] == "ordinary quadratic":
                label = f"A absolute / Ridge quadratic | {log['method']} | share=0.5"
                np.testing.assert_allclose(prediction, [reference[log["task"], label, log["fold"], r["observation_id"]] for r in test], rtol=1e-12, atol=1e-13)
                controls += 1
            if refit and log["method"] == "Real only":
                changed = [dict(r, **{TARGET: 100 + i}) if r["barrel"] == log["fold"] else r for i, r in enumerate(primary)]
                second_real, changed_test = without(changed, (log["fold"],))
                assert second_real == real
                copies, weights, inner = partitions(second_real, log["task"], log["method"], .5, 0)
                spec = specifications(config, log["task"], "final")["A absolute / Ridge quadratic"]
                again, trials, best = tune_time(second_real, copies, weights, inner, spec, config["seed"], log["basis"])
                assert trials == log["trials"] and best == log["best"]
                np.testing.assert_array_equal(again.predict(changed_test)[0], prediction)
                repeated += 1
        for task in ("protocol", "replay"):
            for held in group_names(primary):
                options = [r for r in logs if r["task"] == task and r["fold"] == held]
                for augmented in (False, True):
                    choices = [r for r in options if (r["method"] != "Real only") == augmented]
                    chosen = min(choices, key=lambda r: round(r["best"]["inner_macro_mae"], 12))
                    label = f"Inner selected absolute time basis {'augmented' if augmented else 'real'}"
                    scored = [r for r in rows if r["task"] == task and r["fold"] == held and r["model"] == label]
                    assert all(r["chosen_model"] == chosen["model"] for r in scored)
                    selections += 1
    # Check clock direction and reference, using no response values.
    sample = [dict(primary[0], storage_day=1., temperature_C=t) for t in (5., 10., 20.)]
    thermal = features(sample, "protocol", thermal=True)[:, 0]
    assert 0 < thermal[0] < thermal[1] < thermal[2] == 1
    before = [dict(r) for r in primary]
    transformed = time_inputs(primary, "time interactions")
    assert primary == before
    blind = [{k: v for k, v in r.items() if k != TARGET} for r in primary]
    assert [[r[k] for k in INTERACTIONS] for r in transformed] == [[r[k] for k in INTERACTIONS] for r in time_inputs(blind, "time interactions")]
    result = {"passed": True, "models_reopened": len(logs), "macro_rows_recomputed": len(macro),
              "matched_baseline_controls": controls, "inner_selection_policies_checked": selections,
              "hidden_target_full_retuning_checks": repeated, "thermal_clock_and_response_free_interactions_passed": True,
              "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="time_refinement")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
