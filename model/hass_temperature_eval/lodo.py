"""Leave-one-data-set-out (LODO) test harness for temperature-response refinements (DRAFT; the models and decision
rules are fixed in a separate hashed protocol before any refinement is scored). Reuses eval_all.collect() for the 19
ripening-time ratios. A candidate model is a function fit(train_points) -> predictor, where
predictor(point) -> dict(central=ratio, lo=ratio_5pct, hi=ratio_95pct, draws=optional array of ratios).
Scores on the held-out data set: |ln error|, signed error, 90% coverage, interval score, CRPS (if draws).
AI-written (Claude).
"""
from __future__ import annotations

import math

import numpy as np

import eval_all as E


def score_point(pred, obs):
    y = math.log(obs)
    c = math.log(pred["central"])
    out = dict(abs_err=abs(y - c), signed=y - c)
    if "lo" in pred and "hi" in pred:
        lo, hi = math.log(pred["lo"]), math.log(pred["hi"])
        out["inside"] = bool(lo <= y <= hi)
        out["width"] = hi - lo
        out["is90"] = (hi - lo) + 20 * max(lo - y, 0) + 20 * max(y - hi, 0)
    if pred.get("draws") is not None:
        out["crps"] = E.crps_samples(np.log(pred["draws"]), y)
    return out


def lodo(points, models, use=lambda p: not p["flags"]):
    """models: {name: fit}. Returns per-fold and pooled scores; only points passing `use` are scored (training may
    use the same filter)."""
    pts = [p for p in points if use(p)]
    sets = sorted({p["dataset"] for p in pts})
    res = {m: dict(rows=[]) for m in models}
    for held in sets:
        train = [p for p in pts if p["dataset"] != held]
        test = [p for p in pts if p["dataset"] == held]
        for m, fit in models.items():
            pred = fit(train)
            for p in test:
                r = score_point(pred(p), p["obs"])
                r.update(dataset=held, T=p["T"], batch=p["batch"])
                res[m]["rows"].append(r)
    for m in res:
        rows = res[m]["rows"]
        res[m]["MAE"] = float(np.mean([r["abs_err"] for r in rows]))
        res[m]["bias"] = float(np.mean([r["signed"] for r in rows]))
        if rows and "inside" in rows[0]:
            res[m]["coverage90"] = float(np.mean([r["inside"] for r in rows]))
            res[m]["IS90"] = float(np.mean([r["is90"] for r in rows]))
            res[m]["width90"] = float(np.mean([r["width"] for r in rows]))
        if rows and "crps" in rows[0]:
            res[m]["CRPS"] = float(np.mean([r["crps"] for r in rows]))
        res[m]["by_dataset"] = {d: float(np.mean([r["abs_err"] for r in rows if r["dataset"] == d])) for d in sets}
    return res
