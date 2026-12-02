import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

from _setup import legacy, primary
from hass_e2e import bayes_update as bu


class BayesUpdate(unittest.TestCase):
    def test_shrinkage_pulls_the_barrel_effect_toward_zero(self):
        rows = sorted([r for r in primary() if r["barrel"] == "T02"], key=lambda r: r["storage_day"])[:2]
        params = legacy.PUBLISHED
        free = bu._barrel_effect(rows, params, "protocol")
        tight = bu._barrel_effect(rows, params, "protocol", sigma=0.1, omega=0.05)
        self.assertLess(abs(tight), abs(free) + 1e-9)
        self.assertLess(abs(tight), 0.2)

    def test_update_uses_only_the_first_k_points_of_the_held_out_barrel(self):
        """Poisoning the held-out barrel's LATER targets must not change its update or forecast."""
        out_a = bu._job(("T05", "protocol", (2,)))
        original = legacy.load_data
        try:
            def poisoned_load(*args, **kwargs):
                data = list(original(*args, **kwargs))
                rows = [dict(r) for r in data[0]]
                later = sorted((r for r in rows if r["barrel"] == "T05"), key=lambda r: r["storage_day"])[2:]
                ids = {r["observation_id"] for r in later}
                for r in rows:
                    if r["observation_id"] in ids:
                        r[legacy.TARGET] = 99.0
                data[0] = rows
                return tuple(data)
            legacy.load_data = poisoned_load
            out_b = bu._job(("T05", "protocol", (2,)))
        finally:
            legacy.load_data = original
        a = {r["method"]: r["b"] for r in out_a}
        b = {r["method"]: r["b"] for r in out_b}
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
