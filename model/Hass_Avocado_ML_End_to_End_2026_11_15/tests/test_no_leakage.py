import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import copy
import unittest

import numpy as np

from _setup import legacy, primary
from hass_e2e.common import PATHS, PROJECT, guard, write_json
from hass_e2e.verify_run import GAS_FIELDS, _no_full_data_access

S0 = dict(name="S0", method="Real only", share=0.0)


class NoLeakage(unittest.TestCase):
    def _fit_predict(self, rows, held, task, model, arm):
        legacy.clear_caches()
        real, test = legacy.split(rows, held)
        with _no_full_data_access():
            fitted, evidence, *_ = legacy.fit(real, task, model, arm)
        return fitted.predict(legacy.blind(test)), evidence

    def test_pretraining_target_poisoning_changes_nothing(self):
        """Corrupt held-out targets BEFORE splitting: selection, calibration, generation, fit must be identical."""
        arm = next(a for a in legacy.options("protocol") if a["name"] == "S2_inner_selected")
        base, ev1 = self._fit_predict(primary(), ["T05"], "protocol", "M2", arm)
        poisoned = copy.deepcopy(primary())
        for r in poisoned:
            if r["barrel"] == "T05":
                r[legacy.TARGET] = 1e4
        again, ev2 = self._fit_predict(poisoned, ["T05"], "protocol", "M2", arm)
        np.testing.assert_array_equal(base, again)
        self.assertEqual(ev1["selected"], ev2["selected"])
        self.assertEqual(ev1["preprocessing_sha256"], ev2["preprocessing_sha256"])

    def test_capacity_calibration_ignores_test_targets(self):
        base, _ = self._fit_predict(primary(), ["T02"], "replay", "M1", S0)
        poisoned = [dict(r, **{legacy.TARGET: 99.0}) if r["barrel"] == "T02" else r for r in primary()]
        again, _ = self._fit_predict(poisoned, ["T02"], "replay", "M1", S0)
        np.testing.assert_array_equal(base, again)

    def test_removing_test_rows_entirely_gives_identical_fit(self):
        arm = next(a for a in legacy.options("replay") if a["name"] == "S3_share_0.5")
        base, _ = self._fit_predict(primary(), ["T03"], "replay", "M4", arm)
        legacy.clear_caches()
        real = [r for r in primary() if r["barrel"] != "T03"]
        fitted, *_ = legacy.fit(real, "replay", "M4", arm)
        np.testing.assert_array_equal(base, fitted.predict(legacy.blind([r for r in primary() if r["barrel"] == "T03"])))

    def test_protocol_models_ignore_measured_gas(self):
        real, test = legacy.split(primary(), ["T06"])
        for model in ("M0", "M2", "M4"):
            fitted, *_ = legacy.fit(real, "protocol", model, S0)
            gassed = [dict(r, **{k: 777.0 for k in GAS_FIELDS}) for r in legacy.blind(test)]
            np.testing.assert_array_equal(fitted.predict(legacy.blind(test)), fitted.predict(gassed))

    def test_initialized_prediction_ignores_future_targets(self):
        real, test = legacy.split(primary(), ["T02"])
        fitted, *_ = legacy.fit(real, "protocol", "M0", S0)
        _, a, rec = legacy.initialized_prediction(fitted, test, 2.0)
        poisoned = [dict(r, **{legacy.TARGET: 500.0}) if r["storage_day"] > 2 else r for r in test]
        _, b, _ = legacy.initialized_prediction(fitted, poisoned, 2.0)
        self.assertTrue(rec["eligible"])
        np.testing.assert_array_equal(a, b)

    def test_fitting_cannot_reload_the_full_dataset(self):
        with _no_full_data_access(), self.assertRaises(AssertionError):
            legacy.p4.load_data()

    def test_writers_refuse_protected_and_outside_paths(self):
        for target in (PATHS["phase4"] / "results" / "x.json", PATHS["baseline"] / "x.json",
                       PROJECT.parent / "outside.json"):
            with self.assertRaises(PermissionError):
                guard(target)
            with self.assertRaises(PermissionError):
                write_json(target, {})


if __name__ == "__main__":
    unittest.main()
