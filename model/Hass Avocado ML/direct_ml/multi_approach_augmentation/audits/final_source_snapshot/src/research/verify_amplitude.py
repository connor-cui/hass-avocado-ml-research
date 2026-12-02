"""Independently check the supplementary amplitude search and its matched controls."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, without, write_json
from fit_models import specifications
from workflow import partitions
from refine_amplitude import select
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def verify(run="amplitude_refinement", *, refit=False):
    folder = HERE / "results" / run
    primary, _, _, _, _, config = load_data()
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(path)) == checksum for path, checksum in execution["source_hashes"].items())
    grouped = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        groups = grouped[score["task"], score["model"]]
        assert len(groups) == 5 and sum(map(len, groups.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(abs(np.array(v))) for v in groups.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(v))) for v in groups.values()]), rtol=1e-12)
    prior = table(HERE / "results/verified/predictions.csv")
    reference = {(r["task"], r["model"], r["fold"], r["observation_id"]): float(r["predicted"])
                 for r in prior if r["role"] == "test"}
    controls, poisoned_fits = 0, 0
    with threadpool_limits(limits=1):
        for log in logs:
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            real, test = without(primary, (log["fold"],))
            saved = {r["observation_id"]: r for r in rows if r["task"] == log["task"] and r["model"] == log["model"]
                     and r["fold"] == log["fold"]}
            predicted = model.predict(test)[0]
            np.testing.assert_allclose(predicted, [float(saved[r["observation_id"]]["predicted"]) for r in test], rtol=1e-12, atol=1e-13)
            for parent in test:
                assert float(saved[parent["observation_id"]]["observed"]) == parent[TARGET]
            best = min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            assert best == log["best"]
            assert log["training_barrels"] == group_names(real) and log["fold"] not in model.relative_model.training_scales
            for trial in log["trials"]:
                assert set(trial["inner_barrel_mae"]) == set(group_names(real))
                np.testing.assert_allclose(trial["inner_macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), rtol=1e-13)
            name, method, kind = log["model"].split(" | ")
            if kind == "fixed amplitude 10":
                label = f"{name} | {method} | share=0.5"
                np.testing.assert_allclose(predicted, [reference[log["task"], label, log["fold"], r["observation_id"]] for r in test],
                                           rtol=1e-12, atol=1e-13)
                controls += 1
            if refit and method == "Real only" and kind == "nested amplitude grid":
                # Repeat the entire split/tuning call after changing the hidden outer outcomes.
                changed = [dict(r, **{TARGET: 100 + i}) if r["barrel"] == log["fold"] else r for i, r in enumerate(primary)]
                second_real, changed_test = without(changed, (log["fold"],))
                assert second_real == real
                copies, weights, inner = partitions(second_real, log["task"], method, .5, 0)
                repeated, trials, chosen = select(second_real, copies, weights, inner,
                    specifications(config, log["task"], "final")[name], config)
                assert trials == log["trials"] and chosen == log["best"]
                np.testing.assert_array_equal(repeated.predict(changed_test)[0], predicted)
                np.testing.assert_array_equal(repeated.amplitude_estimator.coef_, model.amplitude_estimator.coef_)
                poisoned_fits += 1
    result = {"passed": True, "models_reopened": len(logs), "matched_baseline_controls": controls,
              "macro_rows_recomputed": len(macro), "hidden_target_full_retuning_checks": poisoned_fits,
              "primary_targets_and_IDs_unchanged": True, "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="amplitude_refinement")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
