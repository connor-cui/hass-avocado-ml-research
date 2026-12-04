"""Parity and physics tests for model/ailsa_craig/simulate_ac.py (Stage 2 of the AC fit plan)."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from model import ethylene_model_core as core  # noqa: E402
from model.ailsa_craig import simulate_ac as ac  # noqa: E402


class ParityWithFrozenCore(unittest.TestCase):
    def test_rhs_matches_frozen_ethylene_equations(self):
        rng = np.random.default_rng(1)
        for _ in range(50):
            c, f = rng.uniform(1e-6, 0.05), rng.uniform(0.01, 0.99)
            vmax, kd, kc = rng.uniform(0.05, 2, 3)
            frozen = core.fruit_model(0, [c, f, 1.4, 98.6, 60.0], vmax, kd, kc, 0.03)
            ours = ac.ethylene_rhs(0, [c, f], vmax, kd, kc, core.Km_clim, core.C2H4out)
            np.testing.assert_allclose(ours, frozen[:2], rtol=1e-12, atol=0)

    def test_reproduces_frozen_cherry_fit_efflux(self):
        p = core.FITTED_PARAMETERS
        _, frozen_ul = core.simulate(p, core.t_obs)
        ours = ac.simulate_efflux(core.t_obs, vmax=p[0], kdiff_ref=p[1], kclim_ref=p[2],
                                  km_clim=core.Km_clim, f0=p[4], temp_c=core.T - 273.15,
                                  rho=core.rho, phi0=core.phi_eff_0,
                                  ea_diff=core.Eadiff, ea_clim=core.Eaclim)
        # 2-state vs 5-state LSODA integrations at rtol 1e-8 differ by ~1e-6 relative.
        np.testing.assert_allclose(ours, frozen_ul, rtol=1e-5, atol=1e-8)

    def test_arrhenius_identity_at_reference(self):
        self.assertAlmostEqual(ac.arrhenius(0.7, 59000, ac.T_REF), 0.7, places=12)
        self.assertAlmostEqual(ac.arrhenius(0.7, 59000, ac.T_REF), core.arrhenius_rate(0.7, 59000, core.Tref))


class Physics(unittest.TestCase):
    # A setting in which the autocatalytic loop can start (avocado Table 2 rates).
    P = dict(vmax=0.49, kdiff_ref=1.36, kclim_ref=0.35, km_clim=0.016)

    def test_positive_bounded_and_peaked(self):
        t = np.linspace(0, 20, 41)
        y, c, f = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, return_states=True, **self.P)
        self.assertTrue(np.all(y >= -1e-9) and np.all(c >= -1e-10))
        self.assertTrue(np.all((f > 0) & (f < 1)) and np.all(np.diff(f) >= -1e-12))
        self.assertGreater(y.max(), 10 * y[0])
        self.assertTrue(0 < t[np.argmax(y)] < 20)

    def test_colder_is_slower(self):
        t = np.linspace(0, 40, 161)
        warm = ac.simulate_efflux(t, f0=0.3, temp_c=25.0, **self.P)
        cold = ac.simulate_efflux(t, f0=0.3, temp_c=20.0, **self.P)
        self.assertLess(t[np.argmax(warm)], t[np.argmax(cold)])

    def test_riper_start_peaks_earlier(self):
        t = np.linspace(0, 30, 121)
        green = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, **self.P)
        riper = ac.simulate_efflux(t, f0=0.5, temp_c=25.0, **self.P)
        self.assertLess(t[np.argmax(riper)], t[np.argmax(green)])

    def test_fast_exchange_without_seed_does_not_ripen(self):
        # With tomato-like fast exchange and a tiny seed, the loop decays: a real model property
        # that the fit must handle (growth rate Vmax*kclim*f(1-f)/Km - kdiff < 0).
        t = np.linspace(0, 20, 41)
        y = ac.simulate_efflux(t, 0.5, 10.0, 0.35, 0.016, 0.05, 25.0)
        self.assertEqual(np.argmax(y), 0)

    def test_unsorted_times_returned_in_input_order(self):
        t = np.array([5.0, 0.0, 2.0])
        y = ac.simulate_efflux(t, 0.5, 10.0, 0.35, 0.016, 0.05, 25.0)
        ys = ac.simulate_efflux(np.sort(t), 0.5, 10.0, 0.35, 0.016, 0.05, 25.0)
        np.testing.assert_allclose(y, ys[[2, 0, 1]])

    def test_extensions_off_by_default_and_tail_is_slower(self):
        t = np.linspace(0, 25, 101)
        base = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, **self.P)
        same = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, p_ripe=0.0, b_tail=1.0, **self.P)
        np.testing.assert_allclose(base, same, rtol=0, atol=0)
        ripe = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, p_ripe=0.05, **self.P)
        tail = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, b_tail=2.5, **self.P)
        # after the peak, both extensions keep more ethylene than the paper's symmetric peak
        late = t > t[np.argmax(base)] + 4
        self.assertTrue(np.all(ripe[late] / ripe.max() > base[late] / base.max()))
        self.assertTrue(np.mean(tail[late] / tail.max()) > np.mean(base[late] / base.max()))

    def test_qss_start_is_a_fixed_point_for_every_extension(self):
        # Bug fix 2026-12-02: with p_ripe > 0 the old formula was not a fixed point of Eq. 2.
        for p, b in [(0.0, 1.0), (0.002, 1.0), (0.05, 1.0), (0.0, 2.1), (0.01, 1.5)]:
            for f in (0.12, 0.2, 0.4):
                vmax, kd, kc, km = 0.1, 15.0, 0.6, 3.8e-4
                c = ac.qss_c0(vmax, kd, kc, km, f, p, b)
                self.assertGreaterEqual(c, 0.0)
                dcdt, _ = ac.ethylene_rhs(0, [c, f], vmax, kd, kc, km, 0.0, p, b)
                self.assertAlmostEqual(dcdt / max(kd * c, 1e-12), 0.0, places=9)

    def test_basal_and_lag_extensions(self):
        # Critique 31/32 (2026-12-04): both nest the paper's model and start at a steady state.
        t = np.linspace(0, 25, 101)
        base = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, c0_mode="qss", **self.P)
        off = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, c0_mode="qss", p_basal=0.0, k_lag=None, **self.P)
        np.testing.assert_allclose(base, off, rtol=0, atol=0)
        fast = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, c0_mode="qss", k_lag=1e4, **self.P)
        np.testing.assert_allclose(fast, base, rtol=2e-3, atol=1e-6)
        slow = ac.simulate_efflux(t, f0=0.24, temp_c=25.0, c0_mode="qss", k_lag=0.3, **self.P)
        late = t > t[np.argmax(slow)] + 3
        self.assertTrue(np.mean(slow[late] / slow.max()) > np.mean(base[t > t[np.argmax(base)] + 3] / base.max()))
        # qss start with p_basal is a fixed point of Eq. 2 (and of the lag system with A in balance)
        vmax, kd, kc, km = 0.1, 15.0, 0.6, 3.8e-4
        for pb in (1e-6, 1e-4, 1e-3):
            for f in (0.05, 0.12, 0.3):
                c = ac.qss_c0(vmax, kd, kc, km, f, 0.0, 1.0, pb)
                dcdt, _ = ac.ethylene_rhs(0, [c, f], vmax, kd, kc, km, 0.0, 0.0, 1.0, pb)
                self.assertAlmostEqual(dcdt / max(kd * c, 1e-12), 0.0, places=9)
        # with basal production a fruit below the old take-off threshold still ripens (no hard threshold)
        tt = np.linspace(0, 60, 241)
        y0 = ac.simulate_efflux(tt, 0.1, 9.95, 0.17, 4e-4, 0.08, 25.0, c0_mode="qss")
        y1 = ac.simulate_efflux(tt, 0.1, 9.95, 0.17, 4e-4, 0.08, 25.0, c0_mode="qss", p_basal=2e-4)
        self.assertEqual(np.argmax(y0), 0)
        self.assertGreater(y1.max(), 5 * y1[0])

    def test_take_off_threshold(self):
        vmax, kd, kc, km = 0.1, 15.0, 0.6, 3.8e-4
        fs = ac.take_off_threshold(vmax, kd, kc, km)
        self.assertAlmostEqual(kc * fs * (1 - fs), kd * km / vmax, places=10)
        self.assertEqual(ac.qss_c0(vmax, kd, kc, km, fs * 0.99), 0.0)
        self.assertGreater(ac.qss_c0(vmax, kd, kc, km, fs * 1.01), 0.0)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            ac.simulate_efflux([0, 1], 0.5, 10, 0.35, 0.016, 1.2, 25)
        with self.assertRaises(ValueError):
            ac.simulate_efflux([-1, 1], 0.5, 10, 0.35, 0.016, 0.1, 25)


if __name__ == "__main__":
    unittest.main()
