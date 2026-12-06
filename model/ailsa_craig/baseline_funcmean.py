"""Functional-mean baseline (2026-12-06), added after the research review "Ailsa Craig fixes after X4 rerun".

AI-written code (Claude). POST HOC: the review showed that the strongest cold predictor so far, the
"observed-noise bank" control in stage5_synth.py (0.765 vs mean curve 0.840 on the 5-lab set), is in cold start
the lab- and series-equal mean of each training series' log-linear interpolant on the 25 C-equivalent axis, held
flat beyond each series' window (averaging 100 copies with 5 % noise returns the series itself; bias ~0.001 log
units). It is therefore a BASELINE, not a method. It is added here without noise, so the cold bar becomes the
better of the kernel mean curve and this functional mean. This makes every comparison harder, never easier.

  Mean curve, functional (flat ends)           PRIMARY form: m(t) = sum_s w_s * interp(t, t25_s, log(y_s + 0.1)),
                                               np.interp holding each series flat outside its window.
  Mean curve, functional (covering series only) [sensitivity]
                                               ablation: at each t only series whose window covers t contribute
                                               (renormalised weights; flat ends only where no series covers t).
Weights: every training lab has equal total weight, and so does every series within a lab (as the mean curve).
Warm start: the same time + level shift fit as baseline_meancurve.warm (residual SD 0.3, priors 5 d and 1).
Output: results/ailsa_craig_fit/lolo_funcmean{suffix}_points.csv (same columns as other LOLO point files).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402

C = F.C_LOG
NAMES = {"flat": "Mean curve, functional (flat ends)",
         "cover": "Mean curve, functional (covering series only) [sensitivity]"}


def series_weights(train):
    labs = {}
    for s in train:
        labs.setdefault(s["lab"], []).append(s["id"])
    return np.array([1.0 / (len(labs) * len(labs[s["lab"]])) for s in train])


def build_functional(train, mode="flat"):
    w = series_weights(train)
    tt = [MC.t25(s) for s in train]
    zz = [np.log(s["y"] + C) for s in train]

    def m(t):
        t = np.atleast_1d(np.asarray(t, float))
        Z = np.array([np.interp(t, a, b) for a, b in zip(tt, zz)])           # series x times, flat ends
        if mode == "flat":
            return w @ Z / w.sum()
        cov = np.array([(t >= a.min()) & (t <= a.max()) for a in tt], float)
        W = w[:, None] * cov
        den = W.sum(0)
        return np.where(den > 0, (W * Z).sum(0) / np.where(den > 0, den, 1.0), w @ Z / w.sum())
    return m


def main():
    series = F.load_series(F.DEV_SERIES)
    pts = []
    for held in sorted({s["lab"] for s in series}):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        for mode, name in NAMES.items():
            m = build_functional(train, mode)
            sd_ = E.labw_rms(train, [np.exp(m(MC.t25(s_))) - C for s_ in train])
            for ser in test:
                cold = np.exp(m(MC.t25(ser))) - C
                w2 = MC.warm(m, ser) if len(ser["y"]) >= 3 else None
                w3 = MC.warm(m, ser, k_fit=3) if len(ser["y"]) >= 4 else None
                for j in range(len(ser["y"])):
                    cr, pit = E.crps_pit(np.log(ser["y"][j] + C), np.log(cold[j] + C), sd_, 1.0)
                    pts.append({"Held-out lab": held, "Series": ser["id"], "Model": name, "Index": j,
                                "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                                "Cold pred": float(cold[j]),
                                "Warm pred": float(w2[j]) if w2 is not None else np.nan,
                                "Warm3 pred": float(w3[j]) if w3 is not None else np.nan,
                                "Cold CRPS": cr, "Cold PIT": pit})
    df = pd.DataFrame(pts)
    df.to_csv(F.OUT / f"lolo_funcmean{F.RUN_SUFFIX}_points.csv", index=False)
    print(df.groupby("Model").size())


if __name__ == "__main__":
    main()
