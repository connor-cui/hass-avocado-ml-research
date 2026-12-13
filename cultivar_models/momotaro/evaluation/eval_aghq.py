"""SUPERSEDED 2026-12-13 (kept for the record; do not use): holding the other fixed effects at the truth while Ea
moves makes the misfit enormous away from the truth, so the comparison is uninformative there (AGHQ with 15 and 25
nodes disagreed by up to 50). Replaced by the AGHQ branch of fit.profile_curve, run inside evaluation/eval_calib.py
at the profile's own fitted fixed effects near the minimum. Stopped after 3 of 12 cells; no result used.

Is the Laplace random-effect correction accurate enough? (W1 check; research report item 2.) AI-written (Claude),
2026-12-13. Synthetic only; fits nothing.

For three synthetic datasets (eval_time_re.py simulator: 10 % scale at Ea 59, rep 0; 1-day shift at Ea 59, rep 0;
10 % scale at Ea 90, rep 0) and the models re30, mf05, sh20 and lsh, evaluate the per-series marginal over the
random effects at the true fixed effects with Ea moved along a grid (35-95), by Laplace and by adaptive
Gauss-Hermite quadrature (15 nodes per dimension; 25 nodes at three grid points as a convergence check).
What matters for Ea is not the size of the Laplace error but whether it changes with Ea: the output reports the
range over the grid of (Laplace - AGHQ), on the objective scale (1.92 = the 95 % cut).
Output: results/evaluation/aghq_check.json.  Usage: python -I evaluation/eval_aghq.py
"""
import sys, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D
import eval_time_re as E

GRID = np.arange(35.0, 95.01, 5.0)
CASES = [("scale", 0.1, 59.0), ("shift", 1.0, 59.0), ("scale", 0.1, 90.0)]


def main():
    ser0 = D.load_development()
    for s in ser0: s["y"] = None; s["z"] = None
    out = {"note": "synthetic; true fixed effects, Ea moved; see docstring", "cases": {}}
    for kind, sv, ea in CASES:
        p = E.centre_params(ser0, ea)
        ser, _ = E.simulate(ser0, p, kind, sv, ea, 0)
        for model in ("re30", "mf05", "sh20", "lsh"):
            t0 = time.time()
            spec = FT.Spec(time_re_sd=E.MODELS[model][0], f0_re_sd=E.MODELS[model][1], shift_re_sd=E.MODELS[model][2])
            rows = []
            for g in GRID:
                q = dict(p); q["ea"] = float(g)
                r = FT.re_marginal(q, ser, spec, n_nodes=15)
                rows.append((float(g), r["laplace"], r["aghq"]))
            rows = np.array(rows)
            diff = rows[:, 1] - rows[:, 2]
            conv = []
            for g in (GRID[0], ea, GRID[-1]):
                q = dict(p); q["ea"] = float(g)
                a15 = FT.re_marginal(q, ser, spec, n_nodes=15)["aghq"]; a25 = FT.re_marginal(q, ser, spec, n_nodes=25)["aghq"]
                conv.append(abs(a15 - a25))
            # profile-like shapes (fixed effects not re-optimised): deviation from each curve's own minimum
            dl = rows[:, 1] - rows[:, 1].min(); dq = rows[:, 2] - rows[:, 2].min()
            key = f"{kind}|{sv}|{ea}|{model}"
            out["cases"][key] = {"grid": GRID.tolist(), "laplace": rows[:, 1].tolist(), "aghq": rows[:, 2].tolist(),
                                 "laplace_minus_aghq_range": float(np.ptp(diff)),
                                 "laplace_minus_aghq_range_within_aghq_dev_lt_5": float(np.ptp(diff[dq < 5])) if np.sum(dq < 5) > 1 else None,
                                 "argmin_laplace": float(GRID[np.argmin(rows[:, 1])]), "argmin_aghq": float(GRID[np.argmin(rows[:, 2])]),
                                 "max_abs_dev_shape_diff": float(np.max(np.abs(dl - dq)[dq < 5])) if np.any(dq < 5) else None,
                                 "aghq_15_vs_25_max": float(max(conv)), "seconds": round(time.time() - t0, 1)}
            print(key, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out["cases"][key].items()
                        if k not in ("grid", "laplace", "aghq")}, flush=True)
            json.dump(out, open(ARM + r"\results\evaluation\aghq_check.json", "w"), indent=1)


if __name__ == "__main__":
    main()
