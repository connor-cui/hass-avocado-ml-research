import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import Ridge

from _setup import legacy, primary
from hass_e2e.common import StageError
from hass_e2e.synthetic_training import lineage_rows, verify_lineage


class SyntheticLineage(unittest.TestCase):
    def setUp(self):
        self.real, self.test = legacy.split(primary(), ["T02"])

    def test_every_generator_conserves_parent_weight_and_lineage(self):
        for task, method in (("protocol", "Repeat x8"), ("protocol", "Gaussian 2% x8"), ("replay", "Gaussian 5% x8"),
                             ("replay", "Train-calibrated mechanism")):
            for share in (0.1, 0.5, 0.8):
                copies, weights, ancestors = legacy.generate(self.real, task, method, share)
                info = verify_lineage(self.real, self.test, copies, np.asarray(weights), ancestors)
                self.assertAlmostEqual(info["synthetic_share"], share, places=12)
                self.assertLess(info["max_parent_mass_error"], 1e-12)
                rows = lineage_rows(self.real, copies, np.asarray(weights), ancestors,
                                    dict(scope="s", fold="f", task=task, model="M2", arm="a"), "run")
                synthetic = [r for r in rows if r["training_status"] == "synthetic"]
                self.assertEqual(len(synthetic), len(copies))
                for r in synthetic:
                    for field in ("record_id", "parent_observation_id", "source_study", "harvest", "barrel",
                                  "generator_type", "generator_parameters", "training_partition", "sample_weight"):
                        self.assertNotIn(r[field], ("", None), field)
                if method == "Train-calibrated mechanism":
                    self.assertEqual(set(ancestors), {r["observation_id"] for r in self.real})

    def test_synthetic_weight_does_not_grow_with_row_count(self):
        copies, weights, _ = legacy.generate(self.real, "protocol", "Gaussian 5% x8", 0.5)
        self.assertEqual(len(copies), 8 * len(self.real))
        self.assertAlmostEqual(float(np.sum(weights)), float(np.sum(legacy.group_weights(self.real))), places=10)

    def test_descendant_of_test_observation_is_rejected(self):
        copies, weights, ancestors = legacy.generate(self.real, "protocol", "Repeat x8", 0.5)
        copies[0] = dict(copies[0], parent_observation_id=self.test[0]["observation_id"])
        with self.assertRaises(StageError):
            verify_lineage(self.real, self.test, copies, np.asarray(weights), ancestors)

    def test_test_ancestor_in_generator_calibration_is_rejected(self):
        copies, weights, _ = legacy.generate(self.real, "replay", "Repeat x8", 0.5)
        with self.assertRaises(StageError):
            verify_lineage(self.real, self.test, copies, np.asarray(weights), [self.test[0]["observation_id"]])

    def test_synthetic_rows_actually_reach_estimator_fit(self):
        """Trace Ridge.fit: the emission learner receives real + synthetic rows with sample weights."""
        calls = []
        original = Ridge.fit

        def traced(estimator, x, y, *args, **kwargs):
            calls.append((len(y), kwargs.get("sample_weight") is not None))
            return original(estimator, x, y, *args, **kwargs)

        arm = next(a for a in legacy.options("replay") if a["name"] == "S3_share_0.8")
        with patch.object(Ridge, "fit", traced):
            model, evidence, copies, weights, _ = legacy.fit(self.real, "replay", "M2", arm)
        self.assertGreater(len(copies), 0)
        self.assertEqual(calls[-1], (len(self.real) + len(copies), True))
        # And the synthetic rows change the fitted model relative to real-only training.
        base, *_ = legacy.fit(self.real, "replay", "M2", dict(name="S0", method="Real only", share=0.0))
        blind = legacy.blind(self.test)
        self.assertGreater(float(np.max(abs(model.predict(blind) - base.predict(blind)))), 1e-6)


if __name__ == "__main__":
    unittest.main()
