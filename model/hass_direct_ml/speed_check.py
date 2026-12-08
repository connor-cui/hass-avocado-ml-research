"""Speed add-on check (8 Dec 2026; pass-4 add-on 5). Pure computation: no outcome data are read; only barrel DESIGNS
(temperature, days, supply, flow) and prior parameter draws. Compares ODE-solver settings for the Eq. 14 mass-balance
simulator (study3m.mb_simulate: LSODA, rtol 1e-7, max_step 0.25) on time and accuracy against a tight Radau reference.
Accuracy is judged against the emulator error already accepted in the likelihood (RMSE 0.0168 log units).
AI-written (Claude).   python speed_check.py -> results_equivalence/speed_check.json
"""
from __future__ import annotations

import json
import time

import numpy as np
from scipy.integrate import solve_ivp

import barrels as B
import study3m as S

M = B.M


def simulate(theta, bar, method="LSODA", rtol=1e-7, max_step=0.25):
    """Identical to study3m.mb_simulate except for the solver settings (and t_eval/interp kept the same)."""
    days = bar["days"]
    params, fclim0 = B.theta_to_params(theta)
    rates = M.rates_at(bar["T_C"] + 273.15, params)
    y0 = list(M.initial_state(rates[0]))
    y0[1] = fclim0
    y0.append(bar["supply_mol"])
    kd, fr, cs = rates[0], bar["FR"], bar["supply_mol"]

    def f(t, y):
        d = list(M.rhs(y[:8], y[8], params[0], rates))
        d.append(fr / S.V * (cs - y[8]) + S.N_FRUIT * S.V_FRUIT / S.V * kd * (y[0] - y[8]))
        return d
    atol = np.r_[M.STATE_ATOL, 2e-11]
    kw = dict(rtol=rtol, atol=atol)
    if max_step is not None:
        kw["max_step"] = max_step
    sol = solve_ivp(f, (0.0, float(max(days.max(), 1e-3))), y0, t_eval=np.unique(np.r_[0.0, days]), method=method, **kw)
    if not sol.success:
        raise RuntimeError(sol.message)
    return np.interp(days, sol.t, M.ethylene_efflux(sol.y[0], kd)), sol.nfev


def main():
    bars = [S.mb_bar(b) for b in B.load()]
    rng = np.random.default_rng(20261216)
    thetas = [B.PUBLISHED_THETA] + [np.clip(B.PUBLISHED_THETA + rng.standard_normal(4), B.PUBLISHED_THETA - 3,
                                            B.PUBLISHED_THETA + 3) for _ in range(29)]
    configs = {"current (LSODA, max_step 0.25)": dict(method="LSODA", rtol=1e-7, max_step=0.25),
               "LSODA, no max_step": dict(method="LSODA", rtol=1e-7, max_step=None),
               "BDF, no max_step": dict(method="BDF", rtol=1e-7, max_step=None),
               "LSODA, max_step 1.0": dict(method="LSODA", rtol=1e-7, max_step=1.0)}
    ref = {}
    for i, th in enumerate(thetas):
        for j, b in enumerate(bars):
            try:
                ref[(i, j)] = np.log(simulate(th, b, method="Radau", rtol=1e-10, max_step=0.05)[0] + B.OFFSET)
            except Exception:
                pass
    out = {"note": "No outcome data used. Error = max |log(efflux+0.01)| difference vs Radau rtol 1e-10, max_step 0.05.",
           "n_cases": len(ref)}
    for name, cfg in configs.items():
        errs, nf, fails = [], [], 0
        t0 = time.perf_counter()
        for (i, j) in ref:
            try:
                e, n = simulate(thetas[i], bars[j], **cfg)
                errs.append(float(np.max(np.abs(np.log(e + B.OFFSET) - ref[(i, j)]))))
                nf.append(n)
            except Exception:
                fails += 1
        dt = time.perf_counter() - t0
        out[name] = dict(ms_per_solve=1000 * dt / len(ref), mean_nfev=float(np.mean(nf)), max_abs_err_log=float(np.max(errs)),
                         p99_abs_err_log=float(np.quantile(errs, 0.99)), failures=fails)
    base = out["current (LSODA, max_step 0.25)"]["ms_per_solve"]
    for name in configs:
        out[name]["speedup_vs_current"] = base / out[name]["ms_per_solve"]
        out[name]["accuracy_ok_vs_emulator_rmse"] = bool(out[name]["max_abs_err_log"] < 0.1 * 0.0168)
    (B.HERE / "results_equivalence" / "speed_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for name in configs:
        r = out[name]
        print(f"{name:35s} {r['ms_per_solve']:.2f} ms/solve  x{r['speedup_vs_current']:.2f}  nfev {r['mean_nfev']:.0f}  "
              f"max err {r['max_abs_err_log']:.2e}  ok={r['accuracy_ok_vs_emulator_rmse']}  fails {r['failures']}")


if __name__ == "__main__":
    main()
