"""Test of one-parameter structural fixes for the under-predicted 20 C climacteric peak (2026-11-16).

Motivation (reports/Repurposing ML for Hass ripening.md): the published mechanism times the 20 C peak
correctly but under-predicts its height (barrel T02: about 0.76 vs 1.87 nmol/kg/s), and a single
temperature-independent capacity multiplier (M1) does not fix it. Gwanpua et al. (2018) fixed the
activation energy of ethylene biosynthesis at 0 (Table 2: EaC2H4 = 0), so temperature acts only through
the climacteric rate. Two single-parameter hypotheses are tested against the same 3-rate fold refit:

  * base  : refit Vmax, kdiff, kclim (= M0-CV-wide of the robustness stage, recomputed here)
  * ea_v  : base + activation energy of ethylene-production capacity, Vmax(T) = Vmax*exp(Ea_v/R*(1/283-1/T))
  * hill  : base + Hill exponent n on the ethylene activation of the climacteric switch,
            gas^n / (Km^n + gas^n) instead of gas / (Km + gas)

The protected step_2/mechanism.py is NOT edited. The variants reuse its functions (rates_at, initial_state,
ethylene_efflux, constants) and differ only in the two marked lines; with ea_v = 0 and n = 1 the variant
reproduces the published simulate() to solver tolerance (tests/test_structural_fixes.py).
All fitting uses outer-training barrels only; scores are on held-out barrels. With 5 barrels (two at 20 C),
any added parameter is weakly identified: profile likelihoods are reported, and nothing is adopted.
"""

from __future__ import annotations

import json
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

from . import model_adapters as legacy  # must precede joblib/sklearn (.deps path)
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize

import mechanism as mech  # the protected, unchanged mechanism module (on sys.path via the adapter)

TARGET = legacy.TARGET
TABLE2_CV = np.array([0.08 / 0.49, 0.33 / 1.36, 0.05 / 0.35])
PRIOR_WIDTH = 3.0                  # same weak prior as M0-CV-wide
EXTRA = {"base": None,
         "ea_v": dict(name="Ea_v_kJ_mol", start=0.0, low=-150.0, high=300.0, prior_sd=150.0),
         "hill": dict(name="hill_n", start=1.0, low=0.5, high=4.0, prior_sd=None)}
HISTORIES = legacy.verified_histories()


def simulate_variant(days, kelvin, chamber, parameters, ea_v_kj=0.0, hill=1.0):
    """Published simulate() with two optional, explicitly marked changes."""
    days = np.asarray(days, dtype=float)
    rates = mech.rates_at(kelvin, parameters)
    capacity = parameters[0] * math.exp(ea_v_kj * 1000.0 * (1 / mech.REFERENCE_K - 1 / kelvin) / mech.GAS_CONSTANT)  # CHANGE 1
    diffusion, ripening_rate, softening_rate, color_rate = rates

    def changes(time, state):
        gas, ripening, soft, soft_pre, firmness, color, color_pre, hue = state
        g = max(gas, 0.0)
        activation = g ** hill / (0.016 ** hill + g ** hill) if hill != 1.0 else gas / (0.016 + gas)  # CHANGE 2
        ripening_change = ripening_rate * activation * ripening * (1 - ripening)
        gas_change = capacity * ripening_change - diffusion * (gas - chamber(time))
        soft_activation = softening_rate * soft_pre * gas / (0.0019 + gas)
        color_activation = color_rate * color_pre * gas / (0.00047 + gas)
        return (gas_change, ripening_change, soft_activation, -soft_activation,
                -0.0045 * soft * (firmness - mech.FIRMNESS_FLOOR), color_activation, -color_activation,
                -0.0021 * color * (hue - mech.HUE_FLOOR))

    result = solve_ivp(changes, (0, days[-1]), mech.initial_state(rates[0]), method="LSODA", t_eval=days,
                       rtol=mech.RTOL, atol=mech.STATE_ATOL, max_step=0.5)
    if not result.success or result.y.shape != (8, len(days)) or not np.isfinite(result.y).all():
        raise RuntimeError(f"Variant solver failed: {result.message}")
    return mech.ethylene_efflux(result.y[0], rates[0])


def values(rows, parameters, task, ea_v_kj=0.0, hill=1.0):
    out = np.empty(len(rows))
    for barrel in legacy.group_names(rows):
        idx = [i for i, r in enumerate(rows) if r["barrel"] == barrel]
        first = rows[idx[0]]
        kelvin = float(first["temperature_C"]) + 273.15
        conversion = 1e-6 * 101325 / (8.314462618 * kelvin)
        if task == "protocol":
            inlet = float(first["inlet_numeric_uL_L"]) * conversion
            chamber = lambda t, v=inlet: v
        else:
            if "chamber_days" in first:
                d, g = np.asarray(first["chamber_days"], float), np.asarray(first["chamber_ethylene_uL_L"], float)
            else:
                d, g = HISTORIES[first["barrel_id"], first["gas_scenario"]]
            chamber = lambda t, d=d, g=g: float(np.interp(t, d, g)) * conversion
        times = sorted({float(rows[i]["storage_day"]) for i in idx})
        positive = [t for t in times if t > 0]
        predicted = {0.0: mech.INITIAL_EFFLUX}
        if positive:
            predicted.update(zip(positive, simulate_variant(positive, kelvin, chamber, parameters, ea_v_kj, hill)))
        for i in idx:
            out[i] = predicted[float(rows[i]["storage_day"])]
    return out


@dataclass
class VariantModel:
    task: str
    parameters: tuple
    ea_v_kj: float = 0.0
    hill: float = 1.0

    def predict(self, rows):
        return values(rows, self.parameters, self.task, self.ea_v_kj, self.hill)


def _unpack(z, variant):
    p = list(legacy.PUBLISHED)
    for k in range(3):
        p[k] *= math.exp(z[k])
    extra = z[3] if variant != "base" else None
    return tuple(p), (extra if variant == "ea_v" else 0.0), (extra if variant == "hill" else 1.0)


def objective_factory(real, task, variant, fixed_extra=None):
    y = np.array([r[TARGET] for r in real])
    barrels = legacy.group_names(real)
    index = {b: np.array([r["barrel"] == b for r in real]) for b in barrels}
    published = legacy.mechanism_values(real, legacy.PUBLISHED, task)
    sigma = max(1e-3, float(np.sqrt(np.mean((published - y) ** 2))))
    spec = EXTRA[variant]

    def objective(z):
        z = np.asarray(z, float)
        if fixed_extra is not None:
            z = np.r_[z, fixed_extra]
        if spec and not spec["low"] <= z[3] <= spec["high"]:
            return 1e6
        params, ea, hill = _unpack(z, variant)
        try:
            f = values(real, params, task, ea, hill)
        except (RuntimeError, ValueError, OverflowError):
            return 1e6
        sse = sum(float(np.mean((f[index[b]] - y[index[b]]) ** 2)) for b in barrels) * len(real) / len(barrels)
        value = 0.5 * sse / sigma ** 2 + 0.5 * float(np.sum((z[:3] / (TABLE2_CV * PRIOR_WIDTH)) ** 2))
        if spec and spec["prior_sd"]:
            value += 0.5 * (z[3] / spec["prior_sd"]) ** 2
        return value
    return objective, sigma


def fit_variant(real, task, variant, starts=6, maxfev=400, seed=20261116):
    objective, sigma = objective_factory(real, task, variant)
    spec = EXTRA[variant]
    rng = np.random.default_rng(seed)
    dim = 3 + (spec is not None)
    candidates = []
    for k in range(starts):
        z = np.zeros(dim) if k == 0 else rng.uniform(-0.7, 0.7, dim)
        if spec:
            z[3] = spec["start"] if k == 0 else rng.uniform(spec["low"] * 0.5 + spec["start"] * 0.5,
                                                            spec["high"] * 0.5 + spec["start"] * 0.5)
        candidates.append(z)
    best = None
    for start in candidates:
        res = minimize(objective, start, method="Nelder-Mead", options=dict(maxfev=maxfev, xatol=1e-3, fatol=1e-4))
        if best is None or res.fun < best.fun:
            best = res
    params, ea, hill = _unpack(best.x, variant)
    return VariantModel(task, params, ea, hill), dict(objective=float(best.fun), sigma=sigma,
                                                      multipliers=[float(math.exp(v)) for v in best.x[:3]],
                                                      extra=float(best.x[3]) if spec else None)


# ------------------------------------------------------------------ evaluation

def _job(args):
    scope, fold, held, task, variant = args
    primary = legacy.load_data()[0]
    real, test = legacy.split(primary, list(held))
    model, info = fit_variant(real, task, variant)
    pred = model.predict(legacy.blind(test))
    return dict(scope=scope, fold=fold, task=task, variant=variant, info=info,
                rows=[dict(barrel=r["barrel"], day=r["storage_day"], temperature_C=r["temperature_C"],
                           observed=r[TARGET], prediction=float(v)) for r, v in zip(test, pred)])


def _profile_job(args):
    task, variant, value = args
    primary = legacy.load_data()[0]
    objective, _ = objective_factory(primary, task, variant, fixed_extra=value)
    best = None
    for start in (np.zeros(3), np.full(3, 0.3), np.full(3, -0.3)):
        res = minimize(objective, start, method="Nelder-Mead", options=dict(maxfev=300, xatol=1e-3, fatol=1e-4))
        if best is None or res.fun < best.fun:
            best = res
    return dict(task=task, variant=variant, value=value, objective=float(best.fun))


def run(out_dir, workers=6):
    from .common import write_json, write_rows
    primary = legacy.load_data()[0]
    folds = [f for f in legacy.folds(primary) if f[1] != "temperature_5"]
    jobs = [(s, f, tuple(h), task, v) for s, f, h in folds for task in ("protocol", "replay")
            for v in ("base", "ea_v", "hill")]
    full_jobs = [("full_data", "all", tuple(), task, v) for task in ("protocol", "replay") for v in ("base", "ea_v", "hill")]
    profile_jobs = [(task, "ea_v", float(v)) for task in ("protocol", "replay") for v in np.linspace(-100, 250, 15)]
    profile_jobs += [(task, "hill", float(v)) for task in ("protocol", "replay") for v in np.linspace(0.6, 3.5, 15)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        held_out = list(pool.map(_job, jobs))
        full = list(pool.map(_job_full, full_jobs))
        profiles = list(pool.map(_profile_job, profile_jobs))

    rows, summary = [], []
    by = {}
    for res in held_out:
        for r in res["rows"]:
            rows.append(dict(scope=res["scope"], fold=res["fold"], task=res["task"], variant=res["variant"], **r))
        by.setdefault((res["task"], res["variant"]), []).append(res)
    write_rows(out_dir / "heldout_predictions.csv", rows)
    for (task, variant), results in sorted(by.items()):
        barrel_rows = [r for res in results if res["scope"] == "barrel_holdout" for r in res["rows"]]
        per_barrel = {}
        for r in barrel_rows:
            per_barrel.setdefault(r["barrel"], []).append(abs(r["prediction"] - r["observed"]))
        mae = {b: float(np.mean(v)) for b, v in per_barrel.items()}
        peaks = {}
        for b in ("T02", "T03"):
            own = sorted((r for r in barrel_rows if r["barrel"] == b), key=lambda r: r["day"])
            if own:
                i_obs = int(np.argmax([r["observed"] for r in own]))
                peaks[b] = dict(observed_peak=own[i_obs]["observed"], predicted_at_that_day=own[i_obs]["prediction"],
                                predicted_max=max(r["prediction"] for r in own))
        temp = {res["fold"]: float(np.mean([abs(r["prediction"] - r["observed"]) for r in res["rows"]]))
                for res in results if res["scope"] == "temperature_holdout"}
        extras = [res["info"]["extra"] for res in results if res["info"]["extra"] is not None]
        summary.append(dict(task=task, variant=variant, equal_barrel_mae=float(np.mean(list(mae.values()))),
                            worst_barrel_mae=max(mae.values()), **{f"mae_{b}": v for b, v in sorted(mae.items())},
                            temperature_10_mae=temp.get("temperature_10"), temperature_20_mae=temp.get("temperature_20"),
                            T02_peak_pred_vs_obs=f"{peaks['T02']['predicted_at_that_day']:.3f} vs {peaks['T02']['observed_peak']:.3f}",
                            T03_peak_pred_vs_obs=f"{peaks['T03']['predicted_at_that_day']:.3f} vs {peaks['T03']['observed_peak']:.3f}",
                            extra_parameter_by_fold=json.dumps([round(e, 3) for e in extras])))
    write_rows(out_dir / "heldout_summary.csv", summary)

    # In-sample information criteria on all 30 rows (Gaussian likelihood with a common sigma per task).
    ic = []
    for res in full:
        n = len(res["rows"])
        resid = np.array([r["prediction"] - r["observed"] for r in res["rows"]])
        k = 3 + (res["variant"] != "base")
        rss = float(np.sum(resid ** 2))
        aic = n * math.log(rss / n) + 2 * k
        ic.append(dict(task=res["task"], variant=res["variant"], parameters=k, rss=rss,
                       aicc=aic + 2 * k * (k + 1) / (n - k - 1), bic=n * math.log(rss / n) + k * math.log(n),
                       fitted_extra=res["info"]["extra"], multipliers=json.dumps(res["info"]["multipliers"])))
    write_rows(out_dir / "full_data_information_criteria.csv", ic)
    for p in profiles:
        p["delta_objective"] = p["objective"] - min(q["objective"] for q in profiles
                                                    if (q["task"], q["variant"]) == (p["task"], p["variant"]))
    write_rows(out_dir / "profile_likelihood.csv", profiles)
    write_json(out_dir / "structural_fixes.json", dict(summary=summary, information_criteria=ic,
                                                        profiles=profiles))
    return dict(summary=summary, information_criteria=ic, profiles=profiles)


def _job_full(args):
    _, _, _, task, variant = args
    primary = legacy.load_data()[0]
    model, info = fit_variant(primary, task, variant)
    pred = model.predict(legacy.blind(primary))
    return dict(scope="full_data", fold="all", task=task, variant=variant, info=info,
                rows=[dict(barrel=r["barrel"], day=r["storage_day"], observed=r[TARGET], prediction=float(v))
                      for r, v in zip(primary, pred)])
