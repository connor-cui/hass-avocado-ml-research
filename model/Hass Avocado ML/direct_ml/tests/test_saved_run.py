"""Independently verify saved row coverage, folds, tuning choices and score formulas."""

import argparse
from collections import defaultdict
import csv
import json
from math import isclose, isfinite, sqrt
from pathlib import Path
from statistics import mean
import unittest


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class SavedRunTests(unittest.TestCase):
    def test_data_and_primary_matching(self):
        primary = csv_rows(self.run_path / "data/primary_observations.csv")
        expected = {r["observation_id"]: r for r in primary}
        self.assertEqual(len(expected), 30)
        self.assertEqual({r["barrel"] for r in primary}, {"T02", "T03", "T05", "T06", "T08"})
        for row in primary:
            self.assertLessEqual(float(row["gas_last_source_day"]), float(row["storage_day"]))
        predicted = defaultdict(set)
        for row in csv_rows(self.run_path / "predictions/primary.csv"):
            if row["role"] != "test":
                continue
            key = row["task"], row["model"]
            self.assertNotIn(row["observation_id"], predicted[key])
            predicted[key].add(row["observation_id"])
            source = expected[row["observation_id"]]
            self.assertEqual((row["barrel"], row["day"], row["observed"], row["unit"]),
                             (source["barrel"], source["storage_day"], source["target_nmol_kg_s"], source["unit"]))
            self.assertNotIn(row["barrel"], row["training_barrels"].split(","))
        self.assertEqual(len(predicted), 19)
        self.assertTrue(all(ids == set(expected) for ids in predicted.values()))

    def test_group_splits_and_tuning(self):
        groups = defaultdict(dict)
        for row in csv_rows(self.run_path / "data/split_manifest.csv"):
            by_barrel = groups[row["scope"], row["outer_fold"]]
            self.assertEqual(by_barrel.setdefault(row["barrel"], row["outer_role"]), row["outer_role"])
            if row["outer_role"] == "train":
                self.assertEqual(row["barrel"], row["inner_validation_fold"])
                self.assertNotIn(row["barrel"], row["inner_training_folds"].split(","))
        tuning = json.loads((self.run_path / "tuning.json").read_bytes())
        for trial in tuning:
            self.assertTrue(set(trial["features"]).isdisjoint({"barrel", "observation_id", "target_nmol_kg_s"}))
            if "held_out" in trial:
                self.assertTrue(trial["target_perturbation_passed"])
                held = set(trial["held_out"])
                self.assertTrue(held.isdisjoint(trial["training_barrels"]))
                roles = groups[trial["scope"] if trial["scope"] in ("temperature_stress", "expanded_protocol", "expanded_replay")
                               else "primary", trial["fold"]]
                self.assertEqual(held, {b for b, role in roles.items() if role == "test"})
            if trial["inner_trials"]:
                for inner in trial["inner_trials"]:
                    self.assertEqual(set(inner["inner_heldout_mae"]), set(trial["training_barrels"]))
                best = min(trial["inner_trials"], key=lambda r: round(r["inner_macro_mae"], 12))
                self.assertEqual(best["settings"], trial["settings"])

    def test_scores_and_uncertainty(self):
        keys = ("scope", "task", "model", "scenario", "role")
        points = defaultdict(list)
        for filename in ("primary.csv", "extended.csv"):
            for row in csv_rows(self.run_path / "predictions" / filename):
                value = float(row["predicted"])
                self.assertTrue(isfinite(value) and value >= 0)
                if row["role"] == "test":
                    self.assertNotIn(row["barrel"], row["training_barrels"].split(","))
                if row["interval_low"]:
                    lower, upper = float(row["interval_low"]), float(row["interval_high"])
                    self.assertTrue(0 <= lower <= value <= upper)
                points[tuple(row[k] for k in keys + ("fold", "barrel"))].append(value - float(row["observed"]))
        macro = defaultdict(list)
        for row in csv_rows(self.run_path / "metrics/by_barrel.csv"):
            key = tuple(row[k] for k in keys)
            errors = points.pop(key + (row["fold"], row["barrel"]))
            self.assertEqual(int(row["points"]), len(errors))
            metrics = (mean(map(abs, errors)), sqrt(mean(e * e for e in errors)), mean(errors))
            for name, value in zip(("mae", "rmse", "bias"), metrics):
                self.assertTrue(isclose(float(row[name]), value, abs_tol=1e-13))
            macro[key].append(metrics)
        self.assertFalse(points)
        for row in csv_rows(self.run_path / "metrics/macro.csv"):
            scores = macro.pop(tuple(row[k] for k in keys))
            for name, values in zip(("macro_mae", "macro_rmse", "macro_bias"), zip(*scores)):
                self.assertTrue(isclose(float(row[name]), mean(values), abs_tol=1e-13))
        self.assertFalse(macro)

    def test_separate_scenarios_and_study(self):
        cases = defaultdict(set)
        for row in csv_rows(self.run_path / "data/conditional_scenarios.csv"):
            self.assertNotIn(row["observation_id"], cases[row["gas_scenario"]])
            cases[row["gas_scenario"]].add(row["observation_id"])
        self.assertEqual(len(cases["assumption_low"]), 19)
        self.assertEqual(cases["assumption_low"], cases["assumption_high"])
        eaks = csv_rows(self.run_path / "predictions/eaks.csv")
        self.assertEqual(len(eaks), 136)
        self.assertTrue(all(r["unit"] == "µL/kg/h" and r["study_sheet_row"] != "76"
                            and r["series"] not in r["training_series"].split(",") for r in eaks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    SavedRunTests.run_path = Path(__file__).resolve().parents[1] / "results" / args.run
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SavedRunTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
