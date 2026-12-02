import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

from hass_e2e import ml_benchmark as mb
from hass_e2e import ml_benchmark_analysis as mba

CONFIGS = [("ridge_poly2", "log_residual", "physiology", "none"), ("knn", "pure_log", "base", "mechanistic"),
           ("decision_tree", "feature_raw", "base", "gaussian")]


class Datasets(unittest.TestCase):
    def test_clean_hass_datasets_have_the_documented_shape(self):
        g, e = mb.build_g55(), mb.build_e69()
        self.assertEqual((len(g), len({r["group"] for r in g})), (55, 9))
        self.assertEqual((len(e), len({r["group"] for r in e})), (69, 7))
        self.assertEqual(sorted({(r["storage_t"], r["weeks"]) for r in e}),
                         [(0.0, 2.0), (0.0, 4.0), (0.0, 6.0), (10.0, 2.0), (10.0, 4.0), (10.0, 6.0), (20.0, 0.0)])


class NoLeakage(unittest.TestCase):
    def test_held_out_targets_never_influence_selection_or_predictions(self):
        held = sorted({r["group"] for r in mb.build_e69()})[0]
        _, clean = mb._outer_job(("E69", held, CONFIGS, {}, {"bound": 1.5, "physiology": True}))
        original = mb.build_e69
        try:
            mb.build_e69 = lambda: [dict(r, y=9999.0) if r["group"] == held else r for r in original()]
            _, poisoned = mb._outer_job(("E69", held, CONFIGS, {}, {"bound": 1.5, "physiology": True}))
        finally:
            mb.build_e69 = original
        for a, b in zip(clean, poisoned):
            self.assertEqual((a["hyper_index"], a["inner_score"], a["predictions"]),
                             (b["hyper_index"], b["inner_score"], b["predictions"]))

    def test_mechanism_cache_is_keyed_by_training_groups_only(self):
        mb._MECH_CACHE.clear()
        mb._MECH_CACHE[frozenset({"T01", "T02"})] = ("sentinel",)
        rows = [r for r in mb.build_g55() if r["group"] in ("T01", "T02")]
        self.assertEqual(mb.fit_mechanism("G55", rows), ("sentinel",))
        mb._MECH_CACHE.clear()


class Untouched5C(unittest.TestCase):
    def test_5c_targets_never_reach_training(self):
        from hass_e2e import eaks_5c_test as t5
        settings = {"bound": 1.5, "physiology": True}
        series = sorted({r["group"] for r in t5.load_5c()})
        self.assertEqual(len(t5.load_5c()), 36)
        base_a, res_a = t5._job((series[0], CONFIGS[:1], settings))
        original = t5.load_5c
        try:
            t5.load_5c = lambda: [dict(r, y=5000.0) for r in original()]
            base_b, res_b = t5._job((series[0], CONFIGS[:1], settings))
        finally:
            t5.load_5c = original
        self.assertEqual((base_a["scale"], res_a[0]["predictions"]), (base_b["scale"], res_b[0]["predictions"]))
        self.assertIs(t5.mb.build_e69, t5._ORIGINAL)


class FollowUp(unittest.TestCase):
    def test_followup_reproduces_frozen_untouched_score_and_bounds_predictions(self):
        from hass_e2e import ml_followup as fu
        e, f = fu.load()
        pred = fu.fit_predict(e, f)
        self.assertAlmostEqual(fu.mae_by_series(f, pred)[0], 25.623, places=2)
        self.assertLessEqual(pred.max(), fu.BOUND * max(r["y"] for r in e) + 1e-9)

    def test_5c_targets_do_not_change_the_fitted_model(self):
        from hass_e2e import ml_followup as fu
        e, f = fu.load()
        a = fu.fit_predict(e, f)
        b = fu.fit_predict(e, [dict(r, y=1e4) for r in f])
        self.assertTrue((a == b).all())


class Inference(unittest.TestCase):
    def test_exact_sign_flip_floor(self):
        self.assertAlmostEqual(mba.sign_flip([1.0] * 7), 2 / 128)
        self.assertAlmostEqual(mba.sign_flip([1.0] * 9), 2 / 512)

    def test_holm_is_monotone(self):
        self.assertEqual(mba._holm([0.01, 0.04]), [0.02, 0.04])


if __name__ == "__main__":
    unittest.main()
