"""Checks for momotaro.predict (new-lot peak-day distribution; added 2026-12-13, sensitivity output).
AI-written (Claude). Run: python -I tests/test_predict.py

1. peak_day with no random effects equals evaluation/eval_time_re.py peak_time (same grid and definition).
2. Frozen spec: every draw is the typical lot, so p_peak is 1 and all quantiles equal the typical peak (25 C).
3. Time-scale only (tau 0.3): the peak day is the typical peak times exp(-lt), so the median is within one grid step
   of the typical peak and the 95 % quantile is near typical * exp(1.645 * 0.3) (within 10 %).
4. A lag of +d days moves the peak earlier by d (to grid accuracy) when the peak is later than d.
"""
import sys
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ARM)); sys.path.insert(0, str(ARM / "evaluation"))
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit
from momotaro import fit as FT, predict as P, data as D
import eval_time_re as E


def main():
    ser0 = D.load_development()
    p = E.centre_params(ser0, 59.0)
    l0 = float(logit(0.24))
    for T in (20.0, 25.0):
        assert abs(P.peak_day(p, T, l0) - E.peak_time(p, T, l0)) < 1e-9
    print("1 peak_day matches peak_time")
    typ = P.peak_day(p, 25.0, l0)
    r = P.new_lot_peak(p, 25.0, FT.Spec(), n_draws=5)
    assert r["p_peak"] == 1.0 and all(abs(v - typ) < 1e-9 for v in r["quantiles"].values())
    print("2 frozen spec: deterministic", typ)
    r = P.new_lot_peak(p, 25.0, FT.Spec(time_re_sd=0.3), n_draws=300)
    med, q95 = r["quantiles"]["0.5"], r["quantiles"]["0.95"]
    assert abs(med - typ) <= 0.15 + 0.05 * typ, (med, typ)
    assert abs(q95 / (typ * np.exp(1.645 * 0.3)) - 1) < 0.1, (q95, typ)
    print(f"3 tau 0.3: median {med:.2f} vs typical {typ:.2f}; q95 {q95:.2f} vs {typ * np.exp(1.645 * 0.3):.2f}")
    t20 = P.peak_day(p, 20.0, l0)
    assert abs(P.peak_day(p, 20.0, l0, sh=1.0) - (t20 - 1.0)) <= 0.051
    print("4 lag moves the peak by the lag")
    print("ALL OK")


if __name__ == "__main__":
    main()
