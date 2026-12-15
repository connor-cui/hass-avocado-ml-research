"""Why is the Hessian non-positive-definite in every criterion-4 replicate? Diagnostic only, 2026-12-15; changes no
protocol result. AI-written (Claude).

The primary fit is covered by diag_hessian_steps.py. Refits saved replicates with the recovery study's own seeds, then reports each parameter's
gradient, second difference at several steps and distance to its bounds, plus the Hessian's eigenvalues.
Usage: python -I evaluation/diag_recovery_hessian.py
Output: results/phase6/recovery_hessian_diagnostic.json
"""
import sys, json, os
from pathlib import Path
ARM = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D, recovery as R

P6 = os.path.join(ARM, "results", "phase6")
OUT = os.path.join(P6, "recovery_hessian_diagnostic.json")
STEPS = (1e-4, 1e-3, 1e-2, 3e-2, 1e-1)


def curvature(x, free, ser, spec):
    fun = lambda xx: float(FT.objective(xx, ser, spec))
    f0, rows = fun(x), {}
    for i, n in enumerate(free):
        unit = 100.0 if n == "ea" else 1.0
        lo, hi = FT.bounds_for(n)
        row = {"x": float(x[i]), "lo": float(lo), "hi": float(hi), "second_diff": {}, "gradient": {}}
        for h in STEPS:
            e = np.zeros_like(x); e[i] = h * unit
            fp, fm = fun(x + e), fun(x - e)
            row["second_diff"][str(h)] = (fp - 2 * f0 + fm) / (h * unit) ** 2
            row["gradient"][str(h)] = (fp - fm) / (2 * h * unit)
        rows[n] = row
    return f0, rows


def eigenvalues(x, rows, ser, spec, k):
    d = np.array([r["second_diff"]["0.001"] for r in rows.values()])
    if np.any(d <= 0): return None
    H = FT.numeric_hessian(lambda xx: FT.objective(xx, ser, spec), x, k / np.sqrt(d))
    s = np.sqrt(np.abs(np.diag(H)))
    return np.linalg.eigvalsh(H / np.outer(s, s)).tolist()


def main():
    ser, spec = D.load_development(), FT.Spec()
    pf = json.load(open(os.path.join(P6, "primary_fit.json"), encoding="utf-8"))["primary"]
    params, out = pf["params"], {}
    cases = [("truth59_rep2", 1, 2), ("truth90_rep1", 2, 1), ("truth35_rep0", 0, 0)]
    for name, ti, rep in cases:
        rng = np.random.default_rng(np.random.SeedSequence(R.SEED).spawn(len(R.TRUTHS))[ti].spawn(R.N_REP)[rep])
        s = R.simulate(ser, params, spec, R.TRUTHS[ti], rng)
        r = FT.fit(s, spec, n_starts=4, seed=R.SEED + 1000 * ti + rep, centre=dict(params))
        x, free = np.asarray(r["x"], float), r["free"]
        f0, rows = curvature(x, free, s, spec)
        out[name] = {"objective": f0, "parameters": rows,
                     "scaled_eigenvalues": {str(k): eigenvalues(x, rows, s, spec, k) for k in (0.05, 0.02, 0.01, 0.005)}}
        json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
        print(f"== {name} objective {f0:.4f}", flush=True)
        for n, r in rows.items():
            print(f"{n:10s} x={r['x']:8.3f} [{r['lo']:.2f},{r['hi']:.2f}] d2:",
                  " ".join(f"{v:10.3g}" for v in r["second_diff"].values()), "| g(0.01): %.3g" % r["gradient"]["0.01"], flush=True)
        print("eig", out[name]["scaled_eigenvalues"], flush=True)


if __name__ == "__main__":
    main()
