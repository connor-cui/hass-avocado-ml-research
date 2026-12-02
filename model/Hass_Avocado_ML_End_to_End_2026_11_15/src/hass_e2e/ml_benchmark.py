"""Exhaustive, honest ML benchmark on the clean Hass datasets (added 2026-11-17).

Datasets (never pooled; each keeps its own units and clock):
  * G55  Gwanpua et al. (2018) Figure 3: all 9 calibration barrels (5/10/20 C x air/1/10 uL/L), 55 means,
         nmol/kg/s, groups = barrels. (The earlier pipeline used only the 5 barrels with measured gas.)
  * E69  Eaks (1983): 7 condition series (0 or 10 C for 2/4/6 weeks, then 20 C; plus a direct 20 C control),
         69 means, uL/kg/h (native units), groups = series.

Validation: outer leave-one-group-out; every hyperparameter, every model choice and every fitted step
(scalers, mechanism refits, scale factors, synthetic generators) is fitted on outer-training groups only and
tuned by inner leave-one-group-out. Thousands of configurations are scored, so the HONEST headline is the
"select-the-whole-configuration-inside-each-fold" score (nested AutoML-style selection); per-configuration
outer scores are descriptive and subject to the winner's curse.

Configuration space = model family x hyperparameter grid x hybrid mode x feature set x synthetic arm:
  hybrid modes: pure (raw / log target), mechanism-as-feature (raw / log), additive residual on the mechanism,
                multiplicative (log-residual) correction of the mechanism
  feature sets: base conditions; base + thermal time (Arrhenius-equivalent days at 20 C, Ea from Table 2)
  synthetic arms: none; Gaussian 5 % x8 (negative control); mechanistic scenarios (+/-10 % Vmax / kclim)
The mechanism for G55 is refitted inside each training set (Vmax, kdiff, kclim; wide Table 2 prior), because
the published parameters were fitted to these barrels. For E69 the published mechanism (never fitted to Eaks)
is simulated through the storage schedule and only a scale factor is fitted per training set.
"""

from __future__ import annotations

import itertools
import json
import math
import re
import warnings
from concurrent.futures import ProcessPoolExecutor

from . import model_adapters as legacy  # must precede joblib/sklearn (.deps path)
import numpy as np
from scipy.integrate import solve_ivp

import mechanism as mech

TARGET = legacy.TARGET
EA_CLIM = 59000.0
UL_PER_NMOL_20C = 1e-9 * 3600 * 8.314462618 * 293.15 / 101325 * 1e9  # nmol/kg/s -> uL/kg/h at 20 C, 1 atm
C_LOG = {"G55": 0.01, "E69": 1.0}


# ------------------------------------------------------------------ data

def thermal_days(segments):
    """Arrhenius-equivalent days at 20 C for a list of (temperature_C, days) segments (climacteric Ea)."""
    return float(sum(d * math.exp(EA_CLIM / mech.GAS_CONSTANT * (1 / 293.15 - 1 / (t + 273.15))) for t, d in segments))


def build_g55():
    primary, extra = legacy.load_data()[0], legacy.load_data()[1]
    rows = []
    for r in list(primary) + list(extra):
        rows.append(dict(id=r["observation_id"], group=r["barrel"], day=float(r["storage_day"]),
                         temperature=float(r["temperature_C"]), inlet=float(r["inlet_numeric_uL_L"]),
                         thermal=thermal_days([(float(r["temperature_C"]), float(r["storage_day"]))]),
                         y=float(r[TARGET]), raw=r))
    return rows


def build_e69():
    import sys
    from .common import PATHS
    sys.path.insert(0, str(PATHS["workspace_root"] / "scripts"))
    import ethylene_dataset as ed
    _, meta = ed.load_master()
    eaks = meta[meta.study_id.eq("STUDY-db729d7c4b")]
    rows = []
    for r in eaks.itertuples():
        label = r.experimental_group
        match = re.search(r"(\d+) weeks at (\d+)", label)
        if "control" in label:
            storage_t, weeks = 20.0, 0.0
        elif match:
            weeks, storage_t = float(match.group(1)), float(match.group(2))
        else:
            raise ValueError(f"unparsed Eaks label: {label!r}")
        day = float(r.time_days)
        rows.append(dict(id=r.observation_id, group=label.split("|")[2].strip(), day=day, storage_t=storage_t,
                         weeks=weeks, chilled=1.0 if storage_t == 0.0 else 0.0,
                         thermal=thermal_days([(storage_t, 7 * weeks), (20.0, day)]), y=float(r.ethylene_uL_kg_h)))
    return rows


# ------------------------------------------------------------------ mechanism helpers

def _simulate_segments(segments, chamber_ul, parameters, sample_days_last):
    """Simulate (temperature_C, duration) segments; return efflux nmol/kg/s and states at the requested days of
    the LAST segment. Rates change between segments; the published functions are reused unchanged."""
    state = None
    for k, (temp_c, duration) in enumerate(segments):
        kelvin = temp_c + 273.15
        rates = mech.rates_at(kelvin, parameters)
        conversion = 1e-6 * 101325 / (8.314462618 * kelvin)
        gas_out = chamber_ul * conversion
        if state is None:
            state = mech.initial_state(rates[0])

        def rhs(t, s, rates=rates, gas_out=gas_out):
            return mech.rhs(s, gas_out, parameters[0], rates)

        last = k == len(segments) - 1
        t_eval = sorted(set(sample_days_last)) if last else [duration]
        end = max(t_eval) if last else duration
        if end <= 0:
            continue
        sol = solve_ivp(rhs, (0, end), state, method="LSODA", t_eval=t_eval, rtol=mech.RTOL, atol=mech.STATE_ATOL,
                        max_step=0.5)
        if not sol.success:
            raise RuntimeError(sol.message)
        if not last:
            state = sol.y[:, -1]
        else:
            efflux = mech.ethylene_efflux(sol.y[0], rates[0])
            return dict(zip(t_eval, efflux)), dict(zip(t_eval, sol.y[0])), dict(zip(t_eval, sol.y[1]))
    raise RuntimeError("empty schedule")


def mechanism_outputs(dataset, rows, parameters):
    """Per row: mechanism efflux (dataset units), log internal ethylene and climacteric fraction."""
    out = {}
    by_group = {}
    for r in rows:
        by_group.setdefault(r["group"], []).append(r)
    for group, own in by_group.items():
        days = [r["day"] for r in own if r["day"] > 0]
        if dataset == "G55":
            first = own[0]
            eff, gas, frac = _simulate_segments([(first["temperature"], max(days))], first["inlet"], parameters, days)
            scale = 1.0
        else:
            first = own[0]
            segs = [(first["storage_t"], 7 * first["weeks"])] if first["weeks"] > 0 else []
            segs.append((20.0, max(days)))
            eff, gas, frac = _simulate_segments(segs, 0.0, parameters, days)
            scale = UL_PER_NMOL_20C
        for r in own:
            d = r["day"]
            if d <= 0:
                out[r["id"]] = (mech.INITIAL_EFFLUX * scale, -12.0, 0.24)
            else:
                out[r["id"]] = (float(eff[d]) * scale, float(math.log(max(gas[d], 1e-9))), float(frac[d]))
    return out


_MECH_CACHE = {}


def fit_mechanism(dataset, train_rows):
    """G55: refit Vmax/kdiff/kclim on the training barrels (wide prior). E69: published parameters.
    Results are looked up in a cache keyed by the exact set of training groups (filled by precompute)."""
    if dataset == "E69":
        return tuple(legacy.PUBLISHED)
    key = frozenset(r["group"] for r in train_rows)
    if key in _MECH_CACHE:
        return _MECH_CACHE[key]
    from .robustness import refit_mechanism
    model, _ = refit_mechanism([r["raw"] for r in train_rows], "protocol", prior="wide", starts=4)
    return model.parameters


# ------------------------------------------------------------------ configuration space

def model_space():
    from sklearn.ensemble import (ExtraTreesRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor,
                                  RandomForestRegressor, AdaBoostRegressor)
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, ConstantKernel, Matern, WhiteKernel, RationalQuadratic
    from sklearn.kernel_ridge import KernelRidge
    from sklearn.linear_model import (BayesianRidge, ElasticNet, HuberRegressor, Lasso, LinearRegression, Ridge)
    from sklearn.cross_decomposition import PLSRegression
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.neural_network import MLPRegressor
    from sklearn.svm import SVR
    from sklearn.tree import DecisionTreeRegressor
    try:
        from xgboost import XGBRegressor
    except ImportError:  # pragma: no cover
        XGBRegressor = None
    gp = lambda k: GaussianProcessRegressor(kernel=k, normalize_y=True, n_restarts_optimizer=2, random_state=0)
    space = {
        "linear_ols": ("poly1", [lambda: LinearRegression()]),
        "ridge_poly2": ("poly2", [lambda a=a: Ridge(alpha=a) for a in (0.01, 0.1, 1.0, 10.0)]),
        "ridge_poly3": ("poly3", [lambda a=a: Ridge(alpha=a) for a in (0.1, 1.0, 10.0)]),
        "lasso_poly2": ("poly2", [lambda a=a: Lasso(alpha=a, max_iter=20000) for a in (0.001, 0.01, 0.1)]),
        "elasticnet_poly2": ("poly2", [lambda a=a: ElasticNet(alpha=a, l1_ratio=0.5, max_iter=20000) for a in (0.001, 0.01, 0.1)]),
        "bayesian_ridge_poly2": ("poly2", [lambda: BayesianRidge()]),
        "huber_poly2": ("poly2", [lambda e=e: HuberRegressor(epsilon=e, alpha=1e-3, max_iter=2000) for e in (1.35, 2.0)]),
        "pls_poly2": ("poly2", [lambda n=n: PLSRegression(n_components=n) for n in (1, 2, 3)]),
        "kernel_ridge_rbf": ("scaled", [lambda a=a, g=g: KernelRidge(kernel="rbf", alpha=a, gamma=g)
                                        for a in (0.01, 0.1, 1.0) for g in (0.1, 0.5)]),
        "svr_rbf": ("scaled", [lambda c=c, e=e: SVR(C=c, epsilon=e, gamma="scale") for c in (1.0, 10.0, 100.0) for e in (0.01, 0.1)]),
        "gp_rbf": ("scaled", [lambda: gp(ConstantKernel() * RBF(np.ones(1)) + WhiteKernel())]),
        "gp_matern": ("scaled", [lambda: gp(ConstantKernel() * Matern(nu=1.5) + WhiteKernel())]),
        "gp_rq": ("scaled", [lambda: gp(ConstantKernel() * RationalQuadratic() + WhiteKernel())]),
        "knn": ("scaled", [lambda k=k: KNeighborsRegressor(n_neighbors=k, weights="distance") for k in (2, 3, 5)]),
        "decision_tree": ("raw", [lambda d=d: DecisionTreeRegressor(max_depth=d, min_samples_leaf=2, random_state=0) for d in (2, 3, 4)]),
        "random_forest": ("raw", [lambda l=l: RandomForestRegressor(n_estimators=200, min_samples_leaf=l, random_state=0) for l in (1, 3)]),
        "extra_trees": ("raw", [lambda l=l: ExtraTreesRegressor(n_estimators=300, min_samples_leaf=l, random_state=0) for l in (1, 3)]),
        "gradient_boosting": ("raw", [lambda lr=lr, d=d: GradientBoostingRegressor(learning_rate=lr, max_depth=d, n_estimators=200,
                                                                                    subsample=0.8, random_state=0)
                                      for lr in (0.05, 0.1) for d in (2, 3)]),
        "hist_gradient_boosting": ("raw", [lambda lr=lr: HistGradientBoostingRegressor(learning_rate=lr, max_depth=3, min_samples_leaf=3,
                                                                                         max_iter=200, random_state=0) for lr in (0.05, 0.1)]),
        "adaboost": ("raw", [lambda: AdaBoostRegressor(n_estimators=100, random_state=0)]),
        "mlp_small": ("scaled", [lambda a=a: MLPRegressor(hidden_layer_sizes=(16,), alpha=a, max_iter=4000, random_state=0)
                                 for a in (1e-3, 1e-1, 1.0)]),
        "mlp_medium": ("scaled", [lambda a=a: MLPRegressor(hidden_layer_sizes=(32, 32), alpha=a, max_iter=4000, random_state=0)
                                  for a in (1e-2, 1.0)]),
        "mlp_deep": ("scaled", [lambda a=a: MLPRegressor(hidden_layer_sizes=(64, 64, 64), alpha=a, max_iter=4000, random_state=0)
                                for a in (1e-2, 1.0)]),
    }
    if XGBRegressor is not None:
        space["xgboost"] = ("raw", [lambda d=d: XGBRegressor(n_estimators=300, max_depth=d, learning_rate=0.05, subsample=0.8,
                                                             reg_lambda=1.0, verbosity=0, random_state=0) for d in (2, 3)])
    return space


MODES = ("pure_raw", "pure_log", "feature_raw", "feature_log", "residual", "log_residual")
FEATURES = ("base", "thermal")
# Round settings. Round 1 = no bound, no physiology set. Round 2 (results/ml_benchmark/ROUND2_DECLARATION.md):
# training-only clip to [0, 1.5 x max training target] and the E69 chilling-dose feature set.
SETTINGS = {"bound": None, "physiology": False}
ROUNDS = {1: {"bound": None, "physiology": False}, 2: {"bound": 1.5, "physiology": True}}
SYNTH = ("none", "gaussian", "mechanistic")


def _x(dataset, rows, mech_out, feature_set, with_mech):
    if dataset == "G55":
        cols = [[r["day"], r["temperature"], math.log1p(r["inlet"])] for r in rows]
    else:
        cols = [[r["day"], r["storage_t"], r["weeks"], r["chilled"]] for r in rows]
    x = np.array(cols, float)
    extra = []
    if feature_set in ("thermal", "physiology"):
        extra.append([r["thermal"] for r in rows])
    if feature_set == "physiology":
        extra.append([r["weeks"] if r["storage_t"] <= 5.0 else 0.0 for r in rows])
    if with_mech:
        extra += [[math.log(mech_out[r["id"]][0] + C_LOG[dataset]) for r in rows],
                  [mech_out[r["id"]][1] for r in rows], [mech_out[r["id"]][2] for r in rows]]
    return np.column_stack([x] + [np.array(e, float) for e in extra]) if extra else x


def _pipeline(kind, estimator):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler
    if kind.startswith("poly"):
        return make_pipeline(StandardScaler(), PolynomialFeatures(int(kind[-1]), include_bias=False), StandardScaler(), estimator)
    if kind == "scaled":
        return make_pipeline(StandardScaler(), estimator)
    return estimator


def _fit_predict(dataset, model, kind, ctor, mode, feature_set, synth, train, test, mech_train, mech_test, scale):
    """One fit on `train` and prediction on `test` (all objects already training-only)."""
    c = C_LOG[dataset]
    with_mech = mode.startswith("feature")
    rows, y, w = list(train), np.array([r["y"] for r in train]), _group_weights(train)
    mech_all = dict(mech_train)
    if synth != "none":
        extra_rows, extra_y, extra_w = _synthetic(dataset, train, synth, mech_train, scale)
        rows, y, w = rows + extra_rows, np.r_[y, extra_y], np.r_[w * 0.5, extra_w]
        mech_all.update({r["id"]: mech_train[r["parent"]] for r in extra_rows})
    x = _x(dataset, rows, mech_all, feature_set, with_mech)
    xt = _x(dataset, test, mech_test, feature_set, with_mech)
    base_tr = np.array([scale * mech_all[r["id"]][0] for r in rows])
    base_te = np.array([scale * mech_test[r["id"]][0] for r in test])
    if mode in ("pure_raw", "feature_raw"):
        target, back = y, (lambda p: p)
    elif mode in ("pure_log", "feature_log"):
        target, back = np.log(y + c), (lambda p: np.exp(p) - c)
    elif mode == "residual":
        target, back = y - base_tr, (lambda p: base_te + p)
    else:
        target, back = np.log(y + c) - np.log(base_tr + c), (lambda p: np.exp(np.log(base_te + c) + p) - c)
    est = _pipeline(kind, ctor())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            last = est.steps[-1][0] if hasattr(est, "steps") else None
            if last:
                est.fit(x, target, **{f"{last}__sample_weight": w})
            else:
                est.fit(x, target, sample_weight=w)
        except TypeError:
            est.fit(x, target)
        pred = np.ravel(est.predict(xt))
    pred = np.maximum(0.0, back(pred))
    if SETTINGS["bound"] is not None:  # training-only physical bound (round 2)
        pred = np.minimum(pred, SETTINGS["bound"] * float(np.max([r["y"] for r in train])))
    if not np.isfinite(pred).all():
        pred = np.where(np.isfinite(pred), pred, base_te if mode in ("residual", "log_residual") else np.median(y))
    return pred


def _group_weights(rows):
    counts = {}
    for r in rows:
        counts[r["group"]] = counts.get(r["group"], 0) + 1
    return np.array([1.0 / counts[r["group"]] for r in rows])


def _synthetic(dataset, train, synth, mech_train, scale):
    """Training-only descendants; total synthetic weight = 50 % of each parent's group weight."""
    w = _group_weights(train)
    rows, ys, ws = [], [], []
    if synth == "gaussian":
        rng = np.random.default_rng(20261117)
        for r, wr in zip(train, w):
            for k in range(8):
                rows.append(dict(r, id=f"{r['id']}#g{k}", parent=r["id"]))
                ys.append(max(0.0, r["y"] * (1 + 0.05 * rng.standard_normal())))
                ws.append(wr * 0.5 / 8)
    else:
        for r, wr in zip(train, w):
            base = scale * mech_train[r["id"]][0]
            for k, f in enumerate((0.9, 1.1)):
                rows.append(dict(r, id=f"{r['id']}#m{k}", parent=r["id"]))
                ys.append(max(0.0, base * f))
                ws.append(wr * 0.5 / 2)
    return rows, np.array(ys), np.array(ws)


def _scale(dataset, train, mech_train):
    if dataset == "G55":
        return 1.0
    m = np.array([mech_train[r["id"]][0] for r in train])
    y = np.array([r["y"] for r in train])
    return float(max(0.05, np.dot(m, y) / max(np.dot(m, m), 1e-12)))


def _mae_by_group(rows, pred):
    by = {}
    for r, p in zip(rows, pred):
        by.setdefault(r["group"], []).append(abs(p - r["y"]))
    return float(np.mean([np.mean(v) for v in by.values()]))


# ------------------------------------------------------------------ worker: one outer fold, all configurations

def _refit_job(groups):
    data = build_g55()
    return tuple(sorted(groups)), tuple(fit_mechanism("G55", [r for r in data if r["group"] in groups]))


def precompute_mechanisms(workers):
    """All G55 outer (8-barrel) and inner (7-barrel) training sets, each fitted once on its own barrels."""
    groups = sorted({r["group"] for r in build_g55()})
    sets = [frozenset(groups) - {a} for a in groups] + [frozenset(groups) - {a, b} for a, b in itertools.combinations(groups, 2)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return {frozenset(k): v for k, v in pool.map(_refit_job, sets)}


def _outer_job(args):
    dataset, held, configs, cache, settings = args
    _MECH_CACHE.update(cache)
    SETTINGS.update(settings)
    data = build_g55() if dataset == "G55" else build_e69()
    groups = sorted({r["group"] for r in data})
    train = [r for r in data if r["group"] != held]
    test = [r for r in data if r["group"] == held]
    space = model_space()
    params_outer = fit_mechanism(dataset, train)
    mech_outer = mechanism_outputs(dataset, data, params_outer)
    scale_outer = _scale(dataset, train, mech_outer)
    inner_groups = [g for g in groups if g != held]
    inner = {}
    for g in inner_groups:
        itr = [r for r in train if r["group"] != g]
        p = fit_mechanism(dataset, itr)
        mo = mechanism_outputs(dataset, train, p)
        inner[g] = (itr, [r for r in train if r["group"] == g], mo, _scale(dataset, itr, mo))
    results = []
    for (model, mode, feature_set, synth) in configs:
        kind, ctors = space[model]
        best = None
        for h, ctor in enumerate(ctors):
            scores = []
            for g, (itr, iva, mo, sc) in inner.items():
                try:
                    pred = _fit_predict(dataset, model, kind, ctor, mode, feature_set, synth, itr, iva, mo, mo, sc)
                    scores.append(_mae_by_group(iva, pred))
                except Exception:  # noqa: BLE001 - a failing hyperparameter is simply not selected
                    scores.append(float("inf"))
            inner_score = float(np.mean(scores))
            if best is None or inner_score < best[0]:
                best = (inner_score, h)
        try:
            pred = _fit_predict(dataset, model, kind, ctors[best[1]], mode, feature_set, synth, train, test,
                                mech_outer, mech_outer, scale_outer)
        except Exception:  # noqa: BLE001
            pred = np.full(len(test), np.nan)
        results.append(dict(dataset=dataset, held=held, model=model, mode=mode, features=feature_set, synthetic=synth,
                            hyper_index=best[1], inner_score=best[0] if math.isfinite(best[0]) else None,
                            predictions=[float(p) if math.isfinite(p) else None for p in pred]))
    base = dict(dataset=dataset, held=held, test_ids=[r["id"] for r in test], observed=[r["y"] for r in test],
                days=[r["day"] for r in test],
                mechanism=[scale_outer * mech_outer[r["id"]][0] for r in test],
                mechanism_inner_score=float(np.mean([_mae_by_group(iva, [sc * mo[r["id"]][0] for r in iva])
                                                     for _, (itr, iva, mo, sc) in inner.items()])),
                train_mean_curve=_mean_curve(train, test), mechanism_parameters=list(params_outer), scale=scale_outer)
    return base, results


def _mean_curve(train, test):
    """Naive baseline: mean of training groups' values at the same day (nearest available day)."""
    by_day = {}
    for r in train:
        by_day.setdefault(r["day"], []).append(r["y"])
    days = np.array(sorted(by_day))
    return [float(np.mean(by_day[days[np.argmin(abs(days - r['day']))]])) for r in test]


def configurations(dataset="G55"):
    space = model_space()
    out = []
    feature_sets = FEATURES + (("physiology",) if SETTINGS["physiology"] and dataset == "E69" else ())
    for model in space:
        for mode in MODES:
            for fs in feature_sets:
                out.append((model, mode, fs, "none"))
            for synth in ("gaussian", "mechanistic"):
                out.append((model, mode, "base", synth))
    return out


def run(out_dir, workers=10, datasets=("G55", "E69"), chunk=40, round_number=1):
    from .common import write_json, write_rows
    SETTINGS.update(ROUNDS[round_number])
    write_json(out_dir / "settings.json", dict(round=round_number, **SETTINGS))
    cache = precompute_mechanisms(workers) if "G55" in datasets else {}
    write_json(out_dir / "mechanism_refits.json", [dict(training_groups=sorted(k), parameters=list(v)) for k, v in cache.items()])
    jobs = []
    for dataset in datasets:
        data = build_g55() if dataset == "G55" else build_e69()
        configs = configurations(dataset)
        for held in sorted({r["group"] for r in data}):
            for i in range(0, len(configs), chunk):
                jobs.append((dataset, held, configs[i:i + chunk], cache if dataset == "G55" else {}, dict(SETTINGS)))
    bases, results = {}, []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for base, res in pool.map(_outer_job, jobs):
            bases[(base["dataset"], base["held"])] = base
            results += res
    write_json(out_dir / "raw_results.json", dict(bases=[dict(v) for v in bases.values()], results=results))
    return bases, results
