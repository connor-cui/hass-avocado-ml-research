"""Evaluation, decision and leakage-guard tests for the Ailsa Craig pipeline (2026-12-06).

AI-written tests (Claude), from the code audit in reports/"Ailsa Craig fixes after X4 rerun.md". No fits are run.
Run with:  python -m unittest discover -s tests -p "test_ailsa_craig_*.py"
"""
import os
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("AC_DEV_SET", "screened_x4_20261205")

from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import simulate_ac as ac  # noqa: E402
from model.ailsa_craig import stage4_ml as S  # noqa: E402
from model.ailsa_craig import effect_report as R  # noqa: E402
from model.ailsa_craig import baseline_funcmean as FM  # noqa: E402

# x4 full-fit shared kinetics (rounded); any plausible values work for these tests.
SHARED = {"Vmax": 0.1154, "kclim_ref": 0.2121, "Km_clim": 5.79e-4, "kdiff_ref": 9.9515, "Ea_clim": 59000.0}


def _prob():
    return F.Problem(F.load_series(F.DEV_SERIES), c0_mode="qss")


class GapReferenceBug1EveryBranch(unittest.TestCase):
    """Code audit item 1: the ripe/basal (no-threshold) branch pooled raw logit f0 across temperatures."""

    def test_reference_is_temperature_dependent_with_production_terms(self):
        prob = _prob()
        for extra in ({}, {"p_basal": 1e-8}, {"p_ripe": 1e-3}):
            sh = dict(SHARED, **extra)
            l20, ok20 = E.logit_ref(prob, sh, 20.0)
            l25, ok25 = E.logit_ref(prob, sh, 25.0)
            self.assertTrue(ok20 and ok25)
            self.assertNotAlmostEqual(l20, l25, places=3)          # the reference moves with temperature
            # same reference with and without production terms (P = 0 threshold of the same kinetics)
            self.assertAlmostEqual(l20, E.logit_ref(prob, SHARED, 20.0)[0], places=10)

    def test_25c_fruit_pooled_to_20c_ripens_with_tiny_basal(self):
        prob = _prob()
        sh = dict(SHARED, p_basal=1e-8)
        f0_25 = float(1 / (1 + np.exp(-(E.logit_ref(prob, sh, 25.0)[0] + 0.3))))   # gap 0.3 above f*_0(25)
        gap = E.gap_of(prob, sh, 25.0, f0_25)
        self.assertAlmostEqual(gap, 0.3, places=6)
        f0_20 = E.cold_f0(prob, sh, 20.0, gap)
        ser = {"id": "test", "lab": "T", "temp": 20.0, "t": np.linspace(0, 30, 61), "y": np.ones(61)}
        y = prob.predict(sh, f0_20, 0.0, ser)
        y_old = prob.predict(sh, f0_25, 0.0, ser)                    # pre-fix: raw logit f0 pooled across temps
        # qss C0 starts an above-threshold fruit high, so test for an interior peak, not a rise from y[0]
        self.assertGreater(ser["t"][int(np.argmax(y))], 0.0)        # it ripens (peaks after day 0) at 20 C
        self.assertGreater(y.max(), 100 * y_old.max())               # old pooling left it below f*_0(20)

    def test_parent_branch_unchanged(self):
        prob = _prob()
        lf = E._logit_floor(prob, SHARED, 20.0, eps=0.0)
        for g in (-0.2, 0.01, 0.4):
            old = float(1 / (1 + np.exp(-(lf + max(g, 0.05)))))
            self.assertAlmostEqual(E.cold_f0(prob, SHARED, 20.0, g), old, places=12)
        lfr, g_lo, g_hi = E.warm_gap_bounds(prob, SHARED, 20.0)
        self.assertAlmostEqual(lfr, lf, places=12)
        self.assertEqual(g_lo, 0.02)
        self.assertAlmostEqual(g_hi, max(6.0 - lf, 0.1))

    def test_no_threshold_warm_bound_allows_low_f0(self):
        prob = _prob()
        lf, g_lo, g_hi = E.warm_gap_bounds(prob, dict(SHARED, p_ripe=1e-3), 20.0)
        self.assertAlmostEqual(lf + g_lo, -8.0)
        self.assertGreater(g_hi, g_lo)


class TailExponentRoundOff(unittest.TestCase):
    """Code audit item 9: (1 - f) ** b_tail was NaN for f a round-off above 1."""

    def test_rhs_and_jacobian_finite_above_one(self):
        for b in (0.5, 1.5, 2.7):
            y = ac.ethylene_rhs(0, [1e-3, 1 + 1e-9], 0.1, 10.0, 0.2, 5e-4, b_tail=b)
            self.assertTrue(np.all(np.isfinite(y)))
            j = ac._jac_multi(0, np.array([1e-3, 1 + 1e-9]), 0.1, 10.0, 0.2, 5e-4, 0.0, b, 0.0)
            self.assertTrue(np.all(np.isfinite(j)))

    def test_b_tail_one_identical_to_paper(self):
        y = ac.ethylene_rhs(0, [1e-3, 0.4], 0.1, 10.0, 0.2, 5e-4)
        c, f = 1e-3, 0.4
        self.assertAlmostEqual(y[1], 0.2 * c / (5e-4 + c) * f * (1 - f), places=15)


class DecisionRule(unittest.TestCase):
    labs = ["A", "B", "C", "D"]

    def s(self, v):
        return pd.Series(v, index=self.labs)

    def test_verdict_names_the_failed_part(self):
        base = self.s([1.0, 1.0, 1.0, 1.0])
        good = self.s([0.8, 0.8, 0.8, 0.85])
        r = S.decide(base, good, "x", n_boot=50)
        self.assertTrue(r["_effect"])
        self.assertEqual(r["Verdict"], S.verdict(True, None))
        self.assertIn("no control", r["Verdict"])
        r = S.decide(base, good, "x", control=self.s([0.9] * 4), n_boot=50)
        self.assertTrue(r["Verdict"].startswith("WORKS"))
        r = S.decide(base, good, "x", control=self.s([0.5] * 4), n_boot=50)
        self.assertEqual(r["Verdict"], "effect met; fails its control")
        r = S.decide(base, self.s([0.8, 0.8, 1.05, 1.1]), "x", n_boot=50)   # 2/4 labs only
        self.assertEqual(r["Verdict"], "effect not met")

    def test_labs_needed_and_min_p(self):
        r = S.decide(self.s([1.0] * 4), self.s([0.8] * 4), "x", n_boot=50)
        self.assertEqual(r["Labs needed"], 3)
        self.assertAlmostEqual(S.sign_flip_p(self.s([0.2] * 4)), 2 / 16)

    def test_single_temperature_folds_x4(self):
        if F.DEV_SET_ID == "screened_x4_20261205":
            self.assertEqual(S.single_temperature_folds(), ["MA16"])

    def test_lab_block_shuffle_is_derangement(self):
        rng = np.random.default_rng(0)
        tr = pd.DataFrame({"Held-out lab": ["A"] * 3 + ["B"] * 2 + ["C"] * 4})
        r = np.r_[np.full(3, 1.0), np.full(2, 2.0), np.full(4, 3.0)]
        for _ in range(20):
            out = S._lab_block_shuffle(tr, r, rng)
            self.assertEqual(len(out), len(r))
            for lab, own in (("A", 1.0), ("B", 2.0), ("C", 3.0)):
                self.assertFalse(np.all(out[tr["Held-out lab"].to_numpy() == lab] == own))

    def test_require_raises_on_missing(self):
        os.environ.pop("AC_ALLOW_MISSING", None)
        with self.assertRaises(FileNotFoundError):
            S.require(ROOT / "results" / "ailsa_craig_fit" / "does_not_exist.csv")


class EffectReport(unittest.TestCase):
    def test_three_way_verdict(self):
        pb, pe, pw = R.bayes_probs(np.array([0.30, 0.32, 0.28, 0.31]), 0.08, 0.3)
        self.assertEqual(R.three_way(pb, pe, pw), "better")
        pb, pe, pw = R.bayes_probs(np.array([0.01, -0.01, 0.0, 0.005]), 0.08, 0.3)
        self.assertEqual(R.three_way(pb, pe, pw), "equivalent")
        pb, pe, pw = R.bayes_probs(np.array([0.4, -0.4, 0.3, -0.2]), 0.08, 0.3)
        self.assertEqual(R.three_way(pb, pe, pw), "undetermined")

    def test_selection_adjustment_penalises_noise_winner(self):
        rng = np.random.default_rng(1)
        tab = pd.DataFrame(1.0 + 0.2 * rng.standard_normal((4, 20)), index=list("ABCD"),
                           columns=[f"m{i}" for i in range(20)])
        sel = R.selection(tab, list(tab.columns))
        self.assertGreater(sel["TT2009 adjusted score"], sel["Raw score"])
        self.assertGreater(sel["Nested re-pick score"], sel["Raw score"])


class EffectReportFixes20261206(unittest.TestCase):
    """Found by reading the first 4-lab effect report: lab dropped from selection, blend misread as a baseline,
    duplicate names counted twice."""

    def test_selection_keeps_all_labs_and_counts_duplicates_once(self):
        tab = pd.DataFrame({"good": [0.8, 0.8, 0.8, 0.8], "dup": [0.8, 0.8, 0.8, 0.8],
                            "temp level": [0.1, 0.1, 0.1, np.nan], "bad": [1.0, 1.0, 1.0, 1.0]},
                           index=list("ABCD"))
        sel = R.selection(tab, list(tab.columns))
        self.assertEqual(sel["Labs"], 4)
        self.assertEqual(sel["Candidates in selection set"], 2)              # "temp level" out, "dup" merged
        self.assertAlmostEqual(sel["Raw score"], 0.8)

    def test_gwanpua_blend_is_a_candidate(self):
        self.assertTrue(R.is_candidate("Template + 25% Gwanpua blend"))
        self.assertFalse(R.is_baseline("Template + 25% Gwanpua blend"))
        self.assertTrue(R.is_baseline("Template (CV prior strength)"))
        self.assertTrue(R.is_baseline("Mean curve, functional (flat ends)"))


class CritiqueAReferenceFallback20261206(unittest.TestCase):
    """Second critique, reviewer A: with production terms and no P = 0 threshold (loop gain g <= 4) the reference
    fell back to 0, so raw logit f0 was pooled across temperatures again (ripe GAM20 fold)."""

    def test_no_threshold_with_production_uses_temperature_dependent_gain(self):
        prob = _prob()
        sh = dict(SHARED, Vmax=2e-5, p_ripe=1e-3)                      # g < 4 at 20 and 25 C
        self.assertLess(max(E.loop_gain(sh, 20.0), E.loop_gain(sh, 25.0)), 4.0)
        self.assertEqual(E.ref_kind(sh, 20.0), "gain")
        f0_25 = 0.3
        f0_20 = E.cold_f0(prob, sh, 20.0, E.gap_of(prob, sh, 25.0, f0_25))
        shift = float(np.log(f0_20 / (1 - f0_20)) - np.log(f0_25 / (1 - f0_25)))
        self.assertAlmostEqual(shift, np.log(E.loop_gain(sh, 25.0) / E.loop_gain(sh, 20.0)), places=8)
        self.assertNotAlmostEqual(shift, 0.0, places=3)

    def test_parent_and_valid_threshold_unchanged(self):
        self.assertEqual(E.ref_kind(SHARED, 20.0), "threshold")
        self.assertEqual(E.ref_kind(dict(SHARED, p_ripe=1e-3), 20.0), "threshold")
        sh = dict(SHARED, Vmax=2e-5)                                      # parent, no threshold: old behaviour
        self.assertEqual(E.ref_kind(sh, 20.0), "none")
        self.assertEqual(E.logit_ref(None, sh, 20.0), (0.0, False))


class CritiqueB20261206(unittest.TestCase):
    """Second independent critique (evaluation reviewer), 2026-12-06."""

    def test_temperature_transfer_fold_x4(self):
        if F.DEV_SET_ID == "screened_x4_20261205":
            self.assertEqual(S.temperature_transfer_folds(), ["MA16"])

    def test_leaky_and_blend_never_print_works(self):
        dec = pd.DataFrame({"Comparison": ["Cold: Gwanpua + residual KRR vs Gwanpua v2",
                                           "Warm: Template + 25% Gwanpua blend vs Gwanpua v2",
                                           "Warm: Extension tail vs Gwanpua v2"],
                            "Verdict": [S.verdict(True, True)] * 3})
        out = S.add_caveats(dec)
        self.assertTrue(out["Verdict"][0].startswith("PROVISIONAL"))
        self.assertFalse(out["Verdict"][1].startswith("WORKS"))
        self.assertTrue(out["Verdict"][2].startswith("WORKS"))
        self.assertIn("second-order leak", out["Caveat"][0])

    def test_new_lab_probability_below_mean_probability_when_heterogeneous(self):
        d = np.array([0.5, 0.1, 0.45, -0.05])
        pb, _, _ = R.bayes_probs(d, 0.05, 0.3)
        nb, nw, tau = R.bayes_new_lab(d, 0.05, 0.3)
        self.assertLess(nb, pb)
        self.assertGreater(tau, 0.05)
        self.assertLess(nb + nw, 1.0)


class FunctionalMean(unittest.TestCase):
    def test_lab_equal_weights_and_flat_ends(self):
        mk = lambda sid, lab, t, y: {"id": sid, "lab": lab, "temp": 25.0, "t": np.array(t, float),  # noqa: E731
                                     "y": np.array(y, float)}
        train = [mk("a1", "A", [0, 4], [1, 1]), mk("a2", "A", [0, 4], [3, 3]), mk("b1", "B", [2, 6], [10, 10])]
        m = FM.build_functional(train, "flat")
        za, zb = np.log(np.array([1.1, 3.1])), np.log(10.1)
        np.testing.assert_allclose(m([0.0, 8.0]), 0.5 * za.mean() + 0.5 * zb)    # lab A and B each weight 1/2
        mc = FM.build_functional(train, "cover")
        np.testing.assert_allclose(mc([5.0]), zb)                                  # only B covers t = 5


if __name__ == "__main__":
    unittest.main()
