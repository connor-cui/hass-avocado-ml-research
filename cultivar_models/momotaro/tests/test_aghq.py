"""Checks for fit.re_marginal and profile_curve(aghq_below=...) (added 2026-12-13; W1 diagnostic, sensitivity only).
AI-written (Claude). Run: python -I tests/test_aghq.py

1. Without random effects, Laplace and AGHQ are identical and equal the data objective up to the 1e-5 stacked vs
   single-series solver difference (nothing to integrate).
2. With tau 0.3 at the true parameters: AGHQ with 15 and 25 nodes agree within 1e-3 per series, and Laplace is
   within 0.5 of AGHQ in total (the random effects are well determined there).
3. profile_curve with aghq_below fills marg_laplace / marg_aghq only at points below the threshold.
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
    ser, p = make(TRUTH, np.random.default_rng(1))
    q = dict(p); q["ea"] = 70.0
    m = FT.re_marginal(q, ser, FT.Spec())
    dn = FT.data_nll(q, ser, FT.Spec())
    # data_nll solves each temperature as one stacked system, re_marginal one series at a time: 1e-5 apart
    assert abs(m["laplace"] - m["aghq"]) < 1e-12 and abs(m["aghq"] - dn) < 1e-3, (m["laplace"], m["aghq"], dn)
    print("1 no random effects: both equal the data term")
    spec = FT.Spec(time_re_sd=0.3)
    m15 = FT.re_marginal(q, ser, spec, n_nodes=15); m25 = FT.re_marginal(q, ser, spec, n_nodes=25)
    worst = max(abs(m15["per_series"][k][1] - m25["per_series"][k][1]) for k in m15["per_series"])
    assert worst < 1e-3, worst
    assert abs(m15["laplace"] - m15["aghq"]) < 0.5, (m15["laplace"], m15["aghq"])
    print(f"2 AGHQ 15 vs 25 nodes max {worst:.1e}; Laplace - AGHQ {m15['laplace'] - m15['aghq']:.3f}")
    sp0 = FT.Spec(time_re_sd=0.3, drop_prior=("ea",))
    rf = FT.fit(ser, sp0, n_starts=2)
    xh = rf["params"]["ea"]
    c = FT.profile_curve(ser, spec, "ea", [xh - 2.0, xh + 2.0, xh + 60.0], res_free=rf, aghq_below=5.0)
    dj = np.array(c["dev_joint"]); mq = np.array(c["marg_aghq"])
    assert np.all(np.isfinite(mq[dj < 5])) and np.all(np.isnan(mq[dj >= 5])), (dj, mq)
    print("3 marginal filled only below the threshold:", np.round(dj, 2).tolist())
    print("ALL OK")


if __name__ == "__main__":
    main()
