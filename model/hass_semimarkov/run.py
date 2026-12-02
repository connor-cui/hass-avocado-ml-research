"""Semi-Markov study runner (protocol.json).  python run.py -> results/"""
from __future__ import annotations

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import hsmm as H

OUT = H.HERE / "results"
SEED, D = 20261202, 3
FROZEN = json.loads((H.ROOT / "model/hass_independent_harvest/frozen_predictions.json").read_text())
R10_20 = FROZEN["central"]["chamber_0.0_uL_L"]["ratio_T10_over_T20"]["firmness_below_15N_day"]


def first5(y):
    hit = np.flatnonzero(y == 4)
    return int(hit[0]) if hit.size else None


def groups_of(seqs):
    return [(T, H.ms.pad([s for s in seqs if s["T_C"] == T])) for T in sorted({s["T_C"] for s in seqs})]


def score(th, test):
    rows = []
    for s in test:
        lp, cdf = H.forecast(th, s, D)
        y = s["y"]
        later = [(t, y[t]) for t in range(D + 1, len(y)) if y[t] >= 0]
        logs = [math.log(max(lp[t - D - 1][yt], 1e-12)) for t, yt in later]
        t5 = first5(y)
        rec = dict(fruit=s["fruit"], group=s["group"], n_later=len(later), log_score_sum=float(np.sum(logs)), T5_obs=t5)
        if t5 is not None and t5 > D:
            q = lambda p: D + 1 + int(np.argmax(cdf >= p)) if cdf[-1] >= p else np.inf
            rec.update(T5_pred=q(0.5), T5_lo=q(0.1), T5_hi=q(0.9))
        rows.append(rec)
    return pd.DataFrame(rows)


def job(args):
    name, train, test, seed = args
    t0 = time.time()
    th = H.fit(groups_of(train), seed=seed)
    sc = score(th, test)
    sc["split"] = name
    return sc, dict(split=name, seconds=time.time() - t0, theta=dict(zip(H.NAMES, map(float, th))))


def median_t5(seqs):
    return float(np.median([first5(s["y"]) for s in seqs if first5(s["y"]) is not None and first5(s["y"]) > D]))


def baselines(splits, seqs, folds):
    rows = []
    for name, (tr, te) in splits.items():
        grp_te = te[0]["group"]
        if name == "V1":
            preds = {"B1_T20_median": round(median_t5([s for s in tr if s["group"] == "T20"]))}
        elif name == "V2a":
            m = median_t5(tr)
            preds = {"B1_scaled": round(m * R10_20), "B1_unscaled": round(m)}
        else:
            m = median_t5(tr)
            preds = {"B1_scaled": round(m / R10_20), "B1_unscaled": round(m)}
        for s in te:
            t5 = first5(s["y"])
            if t5 is not None and t5 > D:
                for b, p in preds.items():
                    rows.append(dict(split=name, baseline=b, fruit=s["fruit"], T5_obs=t5, T5_pred=p))
    for v in range(5):
        tr = [s for s, f in zip(seqs, folds) if f != v]
        te = [s for s, f in zip(seqs, folds) if f == v]
        for s in te:
            t5 = first5(s["y"])
            if t5 is not None and t5 > D:
                p = round(median_t5([x for x in tr if x["group"] == s["group"]]))
                rows.append(dict(split=f"V3_fold{v}", baseline="B1_median_per_temperature", fruit=s["fruit"], T5_obs=t5, T5_pred=p))
    return pd.DataFrame(rows)


def days_left(seqs, folds, thetas):
    rows = []
    for v in range(5):
        tr = [s for s, f in zip(seqs, folds) if f != v]
        te = [s for s, f in zip(seqs, folds) if f == v]
        tab = {}
        for s in tr:
            t5 = first5(s["y"])
            if t5 is None:
                continue
            for d in range(t5):
                if s["y"][d] >= 0:
                    tab.setdefault((s["group"], d, s["y"][d]), []).append(t5 - d)
        th = thetas[f"V3_fold{v}"]
        for s in te:
            t5 = first5(s["y"])
            if t5 is None:
                continue
            for d in range(t5):
                if s["y"][d] < 0:
                    continue
                key = (s["group"], d, s["y"][d])
                lookup = float(np.median(tab[key])) if key in tab else np.nan
                _, cdf = H.forecast(th, {"y": s["y"][: d + 1], "T_C": s["T_C"]}, d)
                pred = int(np.argmax(cdf >= 0.5)) + 1 if cdf[-1] >= 0.5 else np.nan
                rows.append(dict(fruit=s["fruit"], group=s["group"], day=d, obs=t5 - d, model=pred, lookup=lookup))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    seqs = H.ms.sequences()
    by = lambda gs: [s for s in seqs if s["group"] in gs]
    splits = {"V1": (by({"T10", "T20"}), by({"Tamb"})), "V2a": (by({"T20"}), by({"T10"})),
              "V2b": (by({"T10"}), by({"T20"}))}
    folds = np.random.default_rng(SEED).permutation(len(seqs)) % 5      # same assignment as hass_multistate
    tasks = [(n, tr, te, SEED) for n, (tr, te) in splits.items()]
    tasks += [(f"V3_fold{v}", [s for s, f in zip(seqs, folds) if f != v], [s for s, f in zip(seqs, folds) if f == v],
               SEED + v) for v in range(5)]
    scores, fits = [], []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for sc, info in pool.map(job, tasks):
            scores.append(sc)
            fits.append(info)
            print(info["split"], round(info["seconds"]), flush=True)
    pd.concat(scores).to_csv(OUT / "scores.csv", index=False)
    (OUT / "fits.json").write_text(json.dumps(fits, indent=2), encoding="utf-8")
    baselines(splits, seqs, folds).to_csv(OUT / "baselines.csv", index=False)
    thetas = {f["split"]: np.array([f["theta"][n] for n in H.NAMES]) for f in fits}
    days_left(seqs, folds, thetas).to_csv(OUT / "days_left.csv", index=False)
    print("done")


if __name__ == "__main__":
    main()
