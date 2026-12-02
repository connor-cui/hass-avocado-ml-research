"""Corrected re-analysis (v2), EXPLORATORY: written after the external review of 1 Dec 2026 and after
the Chile result had been seen, so nothing here is confirmatory. v1 files are left unchanged
(their freeze hashes still verify); v2 patches behaviour at import time and writes to results_v2/.

Corrections:
1. Unit of analysis: Spain labels come in triples {3m+1, 3m+2, 3m+3} = three impact spots on one
   fruit (within-triple day-0 correlation 0.89-0.98 vs 0.10-0.21 across triples; Acta Hort 945:
   "impacted at 3 different spots"). A fruit-day value is the mean of its valid spot readings
   (each spot = mean of two lasers); 300 fruit, CV grouped and bootstrapped by fruit.
2. GP: constant input columns (e.g. the held-out treatment's indicator in leave-one-treatment-out)
   are dropped, as the MLP already did; v1 standardised them by 1e-9.
3. Mechanistic grid: enzyme levels include the top of the cached range (E0 index 1, 3, ..., 19 ->
   up to 50 %), because v1's sub-grid (0, 2, ..., 18) stopped at 34.8 % where fits piled up.
4. Measurement noise is estimated from the spread of the three spots of the same fruit and day.
Chile is unchanged (one reading per fruit). Chile k = 2 remains schedule-confounded for ML
(Spain second reading on day 2, Chile on day 1) and is reported as such.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import data as D
import mech
import ml
import run as R

OUT = D.HERE / "results_v2"


# -- 1. fruit-level Spain data -----------------------------------------------------------------
def spain_fruit():
    s = D.spain()
    n = s.fruit.str.split("-").str[-1].astype(int)
    s = s.assign(fruit=s.treatment + "-" + ((n - 1) // 3 + 1).astype(str))
    return (s.groupby(["fruit", "treatment", "origin", "temperature_C", "day"], as_index=False)
             .agg(freq=("freq", "mean"), spots=("freq", "size"), spot_sd=("freq", "std")))


def noise_from_spots():
    s = D.spain()
    n = s.fruit.str.split("-").str[-1].astype(int)
    s = s.assign(fruit=s.treatment + "-" + ((n - 1) // 3 + 1).astype(str))
    g = s.groupby(["fruit", "day"]).freq
    by_day = g.std().groupby("day").apply(lambda v: float(np.sqrt(np.mean(v ** 2))))   # pooled spot SD
    return {float(d): float(v) for d, v in by_day.items()}


# -- 2. GP without constant columns -------------------------------------------------------------
if not getattr(ml.GP, "_v2_patched", False):        # idempotent: worker processes re-import this module
    _gp_fit, _gp_predict = ml.GP.fit, ml.GP.predict

    def _fit(self, X, y, groups=None, seed=0, **kw):
        self.keep = X.std(0) > 0
        return _gp_fit(self, X[:, self.keep], y, groups, seed=seed, **kw)

    def _predict(self, X):
        return _gp_predict(self, X[:, self.keep])

    ml.GP.fit, ml.GP.predict = _fit, _predict
    ml.GP._v2_patched = True

# -- 3. enzyme grid including the top level -----------------------------------------------------
mech.E0_IDX = np.arange(1, len(mech.E0), 2)
mech.LOGE0_S = mech.LOGE0[mech.E0_IDX]
mech.SUB = (mech.PHI_IDX[:, None] * len(mech.E0) + mech.E0_IDX[None, :]).ravel()


def spain_cv():
    long = spain_fruit()
    W = D.wide(long)
    rng = np.random.default_rng(R.SEED)
    fold = np.empty(len(W), int)
    for t, idx in W.groupby(level="treatment").indices.items():
        fold[idx] = rng.permutation(len(idx)) % 5
    tasks = [(W.iloc[fold != v], W.iloc[fold == v], R.SPAIN_DAYS, R.SPAIN_DAYS, f"cv{v}", R.SEED + v, True)
             for v in range(5)]
    treat = W.index.get_level_values("treatment")
    tasks += [(W[treat != t], W[treat == t], R.SPAIN_DAYS, R.SPAIN_DAYS, f"loto-{t}", R.SEED + 50, False)
              for t in D.TREATMENTS]
    from concurrent.futures import ProcessPoolExecutor
    rows, params = [], []
    with ProcessPoolExecutor(max_workers=8) as pool:   # spawn re-imports this module, applying the patches
        for r, p in pool.map(R.evaluate_split, tasks):
            rows += r
            params += p
    return pd.DataFrame(rows), pd.DataFrame(params)


def chile():
    W_tr = D.wide(spain_fruit())
    W_te = D.wide(D.chile())
    rows, params = R.evaluate_split((W_tr, W_te, R.SPAIN_DAYS, R.CHILE_DAYS, "chile", R.SEED + 99, True))
    return pd.DataFrame(rows), pd.DataFrame(params)


def main():
    OUT.mkdir(exist_ok=True)
    noise = noise_from_spots()
    (OUT / "spot_noise.json").write_text(json.dumps(dict(
        pooled_spot_sd_by_day=noise,
        note="SD between the three impact spots of the same fruit and day (single spot reading). The fruit-level "
             "value averages three spots, so its noise SD is about this / sqrt(3)."), indent=2), encoding="utf-8")
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "spain"):
        s, p = spain_cv()
        s.to_csv(OUT / "spain_scores.csv", index=False)
        p.to_csv(OUT / "spain_mech_params.csv", index=False)
    if which in ("all", "chile"):
        c, p = chile()
        c.to_csv(OUT / "chile_scores.csv", index=False)
        p.to_csv(OUT / "chile_mech_params.csv", index=False)


if __name__ == "__main__":
    main()
