"""Checks for the per-series lag random effect (Spec.shift_re_sd; added 2026-12-13, sensitivity only).
AI-written (Claude). Run: python -I tests/test_shift_re.py

1. The frozen objective is unchanged by the new code (same recorded values as tests/test_time_re.py).
2. Every series gets one sh entry, placed after lt/mf and before log_sigma.
3. With the random effect on and every sh = 0, the objective equals the frozen objective (also with lt and mf on).
4. sh = d predicts the series at clock max(t + d, 0), for d > 0 and d < 0, on the single-series and the stacked
   (one temperature, several series) solver paths; with lt on as well the clock is max(t exp(lt) + d, 0).
5. The prior term is exactly sum sh^2 / (2 delta^2), its residual form agrees, and re_logdet is finite with sh on.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT
from test_fit_synthetic import make
from test_time_re import FROZEN, TRUTH, _x


def main():
    ser, p = make(TRUTH, np.random.default_rng(1))
    spec0, specs, speca = FT.Spec(), FT.Spec(shift_re_sd=1.0), FT.Spec(time_re_sd=0.3, f0_re_sd=0.5, shift_re_sd=1.0)
    free0, frees, freea = (FT.layout(ser, sp)[1] for sp in (spec0, specs, speca))
    sh = [n for n in frees if n.startswith("sh:")]
    assert sh == [f"sh:{s['id']}" for s in ser] and frees[-1] == "log_sigma"                    # check 2
    assert freea.index(sh[0]) > max(i for i, n in enumerate(freea) if n.startswith(("lt:", "mf:")))
    print("2 one sh entry per series, before log_sigma")
    for k, ea in enumerate(FROZEN):
        q = dict(p); q["ea"] = ea; q["log_theta"] += 0.1 * k
        f0 = FT.objective(_x(q, free0), ser, spec0)
        assert abs(f0 - FROZEN[ea]) <= 1e-9 * max(1, abs(f0)), (ea, f0)                        # check 1
        for sp, fr in ((specs, frees), (speca, freea)):
            f1 = FT.objective(_x(q, fr), ser, sp)
            assert abs(f1 - f0) <= 1e-9 * max(1, abs(f0)), (ea, f0, f1)                         # check 3
    print("1, 3 frozen objective unchanged; sh = 0 reproduces it")

    q = dict(p); q["ea"] = 59.0
    temps = [s["temp_c"] for s in ser]
    multi = [s for s in ser if temps.count(s["temp_c"]) > 1]
    assert multi, "need a temperature with several series for the stacked path"
    worst = 0.0
    for d in (1.3, -0.8):
        for s in (multi[0], ser[-1]):
            qs = dict(q); qs[f"sh:{s['id']}"] = d
            ref_s = dict(s); ref_s["t"] = np.clip(s["t"] + d, 0.0, None)
            ref = FT.predict_series(q, ref_s, spec0)
            one = FT.predict_series(qs, s, specs)
            stk = FT.predict_all(qs, ser, specs)[s["id"]]
            worst = max(worst, float(np.max(np.abs(one - ref) / (np.abs(ref) + 1e-3))),
                        float(np.max(np.abs(stk - ref) / (np.abs(ref) + 1e-3))))
    qa = dict(q); s = multi[0]; qa[f"lt:{s['id']}"] = 0.2; qa[f"sh:{s['id']}"] = -0.5
    ref_s = dict(s); ref_s["t"] = np.clip(s["t"] * np.exp(0.2) - 0.5, 0.0, None)
    ref = FT.predict_series(q, ref_s, spec0)
    worst = max(worst, float(np.max(np.abs(FT.predict_series(qa, s, FT.Spec(time_re_sd=0.3, shift_re_sd=1.0)) - ref)
                                    / (np.abs(ref) + 1e-3))))
    assert worst < 1e-4, worst                                                                    # check 4
    print(f"4 sh = d predicts at max(t exp(lt) + d, 0) (max rel diff {worst:.1e})")

    for i, s in enumerate(ser):
        q[f"sh:{s['id']}"] = 0.2 * (i - 3)
    pr0 = FT.prior_nll({k: v for k, v in q.items() if not k.startswith("sh:")}, specs)
    shs = np.array([v for k, v in q.items() if k.startswith("sh:")])
    assert abs(FT.prior_nll(q, specs) - pr0 - 0.5 * np.sum((shs / 1.0) ** 2)) < 1e-10              # check 5
    assert abs(FT.prior_nll(q, spec0) - pr0) < 1e-12
    assert abs(0.5 * np.sum(FT.prior_resid(q, specs) ** 2) - FT.prior_nll(q, specs)) < 1e-9
    assert np.isfinite(FT.re_logdet(q, ser, specs))
    print("5 prior term, residual form and Laplace correction ok")
    print("ALL OK")


if __name__ == "__main__":
    main()
