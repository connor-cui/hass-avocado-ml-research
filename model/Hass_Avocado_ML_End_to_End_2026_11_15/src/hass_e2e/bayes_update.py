"""Bayesian (MAP) early-data updating of a barrel-level capacity effect (test added 2026-11-16).

Motivation: the 20 C miss is a barrel-level departure (T02 peaks at 1.88 vs T03 1.25 despite 10x less
ethylene), not a temperature-structural error: one-parameter structural fixes made held-out error worse.
Pharmacometric MAP forecasting (population model + random-effect prior + a few samples of the new unit)
is the principled way to adapt to such a unit (reports/Hass ethylene peak variability.md).

Procedure, for every held-out barrel (leave-one-barrel-out; nothing from the held-out barrel is used
except its first k measurements, exactly as in the Phase 4 initialized task):
  1. Population mechanism: Vmax, kdiff, kclim refitted on the 4 training barrels (M0-CV-wide).
  2. Random-effect scale: each TRAINING barrel's own log-capacity effect b_i is fitted with the population
     parameters fixed; omega^2 = (sum b_i^2 + 0.5^2) / (n + 1) (half-normal-type prior, scale 0.5 on the
     log scale, Gelman 2006), sigma = pooled residual SD after those fits.
  3. MAP for the held-out barrel from its first k points: minimise sum (y - f(b))^2 / (2 sigma^2) + b^2 / (2 omega^2).
  4. Forecast the remaining points; compare with (a) no update (b = 0) and (b) the Phase 4 prefix-scale gain,
     on the SAME suffix rows. Metrics: equal-barrel MAE and log-scale MAE |log(y+c) - log(yhat+c)|, c = 0.01.
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor

from . import model_adapters as legacy  # must precede joblib/sklearn (.deps path)
import numpy as np
from scipy.optimize import minimize_scalar

from .robustness import RefitMechanism, refit_mechanism

TARGET = legacy.TARGET
C = 0.01
PRIOR_SCALE = 0.5


def _scaled(params, b):
    p = list(params)
    p[0] *= math.exp(b)
    return tuple(p)


def _barrel_effect(rows, params, task, sigma=None, omega=None):
    y = np.array([r[TARGET] for r in rows])

    def objective(b):
        f = legacy.mechanism_values(rows, _scaled(params, b), task)
        value = float(np.sum((f - y) ** 2))
        if sigma is not None:
            value = value / (2 * sigma ** 2) + b ** 2 / (2 * omega ** 2)
        return value
    return float(minimize_scalar(objective, bounds=(-2.5, 2.5), method="bounded",
                                 options=dict(xatol=1e-4)).x)


def _job(args):
    held, task, ks = args
    primary = legacy.load_data()[0]
    real, test = legacy.split(primary, [held])
    population, info = refit_mechanism(real, task, prior="wide")
    params = population.parameters
    effects, residuals = [], []
    for barrel in legacy.group_names(real):
        own = [r for r in real if r["barrel"] == barrel]
        b = _barrel_effect(own, params, task)
        effects.append(b)
        residuals += list(legacy.mechanism_values(own, _scaled(params, b), task) - [r[TARGET] for r in own])
    omega = math.sqrt((sum(e ** 2 for e in effects) + PRIOR_SCALE ** 2) / (len(effects) + 1))
    sigma = max(1e-3, float(np.sqrt(np.mean(np.square(residuals)))))
    test = sorted(test, key=lambda r: r["storage_day"])
    out = []
    for k in ks:
        if len(test) <= k:
            continue
        prefix, suffix = test[:k], test[k:]
        b = _barrel_effect(prefix, params, task, sigma, omega)
        observed = np.array([r[TARGET] for r in suffix])
        blind = legacy.blind(suffix)
        updated = RefitMechanism(task, _scaled(params, b)).predict(blind)
        none = population.predict(blind)
        # Phase 4 prefix-scale gain on the same population model (for a like-for-like comparison).
        pre = population.predict(legacy.blind(prefix))
        denom = float(np.sum(pre ** 2))
        gain = 1.0 if denom <= 1e-16 else float(np.clip((np.dot(pre, [r[TARGET] for r in prefix]) / denom + 1) / 2, .5, 2))
        scaled = none * gain
        for label, values in (("no_update", none), ("prefix_gain_phase4", scaled), ("map_update", updated)):
            out.append(dict(barrel=held, task=task, k=k, method=label, suffix_points=len(suffix),
                            mae=float(np.mean(abs(values - observed))),
                            log_mae=float(np.mean(abs(np.log(values + C) - np.log(observed + C)))),
                            b=b if label == "map_update" else (math.log(gain) if label.startswith("prefix") else 0.0),
                            omega=omega, sigma=sigma, training_effects=[round(e, 3) for e in effects]))
    return out


def run(out_dir, ks=(1, 2, 3), workers=6):
    import json
    from .common import write_json, write_rows
    primary = legacy.load_data()[0]
    jobs = [(b, task, ks) for b in legacy.group_names(primary) for task in ("protocol", "replay")]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [r for res in pool.map(_job, jobs) for r in res]
    for r in rows:
        r["training_effects"] = json.dumps(r["training_effects"])
    write_rows(out_dir / "metrics" / "tables" / "21b_map_update_per_barrel.csv", rows)
    summary = []
    for task in ("protocol", "replay"):
        for k in ks:
            for method in ("no_update", "prefix_gain_phase4", "map_update"):
                own = [r for r in rows if r["task"] == task and r["k"] == k and r["method"] == method]
                if own:
                    summary.append(dict(task=task, k=k, method=method, barrels=len(own),
                                        equal_barrel_mae=float(np.mean([r["mae"] for r in own])),
                                        equal_barrel_log_mae=float(np.mean([r["log_mae"] for r in own])),
                                        barrels_improved_vs_no_update=sum(
                                            r["mae"] < next(q["mae"] for q in rows if q["task"] == task and q["k"] == k
                                                            and q["barrel"] == r["barrel"] and q["method"] == "no_update")
                                            for r in own) if method != "no_update" else None))
    write_rows(out_dir / "metrics" / "tables" / "21_map_update_summary.csv", summary)
    write_json(out_dir / "audits" / "map_update.json", dict(
        summary=summary, recommended_minimum_points=2,
        rule="Update a new barrel only once at least 2 early measurements exist (k = 1 was worse than no update "
             "in the development test); all k = 1-3 are reported, none is selected on outer results."))
    return summary
