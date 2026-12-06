"""Ablation of the fair warm-prior rule (2026-12-06, exploratory, post hoc; critique B of stage5_fairwarm).

AI-written code (Claude). The fair rule changed four things at once for the template, and the template got much
worse (4-lab 0.464 -> 0.638, mostly MA16). Here each ingredient is switched on alone, starting from the
"Template (CV prior strength)" bar (median centres over all training series, SDs 5 d / 1 log unit, residual SD
0.3, per-series fit weights), with lambda chosen by inner LOLO as before:
  (a) empirical centres (lab-weighted, timing by start-stage group)
  (b) empirical SDs (lab-weighted, timing SD floored at half the all-series SD)
  (c) own residual SD (lab-weighted residual RMS of the template's training fit)
  (d) lab-weighted template fit
  (all) all four = "Template (fair prior)" in stage5_fairwarm
Second check: the fair rule with lambda fixed at 1 for all three methods (no lambda selection noise).
Outputs: stage5_fairwarm_ablation{sfx}_per_lab.csv (warm k = 2 and k = 3, mean per-lab log-RMSE per lab).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402
from model.ailsa_craig import stage4_ml as S  # noqa: E402
from model.ailsa_craig import stage5_fairwarm as FW  # noqa: E402

C, OUT, SFX, TAG = FW.C, FW.OUT, FW.SFX, FW.TAG
VARIANTS = {"CV template (bar)": set(), "(a) empirical centres": {"a"}, "(b) empirical SDs": {"b"},
            "(c) own residual SD": {"c"}, "(d) lab-weighted fit": {"d"}, "(all) fair template": {"a", "b", "c", "d"}}


class Templ:
    def __init__(self, train, flags):
        self.tp = E.fit_template(train, lab_weighted="d" in flags)
        ids = [s["id"] for s in train]
        mu = [self.tp["mu"][i] for i in ids]
        la = [self.tp["loga"][i] for i in ids]
        by_stage, all_t = FW.prior(train, mu, True)
        _, lev = FW.prior(train, la, False)
        med = (float(np.median(mu)), float(np.median(la)))
        pred = [E.template(MC.t25(s), self.tp["mu"][s["id"]], np.exp(self.tp["loga"][s["id"]]),
                           self.tp["sr"], self.tp["sf"], self.tp["b"]) for s in train]
        self.sr = FW.lab_rms(train, pred) if "c" in flags else 0.3
        self.flags, self.by_stage, self.all_t, self.lev, self.med = flags, by_stage, all_t, lev, med

    def predict(self, ser, k, lam):
        if len(ser["y"]) < k + 1:
            return None
        emp_t = self.by_stage.get(E.STAGE.get(ser["id"]), self.all_t)
        mt, ml = (emp_t[0], self.lev[0]) if "a" in self.flags else self.med
        st, sl = (emp_t[1], self.lev[1]) if "b" in self.flags else (5.0, 1.0)
        t, y, tp = MC.t25(ser), ser["y"], self.tp

        def res(q):
            yh = E.template(t[:k], q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])
            return np.r_[(np.log(y[:k] + C) - np.log(yh + C)) / self.sr, (q[0] - mt) / (st * lam),
                         (q[1] - ml) / (sl * lam)]
        q = least_squares(res, [mt, ml]).x
        return E.template(t, q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])


def main():
    meta = json.loads((OUT / f"fit_{TAG}.json").read_text())
    fp = FW._read(OUT / f"lolo_{TAG}_fold_parameters.csv").set_index("Held-out lab")
    ff = FW._read(OUT / f"lolo_{TAG}_fold_f0.csv")
    fs = FW._read(OUT / f"lolo_{TAG}_fold_lab_scales.csv")
    series = F.load_series(F.DEV_SERIES)
    pts, lams = [], []
    for held in sorted(fp.index):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        for name, flags in VARIANTS.items():
            err = {lam: [] for lam in FW.LAMBDAS}
            for inner in sorted({s["lab"] for s in train}):
                itr = [s for s in train if s["lab"] != inner]
                ite = [s for s in train if s["lab"] == inner]
                m = Templ(itr, flags)
                for lam in FW.LAMBDAS:
                    err[lam].append(FW.lab_err(ite, [m.predict(s, 2, lam) for s in ite]))
            lam = min(FW.LAMBDAS, key=lambda v: np.nanmean(err[v]))
            lams.append({"Held-out lab": held, "Variant": name, "Lambda": lam})
            m = Templ(train, flags)
            for ser in test:
                w2, w3 = m.predict(ser, 2, lam), m.predict(ser, 3, lam)
                pts += [{"Held-out lab": held, "Series": ser["id"], "Model": name, "Index": j, "y": float(ser["y"][j]),
                         "Warm pred": np.nan if w2 is None else float(w2[j]),
                         "Warm3 pred": np.nan if w3 is None else float(w3[j])} for j in range(len(ser["y"]))]
        # fair rule, lambda fixed at 1, all three methods
        prob = E.problem_from_meta(train, meta)
        prob.sigma = float(fp.loc[held, "Fold sigma"])
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        fold = ff[ff["Held-out lab"] == held].set_index("Series")
        lsc = {r.Lab: float(np.log(r.Scale)) for r in fs[fs["Held-out lab"] == held].itertuples()}
        meth = FW.FairMethods(train, prob, shared, fold["gap"].to_dict(), lsc, fold["f0"].to_dict())
        for n in FW.NAMES:
            for ser in test:
                w2, w3 = meth.predict(n, ser, 2, 1.0), meth.predict(n, ser, 3, 1.0)
                pts += [{"Held-out lab": held, "Series": ser["id"], "Model": n.replace("fair prior", "fair prior, lambda 1"),
                         "Index": j, "y": float(ser["y"][j]), "Warm pred": np.nan if w2 is None else float(w2[j]),
                         "Warm3 pred": np.nan if w3 is None else float(w3[j])} for j in range(len(ser["y"]))]
        print(held, "done", flush=True)
    pts = pd.DataFrame(pts)
    tabs = {}
    for kind, col, start in (("warm k=2", "Warm pred", 2), ("warm k=3", "Warm3 pred", 3)):
        tabs[kind] = pd.DataFrame({n: S.lab_scores(g, col, start=start) for n, g in pts.groupby("Model", sort=False)})
    per_lab = pd.concat(tabs, names=["Task", "Held-out lab"])
    per_lab.to_csv(OUT / f"stage5_fairwarm_ablation{SFX}_per_lab.csv")
    pd.DataFrame(lams).to_csv(OUT / f"stage5_fairwarm_ablation{SFX}_lambda.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(per_lab.round(3).T)
        print(per_lab.groupby(level=0).mean().T.round(3))


if __name__ == "__main__":
    main()
