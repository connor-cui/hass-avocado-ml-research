"""Exploratory, development-only cold baseline: time-aligned mean curve (2026-12-06; logged before running).

AI-written code (Claude). Motivation (post-test-A research review, reports/Ailsa Craig gaps after test A.md,
future-work task (a)4): the plain mean curves may lose shape skill because averaging curves whose peaks fall on
different days flattens the mean. This baseline aligns curves before averaging:
  1. For each training series, its peak day tp = the 25 C-equivalent day (Q10 = 2 axis, as for the other mean
     curves) of its largest observed value (argmax; fixed rule, also when the peak is the first or last point).
  2. m_rel(tau) = lab-weighted Nadaraya-Watson mean of log(y + 0.1) on tau = t25 - tp, bandwidth h = 2 d
     (the primary bandwidth of the existing mean curve; not tuned).
  3. Cold forecast for a held-out series: m_rel(t25 - tp_hat), where tp_hat = median tp over training series in
     the held-out series' start-stage group (evaluate_ac.STAGE; all training series when the group is empty).
Scored by leave-one-lab-out on the development shape score only (centred log RMSE per series, mean per lab, mean
over labs), the definition used for the saved development shape scores. Reads development series only (no test-A
data). One variant, no tuning. Output: results/ailsa_craig_fit/aligned_meancurve{sfx}_points.csv and
aligned_meancurve{sfx}_shape.csv. Select the development set with AC_DEV_SET as for fit_ac.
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

C, H = F.C_LOG, 2.0


def peak_day(s):
    return float(MC.t25(s)[int(np.argmax(s["y"]))])


def build_aligned(train, h=H):
    shifted = [{**s, "t": s["t"] - peak_day(s) / 2 ** ((s["temp"] - 25) / 10)} for s in train]
    # t25 of the shifted copy = t25 - tp, because t25 is linear in t for a fixed temperature
    return MC.build_curve(shifted, h)


STAGE_RULE = "v1"


def wmedian(v, w):
    o = np.argsort(v)
    v, w = np.asarray(v, float)[o], np.asarray(w, float)[o]
    c = np.cumsum(w) / w.sum()
    i = int(np.searchsorted(c, 0.5))
    return float(v[i]) if not np.isclose(c[i], 0.5) else float((v[i] + v[i + 1]) / 2)


def tp_hat(train, sid):
    """v1: median peak day of the same start-stage group (any size), else of all training series.
    Repair 12-07 (critique F1), rules shared with baseline_sitar.stage_pool: 'gwanpua' = the group only with
    >= 3 training series from >= 2 labs, lab-weighted median, else all training series lab-weighted;
    'nostage' = all training series, lab-weighted median."""
    g = E.STAGE.get(sid)
    if STAGE_RULE == "v1":
        days = [peak_day(s) for s in train if g is not None and E.STAGE.get(s["id"]) == g]
        return float(np.median(days if days else [peak_day(s) for s in train]))
    grp = [s for s in train if g is not None and E.STAGE.get(s["id"]) == g]
    sel = grp if (STAGE_RULE == "gwanpua" and len(grp) >= 3 and len({s["lab"] for s in grp}) >= 2) else train
    labs = [s["lab"] for s in sel]
    return wmedian([peak_day(s) for s in sel], [1.0 / labs.count(lab) for lab in labs])


def shape(y, pred):
    z, zc = np.log(y + C), np.log(np.clip(pred, 0, None) + C)
    return float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))


def main():
    global STAGE_RULE
    if "--stage-rule" in sys.argv:
        STAGE_RULE = sys.argv[sys.argv.index("--stage-rule") + 1]
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    pts, per = [], []
    for held in labs:
        train = [s for s in series if s["lab"] != held]
        m = build_aligned(train)
        for ser in [s for s in series if s["lab"] == held]:
            tp = tp_hat(train, ser["id"])
            cold = np.exp(m(MC.t25(ser) - tp)) - C
            per.append({"Held-out lab": held, "Series": ser["id"], "Stage": E.STAGE.get(ser["id"], "?"),
                        "Predicted peak t25 (d)": tp, "Observed peak t25 (d)": peak_day(ser),
                        "Shape score": shape(ser["y"], cold) if len(ser["y"]) > 1 else np.nan})
            pts += [{"Held-out lab": held, "Series": ser["id"], "Model": "Aligned mean curve (h=2 d)", "Index": j,
                     "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                     "Cold pred": float(cold[j])} for j in range(len(ser["y"]))]
    sfx = F.RUN_SUFFIX + {"v1": "", "gwanpua": "_stagerule", "nostage": "_nostage"}[STAGE_RULE]
    pd.DataFrame(pts).to_csv(F.OUT / f"aligned_meancurve{sfx}_points.csv", index=False)
    per = pd.DataFrame(per)
    per.to_csv(F.OUT / f"aligned_meancurve{sfx}_shape.csv", index=False)
    lab = per.groupby("Held-out lab")["Shape score"].mean()
    with pd.option_context("display.width", 200):
        print(per.round(3).to_string(index=False))
        print(lab.round(3).to_string())
    print(f"DEV SET {F.DEV_SET_ID}: aligned mean curve development shape score = {lab.mean():.3f}")


if __name__ == "__main__":
    main()
