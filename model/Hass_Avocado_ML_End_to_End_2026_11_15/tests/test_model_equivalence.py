import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

import joblib
import numpy as np

from _setup import legacy, primary
from hass_e2e import source_registry
from hass_e2e.common import PATHS, read_json, read_rows, sha256

S0 = dict(name="S0", method="Real only", share=0.0)


class ModelEquivalence(unittest.TestCase):
    def test_reference_code_copy_is_byte_identical(self):
        self.assertTrue(source_registry.verify_reference_code()["passed"])

    def test_mechanism_parameters_are_the_published_ones(self):
        self.assertEqual(tuple(legacy.PUBLISHED), (0.49, 1.36, 0.35, 0.09, 0.10))

    def test_phase4_frozen_models_load_and_predict(self):
        manifest = read_json(PATHS["phase4_frozen"] / "manifest.json")
        rows = legacy.blind(primary())
        for identifier, entry in manifest["models"].items():
            self.assertEqual(sha256(entry["path"]), entry["sha256"])
            values = joblib.load(entry["path"]).predict(rows)
            self.assertTrue(np.isfinite(values).all() and (values >= 0).all(), identifier)

    def test_outer_fold_refit_reproduces_saved_phase4_predictions(self):
        saved = read_rows(PATHS["phase4_final"] / "predictions.csv")
        real, test = legacy.split(primary(), ["T08"])
        for task, model in (("protocol", "M0"), ("replay", "M1"), ("protocol", "M2"), ("replay", "M4")):
            fitted, *_ = legacy.fit(real, task, model, S0)
            expected = {r["observation_id"]: float(r["prediction"]) for r in saved
                        if (r["scope"], r["fold"], r["task"], r["model"], r["arm"]) ==
                        ("barrel_holdout", "T08", task, model, "S0")}
            values = fitted.predict(legacy.blind(test))
            np.testing.assert_allclose(values, [expected[r["observation_id"]] for r in test], rtol=0, atol=1e-12)

    def test_m0_is_the_unchanged_mechanism(self):
        model = legacy.MechanisticModel("protocol")
        direct = legacy.mechanism_values(primary(), legacy.PUBLISHED, "protocol")
        np.testing.assert_array_equal(model.predict(legacy.blind(primary())), direct)



class ReferenceCopyFromScratch(unittest.TestCase):
    def test_reference_copy_can_be_built_on_a_fresh_checkout(self):
        from unittest.mock import patch
        from _setup import TRIALS
        target = TRIALS / "reference_from_scratch"
        if (target / "reference_manifest.json").exists():
            manifest_files = __import__("json").loads((target / "reference_manifest.json").read_text())["files"]
            self.assertTrue(manifest_files)
            return
        with patch.object(source_registry, "REFERENCE", target):
            manifest = source_registry.snapshot_reference_code()
            self.assertGreater(len(manifest["files"]), 20)
            self.assertTrue(source_registry.verify_reference_code()["passed"])


if __name__ == "__main__":
    unittest.main()
