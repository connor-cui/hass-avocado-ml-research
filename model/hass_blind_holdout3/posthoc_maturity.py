"""POST HOC exploration (after holdout 3 was scored; NOT a test). Question: can ONE batch-state parameter (fruit
maturity at harvest) explain the 1992 pattern? Fit a single number per candidate on ONE cell, SL(20 | 6 C hold) = 10.0 d,
then compare all 10 cells. Candidates (research_notes/.../between_batch_sensitivity.md, cold_storage_history.md proposal B):
  f0  initial climacteric fraction (default 0.24)      E0  initial active softening enzyme share (default 0.50 of 100)
Central parameters, chamber 0.0. AI-written (Claude).   python posthoc_maturity.py -> results/posthoc_maturity.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import freeze_grid as G  # noqa: E402
import freeze_holdout as F  # noqa: E402

M = F.FP.M
OBS = json.loads((HERE / "extracted3.json").read_text(encoding="utf-8"))["shelf_life_days"]
CELLS = [(h, t) for h in OBS for t in OBS[h] if OBS[h][t] is not None]


def shelf(y0mod, hold, T, d_pre=10.0, p=G.CP, E=G.CE):
    k = p[1] * math.exp(E[0] * (1 / M.REFERENCE_K - 1 / (hold + 273.15)) / M.GAS_CONSTANT)
    y = list(M.initial_state(k))
    y = y0mod(y)
    st1, _ = F._solve(p, E, hold, 0.0, y, d_pre, None)
    st, _ = F._solve(p, E, T, 0.0, st1[:, -1], 60.0, np.arange(0, 60.001, 0.02))
    i = np.argmax(st[4] <= 15)
    return float(i * 0.02) if st[4][-1] <= 15 else math.nan


def mods():
    return {"f0": lambda v: (lambda y: y[:1] + [v] + y[2:]),
            "E0": lambda v: (lambda y: y[:2] + [v, 100.0 - v] + y[4:])}


def main():
    out = {}
    for name, mk in mods().items():
        lo, hi = (0.12, 0.24) if name == "f0" else (0.01, 0.50)   # f0 bracket from a scan: 0.15 -> 11.7 d, 0.2 -> 8.4 d; <= 0.07 never ripens in 60 d
        g = lambda v: shelf(mk(v), 6.0, 20.0) - OBS["6"]["20"]
        try:
            v = brentq(g, lo, hi, xtol=1e-4)
        except ValueError as e:
            out[name] = dict(error=f"no root in [{lo},{hi}]: {e}", ends=[g(lo), g(hi)])
            continue
        pred = {f"{h}->{t}": shelf(mk(v), float(h), float(t)) for h, t in CELLS}
        obs = {f"{h}->{t}": OBS[h][t] for h, t in CELLS}
        ratios = {}
        for a, b in [(("6", "15"), ("6", "20")), (("6", "18"), ("6", "20")), (("6", "25"), ("6", "20")),
                     (("15", "15"), ("6", "15")), (("15", "20"), ("6", "20")), (("15", "25"), ("6", "25")),
                     (("20", "20"), ("6", "20")), (("20", "25"), ("6", "25")), (("25", "25"), ("6", "25"))]:
            pa, pb = pred[f"{a[0]}->{a[1]}"], pred[f"{b[0]}->{b[1]}"]
            o = OBS[a[0]][a[1]] / OBS[b[0]][b[1]]
            pr = pa / pb if pb and pa else float("nan")
            ratios[f"SL({a[1]}|{a[0]})/SL({b[1]}|{b[0]})"] = dict(obs=o, pred=pr, abs_ln_err=abs(math.log(o / pr)) if pr == pr and pr > 0 else None)
        e = [r["abs_ln_err"] for r in ratios.values() if r["abs_ln_err"] is not None]
        out[name] = dict(fitted_value=v, default=0.24 if name == "f0" else 0.50, days_pred=pred, days_obs=obs, ratios=ratios,
                         ratio_MAE_8_unfitted=float(np.mean(e)) if e else None, n_scored=len(e))
    (HERE / "results" / "posthoc_maturity.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for k, v in out.items():
        print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk in ("fitted_value", "ratio_MAE_8_unfitted", "n_scored", "error", "ends")})
        if "ratios" in v:
            for rk, rv in v["ratios"].items():
                print("   ", rk, round(rv["obs"], 2), round(rv["pred"], 2) if rv["pred"] == rv["pred"] else rv["pred"])


if __name__ == "__main__":
    main()
