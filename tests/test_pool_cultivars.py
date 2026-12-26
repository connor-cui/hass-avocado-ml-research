import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pool_cultivars as P  # noqa: E402


class PoolingTest(unittest.TestCase):
    d = np.array([-0.31, -0.05, 0.22, -0.40, -0.12])
    se = np.array([0.0, 0.10, 0.05, 0.0, 0.20])
    cultivar = np.array(["a", "a", "b", "b", "c"])

    def test_matches_monte_carlo(self):
        rng = np.random.default_rng(4)
        n = 400_000
        mu = rng.normal(0, P.MU_SD, n)
        lab = np.abs(rng.normal(0, P.TAU_LAB, n))
        cult = np.abs(rng.normal(0, P.TAU_CULTIVAR, n))
        u = cult[:, None] * rng.standard_normal((n, 3))
        centre = mu[:, None] + u[:, [0, 0, 1, 1, 2]]
        var = lab[:, None] ** 2 + self.se ** 2
        logw = (-0.5 * np.log(var) - (self.d - centre) ** 2 / (2 * var)).sum(1)
        w = np.exp(logw - logw.max())
        w /= w.sum()
        new = mu + cult * rng.standard_normal(n) + lab * rng.standard_normal(n)
        r = P.pool(self.d, self.se, self.cultivar)
        self.assertAlmostEqual(r["mu_mean"], w @ mu, delta=0.01)
        self.assertAlmostEqual(r["p_mu_negative"], w @ (mu < 0), delta=0.01)
        self.assertAlmostEqual(r["p_new_lab_negative"], w @ (new < 0), delta=0.01)
        order = np.argsort(mu)
        ends = np.interp([0.025, 0.975], np.cumsum(w[order]), mu[order])
        np.testing.assert_allclose(r["mu_ci95"], ends, atol=0.02)

    def test_no_data_returns_the_prior(self):
        r = P.pool([0.0], [1e6], ["a"])
        self.assertAlmostEqual(r["p_mu_negative"], 0.5, places=6)
        np.testing.assert_allclose(r["mu_ci95"], [-1.96 * P.MU_SD, 1.96 * P.MU_SD], atol=0.005)

    def test_sign_flip(self):
        size = np.abs(self.d)
        slow = np.mean([np.dot(s, size) <= self.d.sum() + 1e-12 for s in product((-1, 1), repeat=5)])
        self.assertAlmostEqual(P.sign_flip(self.d), slow)
        self.assertAlmostEqual(P.sign_flip([-1, -2, -3]), 1 / 8)
        self.assertEqual(P.sign_flip([1, 2, 3]), 1.0)

    def test_e_value(self):
        self.assertEqual(P.e_values([-0.2, 0.1, 0.0, -0.3], [1, 1, 2, 3]), {1: 0.75, 2: 0.75, 3: 1.125})
        signs = np.array(list(product((-1, 1), repeat=6)))
        self.assertAlmostEqual(np.mean([P.e_values(s, np.ones(6))[1] for s in signs]), 1.0)

    def test_report_sets(self):
        t = pd.DataFrame(dict(cultivar=["a", "a", "b", "b"], lab=["L1", "L2", "L1", "L3"], d=[-0.2, 0.1, -0.3, 0.4],
                              se=0.0, component=["primary"] * 3 + ["sensitivity"], order=[1, 1, 2, 3]))
        r = P.report(t)
        self.assertEqual([r[k]["labs"] for k in r], [3, 4, 2])
        self.assertEqual(r["primary"]["cultivars"], 2)


if __name__ == "__main__":
    unittest.main()
