"""New-lot peak-day sensitivity and predictive spread (diagnostic sweep W4). AI-written (Claude), 2026-12-13.
Synthetic only; fits nothing; model solves at the prior centre (Ailsa Craig theta and kclim, f0 0.24) for Ea 35, 59
and 90 kJ/mol.

1. Sensitivity: peak day at 15/20/25 C against the lot's logit-f0 offset (-1.5 .. 1.5) and against a lag (days).
2. Predictive spread for a new lot: logit f0 offset ~ N(0, s^2) with s = 0.3 and 0.5 (Monte Carlo, 2000 draws,
   seed 20261213): probability of no peak within 120 days, and the 5/25/50/75/95 % quantiles of the peak day among
   lots that peak. This is the between-lot part of a population predictive distribution (parameter uncertainty not
   included).
Output: results/evaluation/newlot_peak.json.  Usage: python -I evaluation/eval_newlot.py
"""
import sys, os, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit
import eval_time_re as E
from momotaro import data as D

HORIZON = 120.0


def main():
    ser0 = D.load_development()
    out = {"note": "synthetic; prior centre; see docstring", "horizon_days": HORIZON, "by_ea": {}}
    rng = np.random.default_rng(20261213)
    z = rng.normal(size=2000)
    for ea in (35.0, 59.0, 90.0):
        p = E.centre_params(ser0, ea); l0 = float(logit(0.24))
        d = {"sensitivity_f0": {}, "predictive": {}}
        offs = np.round(np.arange(-1.5, 1.51, 0.25), 2)
        for T in (15.0, 20.0, 25.0):
            d["sensitivity_f0"][str(int(T))] = {str(o): E.peak_time(p, T, l0 + o, HORIZON) for o in offs}
        for s in (0.3, 0.5):
            pr = {}
            for T in (15.0, 20.0, 25.0):
                # peak day is monotone in the offset: interpolate between grid nodes that both peak; a draw whose
                # bracketing nodes differ in peak/no-peak is solved directly (code review 12-13, finding 1)
                g = np.linspace(-4 * s, 4 * s, 81)
                pk = np.array([E.peak_time(p, T, l0 + o, HORIZON) for o in g])
                x = np.clip(s * z, g[0], g[-1])
                j = np.clip(np.searchsorted(g, x) - 1, 0, g.size - 2)
                both = np.isfinite(pk[j]) & np.isfinite(pk[j + 1]); neither = ~np.isfinite(pk[j]) & ~np.isfinite(pk[j + 1])
                draws = np.full(x.size, np.nan)
                draws[both] = np.interp(x[both], g, np.where(np.isfinite(pk), pk, 0.0))
                for k in np.flatnonzero(~both & ~neither):
                    draws[k] = E.peak_time(p, T, l0 + x[k], HORIZON)
                draws = np.where(np.isfinite(draws), draws, 1e9)
                peaked = draws < 1e8
                q = np.quantile(draws[peaked], [0.05, 0.25, 0.5, 0.75, 0.95]).tolist() if peaked.any() else None
                pr[str(int(T))] = {"p_no_peak": float(1 - peaked.mean()), "quantiles_5_25_50_75_95": q,
                                   "peak_at_offset_0": E.peak_time(p, T, l0, HORIZON)}
            d["predictive"][f"s{s}"] = pr
        out["by_ea"][str(int(ea))] = d
        print(ea, json.dumps(d["predictive"], indent=None)[:900], flush=True)
    json.dump(out, open(ARM + r"\results\evaluation\newlot_peak.json", "w"), indent=1)


if __name__ == "__main__":
    main()
