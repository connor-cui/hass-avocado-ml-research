"""Stage 5a (2026-12-04, exploratory): empirical-Bayes warm-start priors for every warm-start method.

Why: with 2 known points and 2 free parameters per series, warm-start predictions are decided largely by
the priors. The hand-set prior SDs (template: 5 d and 1 log unit, residual 0.3; mean curve: the same;
Gwanpua: lab-scale SD 0.6) favour some methods by accident: halving the template's SDs moved its warm
error from 0.56 to 0.39. Here every warm-start hyperparameter is estimated from the training fold only:
- prior centre: lab-weighted mean of the per-series parameter in the series' start-stage group
  (group used only with >= 3 training series from >= 2 labs, else all training series);
- prior SD: lab-weighted SD of that parameter over the same series (floor 0.5 after the critique; was 0.1);
- residual SD: the method's own lab-weighted residual RMS on its training fits.
The same rule is applied to all three methods, so none gets hand-tuned priors.

Inputs: saved fold fits from evaluate_ac.py lolo (lolo_<tag>_fold_*.csv), so the mechanistic model is
not refitted. Output: results/ailsa_craig_fit/lolo_eb_<tag>_points.csv (warm k = 2 and k = 3 only).
AI-written code (Claude), 2026-12-04.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402

C = F.C_LOG
OUT = F.OUT
# Critique fix (2026-12-04, reviewer A): the hyperparameters came partly from unidentified per-series fits
# (e.g. CAN09-RRH, 3 declining points, peak time -8 d), and the 0.1 SD floor let them dominate. Now series
# with fewer than MIN_N points are left out of the hyperparameter estimates, and the SD floor is 0.5 (the
# floor used by Gwanpua v2's empirical prior).
SD_FLOOR = 0.5
MIN_N = 4


def groups_for(train, values):
    """Per start-stage group: (values, lab-equal weights), same eligibility rule as evaluate_ac.gap_groups,
    using only training series with at least MIN_N points."""
    keep = [i for i, s in enumerate(train) if len(s["y"]) >= MIN_N]
    return E.gap_groups([train[i] for i in keep], [values[i] for i in keep])


def centre_sd(groups, sid):
    v, w = E.pick_group(groups, sid)
    return E.weighted_mean_sd(v, w, floor=SD_FLOOR)


def lab_rms(train, resid_by_series):
    per = {}
    for s, r in zip(train, resid_by_series):
        per.setdefault(s["lab"], []).append(np.mean(np.asarray(r) ** 2))
    return float(np.sqrt(np.mean([np.mean(v) for v in per.values()])))


# ---------------------------------------------------------------------------------------- template
def template_eb(train):
    tp = E.fit_template(train)
    ids = [s["id"] for s in train]
    mu = np.array([tp["mu"][i] for i in ids]); la = np.array([tp["loga"][i] for i in ids])
    res = []
    for s in train:
        t = s["t"] * 2 ** ((s["temp"] - 25) / 10)
        yh = E.template(t, tp["mu"][s["id"]], np.exp(tp["loga"][s["id"]]), tp["sr"], tp["sf"], tp["b"])
        res.append(np.log(s["y"] + C) - np.log(yh + C))
    return tp, groups_for(train, mu), groups_for(train, la), lab_rms(train, res)


def template_warm_eb(tp, gmu, gla, sres, ser, k_fit):
    t = ser["t"] * 2 ** ((ser["temp"] - 25) / 10)
    y = ser["y"]
    m0, s0 = centre_sd(gmu, ser["id"]); a0, sa = centre_sd(gla, ser["id"])

    def res(q):
        yh = E.template(t[:k_fit], q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])
        return np.r_[(np.log(y[:k_fit] + C) - np.log(yh + C)) / sres, (q[0] - m0) / s0, (q[1] - a0) / sa]
    r = least_squares(res, [m0, a0])
    return E.template(t, r.x[0], np.exp(r.x[1]), tp["sr"], tp["sf"], tp["b"])


# ---------------------------------------------------------------------------------------- mean curve
def meancurve_eb(train, h=MC.PRIMARY_H):
    m = MC.build_curve(train, h)
    sh, lv, res = [], [], []
    for s in train:                                  # weakly penalised full-series shift/level fits
        t, z = MC.t25(s), np.log(s["y"] + C)
        r = least_squares(lambda q: np.r_[z - (m(t - q[0]) + q[1]), q[0] / 20.0, q[1] / 5.0], [0.0, 0.0])
        sh.append(r.x[0]); lv.append(r.x[1]); res.append(z - (m(t - r.x[0]) + r.x[1]))
    return m, groups_for(train, np.array(sh)), groups_for(train, np.array(lv)), lab_rms(train, res)


def meancurve_warm_eb(m, gsh, glv, sres, ser, k_fit):
    t, y = MC.t25(ser), ser["y"]
    q0, sq = centre_sd(gsh, ser["id"]); l0, sl = centre_sd(glv, ser["id"])

    def res(q):
        return np.r_[(np.log(y[:k_fit] + C) - (m(t[:k_fit] - q[0]) + q[1])) / sres, (q[0] - q0) / sq,
                     (q[1] - l0) / sl]
    r = least_squares(res, [q0, l0])
    return np.exp(m(t - r.x[0]) + r.x[1]) - C


# ---------------------------------------------------------------------------------------- Gwanpua
def mech_warm_eb(prob, shared, ser, mu_g, sd_g, sd_s, k_fit):
    """As evaluate_ac.mech_warm_emp, but the lab-scale prior SD is the fold's between-lab SD (sd_s)."""
    t, y = ser["t"], ser["y"]
    lf = E._logit_floor(prob, shared, ser["temp"], eps=0.0)
    # Critique fix (2026-12-05, reviewer A): with no take-off threshold the 0.02 gap floor would force f0 >= 0.5;
    # use the full logit range instead, as evaluate_ac.mech_warm_emp does.
    g_lo = 0.02 if lf > -8 else -8.0
    lf = lf if lf > -8 else 0.0
    g_hi = max(6.0 - lf, 0.1)

    def res(q):
        try:
            yh = prob.predict(shared, float(expit(lf + q[0])), q[1], ser, times=t[:k_fit])
        except (RuntimeError, ValueError):
            return np.full(k_fit + 2, 50.0)
        return np.r_[(np.log(y[:k_fit] + C) - np.log(yh + C)) / prob.sigma, (q[0] - mu_g) / sd_g, q[1] / sd_s]
    best = None
    for g0 in sorted({0.05, mu_g, mu_g + 1.0, mu_g + 2.5}):
        g0 = float(np.clip(g0, g_lo + 0.01, g_hi - 0.01))
        r = least_squares(res, [g0, 0.0], bounds=([g_lo, -3], [g_hi, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(shared, float(expit(lf + best.x[0])), best.x[1], ser)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="qss_k15_lw" + F.RUN_SUFFIX)
    a = ap.parse_args()
    meta = json.loads((OUT / f"fit_{a.tag}.json").read_text())
    fp = pd.read_csv(OUT / f"lolo_{a.tag}_fold_parameters.csv").set_index("Held-out lab")
    ff = pd.read_csv(OUT / f"lolo_{a.tag}_fold_f0.csv")
    fs = pd.read_csv(OUT / f"lolo_{a.tag}_fold_lab_scales.csv")
    series = F.load_series(F.DEV_SERIES)
    pts, hyper = [], []
    for held in sorted(fp.index):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        prob = E.problem_from_meta(train, meta)
        prob.sigma = float(fp.loc[held, "Fold sigma"])
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        g = ff[ff["Held-out lab"] == held].set_index("Series")
        gaps = [float(g.loc[s["id"], "gap"]) for s in train]
        ggroups = groups_for(train, gaps)
        ls = np.log(fs[fs["Held-out lab"] == held]["Scale"].to_numpy())
        sd_s = float(max(SD_FLOOR, np.sqrt(np.mean(ls ** 2))))
        tp, gmu, gla, tres = template_eb(train)
        m, gsh, glv, mres = meancurve_eb(train)
        hyper.append({"Held-out lab": held, "Gwanpua lab-scale SD": sd_s, "Gwanpua residual SD": prob.sigma,
                      "Template residual SD": tres, "Mean-curve residual SD": mres})
        for ser in test:
            n = len(ser["y"])
            mu_g, sd_g = E.weighted_mean_sd(*E.pick_group(ggroups, ser["id"]), floor=SD_FLOOR)
            preds = {}
            for k_fit in (2, 3):
                if n < k_fit + 1:
                    continue
                preds.setdefault("Gwanpua v2 (EB priors)", {})[k_fit] = mech_warm_eb(
                    prob, shared, ser, mu_g, sd_g, sd_s, k_fit)
                preds.setdefault("Template (EB priors)", {})[k_fit] = template_warm_eb(tp, gmu, gla, tres, ser, k_fit)
                preds.setdefault("Mean curve h=2 d (EB priors)", {})[k_fit] = meancurve_warm_eb(
                    m, gsh, glv, mres, ser, k_fit)
            for model, d in preds.items():
                for j in range(n):
                    pts.append({"Held-out lab": held, "Series": ser["id"], "Model": model, "Index": j,
                                "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                                "Cold pred": np.nan,
                                "Warm pred": float(d[2][j]) if 2 in d else np.nan,
                                "Warm3 pred": float(d[3][j]) if 3 in d else np.nan})
    df = pd.DataFrame(pts)
    df.to_csv(OUT / f"lolo_eb_{a.tag}_points.csv", index=False)
    pd.DataFrame(hyper).round(4).to_csv(OUT / f"lolo_eb_{a.tag}_hyperparameters.csv", index=False)
    print(pd.DataFrame(hyper).round(3).to_string(index=False))
    print(df.groupby("Model").size())


if __name__ == "__main__":
    main()
