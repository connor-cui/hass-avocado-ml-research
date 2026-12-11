"""Sensitivity analyses listed in protocol_refine.json (reported, not decisive). AI-written (Claude).
  python run_lodo_sens.py -> results/lodo_sensitivity.json"""
import json
from functools import partial
from pathlib import Path

import numpy as np

import eval_all as E
import lodo as L
import refine_models as R
import run_lodo as RL

HERE = Path(__file__).resolve().parent
FOLDS = ["Erickson1964", "Hopkirk1994", "Nthai2017"]


def run(pts, models):
    out = {}
    for m, fit in models.items():
        rows = []
        for held in FOLDS:
            train = [p for p in pts if p["dataset"] != held]
            pred = fit(train)
            for p in [p for p in pts if p["dataset"] == held and not p.get("train_only")]:
                r = L.score_point(pred(p), p["obs"])
                r["dataset"] = held
                rows.append(r)
        fm = {d: float(np.mean([r["abs_err"] for r in rows if r["dataset"] == d])) for d in FOLDS}
        o = dict(n=len(rows), fold_MAE=fm, macro_MAE=float(np.mean(list(fm.values()))))
        if "inside" in rows[0]:
            o.update(coverage90=float(np.mean([r["inside"] for r in rows])), IS90=float(np.mean([r["is90"] for r in rows])),
                     fold_IS90={d: float(np.mean([r["is90"] for r in rows if r["dataset"] == d])) for d in FOLDS})
        out[m] = o
    return out


def main():
    clean = RL.point_set()
    allp = [dict(p, train_only=(p["dataset"] == "Xavier2024")) for p in E.collect() if not (p["dataset"] == "Xavier2024" and p["T"] != 10.0)]
    no_x = [p for p in clean if p["dataset"] != "Xavier2024"]
    res = {
        "tau_scale_0.15 (clean)": run(clean, {"M0 FACTOR": R.m0_fit, "M1": partial(R.m1_fit, tau_scale=0.15)}),
        "tau_scale_0.5 (clean)": run(clean, {"M0 FACTOR": R.m0_fit, "M1": partial(R.m1_fit, tau_scale=0.5)}),
        "all points incl. flagged (except Xavier 18.7)": run(allp, {"M0 FACTOR": R.m0_fit, "M1": R.m1_fit, "M3": R.m3_fit}),
        "clean, without Xavier training point": run(no_x, {"M0 FACTOR": R.m0_fit, "M1": R.m1_fit}),
    }
    (HERE / "results" / "lodo_sensitivity.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    for k, v in res.items():
        print(k)
        for m, o in v.items():
            print(f"   {m:10s} n={o['n']} macro MAE {o['macro_MAE']:.3f}" + (f" cov {o['coverage90']:.2f} IS90 {o['IS90']:.2f}" if "IS90" in o else ""))


if __name__ == "__main__":
    main()
