"""Duration-dependent practical threshold and calibration-range check for the ethylene-loop threshold.
AI-written (Claude), 13 Dec 2026. Model-only (published equations), post hoc. Independence of the Table 2 parameters
is assumed (the paper gives marginal SDs only); correlated draws cannot be made without the fit's covariance.
  python threshold_practical.py -> results/threshold_practical.json
For storage of D days at T, internal gas changes by exp(lambda(T) D) in the linear regime. 'Practical' bounds: the
temperatures below which gas falls more than 10-fold, and above which it rises more than 10-fold, within D days.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diag_threshold as D  # noqa: E402
import threshold_rigour as TR  # noqa: E402

out = {"label": "POST HOC model-only; independent Table 2 marginals assumed; not a test."}
for days in (14, 28, 42):
    lo = brentq(lambda T: D.lam(T) * days + math.log(10), -20, D.t_star())
    hi = brentq(lambda T: D.lam(T) * days - math.log(10), D.t_star(), 30)
    out[f"{days}d"] = {"gas_falls_10x_below_C": lo, "gas_rises_10x_above_C": hi,
                       "lambda_per_day": {f"{T}": D.lam(T) for T in (0, 2, 5, 7, 10)}}
rng = np.random.default_rng(20261213)
X = TR.sample(rng.random((200000, 5)))
lg = {T: TR.log_gain(X, T) for T in (0, 5, 12)}
out["P_T_star_above_5C"] = float(np.mean(lg[5] < 0))
out["P_T_star_in_0_12C"] = float(np.mean((lg[0] < 0) & (lg[12] > 0)))
out["P_T_star_below_0C"] = float(np.mean(lg[0] >= 0))
out["calibration_range_C"] = [5, 20]
(HERE / "results" / "threshold_practical.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
