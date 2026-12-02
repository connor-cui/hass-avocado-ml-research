import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

import numpy as np

from hass_e2e import ml_benchmark as mb
from hass_e2e import research_ready as rr


class StorageMechanismWrapper(unittest.TestCase):
    def test_wrapper_with_no_damage_and_published_ea_reproduces_the_protected_mechanism(self):
        rows = rr.eaks_training()
        ours = rr.simulate(rows)
        ref = mb.mechanism_outputs("E69", rows, rr.PUBLISHED)
        for r in rows:
            # mechanism_outputs already returns uL/kg/h for E69
            self.assertAlmostEqual(ours[r["id"]][0], ref[r["id"]][0], delta=1e-9 + 1e-6 * ref[r["id"]][0])

    def test_chilling_damage_only_lowers_production_below_tc(self):
        warm = rr.prepare([dict(id=f"w{d}", group="w", day=float(d), storage_t=10.0, weeks=4.0, y=0.0) for d in range(1, 13)])
        cold = rr.prepare([dict(id=f"c{d}", group="c", day=float(d), storage_t=0.0, weeks=4.0, y=0.0) for d in range(1, 13)])
        theta = dict(params=rr.PUBLISHED, ea=rr.EA_CLIM, a=0.05, scale=1.0)
        none = dict(theta, a=0.0)
        self.assertEqual([rr.simulate(warm, theta)[r["id"]][0] for r in warm], [rr.simulate(warm, none)[r["id"]][0] for r in warm])
        self.assertLess(max(rr.simulate(cold, theta)[r["id"]][0] for r in cold), max(rr.simulate(cold, none)[r["id"]][0] for r in cold))


class ExternalData(unittest.TestCase):
    def test_meir_table_values_are_the_published_unwrapped_values(self):
        meir = {r["series"]: float(r["ethylene_uL_kg_h"]) for r in rr._external_csv() if r["study"] == "Meir1997"}
        self.assertEqual(meir, {"control unstored": 160, "3 wk 5C unwrapped": 61, "3 wk 7C unwrapped": 102,
                                "4.5 wk 5C unwrapped": 19, "4.5 wk 7C unwrapped": 22, "6 wk 5C unwrapped": 30,
                                "6 wk 7C unwrapped": 28})

    def test_external_targets_cannot_reach_the_hybrid(self):
        train = rr.eaks_training()
        grid = rr._grid("x", 5, 31.5, 20)
        a = rr.hybrid_predict(train, grid, "v0")
        b = rr.hybrid_predict(train, [dict(r, y=1e4) for r in grid], "v0")
        self.assertTrue(np.array_equal(a, b))


class Metrics(unittest.TestCase):
    def test_ross_factors(self):
        bf, af = rr.ross_factors([10, 10], [20, 5])
        self.assertAlmostEqual(bf, 1.0)
        self.assertAlmostEqual(af, 2.0)


if __name__ == "__main__":
    unittest.main()
