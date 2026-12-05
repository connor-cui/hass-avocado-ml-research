"""Stage 5e (2026-12-04, exploratory): shape-invariant template with a per-series time stretch.

Template (evaluate_ac.template) on 25 C-equivalent days with shared shape (rise SD sr, fall SD sf, base b)
and per-series peak time mu, log amplitude loga and now log time-stretch logk (both widths are multiplied
by k = exp(logk); SITAR-style). Training fit: logk penalised N(0, 0.3^2) (the stretch prior SD, fixed
before results). Warm start: mu, loga, logk fitted to the first k points with priors centred on the
training medians (SD 5 d, 1, 0.3), all multiplied by one lambda chosen by inner leave-one-lab-out, as for
"Template (CV prior strength)". Cold start: stage-median mu and loga, k = 1.
Purpose: a stronger honest baseline (if it wins, Gwanpua's warm-start case is weaker still).
AI-written code (Claude), 2026-12-04.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import expit, logit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import stage5_cv as CV  # noqa: E402

C = F.C_LOG
OUT = F.OUT
K_SD = 0.3


def t25(s):
    return s["t"] * 2 ** ((s["temp"] - 25) / 10)


def fit_stretch(train):
    ser = [(t25(s), s["y"]) for s in train]
    n = len(ser)

    def res(q):
        sr, sf, b = np.exp(q[0]), np.exp(q[1]), expit(q[2])
        out = []
        for i, (t, y) in enumerate(ser):
            k = np.exp(q[3 + 2 * n + i])
            yh = E.template(t, q[3 + i], np.exp(q[3 + n + i]), sr * k, sf * k, b)
            out.append((np.log(y + C) - np.log(yh + C)) / np.sqrt(len(t)))
        out.append(q[3 + 2 * n:] / K_SD)
        return np.concatenate(out)
    q0 = np.r_[np.log(2.0), np.log(4.0), logit(0.1), [t[np.argmax(y)] for t, y in ser],
               [np.log(max(y.max(), 0.1)) for _, y in ser], np.zeros(n)]
    q = least_squares(res, q0, method="trf").x
    ids = [s["id"] for s in train]
    return {"sr": np.exp(q[0]), "sf": np.exp(q[1]), "b": expit(q[2]), "mu": dict(zip(ids, q[3:3 + n])),
            "loga": dict(zip(ids, q[3 + n:3 + 2 * n])), "logk": dict(zip(ids, q[3 + 2 * n:]))}


def warm(tp, ser, k_fit, lam):
    if len(ser["y"]) < k_fit + 1:
        return None
    t, y = t25(ser), ser["y"]
    mu0, a0 = np.median(list(tp["mu"].values())), np.median(list(tp["loga"].values()))

    def res(q):
        k = np.exp(q[2])
        yh = E.template(t[:k_fit], q[0], np.exp(q[1]), tp["sr"] * k, tp["sf"] * k, tp["b"])
        return np.r_[(np.log(y[:k_fit] + C) - np.log(yh + C)) / 0.3, (q[0] - mu0) / (5.0 * lam),
                     (q[1] - a0) / (1.0 * lam), q[2] / (K_SD * lam)]
    r = least_squares(res, [mu0, a0, 0.0])
    k = np.exp(r.x[2])
    return E.template(t, r.x[0], np.exp(r.x[1]), tp["sr"] * k, tp["sf"] * k, tp["b"])


def cold(tp, ser, train_ids):
    grp = [i for i in train_ids if E.STAGE.get(i) == E.STAGE.get(ser["id"])] or train_ids
    mu = np.median([tp["mu"][i] for i in grp]); a = np.median([tp["loga"][i] for i in grp])
    return E.template(t25(ser), mu, np.exp(a), tp["sr"], tp["sf"], tp["b"])


def main():
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    pts, chosen = [], []
    for held in labs:
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        errs = {lam: [] for lam in CV.LAMBDAS}
        for inner in sorted({s["lab"] for s in train}):
            itr = [s for s in train if s["lab"] != inner]
            ite = [s for s in train if s["lab"] == inner]
            tpi = fit_stretch(itr)
            for lam in CV.LAMBDAS:
                errs[lam].append(CV.lab_err(ite, [warm(tpi, s, 2, lam) for s in ite]))
        lam = min(errs, key=lambda l_: np.nanmean(errs[l_]))
        chosen.append({"Held-out lab": held, "lambda": lam})
        tp = fit_stretch(train)
        ids = [s["id"] for s in train]
        for ser in test:
            w2, w3, c = warm(tp, ser, 2, lam), warm(tp, ser, 3, lam), cold(tp, ser, ids)
            for j in range(len(ser["y"])):
                pts.append({"Held-out lab": held, "Series": ser["id"], "Model": "Template + stretch (CV prior strength)",
                            "Index": j, "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                            "Cold pred": float(c[j]), "Warm pred": float(w2[j]) if w2 is not None else np.nan,
                            "Warm3 pred": float(w3[j]) if w3 is not None else np.nan})
        print(held, lam, flush=True)
    pd.DataFrame(pts).to_csv(OUT / f"lolo_stretch{F.RUN_SUFFIX}_points.csv", index=False)
    pd.DataFrame(chosen).to_csv(OUT / f"lolo_stretch{F.RUN_SUFFIX}_chosen_lambda.csv", index=False)


if __name__ == "__main__":
    main()
