"""Cross-checks of home-made statistics against standard references (2026-12-07).

AI-written tests (Claude), research-grade report task (a)5. The project's exact sign-flip test and Gaussian-mixture
CRPS are checked against scipy.stats.permutation_test and the closed-form Gaussian CRPS (Gneiting & Raftery 2007,
doi:10.1198/016214506000001437) / a numerical integral. No fits are run; no data are read.
Run with:  python -m unittest tests.test_ailsa_craig_reference_checks
"""
import os
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy import integrate, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("AC_DEV_SET", "screened_x4_20261205")

from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import stage4_ml as S  # noqa: E402


def gauss_crps(z, mu, sd):
    w = (z - mu) / sd
    return sd * (w * (2 * stats.norm.cdf(w) - 1) + 2 * stats.norm.pdf(w) - 1 / np.sqrt(np.pi))


def crps_numeric(z, mus, sds, w):
    cdf = lambda x: float(np.sum(w * stats.norm.cdf((x - mus) / sds)))  # noqa: E731
    lo, hi = min(mus.min() - 12 * sds.max(), z - 1), max(mus.max() + 12 * sds.max(), z + 1)
    a, _ = integrate.quad(lambda x: cdf(x) ** 2, lo, z, limit=400)
    b, _ = integrate.quad(lambda x: (1 - cdf(x)) ** 2, z, hi, limit=400)
    return a + b


class ReferenceChecks(unittest.TestCase):
    def test_sign_flip_matches_scipy_permutation_test(self):
        rng = np.random.default_rng(20261207)
        for g in (2, 3, 4, 5, 6, 8):
            for _ in range(5):
                d = rng.normal(0.3, 1.0, g)
                ours = S.sign_flip_p(d)
                ref = stats.permutation_test((d,), np.mean, permutation_type="samples", n_resamples=np.inf,
                                             alternative="two-sided").pvalue
                self.assertAlmostEqual(ours, ref, places=10, msg=f"G={g}, d={d}")

    def test_two_clusters_smallest_p(self):
        self.assertAlmostEqual(S.sign_flip_p([-0.3, -0.4]), 0.5)          # two-sided
        one_sided = stats.permutation_test(([-0.3, -0.4],), np.mean, permutation_type="samples",
                                           n_resamples=np.inf, alternative="less").pvalue
        self.assertAlmostEqual(one_sided, 0.25)

    def test_crps_single_gaussian_closed_form(self):
        for z, mu, sd in [(0.0, 0.0, 1.0), (1.3, -0.2, 0.7), (-2.0, 0.5, 0.3)]:
            ours, pit = E.crps_pit(z, [mu], [sd], [1.0])
            self.assertAlmostEqual(ours, gauss_crps(z, mu, sd), places=10)
            self.assertAlmostEqual(pit, stats.norm.cdf((z - mu) / sd), places=12)

    def test_crps_mixture_numeric_integral(self):
        mus, sds, w = np.array([-0.5, 0.4, 1.2]), np.array([0.3, 0.6, 0.45]), np.array([0.2, 0.5, 0.3])
        for z in (-1.0, 0.2, 2.0):
            ours, _ = E.crps_pit(z, mus, sds, w)
            self.assertAlmostEqual(ours, crps_numeric(z, mus, sds, w), places=6)


if __name__ == "__main__":
    unittest.main()
