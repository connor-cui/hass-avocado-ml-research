"""Step-size dependence of the primary fit's Hessian (diagnostic, 2026-12-15; changes no protocol result).
AI-written (Claude). momotaro.fit.laplace_sd uses k = 0.05. Output: results/phase6/hessian_steps.json"""
import sys, json, os
from pathlib import Path
ARM = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D

P6 = os.path.join(ARM, "results", "phase6")
ser, spec = D.load_development(), FT.Spec()
pf = json.load(open(os.path.join(P6, "primary_fit.json"), encoding="utf-8"))["primary"]
x, free = np.array(pf["_x"], float), pf["_free"]
fun = lambda xx: float(FT.objective(xx, ser, spec))
f0 = fun(x)
d = []
for i, n in enumerate(free):
    h = 0.5 if n == "ea" else 1e-3
    e = np.zeros_like(x); e[i] = h
    d.append((fun(x + e) - 2 * f0 + fun(x - e)) / h ** 2)
d = np.array(d); out = {"objective": f0, "free": free, "steps": {}}
for k in (0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002):
    H = FT.numeric_hessian(fun, x, k / np.sqrt(d))
    s = np.sqrt(np.abs(np.diag(H))); C = H / np.outer(s, s)
    w, V = np.linalg.eigh(C)
    var = np.linalg.inv(H)[free.index("ea"), free.index("ea")]
    out["steps"][str(k)] = {"min_scaled_eig": float(w[0]), "second": float(w[1]), "pd": bool(w[0] > 0),
                            "sd_ea": float(np.sqrt(var)) if var > 0 else None,
                            "weakest_direction": {n: round(float(v), 3) for n, v in zip(free, V[:, 0]) if abs(v) > 0.1}}
    print(k, out["steps"][str(k)], flush=True)
    json.dump(out, open(os.path.join(P6, "hessian_steps.json"), "w", encoding="utf-8"), indent=1)
