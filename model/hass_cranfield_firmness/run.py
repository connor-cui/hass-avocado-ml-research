"""Run the preregistered Cranfield firmness study (protocol.json).

    python run.py spain     # 5-fold fruit-grouped CV and leave-one-treatment-out on Spain
    python run.py freeze    # hash protocol, code and Spain results before Chile is touched
    python run.py chile     # one external run on Chile (12 C), all models trained on all Spain fruit
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import data as D
import mech
import ml

OUT = D.HERE / "results"
SEED = 20261130
SPAIN_DAYS = np.array([0.0, 2.0, 3.0, 4.0, 6.0])
CHILE_DAYS = np.array([0.0, 1.0, 3.0, 5.0, 7.0, 9.0, 11.0])
ML_MODELS = {"ridge": ml.Ridge, "gp": ml.GP, "mlp": ml.MLPEnsemble}


def groups_of(W, days):
    return [dict(treatment=t, T_C=float(g.index.get_level_values("temperature_C")[0]), Y=g.to_numpy(float), days=days)
            for t, g in W.groupby(level="treatment")]


def mech_forecasts(model, W, days, k):
    """Mechanistic forecasts for every fruit in W from its first k readings: dict of (n, later) arrays."""
    out = {key: np.full((len(W), len(days) - k), np.nan) for key in ("mean", "median", "lo80", "hi80")}
    for t, idx in W.groupby(level="treatment").indices.items():
        g = W.iloc[idx]
        T_C = float(g.index.get_level_values("temperature_C")[0])
        Y = g.to_numpy(float)
        f = model.forecast(t, T_C, Y[:, :k], days[:k], days[k:], rng=np.random.default_rng(SEED))
        for key in out:
            out[key][idx] = f[key]
    return out


def fit_mech(W, days, rate_mult=1.0, fit_rate=False):
    """Amendment 1 mechanistic model; with fit_rate, one global rate multiplier is profiled."""
    if not fit_rate:
        return mech.MechanisticE0(rate_mult=rate_mult).fit(groups_of(W, days))
    best = None
    for rm in (0.5, 1.0, 2.0, 4.0, 8.0):
        m = mech.MechanisticE0(rate_mult=rm).fit(groups_of(W, days))
        if best is None or m.nll < best.nll:
            best = m
    return best


def score(W, days, k, preds, model, fold, extra=None):
    Y = W.to_numpy(float)[:, k:]
    rows = []
    fruit = W.index.get_level_values("fruit")
    treat = W.index.get_level_values("treatment")
    for i in range(len(W)):
        ok = ~np.isnan(Y[i])
        if not ok.any():
            continue
        e = preds["median"][i][ok] - Y[i][ok]
        lo, hi = preds.get("lo80"), preds.get("hi80")
        cov = np.nan if lo is None else float(np.mean((lo[i][ok] <= Y[i][ok]) & (Y[i][ok] <= hi[i][ok])))
        ready_obs = Y[i][ok] <= CAL["ready_freq_hz"]
        ready_pred = preds["median"][i][ok] <= CAL["ready_freq_hz"]
        rows.append(dict(model=model, fold=fold, k=k, fruit=fruit[i], treatment=treat[i],
                         mae_hz=float(np.abs(e).mean()), bias_hz=float(e.mean()), coverage80=cov,
                         ready_accuracy=float(np.mean(ready_obs == ready_pred)), n_scored=int(ok.sum()),
                         **(extra or {})))
    return rows


def ml_forecasts(Model, W_tr, W_te, days_tr, days_te, k, seed):
    X, y, gi = ml.training_rows(W_tr, days_tr, k)
    m = Model().fit(X, y, gi, seed=seed)
    Yte = W_te.to_numpy(float)
    out = {key: np.full((len(W_te), len(days_te) - k), np.nan) for key in ("median", "lo80", "hi80")}
    treat = W_te.index.get_level_values("treatment")
    for j, d in enumerate(days_te[k:]):
        for t in set(treat):
            sel = treat == t
            mu, sd = m.predict(ml.design(Yte[sel, :k], days_te[:k], d, t))
            out["median"][sel, j] = mu
            out["lo80"][sel, j] = mu - 1.2816 * sd
            out["hi80"][sel, j] = mu + 1.2816 * sd
    return out


def hybrid_forecasts(W_tr, W_te, days_tr, days_te, k, mech_te, seed, inner):
    """Ridge on mechanistic residuals; training mechanistic forecasts are cross-fitted (3 inner folds)."""
    f_in, inner_models = inner
    mech_tr = np.full((len(W_tr), len(days_tr) - k), np.nan)
    for v, m in enumerate(inner_models):
        mech_tr[f_in == v] = mech_forecasts(m, W_tr.iloc[f_in == v], days_tr, k)["mean"]
    Ytr = W_tr.to_numpy(float)
    X, y, groups = [], [], []
    treat = W_tr.index.get_level_values("treatment")
    for j, d in enumerate(days_tr[k:]):
        for t in set(treat):
            sel = (treat == t) & ~np.isnan(Ytr[:, k + j])
            X.append(np.hstack([ml.design(Ytr[sel, :k], days_tr[:k], d, t), mech_tr[sel, j:j + 1]]))
            y.append(Ytr[sel, k + j] - mech_tr[sel, j])
            groups.append(np.flatnonzero(sel))
    r = ml.Ridge().fit(np.vstack(X), np.concatenate(y), np.concatenate(groups), seed=seed)
    Yte = W_te.to_numpy(float)
    out = {key: np.full((len(W_te), len(days_te) - k), np.nan) for key in ("median", "lo80", "hi80")}
    tte = W_te.index.get_level_values("treatment")
    for j, d in enumerate(days_te[k:]):
        for t in set(tte):
            sel = tte == t
            mu, sd = r.predict(np.hstack([ml.design(Yte[sel, :k], days_te[:k], d, t), mech_te["mean"][sel, j:j + 1]]))
            out["median"][sel, j] = mech_te["mean"][sel, j] + mu
            out["lo80"][sel, j] = out["median"][sel, j] - 1.2816 * sd
            out["hi80"][sel, j] = out["median"][sel, j] + 1.2816 * sd
    return out


def evaluate_split(args):
    """Fit every model on W_tr, forecast W_te, return score rows and fitted mechanistic parameters."""
    W_tr, W_te, days_tr, days_te, fold, seed, with_hybrid = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    rows, params = [], []
    t0 = time.time(); m = fit_mech(W_tr, days_tr); t_m = time.time() - t0
    t0 = time.time(); m2 = fit_mech(W_tr, days_tr, fit_rate=True); t_m2 = time.time() - t0
    params += [dict(fold=fold, variant="mechanistic", seconds=t_m, **m.params()),
               dict(fold=fold, variant="mechanistic_rate_refit", seconds=t_m2, **m2.params())]
    inner = None
    if with_hybrid:
        rng = np.random.default_rng(seed)
        f_in = rng.permutation(len(W_tr)) % 3
        inner = (f_in, [fit_mech(W_tr.iloc[f_in != v], days_tr) for v in range(3)])
    W_all = W_te
    for k in (1, 2):
        # deviation 1: every model is scored on the same fruit; fruit missing any of the first k
        # readings cannot be given to the ML models, so they are excluded for all models at that k
        W_te = W_all[~np.isnan(W_all.to_numpy(float)[:, :k]).any(1)]
        f_m = mech_forecasts(m, W_te, days_te, k)
        rows += score(W_te, days_te, k, f_m, "mechanistic", fold, dict(seconds=t_m))
        rows += score(W_te, days_te, k, mech_forecasts(m2, W_te, days_te, k), "mechanistic_rate_refit", fold,
                      dict(seconds=t_m2))
        known = W_te.to_numpy(float)[:, :k]
        pm = np.full((len(W_te), len(days_te) - k), np.nan)
        for t, idx in W_te.groupby(level="treatment").indices.items():
            pm[idx] = ml.population_mean(W_tr, days_tr, known[idx], days_te[:k], days_te[k:], t)
        rows += score(W_te, days_te, k, dict(median=pm), "population_mean", fold)
        rows += score(W_te, days_te, k, dict(median=ml.persistence(known, len(days_te) - k)), "persistence", fold)
        for name, Model in ML_MODELS.items():
            t0 = time.time()
            rows += score(W_te, days_te, k, ml_forecasts(Model, W_tr, W_te, days_tr, days_te, k, seed), name, fold,
                          dict(seconds=time.time() - t0))
        if with_hybrid:
            t0 = time.time()
            rows += score(W_te, days_te, k, hybrid_forecasts(W_tr, W_te, days_tr, days_te, k, f_m, seed, inner),
                          "hybrid", fold, dict(seconds=time.time() - t0))
    return rows, params


CAL = D.calibration()


def spain():
    W = D.wide(D.spain())
    rng = np.random.default_rng(SEED)
    fold = np.empty(len(W), int)
    for t, idx in W.groupby(level="treatment").indices.items():      # stratified by treatment
        fold[idx] = rng.permutation(len(idx)) % 5
    tasks = [(W.iloc[fold != v], W.iloc[fold == v], SPAIN_DAYS, SPAIN_DAYS, f"cv{v}", SEED + v, True) for v in range(5)]
    treat = W.index.get_level_values("treatment")
    tasks += [(W[treat != t], W[treat == t], SPAIN_DAYS, SPAIN_DAYS, f"loto-{t}", SEED + 50, False)
              for t in D.TREATMENTS]
    rows, params = [], []
    with ProcessPoolExecutor(max_workers=min(len(tasks), int(os.environ.get("WORKERS", "8")))) as pool:
        for r, p in pool.map(evaluate_split, tasks):
            rows += r
            params += p
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "spain_scores.csv", index=False)
    pd.DataFrame(params).to_csv(OUT / "spain_mech_params.csv", index=False)
    (OUT / "calibration.json").write_text(json.dumps(CAL, indent=2), encoding="utf-8")


def freeze():
    files = ["protocol.json", "data.py", "mech.py", "ml.py", "run.py", "results/spain_scores.csv",
             "results/spain_mech_params.csv", "results/calibration.json"]
    rec = {f: hashlib.sha256((D.HERE / f).read_bytes()).hexdigest() for f in files}
    rec["frozen_utc"] = pd.Timestamp.utcnow().isoformat()
    rec["note"] = "Chile has not been loaded by any model before this freeze."
    (OUT / "freeze.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print(json.dumps(rec, indent=2))


def chile():
    if not (OUT / "freeze.json").exists():
        raise SystemExit("Freeze the Spain analysis first (python run.py freeze).")
    W_tr = D.wide(D.spain())
    W_te = D.wide(D.chile())
    rows, params = evaluate_split((W_tr, W_te, SPAIN_DAYS, CHILE_DAYS, "chile", SEED + 99, True))
    pd.DataFrame(rows).to_csv(OUT / "chile_scores.csv", index=False)
    pd.DataFrame(params).to_csv(OUT / "chile_mech_params.csv", index=False)


if __name__ == "__main__":
    {"spain": spain, "freeze": freeze, "chile": chile}[sys.argv[1]]()
