"""Checks for the per-series timing random effect (Spec.time_re_sd; added 2026-12-11, sensitivity only).
AI-written (Claude). Run: python -I tests/test_time_re.py

1. The frozen objective is unchanged by the new code (values recorded from the code before the edit).
2. With the random effect switched on and every lt = 0, the objective equals the frozen objective.
3. The stacked solver (several series at one temperature) agrees with one-series solves on warped clocks.
4. lt = d at times t gives the same prediction as lt = 0 at times t * exp(d).
5. The prior term is exactly sum lt^2 / (2 tau^2).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import momotaro  # noqa: F401
import numpy as np
from momotaro import model as M, fit as FT
from test_fit_synthetic import make

FROZEN = {40.0: 7399.071266932872, 59.0: -132.34632709091088, 70.0: 7378.082436517471, 95.0: 11405.834131887654}
TRUTH = {"theta": M.AC["theta25"], "kclim": M.AC["kclim25"], "ea": 70.0,
         "f0": {"A3": 0.2, "A1-T1": 0.18, "A1-T2": 0.22, "A1-T3": 0.2, "A1-T4": 0.25, "A1-T5": 0.16}}


def _x(p, free):
    return np.array([p.get(n, 0.0) for n in free])


def main():
    ser, p = make(TRUTH, np.random.default_rng(1))
    spec0, spec1 = FT.Spec(), FT.Spec(time_re_sd=0.1)
    free0 = FT.layout(ser, spec0)[1]; free1 = FT.layout(ser, spec1)[1]
    assert len(free1) == len(free0) + len(ser) and free1[-1] == "log_sigma"
    for k, ea in enumerate(FROZEN):
        q = dict(p); q["ea"] = ea; q["log_theta"] += 0.1 * k
        f0 = FT.objective(_x(q, free0), ser, spec0)
        assert abs(f0 - FROZEN[ea]) <= 1e-9 * max(1, abs(f0)), (ea, f0)                       # check 1
        f1 = FT.objective(_x(q, free1), ser, spec1)
        assert abs(f1 - f0) <= 1e-9 * max(1, abs(f0)), (ea, f0, f1)                           # check 2
    print("1-2 frozen objective unchanged; lt = 0 reproduces it")

    rng = np.random.default_rng(5)
    q = dict(p); q["ea"] = 59.0
    for s in ser:
        q[f"lt:{s['id']}"] = float(rng.normal(0, 0.15))
    stacked = FT.predict_all(q, ser, spec1)
    worst = 0.0
    for s in ser:
        one = FT.predict_series(q, s, spec1)
        worst = max(worst, float(np.max(np.abs(one - stacked[s["id"]]) / (np.abs(one) + 1e-3))))
    assert worst < 1e-4, worst                                                                 # check 3
    print(f"3 stacked vs single solves on warped clocks: max rel diff {worst:.1e}")

    s = dict(ser[6]); d = 0.17
    q2 = dict(q); q2[f"lt:{s['id']}"] = d
    a = FT.predict_series(q2, s, spec1)
    s2 = dict(s); s2["t"] = s["t"] * np.exp(d); q3 = dict(q2); q3[f"lt:{s['id']}"] = 0.0
    b = FT.predict_series(q3, s2, spec1)
    assert np.allclose(a, b, rtol=1e-10, atol=1e-12)                                            # check 4
    print("4 lt = d equals evaluating on t * exp(d)")

    pr0 = FT.prior_nll({k: v for k, v in q.items() if not k.startswith("lt:")}, spec1)
    lts = np.array([v for k, v in q.items() if k.startswith("lt:")])
    assert abs(FT.prior_nll(q, spec1) - pr0 - 0.5 * np.sum((lts / 0.1) ** 2)) < 1e-10           # check 5
    assert abs(FT.prior_nll(q, spec0) - pr0) < 1e-12        # frozen spec ignores lt entries
    res = FT.prior_resid(q, spec1)
    assert abs(0.5 * np.sum(res ** 2) - FT.prior_nll(q, spec1)) < 1e-9
    print("5 prior term and residual form agree")
    print("ALL OK")


if __name__ == "__main__":
    main()
