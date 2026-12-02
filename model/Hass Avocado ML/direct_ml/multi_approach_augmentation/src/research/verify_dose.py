"""Verify that whole-dose tests preserve observations and exclude all held-dose parents."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, generate, group_names, load_data, sha256, without, write_json, write_rows
from fit_models import fit_approach
from workflow import manifest
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def verify(run="dose_stress", *, refit=False):
    folder = HERE / "results" / run
    primary, _, _, _, _, config = load_data()
    rows, macro = table(folder / "predictions.csv"), table(folder / "macro.csv")
    logs = json.loads((folder / "settings.json").read_bytes())
    execution = json.loads((folder / "execution.json").read_bytes())
    assert all(sha256(Path(p)) == value for p, value in execution["source_hashes"].items())
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["task"], row["model"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in macro:
        by_barrel = groups[score["task"], score["model"]]
        assert len(by_barrel) == 5 and sum(map(len, by_barrel.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in by_barrel.values()]), rtol=1e-12)
        np.testing.assert_allclose(float(score["macro_rmse"]), np.mean([np.sqrt(np.mean(np.square(v))) for v in by_barrel.values()]), rtol=1e-12)
    manifests, source_checks, refits = [], 0, 0
    with threadpool_limits(limits=1):
        for log in logs:
            real, test = without(primary, log["held_barrels"])
            assert group_names(real) == log["training_barrels"]
            assert group_names(test) == log["held_barrels"]
            assert {r["inlet_numeric_uL_L"] for r in real}.isdisjoint({log["held_dose"]})
            model = joblib.load(log["path"])
            assert sha256(Path(log["path"])) == log["sha256"]
            saved = {r["observation_id"]: r for r in rows if r["task"] == log["task"]
                     and r["model"] == log["model"] and float(r["held_dose"]) == log["held_dose"]}
            blind = [{k: v for k, v in r.items() if k != TARGET} for r in test]
            prediction = model.predict(blind)[0]
            np.testing.assert_allclose(prediction, [float(saved[r["observation_id"]]["predicted"]) for r in test], rtol=1e-12, atol=1e-13)
            assert all(float(saved[r["observation_id"]]["observed"]) == r[TARGET] for r in test)
            assert set(model.training_scales).isdisjoint(log["held_barrels"])
            method = log["model"].split(" | ")[-1]
            copies, weights = generate(real, log["task"], method)
            parent_ids = {r["observation_id"] for r in real}
            assert all(r["parent_observation_id"] in parent_ids for r in copies)
            record = manifest(real, copies, weights, log["task"], method, .5, f"dose={log['held_dose']:g}", "")
            if record not in manifests:
                manifests.append(record)
            assert all((saved[r["observation_id"]]["temperature_seen"] == "True") ==
                       (r["temperature_C"] in {a["temperature_C"] for a in real}) for r in test)
            source_checks += len(test)
            if refit:
                poisoned = [dict(r, **{TARGET: 500 + i}) if r["barrel"] in log["held_barrels"] else r for i, r in enumerate(primary)]
                changed_real, changed_test = without(poisoned, log["held_barrels"])
                assert changed_real == real
                copied_again, weights_again = generate(changed_real, log["task"], method)
                assert copied_again == copies
                np.testing.assert_array_equal(weights_again, weights)
                again = fit_approach(changed_real, copied_again, weights_again, log["specification"], log["settings"], config["seed"])
                np.testing.assert_array_equal(again.predict(changed_test)[0], prediction)
                refits += 1
    assert manifests == json.loads((folder / "training_manifests.json").read_bytes())
    # Separate the two dose tests, and flag the extra temperature shift in T08.
    subsets = defaultdict(lambda: defaultdict(list))
    for row in rows:
        difference = float(row["predicted"]) - float(row["observed"])
        key = row["task"], row["model"], row["held_dose"]
        subsets[(*key, "all temperatures")][row["barrel"]].append(difference)
        if row["temperature_seen"] == "True":
            subsets[(*key, "seen temperatures only")][row["barrel"]].append(difference)
    detail = [{"task": t, "model": m, "held_dose": d, "subset": subset, "barrels": len(errors),
               "macro_mae": float(np.mean([np.mean(np.abs(e)) for e in errors.values()]))}
              for (t, m, d, subset), errors in subsets.items()]
    detail_path = folder / "dose_breakdown.csv"
    if detail_path.exists():
        prior = table(detail_path)
        assert len(prior) == len(detail)
        for before, after in zip(prior, detail, strict=True):
            np.testing.assert_allclose(float(before["macro_mae"]), after["macro_mae"], rtol=1e-13)
    else:
        write_rows(detail_path, detail)
    result = {"passed": True, "models_reopened": len(logs), "macro_rows_recomputed": len(macro),
              "manifests_regenerated": len(manifests), "source_row_checks": source_checks,
              "hidden_target_full_refits": refits, "protected_files_byte_identical": check_protected()}
    write_json(folder / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="dose_stress")
    parser.add_argument("--refit-check", action="store_true")
    args = parser.parse_args()
    verify(args.run, refit=args.refit_check)
