"""Physical-unit evaluation tables and reconciliation against saved Phase 4 results.

All metrics are recomputed from saved held-out REAL predictions with the Phase 4 metric function
(equal-barrel = MAE inside each barrel, then the unweighted mean over barrels). Time points are
never treated as independent barrels; no bootstrap over synthetic copies and no confidence
intervals are produced because no valid uncertainty model exists for 5 barrels of one harvest.
"""

from __future__ import annotations

from collections import defaultdict
from statistics import mean

from . import model_adapters as legacy
from .common import PATHS, read_rows, write_json, write_rows

NUMERIC = ("macro_mae", "pooled_mae", "macro_rmse", "pooled_rmse", "macro_bias", "pooled_bias",
           "worst_barrel_mae", "coverage")
MODEL_NAMES = {"M0": "Published mechanism", "M1": "Training-only capacity refit", "M2": "Absolute quadratic Ridge",
               "M3": "Global-scale quadratic Ridge", "M4": "Shape x predicted amplitude"}


def _f(value):
    return None if value in ("", None) else float(value)


def typed_predictions(rows):
    for r in rows:
        for k in ("observed", "prediction", "day", "temperature_C"):
            r[k] = _f(r[k])
    return rows


def reconcile_with_phase4(metrics, predictions) -> dict:
    """Compare every recomputed metric and prediction with the saved Phase 4 final run.

    When this run covers every Phase 4 fold, metrics are compared with Phase 4's saved metrics.csv.
    For a partial profile, Phase 4 metrics are recomputed from Phase 4's saved predictions restricted
    to the same folds (aggregates over different barrel sets are not comparable).
    """
    saved_predictions = read_rows(PATHS["phase4_final"] / "predictions.csv")
    folds = {(r["scope"], r["fold"]) for r in predictions}
    all_folds = {(r["scope"], r["fold"]) for r in saved_predictions}
    if folds == all_folds:
        basis = "Phase 4 saved metrics.csv"
        old_metrics = {(r["scope"], r["task"], r["model"], r["arm"]): r
                       for r in read_rows(PATHS["phase4_final"] / "metrics.csv")}
    else:
        basis = "Phase 4 saved predictions restricted to this run's folds, re-scored"
        keys = {(r["scope"], r["fold"], r["task"], r["model"], r["arm"]) for r in predictions}
        subset = typed_predictions([dict(r) for r in saved_predictions
                                    if (r["scope"], r["fold"], r["task"], r["model"], r["arm"]) in keys])
        old_metrics = {(r["scope"], r["task"], r["model"], r["arm"]): r for r in legacy.calculate(subset)[0]}
    worst_metric, missing, compared = 0.0, [], 0
    for row in metrics:
        key = (row["scope"], row["task"], row["model"], row["arm"])
        old = old_metrics.get(key)
        if old is None:
            missing.append(key)
            continue
        compared += 1
        for k in NUMERIC:
            a, b = _f(row.get(k)), _f(old.get(k))
            if (a is None) != (b is None):
                worst_metric = float("inf")
            elif a is not None:
                worst_metric = max(worst_metric, abs(a - b))
    old_pred = {(r["scope"], r["fold"], r["task"], r["model"], r["arm"], r["observation_id"]): float(r["prediction"])
                for r in saved_predictions}
    worst_pred, pred_missing, pred_compared = 0.0, 0, 0
    for r in predictions:
        key = (r["scope"], r["fold"], r["task"], r["model"], r["arm"], r["observation_id"])
        if key not in old_pred:
            pred_missing += 1
            continue
        pred_compared += 1
        worst_pred = max(worst_pred, abs(float(r["prediction"]) - old_pred[key]))
    return dict(basis=basis, folds_compared=len(folds), phase4_folds=len(all_folds), metric_rows_compared=compared, metric_rows_without_phase4_match=len(missing),
                max_abs_metric_difference=worst_metric, prediction_rows_compared=pred_compared,
                prediction_rows_without_phase4_match=pred_missing, max_abs_prediction_difference=worst_pred,
                phase4_metric_rows=len(old_metrics), phase4_prediction_rows=len(old_pred))


def build_tables(run_dir, metrics, per_barrel, predictions, generation, splits) -> dict:
    tables = {}
    m = [dict(r) for r in metrics]
    for r in m:
        r["model_name"] = MODEL_NAMES.get(r["model"], r["model"])
    by = {(r["scope"], r["task"], r["model"], r["arm"]): r for r in m}

    # 1. Overall comparison (S0 and the inner-selected Gaussian arm; all arms are in metrics.csv).
    tables["01_overall_model_comparison"] = [
        dict(scope=r["scope"], task=r["task"], model=r["model"], model_name=r["model_name"], arm=r["arm"],
             barrels=r["barrels"], points=r["points"], coverage=r["coverage"],
             equal_barrel_mae=r["macro_mae"], pooled_mae=r["pooled_mae"], equal_barrel_rmse=r["macro_rmse"],
             pooled_rmse=r["pooled_rmse"], signed_bias=r["macro_bias"], worst_barrel_mae=r["worst_barrel_mae"],
             unit="nmol/kg/s")
        for r in m if r["arm"] in ("S0", "S2_inner_selected") and r["task"] in ("protocol", "replay")]

    # 2. Real-only versus synthetic training for each learned model.
    rows = []
    for (scope, task, model, arm), r in by.items():
        if model in ("M2", "M3", "M4") and arm != "S0" and (scope, task, model, "S0") in by:
            base = by[scope, task, model, "S0"]
            m0 = by.get((scope, task, "M0", "S0"))
            rows.append(dict(scope=scope, task=task, model=model, arm=arm, barrels=r["barrels"],
                             real_only_mae=base["macro_mae"], augmented_mae=r["macro_mae"],
                             change_vs_real_only=r["macro_mae"] - base["macro_mae"],
                             published_mechanism_mae=m0["macro_mae"] if m0 else None,
                             augmented_minus_mechanism=r["macro_mae"] - m0["macro_mae"] if m0 else None,
                             augmented_bias=r["macro_bias"], augmented_worst_barrel=r["worst_barrel_mae"],
                             unit="nmol/kg/s"))
    tables["02_real_only_vs_synthetic"] = rows

    # 3. Per-barrel errors and paired differences against the published mechanism.
    pb = {(r["scope"], r["task"], r["model"], r["arm"], r["barrel"]): r for r in per_barrel}
    paired = []
    for (scope, task, model, arm, barrel), r in pb.items():
        ref = pb.get((scope, task, "M0", "S0", barrel))
        if ref and r["mae"] is not None:
            paired.append(dict(scope=scope, task=task, model=model, arm=arm, barrel=barrel,
                               temperature_C=r["temperature_C"], points=r["attempted"], mae=r["mae"],
                               rmse=r["rmse"], bias=r["bias"], mechanism_mae=ref["mae"],
                               paired_difference_vs_M0=r["mae"] - ref["mae"], unit="nmol/kg/s"))
    tables["03_per_barrel_errors_and_paired_vs_M0"] = paired
    wins = defaultdict(lambda: [0, 0, 0])
    for r in paired:
        if r["model"] == "M0":
            continue
        key = (r["scope"], r["task"], r["model"], r["arm"])
        wins[key][0 if r["paired_difference_vs_M0"] < 0 else 1] += 1
        wins[key][2] += 1
    tables["03b_paired_barrel_wins_vs_M0"] = [
        dict(scope=k[0], task=k[1], model=k[2], arm=k[3], barrels_better_than_M0=v[0],
             barrels_not_better=v[1], barrels=v[2]) for k, v in sorted(wins.items())]

    # 4. Per-temperature errors (barrel holdout; equal-barrel mean within each temperature).
    temp = defaultdict(list)
    for r in per_barrel:
        if r["scope"] == "barrel_holdout" and r["mae"] is not None:
            temp[(r["task"], r["model"], r["arm"], r["temperature_C"])].append(r)
    tables["04_per_temperature_errors"] = [
        dict(scope="barrel_holdout", task=k[0], model=k[1], arm=k[2], temperature_C=k[3], barrels=len(v),
             points=sum(int(x["attempted"]) for x in v), equal_barrel_mae=mean(x["mae"] for x in v),
             mean_bias=mean(x["bias"] for x in v), unit="nmol/kg/s")
        for k, v in sorted(temp.items()) if k[2] in ("S0", "S2_inner_selected", "S3_share_0.8")]

    # 5. Protocol versus measured replay.
    rows = []
    for (scope, task, model, arm), r in by.items():
        if task == "protocol" and (scope, "replay", model, arm) in by:
            rr = by[scope, "replay", model, arm]
            rows.append(dict(scope=scope, model=model, arm=arm, protocol_mae=r["macro_mae"], replay_mae=rr["macro_mae"],
                             replay_minus_protocol=rr["macro_mae"] - r["macro_mae"], protocol_bias=r["macro_bias"],
                             replay_bias=rr["macro_bias"], unit="nmol/kg/s",
                             caution="Replay is retrospective (uses measured chamber gas); not prospective forecasting. "
                                     "The mechanism integrates the full measured forcing; Ridge sees only the last marker."))
    tables["05_protocol_vs_replay"] = rows

    # 6. Warm-temperature transfer (whole-temperature holdouts).
    pbt = [r for r in per_barrel if r["scope"] == "temperature_holdout"]
    folds = defaultdict(list)
    for r in pbt:
        folds[(r["task"], r["model"], r["arm"], r["temperature_C"])].append(r)
    rows = []
    for (task, model, arm, t), v in sorted(folds.items()):
        if arm not in ("S0", "S2_inner_selected", "S3_share_0.8"):
            continue
        ref = folds.get((task, "M0", "S0", t))
        mae = mean(x["mae"] for x in v)
        rows.append(dict(scope="temperature_holdout", held_temperature_C=t, task=task, model=model, arm=arm,
                         held_barrels=",".join(x["barrel"] for x in v), equal_barrel_mae=mae,
                         bias=mean(x["bias"] for x in v),
                         minus_M0=mae - mean(x["mae"] for x in ref) if ref else None, unit="nmol/kg/s",
                         note="20 C = warm transfer (corrections fitted on 5/10 C only)" if t == 20.0 else ""))
    tables["06_temperature_transfer"] = rows

    # 7. Training / validation group counts.
    tables["07_group_counts"] = splits

    # 8. Synthetic generation and weighting.
    agg = defaultdict(list)
    for g in generation:
        agg[(g["task"], g["model"], g["arm"])].append(g)
    tables["08_synthetic_generation_and_weighting"] = [
        dict(task=k[0], model=k[1], arm=k[2], outer_folds=len(v), real_rows_per_fit=mean(int(x["real_rows"]) for x in v),
             synthetic_rows_per_fit=mean(int(x["synthetic_rows"]) for x in v),
             synthetic_weight_share=mean(float(x["synthetic_share"]) for x in v),
             max_parent_mass_error=max(float(x["max_parent_mass_error"]) for x in v),
             selected_examples=v[0]["selected"][:120])
        for k, v in sorted(agg.items())]

    # 9. Coverage and failures.
    tables["09_coverage_and_failures"] = [
        dict(scope=r["scope"], task=r["task"], model=r["model"], arm=r["arm"], points=r["points"],
             missing=r["missing"], coverage=r["coverage"], solver_failures=0, input_validation_failures=0)
        for r in m]

    # 10. Early-window (initialized) forecasting on matched eligible suffix rows.
    rows = []
    for window in ("2", "4"):
        for (scope, task, model, arm), r in by.items():
            if task == f"initialized_{window}d":
                base = by.get((scope, f"protocol_after_{window}d", model, arm))
                rows.append(dict(scope=scope, window_days=window, model=model, arm=arm, barrels=r["barrels"],
                                 matched_suffix_points=r["points"], protocol_suffix_mae=base["macro_mae"] if base else None,
                                 initialized_suffix_mae=r["macro_mae"],
                                 initialized_minus_protocol=r["macro_mae"] - base["macro_mae"] if base else None,
                                 unit="nmol/kg/s",
                                 note="Compare only within a window: 2-day and 4-day eligible suffix populations differ."))
    tables["10_early_prefix_initialization"] = rows

    # 11. Sampled interior peaks (only where the observed maximum is not the first/last sample).
    tables["11_sampled_interior_peaks"] = [
        dict(scope=r["scope"], task=r["task"], model=r["model"], arm=r["arm"], barrel=r["barrel"],
             peak_magnitude_error=r["sampled_peak_magnitude_error"], peak_day_error=r["sampled_peak_day_error"])
        for r in per_barrel if r["sampled_peak_magnitude_error"] not in (None, "") and r["arm"] == "S0"]

    folder = run_dir / "metrics" / "tables"
    for name, rows in tables.items():
        write_rows(folder / f"{name}.csv", rows or [dict(note="no eligible rows in this profile")])
    return tables


IN_SAMPLE = {"M0": "published parameters estimated from this same study/harvest (all barrels)",
             "M1": "rescales the source-calibrated published Vmax; other parameters source-calibrated"}


def headline(metrics, predictions=None) -> dict:
    """Descriptive summary per task on the barrel holdout. NOT a model selection: the lowest outer-fold MAE
    among a finite predeclared set, with in-sample flags and the number of genuinely distinct configurations."""
    distinct = {}
    if predictions is not None:
        vectors = defaultdict(list)
        for r in predictions:
            if r["scope"] == "barrel_holdout":
                vectors[(r["task"], r["model"], r["arm"])].append(round(float(r["prediction"]), 10))
        for (task, model, arm), v in vectors.items():
            distinct.setdefault(task, set()).add(tuple(v))
    out = {}
    for task in ("protocol", "replay", "initialized_2d", "initialized_4d"):
        rows = [r for r in metrics if r["scope"] == "barrel_holdout" and r["task"] == task and r["macro_mae"] is not None]
        if not rows:
            continue
        best = min(rows, key=lambda r: r["macro_mae"])
        m0 = next((r for r in rows if r["model"] == "M0" and r["arm"] == "S0"), None)
        out[task] = dict(lowest_mae_model=best["model"], lowest_mae_arm=best["arm"], lowest_mae=best["macro_mae"],
                         lowest_is_source_calibrated=IN_SAMPLE.get(best["model"]),
                         mechanism_mae=m0["macro_mae"] if m0 else None,
                         mechanism_worst=m0["worst_barrel_mae"] if m0 else None,
                         lowest_worst=best["worst_barrel_mae"], lowest_bias=best["macro_bias"],
                         mechanism_bias=m0["macro_bias"] if m0 else None, barrels=best["barrels"], points=best["points"],
                         configurations_listed=len(rows),
                         distinct_prediction_vectors=len(distinct.get(task, ())) or None,
                         caution="Descriptive only: lowest outer-fold MAE among a finite predeclared set, not an "
                                 "outer-selected winner. M0/M1 are source-calibrated references (in-sample).")
    return out
