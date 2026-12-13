"""Early points with informative onset priors (exploratory; design in the deviations log, 2026-12-13). k = 0 is the
cold start; for k >= 1 the model refits logit f0 around its cold-start value and SITAR its shift around its cold
pooled shift, each with the spread of all training series as prior SD.

    python -I scripts/micro_tom/early_points_informed_mt.py --tag lolo_primary_mt
"""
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
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
FIRST_SCORED = 3
GAP_SD_FLOOR, SHIFT_SD_FLOOR = 0.25, 0.5


def lab_weights(series):
    labs = [s["lab"] for s in series]
    n = {l: labs.count(l) for l in set(labs)}
    w = np.array([1.0 / n[l] for l in labs])
    return w / w.sum()


def wsd(v, w):
    m = np.sum(w * v)
    return float(np.sqrt(np.sum(w * (v - m) ** 2)))


def mech_informed(prob, shared, ser, T, k, mu, sd, level_sd):
    s = E.ser_at(ser, T)
    t, y, c = s["t"], s["y"], s["c"]
    lfs = E.fstar(shared, T)
    lb = (lfs + 0.02) if lfs is not None else -8.0

    def res(q):
        try:
            yh = prob.predict(shared, float(expit(q[0])), q[1], s, times=t[:k])
        except (RuntimeError, ValueError):
            return np.full(k + 2, 50.0)
        return np.r_[(E.zc(y[:k], c) - E.zc(yh, c)) / prob.sigma, (q[0] - mu) / sd, q[1] / level_sd]
    best = None
    for start in [mu, mu - sd, mu + sd]:
        r = least_squares(res, [min(max(start, lb + 1e-3), 5.9), 0.0], bounds=([lb, -8], [6, 8]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(shared, float(expit(best.x[0])), best.x[1], s)


def sitar_informed(fit, ser, T, k, b_mu, b_sd, level_sd=1.0):
    t25 = E.BS.t25_arrhenius(ser["t"], T)
    z = E.zc(ser["y"], ser["c"])
    a0 = float(np.median(list(fit["a"].values())))
    s = max(float(fit["s"]), 0.05)

    def res(q):
        return np.r_[(z[:k] - (q[1] + fit["h"](t25[:k] - q[0]))) / s, (q[0] - b_mu) / b_sd, (q[1] - a0) / level_sd]
    r = least_squares(res, [b_mu, a0])
    return np.exp(r.x[1] + fit["h"](t25 - r.x[0])) - ser["c"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    ap.add_argument("--level-sd", type=float, default=None,
                    help="level prior SD for both methods (default: model lab_sd, SITAR 1.0)")
    a = ap.parse_args()
    suffix = "" if a.level_sd is None else f"_level{a.level_sd:g}"
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    rows = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        trax = E.with_axis(train)
        sit = E.fit_sitar_rule(trax)
        w = lab_weights(train)
        gap_sd = max(wsd(np.array([fold["gaps"][s["id"]] for s in train]), w), GAP_SD_FLOOR)
        shift_sd = max(wsd(np.array([sit["b"][s["id"]] for s in trax]), w), SHIFT_SD_FLOOR)
        for sid in fold["test"]:
            ser = by_id[sid]
            if len(ser["t"]) < FIRST_SCORED + 2:
                continue
            frows = [r for r in fold["rows"] if r["series"] == sid]
            r = frows[len(frows) // 2]
            T, gap0 = r["T"], r["pooled_gap"]
            lfs = E.fstar(shared, T)
            mu = (lfs if lfs is not None else 0.0) + max(gap0, 0.05)
            sp0, b_mu = E.sitar_cold(sit, trax, ser, T)
            y, c = ser["y"][FIRST_SCORED:], ser["c"]
            for k in range(0, 4):
                if k == 0:
                    mp, sp = E.mech_cold(prob, shared, gap0, ser, T), sp0
                else:
                    mp = mech_informed(prob, shared, ser, T, k, mu, gap_sd, a.level_sd or prob.lab_sd)
                    sp = sitar_informed(sit, ser, T, k, b_mu, shift_sd, a.level_sd or 1.0)
                rows.append({"held": fold["held"], "series": sid, "k": k, "gap_sd": gap_sd, "shift_sd": shift_sd,
                             "model": E.shape(y, np.asarray(mp)[FIRST_SCORED:], c),
                             "sitar": E.shape(y, np.asarray(sp)[FIRST_SCORED:], c),
                             "flat": E.naive_shape(y, c)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"early_points_informed_{a.tag}{suffix}.csv", index=False)
    lab = df.groupby(["k", "held"])[["model", "sitar", "flat"]].mean()
    summ = lab.groupby("k").mean()
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:\n", summ.round(3).to_string())
    print("pooled series:\n", df.groupby("k")[["model", "sitar", "flat"]].mean().round(3).to_string())
    (OUT / f"early_points_informed_{a.tag}{suffix}.json").write_text(json.dumps(
        {"mean_over_labs": {int(k): v for k, v in summ.round(4).to_dict(orient="index").items()},
         "by_lab": {f"{k}|{h}": v for (k, h), v in lab.round(4).to_dict(orient="index").items()},
         "first_scored_index": FIRST_SCORED}, indent=1))


if __name__ == "__main__":
    main()
