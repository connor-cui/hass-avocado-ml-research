"""Diagnostic (10 Dec 2026, post hoc, model-only; no data): how far does the frozen model ripen DURING the cold hold?
For the Hopkirk (10 d at 6 C) and Nthai (28 d at 5.5 C) holds, over the same 400 parameter draws used for the frozen
predictions (independent marginals of Table 2, as in the original freeze): climacteric fraction f and firmness at the
end of the hold, and the share of draws already at firmness <= 15 N. AI-written (Claude).
  python diag_hold.py -> results/diag_hold.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import freeze_grid as G  # noqa: E402
import freeze_holdout as F  # noqa: E402


def end_of_hold(p, E, T_pre, d_pre, c=0.0):
    M = F.FP.M
    k = p[1] * math.exp(E[0] * (1 / M.REFERENCE_K - 1 / (T_pre + 273.15)) / M.GAS_CONSTANT)
    st, _ = F._solve(p, E, T_pre, c, list(M.initial_state(k)), d_pre, None)
    return float(st[1, -1]), float(st[4, -1])


def main():
    out = {}
    for name, (T, d) in {"Hopkirk_10d_6C": (6.0, 10.0), "Nthai_28d_5p5C": (5.5, 28.0)}.items():
        fs, fz = [], []
        for p, E in G.draws():
            try:
                f, firm = end_of_hold(p, E, T, d)
            except RuntimeError:
                continue
            fs.append(f)
            fz.append(firm)
        fs, fz = np.array(fs), np.array(fz)
        fc, firmc = end_of_hold(G.CP, G.CE, T, d)
        out[name] = dict(central_f_end=fc, central_firmness_end_N=firmc, n=len(fs),
                         f_end_quantiles_5_50_95=np.quantile(fs, [0.05, 0.5, 0.95]).tolist(),
                         firmness_end_quantiles_5_50_95=np.quantile(fz, [0.05, 0.5, 0.95]).tolist(),
                         share_ripe_at_transfer_firm_le_15N=float(np.mean(fz <= 15)),
                         share_f_above_0p9=float(np.mean(fs > 0.9)), f_start=0.24, firmness_start_N=64.3)
    (HERE / "results" / "diag_hold.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
