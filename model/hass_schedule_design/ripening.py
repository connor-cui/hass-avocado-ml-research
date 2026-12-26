"""Ethylene model, noise model and exact posterior for the sampling-schedule study (PROTOCOL.md)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model" / "hass_direct_ml"))
import barrels  # noqa: E402

M = barrels.M
PUBLISHED = barrels.PUBLISHED_THETA
NAMES = ("Vmax", "kdiff_ref", "kclim_ref", "fclim0")
DAYS = np.arange(26)
TEMPS = (5, 10, 20)
SUPPLIES = (0.0, 1.0, 10.0)
CONDITIONS = [(T, s) for T in TEMPS for s in SUPPLIES]
PUBLISHED_DAYS = {20: (2, 3, 4, 6, 7, 8), 10: (3, 7, 10, 12, 14), 5: (4, 11, 13, 15, 19, 21, 25)}
EVEN_DAYS = {20: (2, 5, 8), 10: (3, 8, 14), 5: (4, 14, 25)}

BARREL_M3, FRUIT_M3, N_FRUIT, FLOW = 0.0095, 1.7e-4, 20, 0.14
SIGMA_LOW, SIGMA_HIGH = 0.1, 0.5
STEPS_PER_DAY = 100


def draw_prior(n, rng, sd=1.0):
    """Published values plus normal deviations, redrawn beyond 3 prior SDs (SD 1)."""
    z = rng.standard_normal((n, 4))
    while (bad := np.abs(z * sd) > 3).any():
        z[bad] = rng.standard_normal(bad.sum())
    return PUBLISHED + sd * z


def ppm_to_mol(ppm, T_C):
    return np.asarray(ppm, float) * 1e-6 * barrels.P_ATM / (barrels.R_GAS * (T_C + 273.15))


def efflux(theta, T_C, supply_ppm=0.0, gas=None, days=DAYS, steps_per_day=STEPS_PER_DAY):
    """Ethylene efflux (nmol/kg/s) of many batches at once, shape (n, len(days)), by fixed-step RK4.

    The barrel gas follows Eq. 14 from `supply_ppm`, or the recorded history gas = (days, mol/m3) when given.
    """
    theta = np.atleast_2d(theta)
    capacity = np.exp(theta[:, 0])
    kdiff_factor, kclim_factor = M.rates_at(T_C + 273.15, (1.0,) * 5)[:2]
    kdiff = np.exp(theta[:, 1]) * kdiff_factor
    kclim = np.exp(theta[:, 2]) * kclim_factor
    supply = float(ppm_to_mol(supply_ppm, T_C))
    exchange = N_FRUIT * FRUIT_M3 / BARREL_M3 * kdiff

    inside = M.INITIAL_EFFLUX * 86400 * M.DENSITY / (kdiff * 1e9)
    ripe = 1 / (1 + np.exp(-theta[:, 3]))
    barrel = np.full(len(theta), supply)

    def slope(t, g, r, c):
        if gas is not None:
            c = np.interp(t, *gas)
        dr = kclim * g / (0.016 + g) * r * (1 - r)
        dg = capacity * dr - kdiff * (g - c)
        dc = 0.0 if gas is not None else FLOW / BARREL_M3 * (supply - c) + exchange * (g - c)
        return dg, dr, dc

    days = np.asarray(days, float)
    ticks = np.rint(days * steps_per_day).astype(int)
    out = np.empty((len(theta), len(days)))
    h = 1 / steps_per_day
    for i in range(ticks.max() + 1):
        for j in np.flatnonzero(ticks == i):
            out[:, j] = M.ethylene_efflux(inside, kdiff)
        t = i * h
        a = slope(t, inside, ripe, barrel)
        b = slope(t + h / 2, inside + h / 2 * a[0], ripe + h / 2 * a[1], barrel + h / 2 * a[2])
        c = slope(t + h / 2, inside + h / 2 * b[0], ripe + h / 2 * b[1], barrel + h / 2 * b[2])
        d = slope(t + h, inside + h * c[0], ripe + h * c[1], barrel + h * c[2])
        inside = inside + h / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0])
        ripe = ripe + h / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        barrel = barrel + h / 6 * (a[2] + 2 * b[2] + 2 * c[2] + d[2])
    return out


def log_reading(e):
    return np.log(e + barrels.OFFSET)


def add_noise(clean, rng, sigma=None):
    """One noise SD per batch, uniform on 0.1 to 0.5 unless `sigma` fixes it."""
    sd = rng.uniform(SIGMA_LOW, SIGMA_HIGH, len(clean)) if sigma is None else np.full(len(clean), sigma)
    return clean + sd[:, None] * rng.standard_normal(clean.shape)


class Likelihood:
    """log p(readings | parameters) as a function of the residual sum of squares, noise SD integrated out."""

    def __init__(self, n_readings, sigma=None, knots=6000, top=2e4):
        self.x = np.linspace(0, np.log1p(top / 0.01), knots)
        rss = 0.01 * np.expm1(self.x)
        if sigma is None:
            nodes, w = np.polynomial.legendre.leggauss(80)
            s = SIGMA_LOW + (nodes + 1) / 2 * (SIGMA_HIGH - SIGMA_LOW)
            terms = np.log(w / 2) - n_readings * np.log(s) - rss[:, None] / (2 * s ** 2)
            peak = terms.max(1, keepdims=True)
            self.y = (peak + np.log(np.exp(terms - peak).sum(1, keepdims=True)))[:, 0]
        else:
            self.y = -n_readings * np.log(sigma) - rss / (2 * sigma ** 2)
        self.y -= n_readings / 2 * np.log(2 * np.pi)

    def __call__(self, rss):
        return np.interp(np.log1p(np.asarray(rss) / 0.01), self.x, self.y)


def weighted_quantiles(sorted_values, sorted_weights, q):
    c = np.cumsum(sorted_weights)
    return np.interp(np.asarray(q) * c[-1], c - sorted_weights / 2, sorted_values)
