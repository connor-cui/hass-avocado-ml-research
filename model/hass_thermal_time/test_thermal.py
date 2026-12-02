"""Checks for the thermal-time study.  python -m unittest test_thermal"""
import json
import math
import unittest

import numpy as np

import data as D
import run as R


class Data(unittest.TestCase):
    def test_integrity_passes(self):
        res = D.integrity()
        self.assertTrue(res["accepted"])
        self.assertEqual(res["n_photos"], 14722)

    def test_two_sides_per_fruit_day(self):
        fd = D.fruit_days()
        self.assertTrue((fd.sides == 2).all())
        self.assertEqual(fd.fruit.nunique(), 478)


class Warp(unittest.TestCase):
    def test_reference_and_published_ratio(self):
        self.assertAlmostEqual(float(R.w(20.0, 5e4)), 1.0, places=12)
        ratio = float(R.w(20.0, R.EA_PUBLISHED["firmness"]) / R.w(10.0, R.EA_PUBLISHED["firmness"]))
        self.assertAlmostEqual(ratio, 2.63, places=6)

    def test_round_trip(self):
        t, T, Ea = np.array([3.0, 7.0]), np.array([10.0, 18.7]), 6e4
        np.testing.assert_allclose(R.back(np.log(t * R.w(T, Ea)), T, Ea), t, rtol=1e-12)

    def test_frozen_ratios_come_from_the_frozen_file(self):
        f = json.loads((D.ROOT / "model/hass_independent_harvest/frozen_predictions.json").read_text())
        self.assertEqual(R.RATIO_10_20, f["central"]["chamber_0.0_uL_L"]["ratio_T10_over_T20"]["firmness_below_15N_day"])


class Stats(unittest.TestCase):
    def test_km_median_without_censoring_is_median(self):
        self.assertEqual(R.km_median([1, 2, 3, 4, 5], [False] * 5), 3.0)

    def test_km_median_with_censoring(self):
        # censored observations push the median later
        self.assertGreaterEqual(R.km_median([1, 2, 3, 4, 5], [False, True, True, False, False]), 3.0)


class Leakage(unittest.TestCase):
    def test_learners_only_see_training_groups(self):
        df = R.fruit_table()
        tr = df[df.group == "T20"]
        te = df[df.group == "T10"]
        seen = []
        orig = R.fit_predict

        def spy(name, a, b, target, with_temp=False, seed=R.SEED):
            seen.append(set(a.group))
            return orig(name, a, b, target, with_temp, seed)

        R.fit_predict = spy
        try:
            R.cv_mae(tr.dropna(subset=["T5"]), "T5", 0.0, "ridge")
        finally:
            R.fit_predict = orig
        self.assertTrue(all(s == {"T20"} for s in seen))
        self.assertFalse(set(te.fruit) & set(tr.fruit))


if __name__ == "__main__":
    unittest.main()
