"""Fast checks for the ML-assisted calibration study.  python -m unittest test_ml_calibration"""
import unittest

import numpy as np

import bayes
import baselines as B
import common as C


class Data(unittest.TestCase):
    def test_frozen_model_and_primary_data(self):
        C.check_frozen_model()
        series = C.load_series()
        self.assertEqual([C.short(s) for s in series], ["Rojito", "Micro-Tom", "Ailsa Craig", "Cherry"])
        self.assertEqual(sum(len(s["y"]) for s in series), 27)
        cherry = series[3]
        np.testing.assert_array_equal(cherry["days"], [0, 3, 5, 7, 9])
        np.testing.assert_array_equal(cherry["y"], [0, 1, 11, 28, 8])   # audited master values
        self.assertTrue(all(s["temperature_status"] == "reported" for s in series))

    def test_supplement_kept_separate(self):
        every = C.load_series(include_supplement=True)
        assumed = [s for s in every if s["temperature_status"] == "assumed"]
        self.assertEqual(len(assumed), 5)
        self.assertTrue(all(s["temperature_C"] == 20.0 for s in assumed))

    def test_transform_round_trip_and_ode_parity(self):
        p = C.core.FITTED_PARAMETERS
        np.testing.assert_allclose(C.q_to_parameters(C.parameters_to_q(p)), p, rtol=1e-12)
        y = C.ode_emission(C.parameters_to_q(p), C.core.t_obs, 25.0, C.core.phi_eff_0)
        np.testing.assert_allclose(y, C.core.simulate(p, C.core.t_obs)[1], rtol=1e-6)


class Leakage(unittest.TestCase):
    def test_observed_never_uses_initial_point_or_hidden_readings(self):
        s = C.load_series()[2]   # Ailsa Craig, 12 readings
        for k in (1, 2, 3):
            v = bayes.observed(s, k=k)
            self.assertTrue(np.all(v["idx"] >= 1) and np.all(v["idx"] < k))
        v = bayes.observed(s, drop=5)
        self.assertNotIn(5, v["idx"])
        self.assertEqual(len(v["idx"]), 10)

    def test_gp_baseline_sees_only_first_k(self):
        series = C.load_series()
        held, train = series[3], series[:3]
        score = np.arange(2, 5)
        a = B.gp_forecast(train, held, 2, score)
        changed = dict(held, y=held["y"].copy())
        changed["y"][2:] = [100.0, 100.0, 100.0]   # hidden readings must not matter
        b = B.gp_forecast(train, changed, 2, score)
        np.testing.assert_allclose(a["median"], b["median"])


class Sampler(unittest.TestCase):
    def test_stretch_move_recovers_gaussian(self):
        class Toy:
            kind, dim, S = "single", 3, 1
            def log_post(self, th):
                th = np.atleast_2d(th)
                return -0.5 * np.sum(((th - [1.0, -2.0, 0.5]) / [0.5, 1.0, 2.0]) ** 2, axis=1)
        toy = Toy()
        orig = bayes.initial_walkers
        bayes.initial_walkers = lambda p, n, seed: np.random.default_rng(seed).normal(0, 1, (n, 3))
        try:
            run = bayes.ensemble_sample(toy, seed=1, steps=3000, burn=1000)
        finally:
            bayes.initial_walkers = orig
        flat = run["chain"].reshape(-1, 3)
        np.testing.assert_allclose(flat.mean(0), [1.0, -2.0, 0.5], atol=0.15)
        np.testing.assert_allclose(flat.std(0), [0.5, 1.0, 2.0], rtol=0.1)
        self.assertLess(np.max(bayes.split_rhat(run["chain"])), 1.05)


class _SmoothNet:
    """Cheap stand-in emulator: a smooth, nonlinear curve in the 4 parameters (tests the sampler only)."""
    def predict(self, x):
        x = np.atleast_2d(x)
        t = C.GRID_DAYS[None, :] / 10.0
        return 0.6 * x[:, :1] + 0.4 * np.tanh(x[:, 1:2]) * t + 0.3 * x[:, 2:3] * t ** 2 + 0.2 * np.sin(x[:, 3:4] + t)


class GibbsSampler(unittest.TestCase):
    def _compare(self, kind, views):
        prob = bayes.Problem(kind, views, net=_SmoothNet())
        g = bayes.gibbs_sample(prob, seed=3, iterations=12000, burn=4000, chains=4, thin=4)
        e = bayes.ensemble_sample(prob, seed=4, steps=6000, burn=2000)
        fg, fe = g["chain"].reshape(-1, prob.dim), e["chain"].reshape(-1, prob.dim)
        q_g, q_e = prob.q_of(fg)[:, -1, :], prob.q_of(fe)[:, -1, :]
        np.testing.assert_allclose(q_g.mean(0), q_e.mean(0), atol=0.25)
        np.testing.assert_allclose(np.median(fg[:, -1]), np.median(fe[:, -1]), atol=0.15)   # log sigma

    def test_gibbs_matches_ensemble_single(self):
        s = C.load_series()[2]                     # Ailsa Craig: 11 informative readings
        self._compare("single", [bayes.observed(s)])

    def test_gibbs_matches_ensemble_hierarchical(self):
        series = C.load_series()
        self._compare("hierarchical", [bayes.observed(x) for x in series[:3]] + [bayes.observed(series[3], k=3)])


if __name__ == "__main__":
    unittest.main()
