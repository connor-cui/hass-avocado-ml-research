"""Critique fix 13 (2026-12-03): population mean-curve baseline for leave-one-lab-out.

Cold start: a lab-weighted Nadaraya-Watson mean of log(y + 0.1) over 25 C-equivalent days
(t25 = t * 2**((T - 25)/10), the same Q10 = 2 axis as the template), built from the 7 training labs
only. Every training lab has equal total weight, and so does every series within a lab.
Warm start: the same curve, shifted in time and level to the first 2 points. This mirrors the
template's warm fit (residual scale 0.3, time-shift prior SD 5 d, level prior SD 1).

Bandwidth: h = 2 d is PRIMARY. It is the middle of the three values the critique tried after
seeing results (1, 2, 4 d), so it is fixed here without further tuning. h = 1 and h = 4 are
reported as sensitivities only.

Output: results/ailsa_craig_fit/lolo_meancurve_points.csv, in the same format as lolo_<tag>_points.csv.
No mechanistic refit is needed: the baseline uses the observed training data only.
AI-written code (Claude), 2026-12-03.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402

C = F.C_LOG
PRIMARY_H = 2.0
SENS_H = (1.0, 4.0)


def t25(ser):
    return ser["t"] * 2 ** ((ser["temp"] - 25) / 10)


def build_curve(train, h):
    """Return m(t) = lab-weighted kernel mean of log(y + C) at 25 C-equivalent day t."""
    labs = {}
    for s in train:
        labs.setdefault(s["lab"], []).append(s)
    tt, zz, ww = [], [], []
    for lab, sers in labs.items():
        for s in sers:
            n = len(s["y"])
            tt.append(t25(s)); zz.append(np.log(s["y"] + C))
            ww.append(np.full(n, 1.0 / (len(labs) * len(sers) * n)))
    tt, zz, ww = map(np.concatenate, (tt, zz, ww))

    def m(t):
        t = np.atleast_1d(np.asarray(t, float))
        k = ww[None, :] * np.exp(-0.5 * ((t[:, None] - tt[None, :]) / h) ** 2)
        den = k.sum(1)
        out = (k * zz[None, :]).sum(1) / np.where(den > 1e-300, den, 1.0)
        near = zz[np.argmin(np.abs(t[:, None] - tt[None, :]), axis=1)]   # far outside the data
        return np.where(den > 1e-300, out, near)
    return m


def warm(m, ser, k_fit=2, sd_mult=1.0):
    t, y = t25(ser), ser["y"]

    def res(q):
        z = m(t[:k_fit] - q[0]) + q[1]
        return np.r_[(np.log(y[:k_fit] + C) - z) / 0.3, q[0] / (5.0 * sd_mult), q[1] / (1.0 * sd_mult)]
    r = least_squares(res, [0.0, 0.0])
    return np.exp(m(t - r.x[0]) + r.x[1]) - C


def main():
    """2026-12-04 additions (fixes 15/16): a k = 3 warm start, cold CRPS/PIT under a Gaussian on the log
    scale whose SD is the curve's lab-weighted residual RMS on the training labs, and peak metrics."""
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    pts, rows = [], []
    for held in labs:
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        for h in (PRIMARY_H, *SENS_H):
            m = build_curve(train, h)
            sd_ = E.labw_rms(train, [np.exp(m(t25(s_))) - C for s_ in train])
            name = f"Mean curve (h={h:g} d)" + ("" if h == PRIMARY_H else " [sensitivity]")
            for ser in test:
                cold = np.exp(m(t25(ser))) - C
                w = warm(m, ser) if len(ser["y"]) >= 3 else None
                w3 = warm(m, ser, k_fit=3) if len(ser["y"]) >= 4 else None
                tt = np.linspace(0, ser["t"].max() + 2.0, 300)
                rows.append({"Held-out lab": held, "Series": ser["id"], "Model": name, "Pred SD (log)": sd_,
                             **E.peak_metrics(ser, lambda u: np.exp(m(t25({**ser, "t": u}))) - C, tt)})
                for j in range(len(ser["y"])):
                    cr, pit = E.crps_pit(np.log(ser["y"][j] + C), np.log(cold[j] + C), sd_, 1.0)
                    pts.append({"Held-out lab": held, "Series": ser["id"], "Model": name, "Index": j,
                                "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                                "Cold pred": float(cold[j]),
                                "Warm pred": float(w[j]) if w is not None else np.nan,
                                "Warm3 pred": float(w3[j]) if w3 is not None else np.nan,
                                "Cold CRPS": cr, "Cold PIT": pit})
    df = pd.DataFrame(pts)
    df.to_csv(F.OUT / f"lolo_meancurve{F.RUN_SUFFIX}_points.csv", index=False)
    pd.DataFrame(rows).to_csv(F.OUT / f"lolo_meancurve{F.RUN_SUFFIX}_scores.csv", index=False)
    print(df.groupby("Model").size())


if __name__ == "__main__":
    main()
