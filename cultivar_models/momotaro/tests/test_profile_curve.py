"""Checks for fit.profile_curve and fit.interval_from_curve (added 2026-12-13; calibration study, sensitivity only).
AI-written (Claude). Run: python -I tests/test_profile_curve.py

1. interval_from_curve on an exact parabola dev = (x - 60)^2 / 50 returns 60 -/+ sqrt(1.92 * 50) to interpolation
   accuracy, flags a side still below the cut at the grid edge, and returns NaN when nothing is below the cut.
2. On one synthetic dataset (frozen model, Ea 70), the grid profile is 0 at its minimum, every value is >= 0, the
   correction is NaN-free and 0 (no random effect), and the interval read from a 2.5 kJ/mol grid agrees with the
   bisection interval of profile_interval within 1.5 kJ/mol on each finite side.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT
from test_fit_synthetic import make
from test_time_re import TRUTH


def main():
    g = np.arange(20.0, 100.01, 2.0); d = (g - 60.0) ** 2 / 50.0; h = np.sqrt(1.92 * 50)
    lo, hi, clo, chi = FT.interval_from_curve(g, d)
    assert abs(lo - (60 - h)) < 0.1 and abs(hi - (60 + h)) < 0.1 and not clo and not chi, (lo, hi)
    lo, hi, clo, chi = FT.interval_from_curve(g[g <= 64], d[g <= 64])
    assert chi and hi == 64.0 and not clo
    assert np.isnan(FT.interval_from_curve(g, d + 5)[0])
    print("1 parabola interval ok")

    ser, p = make(TRUTH, np.random.default_rng(1))
    spec = FT.Spec()
    sp0 = FT.Spec(drop_prior=("ea",))
    rf = FT.fit(ser, sp0, n_starts=2)
    lo_b, hi_b, xhat, clo_b, chi_b = FT.profile_interval(ser, spec, "ea", res_free=rf)
    grid = np.arange(np.floor(lo_b) - 10, np.ceil(hi_b) + 10.01, 2.5) if np.isfinite(hi_b) else np.arange(20, 150, 2.5)
    c = FT.profile_curve(ser, spec, "ea", grid, res_free=rf)
    dj = np.array(c["dev_joint"])
    assert abs(np.nanmin(dj)) < 1e-12 and np.all(dj[np.isfinite(dj)] >= 0)
    assert np.allclose(c["correction"], 0.0)
    lo_c, hi_c, clo_c, chi_c = FT.interval_from_curve(c["grid"], dj)
    print(f"2 bisection [{lo_b:.2f}, {hi_b:.2f}] vs grid [{lo_c:.2f}, {hi_c:.2f}]")
    if not clo_b: assert abs(lo_c - lo_b) < 1.5
    if not chi_b: assert abs(hi_c - hi_b) < 1.5
    print("all profile-curve checks passed")


if __name__ == "__main__":
    main()
