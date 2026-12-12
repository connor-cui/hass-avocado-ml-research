"""Checks for the per-series maturity random effect (Spec.f0_re_sd; added 2026-12-11, sensitivity only).
AI-written (Claude). Run: python -I tests/test_maturity_re.py

1. The frozen objective is unchanged by the new code (same recorded values as tests/test_time_re.py).
2. Only series that share their f0 group get an mf entry (the three A3 series, not the A1 traces with own f0).
3. With the random effect on and every mf = 0, the objective equals the frozen objective (also combined with lt).
4. mf = d for one series equals giving that series its own f0 = group f0 + d (stacked solver path included).
5. The prior term is exactly sum mf^2 / (2 s_f^2), and its residual form agrees.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import momotaro  # noqa: F401
import numpy as np
from momotaro import model as M, fit as FT
from test_fit_synthetic import make
from test_time_re import FROZEN, TRUTH, _x


def main():
    ser, p = make(TRUTH, np.random.default_rng(1))
    spec0, specm, specb = FT.Spec(), FT.Spec(f0_re_sd=0.5), FT.Spec(time_re_sd=0.3, f0_re_sd=0.5)
    free0, freem, freeb = (FT.layout(ser, sp)[1] for sp in (spec0, specm, specb))
    mf = [n for n in freem if n.startswith("mf:")]
    shared = [s["id"] for s in ser if sum(t["f0_group"] == s["f0_group"] for t in ser) > 1]
    assert mf == [f"mf:{i}" for i in shared] and len(mf) == 3 and freem[-1] == "log_sigma", mf     # check 2
    print("2 mf entries only for series sharing an f0 group:", mf)
    for k, ea in enumerate(FROZEN):
        q = dict(p); q["ea"] = ea; q["log_theta"] += 0.1 * k
        f0 = FT.objective(_x(q, free0), ser, spec0)
        assert abs(f0 - FROZEN[ea]) <= 1e-9 * max(1, abs(f0)), (ea, f0)                        # check 1
        for sp, fr in ((specm, freem), (specb, freeb)):
            f1 = FT.objective(_x(q, fr), ser, sp)
            assert abs(f1 - f0) <= 1e-9 * max(1, abs(f0)), (ea, f0, f1)                         # check 3
    print("1, 3 frozen objective unchanged; mf = 0 (and lt = 0) reproduces it")

    q = dict(p); q["ea"] = 59.0
    sid = shared[0]; d = 0.4
    q[f"mf:{sid}"] = d
    stacked = FT.predict_all(q, ser, specm)
    # reference: per-series f0 model where this series has f0 = group + d and the others the group value
    specp = FT.Spec(per_series_f0=True)
    r = {k: v for k, v in q.items() if not k.startswith("mf:")}
    g = q[f"f0:{[s for s in ser if s['id'] == sid][0]['f0_group']}"]
    for s in ser:
        if s["id"] in shared:
            r[f"f0:{s['id']}"] = g + (d if s["id"] == sid else 0.0)
        else:
            r[f"f0:{s['id']}"] = q[f"f0:{s['f0_group']}"]
    ref = FT.predict_all(r, ser, specp)
    worst = max(float(np.max(np.abs(stacked[s["id"]] - ref[s["id"]]) / (np.abs(ref[s["id"]]) + 1e-3))) for s in ser)
    assert worst < 1e-6, worst                                                                   # check 4
    one = FT.predict_series(q, [s for s in ser if s["id"] == sid][0], specm)
    assert np.max(np.abs(one - stacked[sid]) / (np.abs(one) + 1e-3)) < 1e-4
    print(f"4 mf = d equals own f0 = group + d (max rel diff {worst:.1e})")

    for i, s in enumerate(shared):
        q[f"mf:{s}"] = 0.1 * (i + 1)
    pr0 = FT.prior_nll({k: v for k, v in q.items() if not k.startswith("mf:")}, specm)
    mfs = np.array([v for k, v in q.items() if k.startswith("mf:")])
    assert abs(FT.prior_nll(q, specm) - pr0 - 0.5 * np.sum((mfs / 0.5) ** 2)) < 1e-10              # check 5
    assert abs(FT.prior_nll(q, spec0) - pr0) < 1e-12
    res = FT.prior_resid(q, specm)
    assert abs(0.5 * np.sum(res ** 2) - FT.prior_nll(q, specm)) < 1e-9
    print("5 prior term and residual form agree")
    print("ALL OK")


if __name__ == "__main__":
    main()
