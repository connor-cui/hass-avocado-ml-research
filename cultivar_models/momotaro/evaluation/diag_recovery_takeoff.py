"""Which A3 temperatures take off in the criterion-4 simulations? Diagnostic, 2026-12-15. AI-written (Claude).
The recovery study simulates at the primary fit's parameters with only Ea_clim changed (protocol section 7).
Output: results/phase6/recovery_takeoff.json"""
import sys, json, os
from pathlib import Path
ARM = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
from momotaro import model as M

P6 = os.path.join(ARM, "results", "phase6")
p = json.load(open(os.path.join(P6, "primary_fit.json"), encoding="utf-8"))["primary"]["params"]
th, kc, f0 = np.exp(p["log_theta"]), np.exp(p["log_kclim"]), float(expit(p["f0:A3"]))


def fstar(T, ea):
    v = M.fstar(T, th, kc, 1000.0 * ea)
    return float(v) if np.isfinite(v) else None


out = {"f0_A3": f0, "fstar": {str(ea): {str(T): fstar(T, ea) for T in (15.0, 20.0, 25.0)}
                              for ea in (p["ea"], 24.0, 30.0, 35.0, 59.0, 90.0)}}
gap = lambda ea, T: (fstar(T, ea) or 0.5) - f0
out["cliff_ea"] = {str(T): round(brentq(gap, 20, 150, args=(T,)), 2) if gap(20, T) * gap(150, T) < 0 else None
                   for T in (15.0, 20.0)}
rows = [json.loads(l) for l in open(os.path.join(P6, "recovery_criterion4.jsonl"), encoding="utf-8") if l.strip()]
out["rows"] = {str(t): {"n": len(r), "mode_over_truth": [round(q["ea_mode"] / t, 2) for q in r],
                        "interval_misses_truth": sum(not q["prof_lo"] <= t <= q["prof_hi"] for q in r)}
               for t in (35.0, 59.0, 90.0) for r in [[q for q in rows if q["truth"] == t]]}
json.dump(out, open(os.path.join(P6, "recovery_takeoff.json"), "w", encoding="utf-8"), indent=1)
print("f0_A3 %.4f" % f0)
for ea, v in out["fstar"].items():
    print("Ea %5.1f" % float(ea), {T: ("%.4f %s" % (x, "takes off" if f0 > x else "no") if x else "none") for T, x in v.items()})
print("cliff", out["cliff_ea"]); print(json.dumps(out["rows"]))
