"""Complete the nine-barrel protocol comparison; keep its 55-point score separate."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, group_names, load_data, sha256, without, write_json, write_rows
from fit_models import specifications
from extend_protocol import augment, tune
from verify_amplitude import table
from train import prediction_rows
from evaluate import summarize
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify(folder, *, refit=False):
    primary, extra, _, _, _, config = load_data()
    all_real = primary + extra
    rows, metrics = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "tuning.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == v for p, v in execution["source_hashes"].items())
    from collections import defaultdict
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        groups[r["scope"], r["model"]][r["barrel"]].append(float(r["predicted"]) - float(r["observed"]))
    counts = {"full_matrix": (55, 9), "primary_subset": (30, 5), "extra_subset": (25, 4)}
    for r in metrics:
        errors = groups[r["scope"], r["model"]]
        assert (sum(map(len, errors.values())), len(errors)) == counts[r["scope"]]
        np.testing.assert_allclose(float(r["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in errors.values()]), rtol=1e-12)
    reference_rows = table(HERE / "results" / execution["primary_run"] / "predictions.csv")
    reference = {(r["model"], r["observation_id"]): float(r["predicted"]) for r in reference_rows if r["role"] == "test"}
    repeats, matched = 0, 0
    with threadpool_limits(limits=1):
        for log in logs:
            training, test = without(all_real, (log["fold"],))
            assert group_names(training) == log["training_barrels"] and len(group_names(training)) == 8
            assert [r["observation_id"] for r in training] == log["training_ids"]
            fitted = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            saved = {r["observation_id"]: r for r in rows if r["scope"] == "full_matrix"
                     and r["model"] == log["model"] and r["fold"] == log["fold"]}
            assert set(saved) == {r["observation_id"] for r in test}
            blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
            predicted = fitted.predict(blind)[0]
            np.testing.assert_array_equal(predicted, [float(saved[r["observation_id"]]["predicted"]) for r in test])
            assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in test)
            if log["reused_primary_fold"]:
                np.testing.assert_array_equal(predicted, [reference[log["source_model_label"], r["observation_id"]] for r in test])
                matched += 1
            copies, weights = augment(training, log["method"])
            assert all(r["parent_barrel"] != log["fold"] for r in copies)
            assert log["best"] == min(log["trials"], key=lambda r: round(r["inner_macro_mae"], 12))
            assert all(set(t["inner_barrel_mae"]) == set(group_names(training)) for t in log["trials"])
            if refit and not log["reused_primary_fold"] and log["method"] == "Real only":
                changed = [dict(r, **{TARGET: 5000 + i}) if r["barrel"] == log["fold"] else r for i, r in enumerate(all_real)]
                real, changed_test = without(changed, (log["fold"],))
                assert real == training
                again, trials, best, _, _ = tune(real, log["method"], specifications(config, "protocol", "final")[log["name"]], config["seed"])
                assert trials == log["trials"] and best == log["best"]
                np.testing.assert_array_equal(again.predict(changed_test)[0], predicted)
                repeats += 1
    result = {"passed": True, "models_reopened": len(logs), "new_outer_models": sum(not r["reused_primary_fold"] for r in logs),
              "matched_preexisting_primary_folds": matched, "hidden_target_full_retuning_checks": repeats,
              "metric_rows_recomputed": len(metrics), "full_matrix_real_rows_per_arm": 55, "full_matrix_barrels": 9,
              "primary_rows_stay_separate": 30, "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


def run(name, primary_run):
    folder = (HERE / "results" / name).resolve()
    if folder.parent != (HERE / "results").resolve():
        raise ValueError("Choose a fresh local run name.")
    folder.mkdir()
    models = HERE / "models" / name
    models.mkdir()
    primary, extra, _, _, inputs, config = load_data()
    all_real = primary + extra
    previous = HERE / "results" / primary_run
    prior_execution = json.loads((previous / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == v for p, v in prior_execution["source_hashes"].items())
    previous_logs = json.loads((previous / "tuning.json").read_bytes())
    previous_rows = table(previous / "predictions.csv")
    source_hashes = {**inputs, **{str(p): sha256(p) for p in (Path(__file__), RESEARCH / "extend_protocol.py", RESEARCH / "protocol_models.py",
                                                         previous / "execution.json", previous / "tuning.json", previous / "predictions.csv")}}
    rows, logs = [], []
    # The sixty primary-fold models already use the identical eight-barrel training sets.
    for entry in previous_logs:
        if not entry["extended"]:
            continue
        label = f"{entry['name']} | {entry['method']}"
        logs.append(dict(entry, model=label, source_model_label=entry["model"], reused_primary_fold=True))
        training, test = without(all_real, (entry["fold"],))
        fitted = joblib.load(entry["path"])
        scored = prediction_rows(fitted, test, training, scope="full_matrix", task="protocol", name=label,
                                 fold=entry["fold"], scenario="verified", role="test")
        saved = {r["observation_id"]: float(r["predicted"]) for r in previous_rows
                 if r["model"] == entry["model"] and r["fold"] == entry["fold"] and r["role"] == "test"}
        for row in scored:
            assert row["predicted"] == saved[row["observation_id"]]
            for key, value in row.items():
                if isinstance(value, np.generic): row[key] = value.item()
        rows.extend(scored)
    bank = specifications(config, "protocol", "final")
    names = ("A absolute / Linear", "A absolute / Ridge quadratic", "A absolute / XGBoost", "A absolute / Gaussian Process")
    with threadpool_limits(limits=1):
        for held in group_names(extra):
            training, test = without(all_real, (held,))
            for method in ("Real only", "Repeat x8", "Gaussian 5% x8"):
                for candidate in names:
                    model, trials, best, _, _ = tune(training, method, bank[candidate], config["seed"])
                    label = f"{candidate} | {method}"
                    token = hashlib.sha256(label.encode()).hexdigest()[:14]
                    path = models / f"protocol_{held}_{token}.joblib"
                    joblib.dump(model, path)
                    scored = prediction_rows(model, test, training, scope="full_matrix", task="protocol", name=label,
                                             fold=held, scenario="verified", role="test")
                    for row in scored:
                        for key, value in row.items():
                            if isinstance(value, np.generic): row[key] = value.item()
                    rows.extend(scored)
                    logs.append({"fold": held, "model": label, "name": candidate, "method": method, "extended": True,
                                 "path": str(path), "sha256": sha256(path), "training_barrels": group_names(training),
                                 "training_ids": [r["observation_id"] for r in training], "trials": trials, "best": best,
                                 "reused_primary_fold": False})
            print(f"Full protocol matrix: held {held} complete", flush=True)
    primary_names = set(group_names(primary))
    rows.extend(dict(r, scope="primary_subset" if r["barrel"] in primary_names else "extra_subset") for r in list(rows))
    per_barrel, macro, peaks = summarize(rows)
    for filename, data in (("predictions.csv", rows), ("per_barrel.csv", per_barrel), ("macro.csv", macro), ("peaks.csv", peaks)):
        write_rows(folder / filename, data)
    write_json(folder / "tuning.json", logs)
    assert all(sha256(Path(p)) == v for p, v in source_hashes.items())
    write_json(folder / "execution.json", {"source_hashes": source_hashes, "primary_run": primary_run,
        "finished_local": datetime.now().astimezone().isoformat(), "command": [sys.executable, *sys.argv],
        "new_models_saved": 48, "reused_identical_primary_models": 60,
        "role": "Secondary same-study full protocol matrix; never substitute its 55-point score for the primary 30-point score."})
    verify(folder, refit=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="full_protocol_verified")
    parser.add_argument("--primary-run", default="protocol_verified")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        verify(HERE / "results" / args.run, refit=True)
    else:
        run(args.run, args.primary_run)
