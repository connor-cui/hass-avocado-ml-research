"""Run the multi-state study (protocol.json).  python run.py  ->  results/"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import ms

OUT = ms.HERE / "results"
SEED = 20261202
D_EARLY = 3
FROZEN = json.loads((ms.ROOT / "model/hass_independent_harvest/frozen_predictions.json").read_text())
CENTRAL = FROZEN["central"]["chamber_0.0_uL_L"]
RATIO = {("T20", "T10"): CENTRAL["ratio_T10_over_T20"]["firmness_below_15N_day"],
         ("T10", "T20"): 1 / CENTRAL["ratio_T10_over_T20"]["firmness_below_15N_day"],
         ("T10+T20", "Tamb"): CENTRAL["ratio_Tamb_over_T20"]["firmness_below_15N_day"]}
VARIANTS = {"full": {}, "no_frailty": dict(no_frailty=True), "no_misclassification": dict(no_miscl=True),
            "shared_Ea": dict(shared_ea=True), "temperature_free": dict(temperature_free=True)}


def groups_of(seqs):
    return [(T, ms.pad([s for s in seqs if s["T_C"] == T])) for T in sorted({s["T_C"] for s in seqs})]


def first5(y):
    hit = np.flatnonzero(y == ms.K - 1)
    return int(hit[0]) if hit.size else None


def score(model, test, d=D_EARLY, theta=None, draws=None):
    """Log score, RPS of later labels; T5 median/80% interval from the true-stage first passage."""
    fcs = [model.forecast(test, d, theta=t) for t in (draws if draws is not None else [theta])]
    rows = []
    for j, s in enumerate(test):
        lp = np.mean([f[j]["label_probs"] for f in fcs], axis=0)
        cdf = np.mean([f[j]["cdf5"] for f in fcs], axis=0)
        y = s["y"]
        later = [(t, y[t]) for t in range(d + 1, len(y)) if y[t] >= 0]
        if not later:
            continue
        logs = [math.log(max(lp[t - d - 1][yt], 1e-12)) for t, yt in later]
        rps = []
        for t, yt in later:
            F = np.cumsum(lp[t - d - 1])
            O = (np.arange(ms.K) >= yt).astype(float)
            rps.append(float(np.sum((F - O) ** 2) / (ms.K - 1)))
        t5 = first5(y)
        rec = dict(fruit=s["fruit"], group=s["group"], log_score=float(np.mean(logs)), rps=float(np.mean(rps)),
                   n_later=len(later), T5_obs=t5)
        if t5 is not None and t5 > d:
            q = lambda p: d + 1 + int(np.argmax(cdf >= p)) if cdf[-1] >= p else np.nan
            rec.update(T5_pred=q(0.5), T5_lo=q(0.1), T5_hi=q(0.9))
        rows.append(rec)
    return pd.DataFrame(rows)


def fit_and_score(args):
    name, train, test, variant, use_mcmc, seed = args
    t0 = time.time()
    m = ms.Model(**VARIANTS[variant]).fit(groups_of(train), seed=seed)
    info = dict(split=name, variant=variant, map_seconds=time.time() - t0,
                theta=dict(zip(ms.NAMES, map(float, m.theta))))
    draws = None
    if use_mcmc:
        scale = np.r_[np.full(4, 0.05), np.full(4, 3e3), 0.1, 0.3]
        lp = lambda th: m.log_post(th, groups_of(train))
        chain, acc = ms.stretch_sampler(lp, m.theta, n_walkers=24, steps=1500, burn=500, seed=seed, scale=scale)
        flat = chain.reshape(-1, chain.shape[-1])
        rh = ms.split_rhat(chain)
        info.update(acceptance=float(acc), rhat_max=float(np.nanmax(rh[np.isfinite(rh)])),
                    posterior={n: [float(np.quantile(flat[:, i], q)) for q in (0.05, 0.5, 0.95)]
                               for i, n in enumerate(ms.NAMES)})
        draws = flat[np.random.default_rng(seed).choice(len(flat), 100, replace=False)]
    sc = score(m, test, theta=m.theta, draws=draws)
    sc["split"], sc["variant"] = name, variant
    return sc, info


def scaled_median_baseline(train, test, key, d=D_EARLY):
    t5 = [first5(s["y"]) for s in train]
    if key == ("T10+T20", "Tamb"):
        t5 = [first5(s["y"]) for s in train if s["group"] == "T20"]
    med = float(np.median([t for t in t5 if t is not None and t > d]))
    rows = []
    for s in test:
        t = first5(s["y"])
        if t is not None and t > d:
            rows.append(dict(fruit=s["fruit"], T5_obs=t, T5_pred=med * RATIO[key]))
    return pd.DataFrame(rows)


def days_left_cv(seqs, folds=5, seed=SEED):
    """Within-temperature comparison with Xavier 2024 Table 6: for every day a fruit is at stage <= 4,
    filter on all labels so far and predict the remaining days to true stage 5 (median)."""
    f = np.random.default_rng(seed).permutation(len(seqs)) % folds
    rows = []
    for v in range(folds):
        train = [s for s, fv in zip(seqs, f) if fv != v]
        test = [s for s, fv in zip(seqs, f) if fv == v]
        m = ms.Model().fit(groups_of(train), seed=seed + v)
        for s in test:
            t5 = first5(s["y"])
            if t5 is None:
                continue
            for d in range(0, t5):
                if s["y"][d] < 0:
                    continue
                cdf = m.forecast([s], d)[0]["cdf5"]
                pred = (int(np.argmax(cdf >= 0.5)) + 1) if cdf[-1] >= 0.5 else np.nan
                rows.append(dict(fruit=s["fruit"], group=s["group"], day=d, days_left_obs=t5 - d,
                                 days_left_pred=pred))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    seqs = ms.sequences()
    by = lambda gs: [s for s in seqs if s["group"] in gs]
    splits = {"V1_T10+T20_to_Tamb": (by({"T10", "T20"}), by({"Tamb"}), ("T10+T20", "Tamb")),
              "V2_T20_to_T10": (by({"T20"}), by({"T10"}), ("T20", "T10")),
              "V2_T10_to_T20": (by({"T10"}), by({"T20"}), ("T10", "T20"))}
    tasks = []
    for name, (tr, te, _) in splits.items():
        for variant in VARIANTS:
            if name.startswith("V2") and variant in ("shared_Ea", "temperature_free"):
                continue   # one training temperature: Ea comes only from the prior / no temperature effect
            tasks.append((name, tr, te, variant, variant == "full", SEED))
    f = np.random.default_rng(SEED).permutation(len(seqs)) % 5
    for v in range(5):
        tasks.append((f"V3_fold{v}", [s for s, fv in zip(seqs, f) if fv != v], [s for s, fv in zip(seqs, f) if fv == v],
                      "full", False, SEED + v))
    scores, infos = [], []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for sc, info in pool.map(fit_and_score, tasks):
            scores.append(sc)
            infos.append(info)
            print(info["split"], info["variant"], round(info["map_seconds"]), flush=True)
    sc = pd.concat(scores, ignore_index=True)
    sc.to_csv(OUT / "scores.csv", index=False)
    (OUT / "fits.json").write_text(json.dumps(infos, indent=2), encoding="utf-8")
    base = []
    for name, (tr, te, key) in splits.items():
        b = scaled_median_baseline(tr, te, key)
        b["split"] = name
        base.append(b)
    pd.concat(base).to_csv(OUT / "baseline_scaled_median.csv", index=False)
    dl = days_left_cv(seqs)
    dl.to_csv(OUT / "days_left_cv.csv", index=False)
    print("done")


if __name__ == "__main__":
    main()
