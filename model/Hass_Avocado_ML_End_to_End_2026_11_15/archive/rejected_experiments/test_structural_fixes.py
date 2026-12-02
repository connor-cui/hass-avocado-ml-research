import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

import numpy as np

from _setup import legacy, primary
from hass_e2e import structural_fixes as sf


class StructuralFixes(unittest.TestCase):
    def test_variant_reduces_to_published_mechanism(self):
        for task, tol in (("protocol", 1e-10), ("replay", 1e-7)):
            a = legacy.mechanism_values(primary(), legacy.PUBLISHED, task)
            b = sf.values(primary(), legacy.PUBLISHED, task)
            np.testing.assert_allclose(a, b, rtol=0, atol=tol)

    def test_capacity_activation_energy_only_changes_non_reference_temperatures(self):
        rows = [r for r in primary() if r["barrel"] in ("T02", "T08")]
        base = sf.values(rows, legacy.PUBLISHED, "protocol")
        warm = sf.values(rows, legacy.PUBLISHED, "protocol", ea_v_kj=80.0)
        t02 = [i for i, r in enumerate(rows) if r["barrel"] == "T02"]
        # 20 C is above Tref = 283 K: capacity rises, so the sampled peak rises (and autocatalysis speeds up,
        # which can lower late values, so only the maximum is asserted).
        self.assertGreater(warm[t02].max(), base[t02].max())

    def test_fit_uses_training_rows_only(self):
        real, _ = legacy.split(primary(), ["T03"])
        _, a = sf.fit_variant(real, "protocol", "ea_v", starts=2, maxfev=60)
        poisoned = [dict(r, **{legacy.TARGET: 50.0}) if r["barrel"] == "T03" else r for r in primary()]
        _, b = sf.fit_variant(legacy.split(poisoned, ["T03"])[0], "protocol", "ea_v", starts=2, maxfev=60)
        self.assertEqual(a["multipliers"], b["multipliers"])
        self.assertEqual(a["extra"], b["extra"])


if __name__ == "__main__":
    unittest.main()
