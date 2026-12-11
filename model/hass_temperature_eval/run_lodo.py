"""Leave-one-data-set-out comparison of the refinement candidates (protocol_refine.json, part A). Post hoc: all
data seen. AI-written (Claude).   python run_lodo.py -> results/lodo.json
Point set (fixed in the protocol): clean points of Erickson 1964 (9, 12, 15, 18 C vs 21), Hopkirk 1994 (15, 25 C vs
20) and Nthai 2017 early/mid (16, 25 C vs 21); Xavier 2024 10 C vs 20 is a TRAINING-ONLY point (FIT-T3 was fitted on
Xavier). Folds hold out Erickson, Hopkirk, Nthai in turn.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import eval_all as E
import lodo as L
import refine_models as R

HERE = Path(__file__).resolve().parent


def point_set():
    pts = E.collect()
    keep = []
    for p in pts:
        if p["dataset"] == "Xavier2024" and p["T"] == 10.0:
            p = dict(p, flags="", train_only=True)
            keep.append(p)
        elif p["dataset"] != "Xavier2024" and not p["flags"]:
            keep.append(dict(p, train_only=False))
    return keep


def main():
    pts = point_set()
    folds = ["Erickson1964", "Hopkirk1994", "Nthai2017"]
    res = {m: dict(rows=[], fit_summaries={}) for m in R.MODELS}
    for held in folds:
        train = [p for p in pts if p["dataset"] != held]
        test = [p for p in pts if p["dataset"] == held and not p["train_only"]]
        for m, fit in R.MODELS.items():
            pred = fit(train)
            if hasattr(pred, "summary"):
                res[m]["fit_summaries"][held] = pred.summary
            for p in test:
                r = L.score_point(pred(p), p["obs"])
                r.update(dataset=held, T=p["T"], batch=p["batch"])
                res[m]["rows"].append(r)
    for m in res:
        rows = res[m]["rows"]
        fm = {d: float(np.mean([r["abs_err"] for r in rows if r["dataset"] == d])) for d in folds}
        res[m]["fold_MAE"] = fm
        res[m]["macro_MAE"] = float(np.mean(list(fm.values())))
        res[m]["pooled_MAE"] = float(np.mean([r["abs_err"] for r in rows]))
        res[m]["bias"] = float(np.mean([r["signed"] for r in rows]))
        if "inside" in rows[0]:
            res[m]["coverage90"] = float(np.mean([r["inside"] for r in rows]))
            res[m]["fold_IS90"] = {d: float(np.mean([r["is90"] for r in rows if r["dataset"] == d])) for d in folds}
            res[m]["IS90"] = float(np.mean([r["is90"] for r in rows]))
            res[m]["width90"] = float(np.mean([r["width"] for r in rows]))
        if "crps" in rows[0]:
            res[m]["CRPS"] = float(np.mean([r["crps"] for r in rows]))
    base = res["M0 FACTOR"]["fold_MAE"]
    dec = {}
    for m in res:
        if m == "M0 FACTOR":
            continue
        fm = res[m]["fold_MAE"]
        all_better = all(fm[d] < base[d] for d in folds)
        gain = res["M0 FACTOR"]["macro_MAE"] - res[m]["macro_MAE"]
        dec[m] = ("IMPROVES" if (all_better and gain >= 0.02) else
                  "NO WORSE" if gain > -0.02 else "WORSE")
    if "fold_IS90" in res["M1 HIER-SENS"]:
        b = res["M0 FACTOR"]["fold_IS90"]
        f = res["M1 HIER-SENS"]["fold_IS90"]
        dec["M1 intervals (IS90 lower in >= 2 of 3 folds)"] = bool(sum(f[d] < b[d] for d in folds) >= 2)
    out = dict(protocol="protocol_refine.json (part A)", n_test_points=len(res["M0 FACTOR"]["rows"]), decisions=dec,
               models={m: {k: v for k, v in r.items() if k != "rows"} | dict(rows=r["rows"]) for m, r in res.items()})
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "lodo.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    for m, r in res.items():
        print(f"{m:14s} macro MAE {r['macro_MAE']:.3f} folds {({k: round(v, 3) for k, v in r['fold_MAE'].items()})} bias {r['bias']:+.3f}"
              + (f" cov90 {r['coverage90']:.2f} IS90 {r['IS90']:.2f} width {r['width90']:.2f}" if "coverage90" in r else "")
              + (f" CRPS {r['CRPS']:.3f}" if "CRPS" in r else "") + (f" | fits {r['fit_summaries']}" if r["fit_summaries"] else ""))
    print("decisions:", dec)


if __name__ == "__main__":
    main()
