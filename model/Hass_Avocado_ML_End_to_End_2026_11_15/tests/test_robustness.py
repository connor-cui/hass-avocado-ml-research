import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

import numpy as np

from _setup import legacy, primary
from hass_e2e import robustness as rb


class PairedInference(unittest.TestCase):
    def test_exact_sign_flip_limits_with_five_barrels(self):
        d = [-0.02, -0.05, -0.01, -0.05, -0.02]
        self.assertAlmostEqual(rb.sign_flip_p(d), 2 / 32)          # smallest possible two-sided p
        self.assertAlmostEqual(rb.sign_flip_p(d, "less"), 1 / 32)  # smallest possible one-sided p
        self.assertAlmostEqual(rb.sign_flip_p([0.0] * 5), 1.0)

    def test_equivalence_and_noninferiority(self):
        ref = dict(a=0.2, b=0.2, c=0.2, d=0.2, e=0.2)
        tiny = {k: v + 0.001 for k, v in ref.items()}
        result = rb.paired_inference(tiny, ref, margin=0.02)
        self.assertTrue(result["equivalent_at_5pct"])
        self.assertTrue(result["noninferior_at_5pct"])
        mixed = dict(ref, a=0.3)  # one barrel far outside the margin
        self.assertFalse(rb.paired_inference(mixed, ref, margin=0.02)["equivalent_at_5pct"])
        self.assertEqual(rb.paired_inference(tiny, ref, 0.02)["barrels_better"], 0)


class FoldRefit(unittest.TestCase):
    def test_refit_uses_training_rows_only_and_is_deterministic(self):
        real, test = legacy.split(primary(), ["T05"])
        a, info_a = rb.refit_mechanism(real, "protocol", prior="wide", starts=3, maxfev=80)
        b, info_b = rb.refit_mechanism(real, "protocol", prior="wide", starts=3, maxfev=80)
        self.assertEqual(info_a["multipliers"], info_b["multipliers"])
        self.assertNotIn("T05", info_a["training_barrels"])
        poisoned = [dict(r, **{legacy.TARGET: 99.0}) if r["barrel"] == "T05" else r for r in primary()]
        c, info_c = rb.refit_mechanism(legacy.split(poisoned, ["T05"])[0], "protocol", prior="wide", starts=3, maxfev=80)
        self.assertEqual(info_a["multipliers"], info_c["multipliers"])
        values = a.predict(legacy.blind(test))
        self.assertTrue(np.isfinite(values).all() and (values >= 0).all())

    def test_refit_rejects_synthetic_rows(self):
        real, _ = legacy.split(primary(), ["T02"])
        with self.assertRaises(ValueError):
            rb.refit_mechanism([dict(real[0], synthetic_id="x")] + real[1:], "protocol")


if __name__ == "__main__":
    unittest.main()
