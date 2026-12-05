"""Stage 5b (2026-12-04, exploratory): warm-start prior strength chosen by inner leave-one-lab-out.

Each warm-start method keeps its usual prior shape (centres from the training fold; template and mean
curve SDs 5 d / 1 log unit; Gwanpua gap SD from the training gaps and lab-scale SD 0.6), and one
multiplier lambda on all its prior SDs is chosen from LAMBDAS by inner leave-one-lab-out over the 7
training labs (warm k = 2 error, per-lab mean). The chosen lambda is then used for the held-out lab
(k = 2 and k = 3). The same rule is applied to all three methods.

Approximation (stated): for Gwanpua, the inner folds reuse the outer fold's shared kinetic parameters
(refitting the ODE 56 times is too costly); only the gap prior is rebuilt from the inner training labs.
The inner held-out lab therefore contributed to the shared parameters, a small leak that favours
Gwanpua slightly. Template and mean curve are fully refitted in every inner fold.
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

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402

C = F.C_LOG
OUT = F.OUT
LAMBDAS = (0.03125, 0.0625, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0)   # widened after 0.25 hit the edge


def lab_err(series, preds, start=2):
    per = {}
    for s, yh in zip(series, preds):
        if yh is None:
            continue
        e = np.sqrt(np.mean((np.log(s["y"][start:] + C) - np.log(np.clip(yh[start:], 0, None) + C)) ** 2))
        per.setdefault(s["lab"], []).append(e)
    return float(np.mean([np.mean(v) for v in per.values()])) if per else np.nan


class Methods:
    """Warm predictors for one training set; `predict(name, ser, k, lam)`."""

    def __init__(self, train, prob, shared, gaps_by_id):
        self.train, self.prob, self.shared = train, prob, shared
        self.tp = E.fit_template(train)
        self.m = MC.build_curve(train, MC.PRIMARY_H)
        self.groups = E.gap_groups(train, [gaps_by_id[s["id"]] for s in train])

    def predict(self, name, ser, k, lam):
        if len(ser["y"]) < k + 1:
            return None
        if name == "Gwanpua v2 (CV prior strength)":
            mu, sd = E.weighted_mean_sd(*E.pick_group(self.groups, ser["id"]))
            return E.mech_warm_emp(self.prob, self.shared, ser, mu, sd, k_fit=k, sd_mult=lam)
        if name == "Template (CV prior strength)":
            return E.templ_warm(self.tp, ser, k_fit=k, sd_mult=lam)
        return MC.warm(self.m, ser, k_fit=k, sd_mult=lam)


NAMES = ["Gwanpua v2 (CV prior strength)", "Template (CV prior strength)", "Mean curve h=2 d (CV prior strength)"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="qss_k15_lw" + F.RUN_SUFFIX)
    a = ap.parse_args()
    meta = json.loads((OUT / f"fit_{a.tag}.json").read_text())
    fp = pd.read_csv(OUT / f"lolo_{a.tag}_fold_parameters.csv").set_index("Held-out lab")
    ff = pd.read_csv(OUT / f"lolo_{a.tag}_fold_f0.csv")
    series = F.load_series(F.DEV_SERIES)
    pts, chosen = [], []
    for held in sorted(fp.index):
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        prob = E.problem_from_meta(train, meta)
        prob.sigma = float(fp.loc[held, "Fold sigma"])
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        g = ff[ff["Held-out lab"] == held].set_index("Series")["gap"].to_dict()
        # inner leave-one-lab-out over the training labs
        inner_err = {n: {lam: [] for lam in LAMBDAS} for n in NAMES}
        for inner in sorted({s["lab"] for s in train}):
            itr = [s for s in train if s["lab"] != inner]
            ite = [s for s in train if s["lab"] == inner]
            meth = Methods(itr, prob, shared, g)
            for n in NAMES:
                for lam in LAMBDAS:
                    inner_err[n][lam].append(lab_err(ite, [meth.predict(n, s, 2, lam) for s in ite]))
        meth = Methods(train, prob, shared, g)
        row = {"Held-out lab": held}
        for n in NAMES:
            means = {lam: np.nanmean(v) for lam, v in inner_err[n].items()}
            lam = min(means, key=means.get)
            row[n] = lam
            for ser in test:
                w2, w3 = meth.predict(n, ser, 2, lam), meth.predict(n, ser, 3, lam)
                for j in range(len(ser["y"])):
                    pts.append({"Held-out lab": held, "Series": ser["id"], "Model": n, "Index": j,
                                "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                                "Cold pred": np.nan, "Warm pred": float(w2[j]) if w2 is not None else np.nan,
                                "Warm3 pred": float(w3[j]) if w3 is not None else np.nan})
        chosen.append(row)
        print(row, flush=True)
    pd.DataFrame(pts).to_csv(OUT / f"lolo_cvprior_{a.tag}_points.csv", index=False)
    pd.DataFrame(chosen).to_csv(OUT / f"lolo_cvprior_{a.tag}_chosen_lambda.csv", index=False)


if __name__ == "__main__":
    main()
