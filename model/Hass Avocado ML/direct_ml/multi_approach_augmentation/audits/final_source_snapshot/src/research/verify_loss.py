"""Recalculate errors and challenge the loss-weighting experiment independently."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, without, write_json
from fit_models import barrel_scales, specifications
from workflow import partitions
from refine_amplitude import select
from refine_loss import physical_weights
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def verify(run="loss_refinement", *, refit=False):
    folder = HERE / "results" / run
    primary, _, _, _, _, config = load_data()
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == value for p, value in execution["source_hashes"].items())
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        errors = groups[score["task"], score["model"]]
        assert len(errors) == 5 and sum(map(len, errors.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in errors.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(v))) for v in errors.values()]), rtol=1e-12)
    baseline = table(HERE / "results/verified/predictions.csv")
    reference = {(r["task"], r["model"], r["fold"], r["observation_id"]): float(r["predicted"])
                 for r in baseline if r["role"] == "test"}
    matched = repeated = weight_checks = 0
    with threadpool_limits(limits=1):
        for log in logs:
            real, test = without(primary, (log["fold"],))
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            saved = {r["observation_id"]: r for r in rows
                     if (r["task"], r["model"], r["fold"]) == (log["task"], log["model"], log["fold"])}
            predicted = model.predict([{k: v for k, v in r.items() if k != TARGET} for r in test])[0]
            np.testing.assert_allclose(predicted, [float(saved[r["observation_id"]]["predicted"]) for r in test], rtol=1e-12, atol=1e-13)
            assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in test)
            assert log["training_barrels"] == group_names(real)
            assert log["fold"] not in model.relative_model.training_scales
            assert log["best"] == min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            for trial in log["trials"]:
                assert set(trial["inner_barrel_mae"]) == set(group_names(real))
                np.testing.assert_allclose(trial["inner_macro_mae"], np.mean(list(trial["inner_barrel_mae"].values())), rtol=1e-13)
            name, method, kind = log["model"].split(" | ")
            spec = specifications(config, log["task"], "final")[name]
            copies, weights, inner = partitions(real, log["task"], method, .5, 0)
            adjusted = physical_weights(real, copies, weights, spec)
            scales = barrel_scales(real, spec.get("scale_statistic", "max"))
            scale = np.array([scales[r["barrel"]] for r in real + copies])
            factor = adjusted / (weights * scale ** 2)
            np.testing.assert_allclose(factor, factor[0], rtol=1e-13)
            # Check the actual squared-error identity, not just the array shape.
            differences = np.linspace(-.4, .7, len(weights))
            np.testing.assert_allclose(np.sum(adjusted * (differences / scale) ** 2),
                                       factor[0] * np.sum(weights * differences ** 2), rtol=1e-13)
            for barrel in group_names(real):
                mask = np.array([r["barrel"] == barrel for r in real + copies])
                np.testing.assert_allclose(adjusted[mask] / weights[mask], (adjusted / weights)[mask][0], rtol=1e-13)
            weight_checks += 1
            if kind == "relative-error weights":
                label = f"{name} | {method} | share=0.5"
                np.testing.assert_allclose(predicted, [reference[log["task"], label, log["fold"], r["observation_id"]] for r in test], rtol=1e-12, atol=1e-13)
                matched += 1
            if refit and method == "Real only":
                changed = [dict(r, **{TARGET: 1000. + i}) if r["barrel"] == log["fold"] else r for i, r in enumerate(primary)]
                second_real, changed_test = without(changed, (log["fold"],))
                assert second_real == real
                physical = log["physical_error_weighting"]
                actual = adjusted if physical else weights
                training = {h: (a, b, physical_weights(a, b, w, spec) if physical else w, v)
                            for h, (a, b, w, v) in inner.items()}
                again, trials, best = select(second_real, copies, actual, training, spec, config, control=True)
                assert trials == log["trials"] and best == log["best"]
                np.testing.assert_array_equal(again.predict(changed_test)[0], predicted)
                repeated += 1
    result = {"passed": True, "models_reopened": len(logs), "macro_rows_recomputed": len(macro),
              "matched_baseline_controls": matched, "weight_identities_checked": weight_checks,
              "hidden_target_full_retuning_checks": repeated, "primary_targets_and_IDs_unchanged": True,
              "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="loss_refinement")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
