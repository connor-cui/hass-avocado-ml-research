"""Checks for the Cranfield firmness study.  python -m unittest test_cranfield"""
import json
import math
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.stats import multivariate_normal

import data as D
import mech
import ml


class Data(unittest.TestCase):
    def test_spain_and_chile_shapes(self):
        s, c = D.spain(), D.chile()
        self.assertEqual(s.fruit.nunique(), 900)
        self.assertTrue((s.groupby("fruit").size() == 5).all())
        self.assertEqual(sorted(s.day.unique()), [0.0, 2.0, 3.0, 4.0, 6.0])
        self.assertEqual(c.fruit.nunique(), 60)
        self.assertEqual(len(c), 419)                    # one failed-impact reading removed
        self.assertTrue(((s.freq >= D.LOW) & (s.freq <= D.HIGH)).all())

    def test_calibration_uses_destructive_spain_only(self):
        cal = D.calibration()
        self.assertEqual(cal["n"], 103)
        self.assertGreater(cal["r"], 0.9)
        self.assertGreater(cal["beta"], 0)                # firmer fruit ring at higher frequency


class MechanisticMaths(unittest.TestCase):
    def test_analytic_intercept_marginal_matches_numeric_integration(self):
        """log N(y | mu_c 1 + b h, s^2 I + t^2 11') == log int N(y | c + b h, s^2 I) N(c | mu_c, t^2) dc."""
        m = mech.MechanisticE0()
        rng = np.random.default_rng(0)
        y = np.array([[1500.0, 1210.0, np.nan, 700.0]])
        H = rng.uniform(-1.5, 0, (3, 4)); H[:, 0] = 0.0
        th = np.array([1450.0, math.log(80.0), 600.0, math.log(110.0), -2.0, 0, 0, 0, 0])
        got = m._loglik(y, H, th)[0]
        obs = ~np.isnan(y[0])
        for g in range(3):
            mean = th[0] + th[2] * H[g, obs]
            cov = math.exp(th[3]) ** 2 * np.eye(obs.sum()) + math.exp(th[1]) ** 2
            ref = multivariate_normal(mean, cov).logpdf(y[0, obs])
            self.assertAlmostEqual(got[g], ref, places=8)
            f = lambda c: math.exp(sum(-0.5 * ((y[0, obs] - c - th[2] * H[g, obs]) / math.exp(th[3])) ** 2
                                       - math.log(math.exp(th[3]) * math.sqrt(2 * math.pi)))
                                   - 0.5 * ((c - th[0]) / math.exp(th[1])) ** 2
                                   - math.log(math.exp(th[1]) * math.sqrt(2 * math.pi)) - ref)
            self.assertAlmostEqual(math.log(quad(f, th[0] - 1500, th[0] + 1500, limit=200)[0]), 0.0, places=6)

    def test_prior_is_normalised_on_grid(self):
        lp = mech.MechanisticE0()._log_prior(np.array([0, 0, 0, 0, 0, -1.0, 0.0, 0.5, 0.2]))
        self.assertAlmostEqual(float(np.exp(lp).sum()), 1.0, places=10)

    def test_subgrid_indices(self):
        self.assertEqual(len(mech.SUB), len(mech.PHI_S) * len(mech.LOGE0_S))
        full = np.arange(len(mech.PHI) * len(mech.E0)).reshape(len(mech.PHI), len(mech.E0))
        np.testing.assert_array_equal(mech.SUB, full[np.ix_(mech.PHI_IDX, mech.E0_IDX)].ravel())

    def test_softening_is_monotone_and_starts_at_one(self):
        r = mech.cached_table_e0("noBox", 18.0, 0.0, 1.0)
        self.assertTrue(np.allclose(r[:, 0], 1.0))
        self.assertTrue((np.diff(r, axis=1) <= 1e-9).all())

    def test_colder_softens_slower(self):
        r18 = mech.cached_table_e0("noBox", 18.0, 0.0, 1.0)
        r12 = mech.cached_table_e0("noBox", 12.0, 0.0, 1.0)
        self.assertTrue((r12[:, -1] >= r18[:, -1] - 1e-9).all())


class Leakage(unittest.TestCase):
    def test_training_rows_use_only_known_readings_as_inputs(self):
        W = D.wide(D.spain()).iloc[:30]
        X, y, idx = ml.training_rows(W, np.array([0, 2, 3, 4, 6.0]), 2)
        Y = W.to_numpy(float)
        # first two columns of X are the first two readings of the same fruit
        np.testing.assert_array_equal(X[:, :2], Y[idx, :2])

    def test_freeze_precedes_chile_results(self):
        R = D.HERE / "results"
        freeze = json.loads((R / "freeze.json").read_text())
        self.assertIn("note", freeze)
        self.assertLess((R / "freeze.json").stat().st_mtime, (R / "chile_scores.csv").stat().st_mtime)


if __name__ == "__main__":
    unittest.main()
