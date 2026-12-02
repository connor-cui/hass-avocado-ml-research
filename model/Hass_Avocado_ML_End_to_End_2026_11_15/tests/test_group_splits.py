import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

from _setup import primary
from hass_e2e.common import load_config
from hass_e2e.split_groups import build_splits


class GroupSplits(unittest.TestCase):
    def setUp(self):
        self.profile = load_config("experiment_protocol")["profiles"]["grouped-development"]
        self.outer, self.inner = build_splits(primary(), self.profile)

    def test_eight_outer_folds_whole_groups(self):
        self.assertEqual(len(self.outer), 8)
        for fold in self.outer:
            self.assertFalse(set(fold["training_groups"].split(",")) & set(fold["test_groups"].split(",")))
            self.assertFalse(set(fold["training_ids"]) & set(fold["test_ids"]))
            self.assertEqual(fold["training_rows"] + fold["test_rows"], 30)

    def test_each_barrel_is_held_out_once_in_barrel_scope(self):
        held = [f["test_groups"] for f in self.outer if f["scope"] == "barrel_holdout"]
        self.assertEqual(sorted(held), ["T02", "T03", "T05", "T06", "T08"])

    def test_temperature_holdouts_hold_whole_temperatures(self):
        rows = primary()
        for f in (f for f in self.outer if f["scope"] == "temperature_holdout"):
            temps = {r["temperature_C"] for r in rows if r["barrel"] in f["test_groups"].split(",")}
            train = {r["temperature_C"] for r in rows if r["barrel"] in f["training_groups"].split(",")}
            self.assertEqual(len(temps), 1)
            self.assertFalse(temps & train)

    def test_inner_partitions_never_include_outer_test_groups(self):
        outer = {(f["scope"], f["fold"]): set(f["test_groups"].split(",")) for f in self.outer}
        for i in self.inner:
            test = outer[(i["scope"], i["fold"])]
            self.assertNotIn(i["inner_validation_group"], test)
            self.assertFalse(set(i["inner_training_groups"].split(",")) & test)
            self.assertNotIn(i["inner_validation_group"], i["inner_training_groups"].split(","))


if __name__ == "__main__":
    unittest.main()
