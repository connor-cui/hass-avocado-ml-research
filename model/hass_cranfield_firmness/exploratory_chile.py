"""EXPLORATORY, POST HOC (not preregistered): decompose the Chile external result.

Re-creates the frozen k = 1 and k = 2 Chile forecasts (same code, seeds and Spain-only training;
nothing is fitted to Chile) and scores them (a) inside the Spain training horizon (days <= 6)
versus beyond it, and (b) by fruit size. Written after the confirmatory Chile result was seen,
so it can explain that result but cannot confirm anything.
"""
import json

import numpy as np
import pandas as pd

import data as D
import ml
import run as R


def forecasts(k):
    W_tr, W_all = D.wide(D.spain()), D.wide(D.chile())
    W_te = W_all[~np.isnan(W_all.to_numpy(float)[:, :k]).any(1)]
    m = R.fit_mech(W_tr, R.SPAIN_DAYS)
    out = {"mechanistic": R.mech_forecasts(m, W_te, R.CHILE_DAYS, k)["median"]}
    for name in ("mlp", "gp"):
        out[name] = R.ml_forecasts(R.ML_MODELS[name], W_tr, W_te, R.SPAIN_DAYS, R.CHILE_DAYS, k, R.SEED + 99)["median"]
    known = W_te.to_numpy(float)[:, :k]
    out["population_mean"] = ml.population_mean(W_tr, R.SPAIN_DAYS, known, R.CHILE_DAYS[:k], R.CHILE_DAYS[k:], "noBox")
    return W_te, out


def main():
    rows = []
    rng = np.random.default_rng(7)
    for k in (1, 2):
        W_te, f = forecasts(k)
        Y = W_te.to_numpy(float)[:, k:]
        days = R.CHILE_DAYS[k:]
        size = np.array([int(x.split("-")[1]) for x in W_te.index.get_level_values("fruit")])
        windows = {"days<=6 (inside training horizon)": days <= 6, "days>6 (beyond it)": days > 6}
        for wname, wmask in windows.items():
            for sname, smask in {"all": np.ones(len(size), bool), "size 18": size == 18, "size 22": size == 22}.items():
                per = {}
                for name, P in f.items():
                    e = np.abs(P[smask][:, wmask] - Y[smask][:, wmask])
                    b = (P[smask][:, wmask] - Y[smask][:, wmask])
                    per[name] = (np.nanmean(e, 1), np.nanmean(b))
                d = per["mechanistic"][0] - per["mlp"][0]
                d = d[np.isfinite(d)]
                bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
                rows.append(dict(k=k, window=wname, subset=sname, n_fruit=int(len(d)),
                                 **{f"mae_{n}": float(np.nanmean(v[0])) for n, v in per.items()},
                                 **{f"bias_{n}": float(v[1]) for n, v in per.items()},
                                 mech_minus_mlp=float(d.mean()), ci_low=float(np.quantile(bs, .025)),
                                 ci_high=float(np.quantile(bs, .975))))
    df = pd.DataFrame(rows)
    df.to_csv(D.HERE / "results" / "exploratory_chile_decomposition.csv", index=False)
    print(df.round(1).to_string())


if __name__ == "__main__":
    main()
