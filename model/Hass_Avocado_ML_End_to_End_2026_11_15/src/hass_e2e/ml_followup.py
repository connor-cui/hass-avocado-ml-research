"""Luck checks and follow-up applications for the cold-storage ML result.

Criteria are declared in results/ml_benchmark/LUCK_CHECK_DECLARATION.md (written before this ran). Training is
always the 7 E69 series (or a leave-one-out subset of them). The digitised 5 C series are only ever predicted.
"""

from __future__ import annotations

import itertools
import math
import warnings
from concurrent.futures import ProcessPoolExecutor

from . import ml_benchmark as mb  # imports model_adapters first (.deps path)
import numpy as np
from scipy.optimize import minimize, minimize_scalar

from . import eaks_5c_test as t5
from .common import write_json, write_rows

PUBLISHED = tuple(mb.legacy.PUBLISHED)
COLUMNS = ("day", "storage_t", "weeks", "chilled", "thermal", "chill_weeks", "mech_log_efflux", "mech_log_gas", "mech_frac")
FROZEN_XGB = dict(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, reg_lambda=1.0)
FROZEN_GBM = dict(n_estimators=200, max_depth=3, learning_rate=0.1, subsample=0.8)
BOUND = 1.5


# ------------------------------------------------------------------ data and features

def with_conditions(rows, chill_threshold=5.0):
    out = []
    for r in rows:
        r = dict(r)
        r["chilled"] = 1.0 if r["storage_t"] == 0.0 else 0.0
        r["thermal"] = mb.thermal_days([(r["storage_t"], 7 * r["weeks"]), (20.0, r["day"])])
        r["chill_weeks"] = r["weeks"] if r["storage_t"] <= chill_threshold and r["weeks"] > 0 else 0.0
        out.append(r)
    return out


def attach_mechanism(rows, params=PUBLISHED):
    m = mb.mechanism_outputs("E69", rows, params)
    out = []
    for r in rows:
        e, g, f = m[r["id"]]
        out.append(dict(r, mech=e, mech_log_efflux=math.log(e + 1.0), mech_log_gas=g, mech_frac=f))
    return out


def load(chill_threshold=5.0):
    e = attach_mechanism(with_conditions(mb.build_e69(), chill_threshold))
    f = attach_mechanism(with_conditions(t5.load_5c(), chill_threshold))
    return e, f


def matrix(rows, drop=()):
    cols = [c for c in COLUMNS if c not in drop]
    return np.array([[r[c] for c in cols] for r in rows], float)


def weights(rows):
    return mb._group_weights(rows)


def fit_predict(train, test, kind="xgb", params=None, drop=(), seed=0, y_override=None):
    y = np.array([r["y"] for r in train]) if y_override is None else np.asarray(y_override, float)
    if kind == "xgb":
        from xgboost import XGBRegressor
        est = XGBRegressor(**{**FROZEN_XGB, **(params or {})}, random_state=seed, verbosity=0)
    else:
        from sklearn.ensemble import GradientBoostingRegressor
        est = GradientBoostingRegressor(**{**FROZEN_GBM, **(params or {})}, random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        est.fit(matrix(train, drop), np.log(y + 1.0), sample_weight=weights(train))
        pred = np.exp(est.predict(matrix(test, drop))) - 1.0
    return np.clip(pred, 0.0, BOUND * float(y.max()))


def mae_by_series(rows, pred, y=None):
    y = np.array([r["y"] for r in rows]) if y is None else np.asarray(y)
    by = {}
    for r, p, o in zip(rows, pred, y):
        by.setdefault(r["group"], []).append(abs(p - o))
    return float(np.mean([np.mean(v) for v in by.values()])), {g: float(np.mean(v)) for g, v in by.items()}


def scale_fit(rows):
    m = np.array([r["mech"] for r in rows])
    y = np.array([r["y"] for r in rows])
    return float(max(0.05, m @ y / max(m @ m, 1e-12)))


def mechanism_pred(train, test):
    s = scale_fit(train)
    return np.array([s * r["mech"] for r in test])


def logo(e, predictor):
    """Leave-one-series-out over E69 with a predictor(train, test) -> predictions."""
    preds = {}
    for g in sorted({r["group"] for r in e}):
        tr = [r for r in e if r["group"] != g]
        te = [r for r in e if r["group"] == g]
        for r, p in zip(te, predictor(tr, te)):
            preds[r["id"]] = p
    return mae_by_series(e, [preds[r["id"]] for r in e])


# ------------------------------------------------------------------ 1. permutation null

def _perm_job(perms):
    e, f = load()
    groups = sorted({r["group"] for r in e})
    cond = {g: next((r["storage_t"], r["weeks"]) for r in e if r["group"] == g) for g in groups}
    out = []
    for perm in perms:
        mapping = {g: cond[groups[i]] for g, i in zip(groups, perm)}
        rows = [dict(r, storage_t=mapping[r["group"]][0], weeks=mapping[r["group"]][1]) for r in e]
        rows = attach_mechanism(with_conditions(rows))
        out.append((tuple(perm), mae_by_series(f, fit_predict(rows, f))[0]))
    return out


def permutation_null(workers=11):
    perms = list(itertools.permutations(range(7)))
    chunks = [perms[i::workers * 4] for i in range(workers * 4)]
    results = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(_perm_job, chunks):
            results += part
    true = dict(results)[tuple(range(7))]
    values = np.array([v for _, v in results])
    return dict(n=len(values), true_mae=true, p_value=float(np.mean(values <= true + 1e-12)),
                null_median=float(np.median(values)), null_5th=float(np.percentile(values, 5)),
                values=values.tolist())


# ------------------------------------------------------------------ main

def run(out_dir, workers=11):
    e, f = load()
    mech_5c = mae_by_series(f, mechanism_pred(e, f))
    xgb_5c = mae_by_series(f, fit_predict(e, f))
    gbm_5c = mae_by_series(f, fit_predict(e, f, kind="gbm"))
    summary = dict(reproduce=dict(mechanism=mech_5c, xgb=xgb_5c, gbm=gbm_5c))
    ref = mech_5c[0]

    # 1 permutation null
    perm = permutation_null(workers)
    write_json(out_dir / "permutation_null.json", perm)
    summary["1_permutation"] = {k: v for k, v in perm.items() if k != "values"}
    summary["1_permutation"]["pass"] = perm["p_value"] <= 0.05

    # 2 seeds
    seeds = []
    for kind in ("xgb", "gbm"):
        for s in range(50):
            seeds.append(dict(kind=kind, seed=s, mae=mae_by_series(f, fit_predict(e, f, kind=kind, seed=s))[0]))
    write_rows(out_dir / "seeds.csv", seeds)
    frac = {k: float(np.mean([r["mae"] < ref for r in seeds if r["kind"] == k])) for k in ("xgb", "gbm")}
    summary["2_seeds"] = dict(fraction_beating_mechanism=frac,
                              range={k: [min(r["mae"] for r in seeds if r["kind"] == k),
                                         max(r["mae"] for r in seeds if r["kind"] == k)] for k in ("xgb", "gbm")},
                              **{"pass": min(frac.values()) >= 0.9})

    # 3 hyperparameter neighbourhood
    grid = []
    for d, lr, n in itertools.product((1, 2, 3, 4, 6), (0.02, 0.05, 0.1, 0.3), (100, 300, 600)):
        m = mae_by_series(f, fit_predict(e, f, params=dict(max_depth=d, learning_rate=lr, n_estimators=n)))[0]
        grid.append(dict(depth=d, learning_rate=lr, n_estimators=n, mae=m, beats_mechanism=m < ref))
    write_rows(out_dir / "hyper_grid.csv", grid)
    fg = float(np.mean([g["beats_mechanism"] for g in grid]))
    summary["3_hyper_grid"] = dict(fraction_beating_mechanism=fg, median_mae=float(np.median([g["mae"] for g in grid])),
                                   worst=max(g["mae"] for g in grid), **{"pass": fg >= 0.8})

    # 4 digitisation noise
    rng = np.random.default_rng(20261117)
    p_ml, p_m = fit_predict(e, f), mechanism_pred(e, f)
    y5 = np.array([r["y"] for r in f])
    diffs = []
    for _ in range(5000):
        yn = np.maximum(0, y5 + rng.uniform(-15, 15, len(y5)))
        diffs.append(mae_by_series(f, p_m, yn)[0] - mae_by_series(f, p_ml, yn)[0])
    ytr = np.array([r["y"] for r in e])
    refits = []
    for _ in range(100):
        yn = np.maximum(0, ytr + rng.uniform(-15, 15, len(ytr)))
        noisy = [dict(r, y=v) for r, v in zip(e, yn)]
        refits.append(mae_by_series(f, mechanism_pred(noisy, f))[0] - mae_by_series(f, fit_predict(noisy, f))[0])
    summary["4_digitisation"] = dict(test_noise_fraction_ml_better=float(np.mean(np.array(diffs) > 0)),
                                     test_noise_median_gain=float(np.median(diffs)),
                                     train_noise_fraction_ml_better=float(np.mean(np.array(refits) > 0)),
                                     train_noise_median_gain=float(np.median(refits)),
                                     **{"pass": np.mean(np.array(diffs) > 0) >= 0.95 and np.mean(np.array(refits) > 0) >= 0.9})

    # 5 feature ablation (5 C test + frozen-hyperparameter LOGO on E69)
    ablations = {"full": (), "no_mechanism_features": ("mech_log_efflux", "mech_log_gas", "mech_frac"),
                 "no_chill_weeks": ("chill_weeks",), "no_thermal": ("thermal",),
                 "no_chill_information": ("chill_weeks", "chilled"),
                 "no_storage_conditions": ("storage_t", "weeks", "chilled", "thermal", "chill_weeks"),
                 "mechanism_features_and_day_only": ("storage_t", "weeks", "chilled", "thermal", "chill_weeks"),
                 "conditions_only_no_mechanism": ("mech_log_efflux", "mech_log_gas", "mech_frac"),
                 "no_day": ("day",), "no_internal_gas_or_fraction": ("mech_log_gas", "mech_frac")}
    rows = []
    for name, drop in ablations.items():
        t = mae_by_series(f, fit_predict(e, f, drop=drop))
        lo = logo(e, lambda tr, te, d=drop: fit_predict(tr, te, drop=d))
        rows.append(dict(ablation=name, dropped=";".join(drop), mae_5C=t[0], logo_E69=lo[0],
                         **{f"5C_{k}": v for k, v in t[1].items()}))
    rows.append(dict(ablation="mechanism_alone", dropped="", mae_5C=ref,
                     logo_E69=logo(e, mechanism_pred)[0], **{f"5C_{k}": v for k, v in mech_5c[1].items()}))
    write_rows(out_dir / "ablation.csv", rows)
    summary["5_ablation"] = {r["ablation"]: dict(mae_5C=r["mae_5C"], logo_E69=r["logo_E69"]) for r in rows}

    # 6 chilling-threshold sensitivity
    thr = {}
    for label, t in (("chilled_if_<=5C (declared)", 5.0), ("chilled_if_<5C (5C not chilling)", 4.9),
                     ("chilled_if_0C_only", 0.0), ("chilled_if_<=10C", 10.0)):
        e2, f2 = load(t)
        thr[label] = mae_by_series(f2, fit_predict(e2, f2))[0]
    summary["6_threshold"] = thr

    # 7 stronger mechanism baselines and the chilling-damage equation
    summary["7_mechanism_baselines"] = mechanism_baselines(e, f)

    # 8 physical sanity grid
    summary["8_sanity"] = sanity_grid(out_dir, e)

    # applications
    summary["app_sparse_equation"] = sparse_equation(e, f)
    summary["app_early_forecast"] = early_forecast(out_dir, e, f)
    write_json(out_dir / "summary.json", summary)
    _figures(out_dir, e, f, perm)
    return summary


# ------------------------------------------------------------------ 7. mechanism baselines / damage equation

def _damage(rows, a, tc):
    return np.array([math.exp(-a * r["weeks"] * max(0.0, tc - r["storage_t"])) for r in rows])


def _fit_mech_params(train, damage_tc=None):
    """Refit log kclim, log kdiff, scale (and damage rate a) on log(y+1); other parameters stay published."""
    def build(theta):
        p = list(PUBLISHED)
        p[1], p[2] = PUBLISHED[1] * math.exp(theta[0]), PUBLISHED[2] * math.exp(theta[1])
        return tuple(p)

    def loss(theta):
        try:
            rows = attach_mechanism(train, build(theta))
        except Exception:  # noqa: BLE001
            return 1e6
        m = np.array([r["mech"] for r in rows]) * math.exp(theta[2])
        if damage_tc is not None:
            m = m * _damage(rows, math.exp(theta[3]), damage_tc)
        y = np.array([r["y"] for r in rows])
        w = weights(rows)
        return float(np.sum(w * (np.log(m + 1) - np.log(y + 1)) ** 2) + 0.05 * (theta[0] ** 2 + theta[1] ** 2))

    x0 = [0.0, 0.0, math.log(scale_fit(train))] + ([math.log(0.05)] if damage_tc is not None else [])
    res = minimize(loss, x0, method="Nelder-Mead", options=dict(maxfev=400, xatol=1e-3, fatol=1e-5))
    return build(res.x), res.x


def _mech_refit_predict(train, test, damage_tc=None):
    params, theta = _fit_mech_params(train, damage_tc)
    rows = attach_mechanism(test, params)
    m = np.array([r["mech"] for r in rows]) * math.exp(theta[2])
    if damage_tc is not None:
        m = m * _damage(rows, math.exp(theta[3]), damage_tc)
    return m


def _scale_damage_predict(train, test, tc):
    """Published mechanism x scale x exp(-a D): 2 parameters fitted on log(y+1)."""
    def loss(theta):
        m = np.array([r["mech"] for r in train]) * math.exp(theta[0]) * _damage(train, math.exp(theta[1]), tc)
        y = np.array([r["y"] for r in train])
        return float(np.sum(weights(train) * (np.log(m + 1) - np.log(y + 1)) ** 2))
    res = minimize(loss, [math.log(scale_fit(train)), math.log(0.05)], method="Nelder-Mead")
    return np.array([r["mech"] for r in test]) * math.exp(res.x[0]) * _damage(test, math.exp(res.x[1]), tc), res.x


def mechanism_baselines(e, f):
    out = {}
    nonchilled = [r for r in e if r["storage_t"] != 0.0]
    out["published_scale_all7"] = dict(mae_5C=mae_by_series(f, mechanism_pred(e, f))[0], logo_E69=logo(e, mechanism_pred)[0])
    out["published_scale_nonchilled"] = dict(mae_5C=mae_by_series(f, mechanism_pred(nonchilled, f))[0])
    out["refit_kclim_kdiff_scale"] = dict(mae_5C=mae_by_series(f, _mech_refit_predict(e, f))[0],
                                          logo_E69=logo(e, _mech_refit_predict)[0])
    for tc in (5.0, 7.0, 10.0, 12.0):
        pred, theta = _scale_damage_predict(e, f, tc)
        out[f"published_x_damage_Tc{tc:g}"] = dict(
            mae_5C=mae_by_series(f, pred)[0], damage_rate_per_degree_week=math.exp(theta[1]),
            logo_E69=logo(e, lambda tr, te, t=tc: _scale_damage_predict(tr, te, t)[0])[0])
    out["refit_plus_damage_Tc7"] = dict(mae_5C=mae_by_series(f, _mech_refit_predict(e, f, 7.0))[0])
    return out


# ------------------------------------------------------------------ 8. sanity grid

def sanity_grid(out_dir, e):
    temps, weeks_list, days = (0.0, 2.0, 5.0, 7.0, 10.0), (0, 1, 2, 3, 4, 5, 6), list(range(1, 13))
    grid = []
    for t, w in itertools.product(temps, weeks_list):
        t_eff = 20.0 if w == 0 else t
        rows = [dict(id=f"G{t}_{w}_{d}", group=f"{t}C {w}wk", day=float(d), storage_t=t_eff, weeks=float(w), y=0.0)
                for d in days]
        rows = attach_mechanism(with_conditions(rows))
        p = fit_predict(e, rows)
        m = mechanism_pred(e, rows)
        grid.append(dict(temperature=t, weeks=w, ml_peak=float(p.max()), ml_peak_day=int(days[int(p.argmax())]),
                         mech_peak=float(m.max()), mech_peak_day=int(days[int(m.argmax())]), ml_curve=p.round(2).tolist()))
    write_rows(out_dir / "sanity_grid.csv", [{k: v for k, v in g.items() if k != "ml_curve"} for g in grid])
    write_json(out_dir / "sanity_grid_curves.json", grid)
    g = {(r["temperature"], r["weeks"]): r for r in grid}
    control = g[(0.0, 0)]["ml_peak"]
    violations = []
    for w in (4, 5, 6):
        if g[(5.0, w)]["ml_peak"] < g[(0.0, w)]["ml_peak"] - 1e-9:
            violations.append(f"(a) {w} wk: 5C peak {g[(5.0, w)]['ml_peak']:.0f} < 0C peak {g[(0.0, w)]['ml_peak']:.0f}")
    for w0, w1 in zip(weeks_list[1:], weeks_list[2:]):
        if g[(10.0, w1)]["ml_peak_day"] > g[(10.0, w0)]["ml_peak_day"]:
            violations.append(f"(b) 10C: peak day {g[(10.0, w1)]['ml_peak_day']} at {w1} wk > {g[(10.0, w0)]['ml_peak_day']} at {w0} wk")
    for t in (0.0, 2.0, 5.0, 7.0, 10.0):
        ratio = g[(t, 2)]["ml_peak"] / control
        if not 0.5 <= ratio <= 1.5:
            violations.append(f"(c) 2 wk at {t:g}C: peak {g[(t, 2)]['ml_peak']:.0f} = {ratio:.2f} x control {control:.0f}")
    return dict(control_peak=control, violations=violations, n_violations=len(violations),
                **{"pass": not violations})


# ------------------------------------------------------------------ applications

def sparse_equation(e, f):
    """Lasso on the log residual of the scaled mechanism with a small physical library; alpha by LOGO."""
    from sklearn.linear_model import Lasso

    def lib(rows):
        cols = {"chill_weeks": [r["chill_weeks"] for r in rows],
                "chill_weeks*day": [r["chill_weeks"] * r["day"] for r in rows],
                "chill_weeks*mech_frac": [r["chill_weeks"] * r["mech_frac"] for r in rows],
                "storage_weeks": [r["weeks"] for r in rows],
                "storage_weeks*day": [r["weeks"] * r["day"] for r in rows],
                "thermal": [r["thermal"] for r in rows], "day": [r["day"] for r in rows],
                "mech_frac": [r["mech_frac"] for r in rows]}
        return list(cols), np.array(list(cols.values()), float).T

    def predictor(alpha):
        def p(tr, te):
            s = scale_fit(tr)
            names, x = lib(tr)
            mu, sd = x.mean(0), x.std(0) + 1e-9
            target = np.log(np.array([r["y"] for r in tr]) + 1) - np.log(s * np.array([r["mech"] for r in tr]) + 1)
            model = Lasso(alpha=alpha, max_iter=50000).fit((x - mu) / sd, target, sample_weight=weights(tr))
            _, xt = lib(te)
            out = np.exp(np.log(s * np.array([r["mech"] for r in te]) + 1) + model.predict((xt - mu) / sd)) - 1
            p.model, p.names, p.sd = model, names, sd
            return np.clip(out, 0, BOUND * max(r["y"] for r in tr))
        return p

    scores = {a: logo(e, predictor(a))[0] for a in (0.003, 0.01, 0.03, 0.1, 0.3)}
    best = min(scores, key=scores.get)
    pr = predictor(best)
    pred = pr(e, f)
    terms = {n: float(c / s) for n, c, s in zip(pr.names, pr.model.coef_, pr.sd) if abs(c) > 1e-6}
    return dict(alpha_logo_scores=scores, alpha=best, logo_E69=scores[best], mae_5C=mae_by_series(f, pred)[0],
                selected_terms_per_unit=terms, intercept=float(pr.model.intercept_),
                note="alpha chosen by LOGO on E69 only; 5C never used")


def _map_update(pred_early, y_early, sigma=0.3, omega=0.5):
    def loss(b):
        return float(np.sum((np.log(np.asarray(y_early) + 1) - np.log(np.asarray(pred_early) * math.exp(b) + 1)) ** 2)
                     / sigma ** 2 + b ** 2 / omega ** 2)
    return minimize_scalar(loss, bounds=(-3, 3), method="bounded").x


def early_forecast(out_dir, e, f):
    rows_out = []
    folds = [(g, [r for r in e if r["group"] != g], [r for r in e if r["group"] == g]) for g in sorted({r["group"] for r in e})]
    folds += [(g, e, [r for r in f if r["group"] == g]) for g in sorted({r["group"] for r in f})]
    for k in (2, 3):
        for g, tr, te in folds:
            te = sorted(te, key=lambda r: r["day"])
            early, late = te[:k], te[k:]
            y_e, y_l = [r["y"] for r in early], np.array([r["y"] for r in late])
            base = {"mechanism": mechanism_pred(tr, te), "ml_xgb": fit_predict(tr, te)}
            for name, p in base.items():
                p_e, p_l = p[:k], p[k:]
                b = _map_update(p_e, y_e)
                for label, pl in ((name, p_l), (name + "+MAP", p_l * math.exp(b))):
                    rows_out.append(dict(k=k, series=g, source="5C untouched" if tr is e else "E69 LOGO",
                                         method=label, mae_rest=float(np.mean(np.abs(pl - y_l))),
                                         peak_day_error=abs(float([r["day"] for r in late][int(np.argmax(pl))]) -
                                                            float([r["day"] for r in late][int(np.argmax(y_l))]))))
            rows_out.append(dict(k=k, series=g, source="5C untouched" if tr is e else "E69 LOGO", method="persistence",
                                 mae_rest=float(np.mean(np.abs(y_e[-1] - y_l))), peak_day_error=None))
    write_rows(out_dir / "early_forecast.csv", rows_out)
    summary = {}
    for k in (2, 3):
        for src in ("E69 LOGO", "5C untouched"):
            sub = [r for r in rows_out if r["k"] == k and r["source"] == src]
            summary[f"k={k} {src}"] = {m: float(np.mean([r["mae_rest"] for r in sub if r["method"] == m]))
                                      for m in dict.fromkeys(r["method"] for r in sub)}
    return summary


def _figures(out_dir, e, f, perm):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.hist(perm["values"], bins=60, color="#9bb8e0")
    ax.axvline(perm["true_mae"], color="#3b7dd8", lw=2, label=f"true labels: {perm['true_mae']:.1f}")
    ax.axvline(mae_by_series(f, mechanism_pred(e, f))[0], color="#c33", ls="--", label="mechanism alone")
    ax.set_xlabel("5 C untouched-test MAE (uL/kg/h)")
    ax.set_ylabel("label permutations")
    ax.set_title(f"Shuffled storage conditions (all {perm['n']}); p = {perm['p_value']:.4f}")
    ax.legend(fontsize=8)
    fig.savefig(out_dir / "fig_permutation_null.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
