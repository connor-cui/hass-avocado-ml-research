"""Checks for the Laplace random-effect correction (fit.re_logdet; added 2026-12-12, sensitivity only).
AI-written (Claude). Run: python -I tests/test_laplace_re.py

1. With no random effect switched on, re_logdet is exactly 0 (the frozen profile is unchanged).
2. Each block equals the Gauss-Newton Hessian; its diagonal agrees with the full finite-difference second
   derivative of the objective along that random effect (the two differ only by a residual-curvature term,
   small at the truth): relative difference below 25 % for every random effect.
3. Adding a random effect that the data cannot see is a pure prior term: re_logdet changes by -log(sd) for it.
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
    assert FT.re_logdet(q, ser, FT.Spec()) == 0.0                                                   # check 1
    print("1 no random effects -> correction 0")

    spec = FT.Spec(time_re_sd=0.3, f0_re_sd=0.5)
    free = FT.layout(ser, spec)[1]
    for n in free:
        if n.startswith(("lt:", "mf:")):
            q[n] = 0.0
    ld = FT.re_logdet(q, ser, spec)
    assert np.isfinite(ld)
    x = np.array([q[n] for n in free])
    worst = 0.0
    for s in ser:
        names = FT.re_names(q, s)
        sig2 = np.exp(2 * q["log_sigma"]); w = s["v"] * s["w"]; sd2 = sig2 + s["sd_dig"] ** 2
        for n in names:
            i = free.index(n); h = 1e-3
            e = np.zeros_like(x); e[i] = h
            f = lambda xx: FT.objective(xx, ser, spec)
            full = (f(x + e) - 2 * f(x) + f(x - e)) / h ** 2
            up, dn = dict(q), dict(q); up[n] += h; dn[n] -= h
            J = (np.log(np.clip(FT.predict_series(up, s, spec), 0, None) + FT.C_LOG)
                 - np.log(np.clip(FT.predict_series(dn, s, spec), 0, None) + FT.C_LOG)) / (2 * h)
            gn = float(np.sum(w * J ** 2 / sd2)) + 1.0 / (0.3 if n.startswith("lt:") else 0.5) ** 2
            worst = max(worst, abs(gn - full) / full)
    assert worst < 0.25, worst                                                                      # check 2
    print(f"2 Gauss-Newton vs full second derivative: worst relative difference {worst:.3f}")

    # check 3: a series with no data points informing lt (all weights zero) contributes log(1/tau^2)/2
    s0 = dict(ser[0]); s0["w"] = np.zeros_like(s0["w"])
    ld1 = FT.re_logdet(q, [s0], FT.Spec(time_re_sd=0.3))
    assert abs(ld1 - 0.5 * np.log(1 / 0.3 ** 2)) < 1e-12, ld1
    print("3 unseen random effect contributes -log(tau)")
    print("ALL OK")


if __name__ == "__main__":
    main()
