"""Checks of the fast ethylene solver and the noise-integrated likelihood."""
import unittest

import numpy as np
from scipy.integrate import quad, solve_ivp

import ripening as R


def eight_state(theta, T_C, supply_ppm):
    """The published eight-state model with the Eq. 14 barrel, solved with LSODA."""
    params, fclim0 = R.barrels.theta_to_params(theta)
    rates = R.M.rates_at(T_C + 273.15, params)
    supply = float(R.ppm_to_mol(supply_ppm, T_C))
    y0 = [*R.M.initial_state(rates[0]), supply]
    y0[1] = fclim0

    def slope(t, y):
        out = R.FLOW / R.BARREL_M3 * (supply - y[8]) + R.N_FRUIT * R.FRUIT_M3 / R.BARREL_M3 * rates[0] * (y[0] - y[8])
        return [*R.M.rhs(y[:8], y[8], params[0], rates), out]

    sol = solve_ivp(slope, (0, 25), y0, method="LSODA", t_eval=R.DAYS, rtol=1e-9,
                    atol=np.r_[R.M.STATE_ATOL * 0.01, 2e-13], max_step=0.25)
    return R.M.ethylene_efflux(sol.y[0], rates[0])


class SolverTest(unittest.TestCase):
    def test_matches_eight_state_model(self):
        theta = R.draw_prior(60, np.random.default_rng(11))
        worst = 0.0
        for k, th in enumerate(theta):
            T_C, supply = R.CONDITIONS[k % 9]
            fast = R.log_reading(R.efflux(th, T_C, supply))[0]
            worst = max(worst, np.abs(fast - R.log_reading(eight_state(th, T_C, supply))).max())
        print("largest log-scale difference, simulated barrel:", worst)
        self.assertLess(worst, 0.005)

    def test_matches_recorded_gas_simulator(self):
        theta = R.draw_prior(6, np.random.default_rng(12))
        worst = 0.0
        for bar in R.barrels.load():
            fast = R.log_reading(R.efflux(theta, bar["T_C"], gas=(bar["gas_days"], bar["gas_mol"]), days=bar["days"]))
            slow = np.array([R.log_reading(R.barrels.simulate(th, bar)) for th in theta])
            worst = max(worst, np.abs(fast - slow).max())
        print("largest log-scale difference, recorded gas:", worst)
        self.assertLess(worst, 0.005)

    def test_likelihood_table(self):
        for n in (1, 3, 7, 26):
            table = R.Likelihood(n)
            for rss in (0.002, 0.3, 4.0, 90.0):
                f = lambda s: s ** -n * np.exp(-rss / (2 * s * s) + rss / 0.5) / 0.4 * (2 * np.pi) ** (-n / 2)
                exact = np.log(quad(f, 0.1, 0.5, epsabs=0, epsrel=1e-10)[0]) - rss / 0.5
                self.assertAlmostEqual(float(table(rss)), exact, places=3)

    def test_weighted_quantiles(self):
        x = np.sort(np.random.default_rng(1).normal(size=200_000))
        q = R.weighted_quantiles(x, np.exp(x - x ** 2 / 8), [0.05, 0.5, 0.95])
        v = 1 / 1.25
        np.testing.assert_allclose(q, v + np.sqrt(v) * np.array([-1.645, 0, 1.645]), atol=0.03)


if __name__ == "__main__":
    unittest.main()
