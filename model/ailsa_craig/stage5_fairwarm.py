"""Stage 5 (2026-12-06, exploratory, post hoc): warm start with ONE prior rule for every method.

Code-audit item 7 ("Ailsa Craig fixes after X4 rerun", warm fairness). In stage5_cv the three warm methods got
different treatment: one SD floor of 0.5 on three different scales (logit gap, template days, log level), so the
Gwanpua gap prior was always the floor; a hand-set level prior (Gwanpua lab scale SD 0.6, template / mean curve
1 log unit, timing 5 d); a fixed template / mean-curve residual SD of 0.3 against the Gwanpua fold sigma; and a
template fitted per series while the Gwanpua fit is lab-weighted. Here every method uses the same rule:
  * two warm parameters per method: timing (Gwanpua gap above the P = 0 reference; template peak day mu;
    mean-curve shift, all in the method's own units) and level (Gwanpua lab log scale; template log a;
    mean-curve log offset);
  * prior centre and SD = lab-weighted mean and SD of that parameter's fitted values on the training labs
    (timing: by start-stage group with the gap_groups rule; level: all training series), no fixed floor; the
    timing SD is floored at half the all-series SD of the same parameter (a floor on its own scale);
  * residual SD in the warm fit = the method's own lab-weighted residual RMS on its training fit;
  * the template is fitted with lab-equal weights (evaluate_ac.fit_template(lab_weighted=True));
  * one multiplier lambda on both prior SDs, chosen by inner leave-one-lab-out (warm k = 2), as in stage5_cv.
Stated approximation (unchanged from stage5_cv): Gwanpua inner folds reuse the outer fold's shared kinetics,
gaps and lab scales (no ODE refit), a small leak that favours Gwanpua. Template and mean curve are refitted in
every inner fold. Outputs: lolo_fairwarm{sfx}_points.csv, _chosen_lambda.csv, _priors.csv, and
stage5_fairwarm{sfx}_per_lab.csv / _decisions.csv (fair vs old, and against the hardest warm baseline).
AI-written code (Claude), 2026-12-06. Label: post hoc evaluation change (after results were seen).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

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
from model.ailsa_craig import stage4_ml as S  # noqa: E402
from model.ailsa_craig import effect_report as R  # noqa: E402

C = F.C_LOG
OUT = F.OUT
SFX = F.RUN_SUFFIX
TAG = "qss_k15_lw" + SFX
# v2 (2026-12-06, critique A of v1): robust priors (lab-weighted median and 1.4826 x MAD, because unregularised
# per-series template / mean-curve fits on 3-point series give wild values, e.g. CAN09-RRH template mu -4.9 d);
# Gwanpua level prior centred at 0 (the fit's own sum-to-zero convention; the inner-fold mean of the other labs'
# scales points away from the inner held-out lab); the same starts (centre, centre +/- 1 prior SD) and finite
# bounds for every method; lambda grid extended down to 1/128 (v1 hit the lower edge). Outputs *_fairwarm_v2*.
V2 = "--v2" in sys.argv
LAMBDAS = ((0.0078125, 0.015625) if V2 else ()) + (0.03125, 0.0625, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
FWN = "fairwarm_v2" if V2 else "fairwarm"
NAMES = ["Gwanpua v2 (fair prior)", "Template (fair prior)", "Mean curve h=2 d (fair prior)"]
OLD = {"Gwanpua v2 (fair prior)": "Gwanpua v2 (CV prior strength)",
       "Template (fair prior)": "Template (CV prior strength)",
       "Mean curve h=2 d (fair prior)": "Mean curve h=2 d (CV prior strength)"}


def _wmedian(v, w):
    o = np.argsort(v)
    cw = np.cumsum(np.asarray(w)[o]) / np.sum(w)
    return float(np.asarray(v)[o][np.searchsorted(cw, 0.5)])


def _centre_spread(v, w):
    """v1: lab-weighted mean and SD; v2: lab-weighted median and 1.4826 x lab-weighted MAD."""
    v, w = np.asarray(v, float), np.asarray(w, float)
    if not V2:
        return E.weighted_mean_sd(v, w, floor=0.0)
    m = _wmedian(v, w)
    return m, 1.4826 * _wmedian(np.abs(v - m), w)


def prior(train, values, by_stage):
    """Lab-weighted centre and SD; timing by stage group (gap_groups rule), level over all training series."""
    v = np.asarray(values, float)
    groups = E.gap_groups(train, list(v))
    if "all" in groups:
        m_all, s_all = _centre_spread(*groups["all"])
    else:                                          # too few series / labs: unweighted fallback
        m_all, s_all = float(np.mean(v)), float(np.std(v))
    out = {}
    for s in train:
        sid = s["id"]
        if by_stage and E.STAGE.get(sid) in groups:
            m, sd = _centre_spread(*groups[E.STAGE.get(sid)])
            sd = max(sd, 0.5 * s_all)
        else:
            m, sd = m_all, s_all
        out[E.STAGE.get(sid)] = (m, max(sd, 1e-3))
    return out, (m_all, max(s_all, 1e-3))


def lab_rms(train, preds):
    return E.labw_rms(train, preds)


def _ls_best(res, starts, lo, hi):
    best = None
    for x0 in starts:
        x0 = np.clip(np.asarray(x0, float), np.asarray(lo) + 1e-6, np.asarray(hi) - 1e-6)
        r = least_squares(res, x0, bounds=(lo, hi))
        if best is None or r.cost < best.cost:
            best = r
    return best.x


class FairMethods:
    """All three warm predictors for one training set, under the same prior rule."""

    def __init__(self, train, prob, shared, gap_by_id, logscale_by_lab, f0_by_id):
        self.train, self.prob, self.shared = train, prob, shared
        ids = [s["id"] for s in train]
        # --- Gwanpua v2: fold gaps and lab log scales (outer fold fit), residual RMS of that fit
        g_t = [gap_by_id[i] for i in ids]
        g_l = [logscale_by_lab[s["lab"]] for s in train]
        g_pred = [prob.predict(shared, f0_by_id[s["id"]], logscale_by_lab[s["lab"]], s) for s in train]
        # --- template, lab-weighted fit
        self.tp = E.fit_template(train, lab_weighted=True)
        t_t = [self.tp["mu"][i] for i in ids]
        t_l = [self.tp["loga"][i] for i in ids]
        t_pred = [E.template(MC.t25(s), self.tp["mu"][s["id"]], np.exp(self.tp["loga"][s["id"]]),
                             self.tp["sr"], self.tp["sf"], self.tp["b"]) for s in train]
        # --- mean curve h = 2 d, per-series shift / offset fitted without a prior
        self.m = MC.build_curve(train, MC.PRIMARY_H)
        m_t, m_l, m_pred = [], [], []
        for s in train:
            t, z = MC.t25(s), np.log(s["y"] + C)
            q = _ls_best(lambda q: z - (self.m(t - q[0]) + q[1]), [[0.0, 0.0], [-3.0, 0.0], [3.0, 0.0]],
                         [-20.0, -10.0], [20.0, 10.0])
            m_t.append(q[0]); m_l.append(q[1]); m_pred.append(np.exp(self.m(t - q[0]) + q[1]) - C)
        self.p = {}
        for name, vt, vl, pr in ((NAMES[0], g_t, g_l, g_pred), (NAMES[1], t_t, t_l, t_pred),
                                 (NAMES[2], m_t, m_l, m_pred)):
            by_stage, all_t = prior(train, vt, True)
            _, lev = prior(train, vl, False)
            if V2 and name == NAMES[0]:
                lev = (0.0, lev[1])
            self.p[name] = {"timing": by_stage, "timing_all": all_t, "level": lev, "sd_res": lab_rms(train, pr)}

    def priors(self, name, sid):
        p = self.p[name]
        mt, st = p["timing"].get(E.STAGE.get(sid), p["timing_all"])
        ml, sl = p["level"]
        return mt, st, ml, sl, p["sd_res"]

    def predict(self, name, ser, k, lam):
        if len(ser["y"]) < k + 1:
            return None
        mt, st, ml, sl, sr = self.priors(name, ser["id"])
        y = ser["y"]
        if name == NAMES[0]:
            prob, sh = self.prob, self.shared
            lf, g_lo, g_hi = E.warm_gap_bounds(prob, sh, ser["temp"])

            def res(q):
                try:
                    yh = prob.predict(sh, float(expit(lf + q[0])), q[1], ser, times=ser["t"][:k])
                except (RuntimeError, ValueError):
                    return np.full(k + 2, 50.0)
                return np.r_[(np.log(y[:k] + C) - np.log(yh + C)) / sr, (q[0] - mt) / (st * lam),
                             (q[1] - ml) / (sl * lam)]
            starts = ([[mt, ml], [mt - st, ml], [mt + st, ml]] if V2 else
                      [[g, ml] for g in sorted({0.05, mt, mt + 1.0, mt + 2.5})])
            q = _ls_best(res, starts, [g_lo, -3.0], [g_hi, 3.0])
            return prob.predict(sh, float(expit(lf + q[0])), q[1], ser)
        t = MC.t25(ser)
        if name == NAMES[1]:
            tp = self.tp

            def res(q):
                yh = E.template(t[:k], q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])
                return np.r_[(np.log(y[:k] + C) - np.log(yh + C)) / sr, (q[0] - mt) / (st * lam),
                             (q[1] - ml) / (sl * lam)]
            q = (_ls_best(res, [[mt, ml], [mt - st, ml], [mt + st, ml]], [mt - 20.0, ml - 5.0], [mt + 20.0, ml + 5.0])
                 if V2 else least_squares(res, [mt, ml]).x)
            return E.template(t, q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])

        def res(q):
            return np.r_[(np.log(y[:k] + C) - (self.m(t[:k] - q[0]) + q[1])) / sr, (q[0] - mt) / (st * lam),
                         (q[1] - ml) / (sl * lam)]
        q = _ls_best(res, [[mt, ml], [mt - st, ml], [mt + st, ml]] if V2 else [[mt, ml], [mt - 3.0, ml], [mt + 3.0, ml]],
                     [-20.0, -10.0], [20.0, 10.0])
        return np.exp(self.m(t - q[0]) + q[1]) - C


def _read(path):
    S.require(path)
    return pd.read_csv(path)


def lab_err(series, preds, start=2):
    per = {}
    for s, yh in zip(series, preds):
        if yh is None:
            continue
        e = np.sqrt(np.mean((np.log(s["y"][start:] + C) - np.log(np.clip(yh[start:], 0, None) + C)) ** 2))
        per.setdefault(s["lab"], []).append(e)
    return float(np.mean([np.mean(v) for v in per.values()])) if per else np.nan


def run_lolo():
    meta = json.loads((OUT / f"fit_{TAG}.json").read_text())
    fp = _read(OUT / f"lolo_{TAG}_fold_parameters.csv").set_index("Held-out lab")
    ff = _read(OUT / f"lolo_{TAG}_fold_f0.csv")
    fs = _read(OUT / f"lolo_{TAG}_fold_lab_scales.csv")
    series = F.load_series(F.DEV_SERIES)
    pts, chosen, pri = [], [], []
    for held in sorted(fp.index):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        prob = E.problem_from_meta(train, meta)
        prob.sigma = float(fp.loc[held, "Fold sigma"])
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        fold = ff[ff["Held-out lab"] == held].set_index("Series")
        gaps, f0s = fold["gap"].to_dict(), fold["f0"].to_dict()
        lsc = {r.Lab: float(np.log(r.Scale)) for r in fs[fs["Held-out lab"] == held].itertuples()}
        inner_err = {n: {lam: [] for lam in LAMBDAS} for n in NAMES}
        for inner in sorted({s["lab"] for s in train}):
            itr = [s for s in train if s["lab"] != inner]
            ite = [s for s in train if s["lab"] == inner]
            meth = FairMethods(itr, prob, shared, gaps, lsc, f0s)
            for n in NAMES:
                for lam in LAMBDAS:
                    inner_err[n][lam].append(lab_err(ite, [meth.predict(n, s, 2, lam) for s in ite]))
        meth = FairMethods(train, prob, shared, gaps, lsc, f0s)
        row = {"Held-out lab": held}
        for n in NAMES:
            means = {lam: np.nanmean(v) for lam, v in inner_err[n].items()}
            lam = min(means, key=means.get)
            row[n] = lam
            row[n + " at grid edge"] = lam in (LAMBDAS[0], LAMBDAS[-1])
            for ser in test:
                mt, st, ml, sl, sr = meth.priors(n, ser["id"])
                pri.append({"Held-out lab": held, "Series": ser["id"], "Model": n, "Timing centre": mt,
                            "Timing SD": st, "Level centre": ml, "Level SD": sl, "Residual SD": sr, "Lambda": lam})
                w2, w3 = meth.predict(n, ser, 2, lam), meth.predict(n, ser, 3, lam)
                for j in range(len(ser["y"])):
                    pts.append({"Held-out lab": held, "Series": ser["id"], "Model": n, "Index": j,
                                "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                                "Cold pred": np.nan, "Warm pred": float(w2[j]) if w2 is not None else np.nan,
                                "Warm3 pred": float(w3[j]) if w3 is not None else np.nan})
        chosen.append(row)
        print(row, flush=True)
    pts = pd.DataFrame(pts)
    pts.to_csv(OUT / f"lolo_{FWN}{SFX}_points.csv", index=False)
    pd.DataFrame(chosen).to_csv(OUT / f"lolo_{FWN}{SFX}_chosen_lambda.csv", index=False)
    pd.DataFrame(pri).to_csv(OUT / f"lolo_{FWN}{SFX}_priors.csv", index=False)
    return pts


def report(pts):
    old = _read(OUT / f"lolo_cvprior_{TAG}_points.csv")
    tabs = {}
    for kind, col, start in (("warm k=2", "Warm pred", 2), ("warm k=3", "Warm3 pred", 3)):
        t = {}
        for n in NAMES:
            t[n] = S.lab_scores(pts[pts["Model"] == n], col, start=start)
            t[OLD[n]] = S.lab_scores(old[old["Model"] == OLD[n]], col, start=start)
        tabs[kind] = pd.DataFrame(t)
    per_lab = pd.concat({k: v for k, v in tabs.items()}, names=["Task", "Held-out lab"])
    per_lab.to_csv(OUT / f"stage5_{FWN}{SFX}_per_lab.csv")
    rows = []
    for kind, tab in tabs.items():
        bases = [c for c in tab.columns if c.startswith(("Template", "Mean curve"))]
        hard = min(bases, key=lambda c: tab[c].mean())
        comps = [(OLD[n], n, "fair vs old prior rule (same method)") for n in NAMES]
        comps += [(NAMES[1], NAMES[0], "Gwanpua v2 vs template, both under the same (fair) rule"),
                  (NAMES[2], NAMES[0], "Gwanpua v2 vs mean curve, both under the same (fair) rule"),
                  (hard, NAMES[0], "Gwanpua v2 (fair) vs hardest warm baseline")]
        if hard != "Template (CV prior strength)":
            comps += [("Template (CV prior strength)", NAMES[0], "Gwanpua v2 (fair) vs the earlier warm bar")]
        for base, cand, what in comps:
            d = S.decide(tab[base], tab[cand], f"{cand} vs {base}", n_boot=500)
            e = R.compare(tab[base], tab[cand])
            rows.append({"Task": kind, "What": what, "Hardest baseline": hard,
                         **{k: v for k, v in d.items() if not k.startswith("_")},
                         "Bayesian verdict": e["Bayesian verdict"], "P(better on a new lab)": e["P(better on a new lab)"],
                         "P(worse on a new lab)": e["P(worse on a new lab)"]})
    dec = pd.DataFrame(rows)
    dec.to_csv(OUT / f"stage5_{FWN}{SFX}_decisions.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(per_lab.groupby(level=0).mean().T.round(3))
        print(dec[["Task", "What", "Parent mean", "Child mean", "Labs improved", "Verdict",
                   "Bayesian verdict"]].to_string(index=False))


if __name__ == "__main__":
    if "--report-only" in sys.argv:
        report(_read(OUT / f"lolo_{FWN}{SFX}_points.csv"))
    else:
        report(run_lolo())
