"""Research-backed robustness analyses (added 2026-11-16 after deep research; see
reports/Small data hybrid ethylene ML.md and research/ml_principles_applied.md).

None of these change the predeclared Phase 4 comparison. They answer the audit's open questions:

1. Fair mechanistic baseline ("M0-CV"). The published parameters were estimated from these barrels,
   so M0 is an in-sample reference (Kapoor & Narayanan 2023 leakage type L1.1). Here the identifiable
   ethylene-submodel rates (Vmax_C2H4, kdiff_ref, kclim_ref; Gwanpua 2018 Table 2) are refitted inside
   every outer fold, in log space, by multistart Nelder-Mead:
     * M0-CV-prior: penalised toward Table 2 with the Table 2 coefficient of variation as the prior
       width (equivalent to a log-normal prior; Villaverde et al. calibration protocol);
     * M0-CV-wide: the same prior with widths x3 (Table 2 was itself fitted on these barrels, so a
       Table 2-centred prior partly reinstates the leak; the wide prior weakens that anchor);
     * M0-CV-free: no prior, multipliers bounded to [0.2, 5].
   Other parameters (Arrhenius energies, Km values, initial states) stay at published values, so the
   refit is only PARTLY out-of-sample; this is disclosed in every output.
2. (Removed 2026-11-16: the hard-shrunk residual hybrid "H1" gave no gain; see archive/rejected_experiments.)
   It was: M0-CV-wide + quadratic Ridge on the residual,
   with alpha (including alpha = infinity, i.e. the mechanism alone) chosen by inner leave-one-barrel-out
   in which the mechanism is refitted on the inner-training barrels only.
3. Paired inference with 5 barrels: per-barrel differences, t-interval (df = 4), exact sign-flip test
   (32 sign patterns; smallest two-sided p = 0.0625) and an exact sign-flip equivalence test (TOST) with a
   predeclared margin (config/experiment_protocol.json -> equivalence_margin).
4. Augmentation diagnostics: 20 independent Gaussian draws (negative control), a deliberately wrong
   simulator for the mechanistic arm (does the 'benefit' survive a wrong mechanism? then it is generic
   shrinkage), and a learning curve over the synthetic share.
Outer folds: 5 whole-barrel holdouts plus the 10 C (interpolation) and 20 C (extrapolation) temperature
holdouts. The 5 C temperature fold is omitted because it is identical to the T08 barrel fold.
"""

from __future__ import annotations

import itertools
import json
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

from . import model_adapters as legacy  # must precede joblib/sklearn (.deps path)
import numpy as np
from scipy.optimize import minimize
from scipy.stats import t as student_t

TARGET = legacy.TARGET
FIT_INDEX = (0, 1, 2)                       # Vmax_C2H4, kdiff_ref, kclim_ref
TABLE2_CV = (0.08 / 0.49, 0.33 / 1.36, 0.05 / 0.35)
BOUNDS = (math.log(0.2), math.log(5.0))
S0 = dict(name="S0", method="Real only", share=0.0)


# ------------------------------------------------------------------ 1. fold-refit mechanism

@dataclass
class RefitMechanism:
    task: str
    parameters: tuple

    def predict(self, rows):
        return legacy.mechanism_values(rows, self.parameters, self.task)


def _parameters(log_multipliers):
    p = list(legacy.PUBLISHED)
    for index, value in zip(FIT_INDEX, log_multipliers):
        p[index] = p[index] * math.exp(value)
    return tuple(p)


PRIOR_SCALE = {True: 1.0, "wide": 3.0}


def refit_mechanism(real, task, prior=True, starts=6, maxfev=260, seed=20261116):
    """Multistart log-space refit of (Vmax, kdiff, kclim) on TRAINING rows only."""
    if any("synthetic_id" in r for r in real):
        raise ValueError("Mechanism refit uses real training rows only")
    barrels = legacy.group_names(real)
    y = np.array([r[TARGET] for r in real])
    index = {b: np.array([r["barrel"] == b for r in real]) for b in barrels}
    published = legacy.mechanism_values(real, legacy.PUBLISHED, task)
    # Noise scale for the Gaussian likelihood: RMS residual of the published model on the TRAINING rows.
    sigma = max(1e-3, float(np.sqrt(np.mean((published - y) ** 2))))

    def objective(z):
        if prior is False and (np.any(z < BOUNDS[0]) or np.any(z > BOUNDS[1])):
            return 1e6
        try:
            f = legacy.mechanism_values(real, _parameters(z), task)
        except (RuntimeError, ValueError):
            return 1e6
        # Equal-barrel weighting: every barrel contributes the same total likelihood weight.
        sse = sum(float(np.mean((f[index[b]] - y[index[b]]) ** 2)) for b in barrels) * len(real) / len(barrels)
        value = 0.5 * sse / sigma ** 2
        if prior:
            width = np.asarray(TABLE2_CV) * PRIOR_SCALE[prior]
            value += 0.5 * float(np.sum((np.asarray(z) / width) ** 2))
        return value

    rng = np.random.default_rng(seed)
    # Latin-hypercube-style starts in [-1, 1] (log units), plus the published values.
    lhs = (np.argsort(rng.random((starts - 1, 3)), axis=0) + rng.random((starts - 1, 3))) / (starts - 1) * 2 - 1
    candidates = [np.zeros(3), *lhs]
    best = None
    for start in candidates:
        result = minimize(objective, start, method="Nelder-Mead",
                          options=dict(maxfev=maxfev, xatol=1e-3, fatol=1e-4))
        if best is None or result.fun < best.fun:
            best = result
    return RefitMechanism(task, _parameters(best.x)), dict(
        log_multipliers=[float(v) for v in best.x], multipliers=[float(math.exp(v)) for v in best.x],
        objective=float(best.fun), sigma=sigma, prior=prior, starts=len(candidates),
        training_barrels=barrels)


# ------------------------------------------------------------------ outer evaluation (parallel)

def outer_folds(primary):
    return [f for f in legacy.folds(primary) if f[1] != "temperature_5"]


def _job(args):
    scope, fold, held, task, kind = args
    primary = legacy.load_data()[0]
    real, test = legacy.split(primary, list(held))
    if kind == "M0-CV-prior":
        model, info = refit_mechanism(real, task, prior=True)
    elif kind == "M0-CV-wide":
        model, info = refit_mechanism(real, task, prior="wide")
    elif kind == "M0-CV-free":
        model, info = refit_mechanism(real, task, prior=False)
    else:
        raise ValueError(kind)
    values = model.predict(legacy.blind(test))
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise RuntimeError(f"Nonphysical prediction from {kind} in {fold}")
    return dict(scope=scope, fold=fold, task=task, model=kind, info=info,
                rows=[dict(barrel=r["barrel"], observation_id=r["observation_id"], day=r["storage_day"],
                           temperature_C=r["temperature_C"], observed=r[TARGET], prediction=float(v))
                      for r, v in zip(test, values)])


def evaluate_refits(primary, workers=6):
    jobs = [(scope, fold, tuple(held), task, kind)
            for scope, fold, held in outer_folds(primary)
            for task in ("protocol", "replay")
            for kind in ("M0-CV-prior", "M0-CV-wide", "M0-CV-free")]  # H1 rejected 2026-11-16 (no gain)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_job, jobs))


# ------------------------------------------------------------------ 3. paired inference

def sign_flip_p(d, alternative="two-sided"):
    """Exact sign-flip (randomisation) test of mean(d) = 0 over all 2^n sign patterns."""
    d = np.asarray(d, float)
    observed = d.mean()
    flips = np.array(list(itertools.product((1, -1), repeat=len(d))))
    means = (flips * d).mean(axis=1)
    if alternative == "less":
        return float(np.mean(means <= observed + 1e-15))
    if alternative == "greater":
        return float(np.mean(means >= observed - 1e-15))
    return float(np.mean(abs(means) >= abs(observed) - 1e-15))


def paired_inference(candidate, reference, margin):
    """candidate/reference: {barrel: MAE}. Negative differences = candidate better."""
    barrels = sorted(set(candidate) & set(reference))
    d = np.array([candidate[b] - reference[b] for b in barrels])
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1)) if n > 1 else float("nan")
    half = float(student_t.ppf(0.975, n - 1) * sd / math.sqrt(n)) if n > 1 else float("nan")
    p_upper = sign_flip_p(d - margin, "less")      # H0: mean >= +margin
    p_lower = sign_flip_p(d + margin, "greater")   # H0: mean <= -margin
    p_noninferior = p_upper
    return dict(barrels=n, mean_difference=mean, sd_difference=sd, t95_low=mean - half, t95_high=mean + half,
                barrels_better=int(np.sum(d < 0)), sign_flip_p_two_sided=sign_flip_p(d),
                equivalence_p=max(p_upper, p_lower), equivalent_at_5pct=max(p_upper, p_lower) <= 0.05,
                noninferiority_p=p_noninferior, noninferior_at_5pct=p_noninferior <= 0.05,
                smallest_possible_two_sided_p=2 / 2 ** n if n else None, margin=margin,
                differences={b: float(v) for b, v in zip(barrels, d)})


# ------------------------------------------------------------------ 4. augmentation diagnostics

def gaussian_draws(primary, draws=20):
    from .sensitivity import gaussian_seed_sensitivity
    return gaussian_seed_sensitivity(primary, offsets=tuple(range(0, draws * 1000, 1000)))


def _mech_arm(share):
    return dict(name=f"S3_share_{share:g}", method="Train-calibrated mechanism", share=share)


def share_curve_and_wrong_simulator(primary, shares=(0.1, 0.25, 0.5, 0.65, 0.8, 0.9, 0.95)):
    import methods  # Phase 4 module
    from unittest.mock import patch

    barrels = legacy.group_names(primary)

    def mae(model_name, arm):
        values = []
        for held in barrels:
            real, test = legacy.split(primary, [held])
            fitted, *_ = legacy.fit(real, "replay", model_name, arm)
            values.append(float(np.mean(abs(fitted.predict(legacy.blind(test)) - [r[TARGET] for r in test]))))
        return float(np.mean(values)), values

    rows = []
    for model_name in ("M2", "M4"):
        base, _ = mae(model_name, S0)
        rows.append(dict(model=model_name, simulator="none (real only)", share=0.0, equal_barrel_mae=base))
        for share in shares:
            legacy.clear_caches()
            value, _ = mae(model_name, _mech_arm(share))
            rows.append(dict(model=model_name, simulator="train-calibrated mechanism", share=share,
                             equal_barrel_mae=value))
    # Wrong simulator: the scenario centre is deliberately distorted (kdiff x3, kclim x0.5).
    original = methods.capacity_parameters

    def wrong(multiplier):
        p = list(original(multiplier))
        p[1] *= 3.0
        p[2] *= 0.5
        return tuple(p)

    for model_name in ("M2", "M4"):
        legacy.clear_caches()
        with patch.object(methods, "capacity_parameters", wrong):
            value, _ = mae(model_name, _mech_arm(0.8))
        rows.append(dict(model=model_name, simulator="WRONG mechanism (kdiff x3, kclim x0.5)", share=0.8,
                         equal_barrel_mae=value))
    legacy.clear_caches()
    return rows


# ------------------------------------------------------------------ stage entry

def _per_barrel_from_rows(rows):
    by = {}
    for r in rows:
        by.setdefault(r["barrel"], []).append(abs(r["prediction"] - r["observed"]))
    return {b: float(np.mean(v)) for b, v in by.items()}


def run_robustness(run_dir, primary, profile) -> dict:
    from collections import defaultdict
    from .common import load_config, read_rows, write_json, write_rows

    protocol_cfg = load_config("experiment_protocol")
    margin_rule = protocol_cfg["equivalence_margin"]
    full = profile["folds"] == "all"
    folds = [f for f in outer_folds(primary) if full or f[1] in profile["folds"]]
    jobs = [(scope, fold, tuple(held), task, kind) for scope, fold, held in folds
            for task in ("protocol", "replay") for kind in ("M0-CV-prior", "M0-CV-wide", "M0-CV-free")]  # H1 rejected 2026-11-16 (no gain)
    with ProcessPoolExecutor(max_workers=min(6, len(jobs))) as pool:
        results = list(pool.map(_job, jobs))
    prediction_rows, parameter_rows = [], []
    for res in results:
        for r in res["rows"]:
            prediction_rows.append(dict(scope=res["scope"], fold=res["fold"], task=res["task"], model=res["model"], **r,
                                        unit="nmol/kg/s"))
        info = res["info"]
        parameter_rows.append(dict(scope=res["scope"], fold=res["fold"], task=res["task"], model=res["model"],
                                   multipliers=json.dumps(info.get("multipliers") or info.get("mechanism_multipliers")),
                                   selected_alpha=info.get("selected_alpha"),
                                   inner_scores=json.dumps(info.get("inner_scores")) if "inner_scores" in info else ""))
    write_rows(run_dir / "predictions" / "fold_refit_predictions.csv", prediction_rows)
    write_rows(run_dir / "metrics" / "tables" / "15_fold_refit_parameters.csv", parameter_rows)

    # Per-barrel MAE for every model on the barrel holdout (existing Phase 4 models + new refits).
    per_barrel = read_rows(run_dir / "metrics" / "per_barrel.csv")
    existing = {("M0-published", "protocol"): ("protocol", "M0", "S0"), ("M0-published", "replay"): ("replay", "M0", "S0"),
                ("M1", "protocol"): ("protocol", "M1", "S0"), ("M1", "replay"): ("replay", "M1", "S0"),
                ("M2", "protocol"): ("protocol", "M2", "S0"), ("M2", "replay"): ("replay", "M2", "S0"),
                ("M4", "protocol"): ("protocol", "M4", "S0"), ("M4", "replay"): ("replay", "M4", "S0"),
                ("M2+S3 80%", "replay"): ("replay", "M2", "S3_share_0.8")}
    barrel_mae = defaultdict(dict)
    for (name, task), (t, m, a) in existing.items():
        for r in per_barrel:
            if r["scope"] == "barrel_holdout" and (r["task"], r["model"], r["arm"]) == (t, m, a):
                barrel_mae[(name, task)][r["barrel"]] = float(r["mae"])
    grouped = defaultdict(list)
    for r in prediction_rows:
        grouped[(r["model"], r["task"], r["scope"], r["fold"])].append(r)
    fold_mae = defaultdict(dict)
    for (model, task, scope, fold), rows in grouped.items():
        if scope == "barrel_holdout":
            barrel_mae[(model, task)].update(_per_barrel_from_rows(rows))
        else:
            fold_mae[(model, task)][fold] = float(np.mean(list(_per_barrel_from_rows(rows).values())))
    for r in per_barrel:  # temperature folds of the existing models, for the same table
        if r["scope"] == "temperature_holdout" and r["arm"] == "S0" and r["model"] in ("M0", "M1", "M2", "M4"):
            name = "M0-published" if r["model"] == "M0" else r["model"]
            fold = f"temperature_{float(r['temperature_C']):g}"
            if fold != "temperature_5":
                fold_mae[(name, r["task"])].setdefault(fold, [])
                fold_mae[(name, r["task"])][fold].append(float(r["mae"]))
    for key, folds_ in fold_mae.items():
        for fold, value in list(folds_.items()):
            if isinstance(value, list):
                folds_[fold] = float(np.mean(value))
    summary = []
    for (model, task), values in sorted(barrel_mae.items()):
        summary.append(dict(model=model, task=task, barrels=len(values),
                            equal_barrel_mae=float(np.mean(list(values.values()))) if values else None,
                            worst_barrel_mae=max(values.values()) if values else None,
                            temperature_10_mae=fold_mae.get((model, task), {}).get("temperature_10"),
                            temperature_20_mae=fold_mae.get((model, task), {}).get("temperature_20"),
                            in_sample=("published parameters estimated from these barrels" if model in ("M0-published", "M1")
                                       else "Table 2-centred prior (partly in-sample)" if model == "M0-CV-prior"
                                       else "refit inside each fold; Arrhenius energies, Km and initial states fixed at "
                                            "published values" if model.startswith(("M0-CV", "H1")) else "fold-fitted"),
                            **{f"mae_{b}": v for b, v in sorted(values.items())}))
    write_rows(run_dir / "metrics" / "tables" / "16_fair_baselines.csv", summary)

    # Paired inference against the fair reference (M0-CV-wide) and the published mechanism.
    inference = []
    for reference in ("M0-CV-wide", "M0-published"):
        for task in ("protocol", "replay"):
            ref = barrel_mae.get((reference, task))
            if not ref or len(ref) < 2:
                continue
            ref_mae = float(np.mean(list(ref.values())))
            margin = max(margin_rule["digitization_tolerance_nmol_kg_s"], margin_rule["fraction_of_reference_mae"] * ref_mae)
            for (model, t), values in sorted(barrel_mae.items()):
                if t != task or model == reference or len(set(values) & set(ref)) < 2:
                    continue
                result = paired_inference(values, ref, margin)
                inference.append(dict(reference=reference, task=task, model=model,
                                      **{k: v for k, v in result.items() if k != "differences"},
                                      differences=json.dumps(result["differences"])))
    write_rows(run_dir / "metrics" / "tables" / "17_paired_inference.csv",
               inference or [dict(note="not enough barrels in this profile")])

    out = dict(fold_refit_jobs=len(jobs), outer_folds=[f"{s}/{f}" for s, f, _ in folds],
               margin_rule=margin_rule, summary=summary)
    if full:
        draws, draw_summary = gaussian_draws(primary, draws=20)
        write_rows(run_dir / "metrics" / "tables" / "18_gaussian_20_draws.csv", draws)
        write_rows(run_dir / "metrics" / "tables" / "18b_gaussian_20_draws_summary.csv", draw_summary)
        curve = share_curve_and_wrong_simulator(primary)
        write_rows(run_dir / "metrics" / "tables" / "19_share_curve_and_wrong_simulator.csv", curve)
        out.update(gaussian_20_draws=draw_summary, share_curve=curve)
    legacy.clear_caches()
    write_json(run_dir / "audits" / "robustness.json", dict(out, inference=inference))
    return dict(fold_refit_jobs=len(jobs), models=sorted({s["model"] for s in summary}),
                inference_rows=len(inference), gaussian_draws=20 if full else 0)
