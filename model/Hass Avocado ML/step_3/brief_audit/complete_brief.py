"""Verify the frozen V2 run and export the remaining Step 3 deliverables."""

import argparse
from collections import defaultdict
from itertools import product
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
STEP3 = HERE.parent
HASS = STEP3.parent
sys.path[:0] = [str(STEP3), str(HASS / "step_2"), str(HASS / "step_4")]

import numpy as np

from audit_v2 import (PREDICTION_KEY, SAVED, STEP2, assert_csv, audit_predictions, compare_step2, fit_checks,
                      index, read_json, scores)
from check_mechanism import NOTEBOOK, parity
from evaluate_v2 import plot, read_csv
from hybrid_v2 import predict
from mechanism import simulate
from prepare_data import digest, load_sources, locked_data, primary_data, protocol_context, write_csv, write_json
from run_step_2 import CHAMBER, CONDITIONAL, SCENARIOS, barrels, observations
from train_v2 import MODELS, predictions


def gas_context(barrel_id, day, knots):
    # Keep the gas clock separate from the assay clock. Some assays fall between gas marks.
    days = [float(row["day"]) for row in knots]
    assert days[0] <= day <= days[-1] and days == sorted(set(days)), barrel_id
    right = int(np.searchsorted(days, day))
    left = right if days[right] == day else right - 1
    endpoints = [knots[i] for i in sorted({left, right})]
    return {"gas_left_marker_day": days[left], "gas_right_marker_day": days[right],
            "gas_at_plotted_knot": left == right,
            "gas_trace_status": "; ".join(dict.fromkeys(row["status"] for row in endpoints)),
            "gas_trace_note": "; ".join(dict.fromkeys(row["ambiguity"] for row in endpoints if row["ambiguity"])),
            "gas_history_has_limited_marker": any(row["status"] == "limited" and float(row["day"]) <= day
                                                 for row in knots)}


def observation_table(ledger, coverage, primary, rows, folds):
    source = index(read_json(ledger)["rows"], ("id",))
    primary_rows = [r for r in rows if r["scope"] == "outer_barrel"]
    by_model = index(primary_rows, ("observation_id", "model"))
    gas_knots = defaultdict(list)
    for row in read_csv(CHAMBER / "reconciled_points.csv"):
        gas_knots[row["barrel_id"]].append(row)
    output = []
    for name, barrel in primary.items():
        info = coverage[name]
        fitted = folds[name]
        states, baseline = simulate(barrel.days, barrel.temperature, barrel.chamber, fitted["v1_parameters"])
        mol_per_volume_fraction = 1e-6 * 101325 / (8.314462618 * barrel.temperature)
        for i, (identifier, day) in enumerate(zip(barrel.ids, barrel.days, strict=True)):
            record = source[identifier,]
            row = by_model[identifier, "V1"]
            outlet = float(barrel.chamber(day))
            assert record["series"] == barrel.series and day == record["source_day"]
            assert record["live_storage_temp_C"] == barrel.temperature_C == record["assay_temp_C"]
            assert float(barrel.inlet) == record["supplied_ethylene_uL_L"]
            assert row["predicted"] == baseline[i] and record["original_value"] == row["observed"]
            assert record["figure"] == "3" and record["original_unit"] == "nmol/kg/s"
            output.append({
                "observation_id": identifier, "source_observation_id": record["original_source_id"],
                "barrel_id": info["barrel_id"], "series_id": barrel.series,
                "study": info["source"], "figure": record["figure"], "source_url": record["source_url"],
                "harvest_batch": record["batch"], "storage_day": float(day),
                "time_origin": record["live_time_origin"], "storage_temp_C": barrel.temperature_C,
                "assay_temp_C": record["assay_temp_C"], "nominal_inlet_uL_L": barrel.inlet,
                "flow_mL_min": info["flow_mL_min"], "replayed_outlet_uL_L": outlet / mol_per_volume_fraction,
                "replayed_outlet_mol_m3": outlet, "outlet_source": "Figure 2 digitized marker centers",
                "forcing_scenario": barrel.scenario, "forcing_readiness": info["readiness"],
                **gas_context(info["barrel_id"], day, gas_knots[info["barrel_id"]]),
                "response_quality": record["live_verification"], "response_uncertainty": record["uncertainty_kind"],
                "response_trace_tolerance_nmol_kg_s": record["pixel_tolerance_nmol_kg_s"],
                "fruit_count_per_mean": record["n"], "observed_nmol_kg_s": row["observed"],
                **{f"{label}_predicted_nmol_kg_s": by_model[identifier, label]["predicted"] for label in MODELS},
                "V1_internal_ethylene_mol_m3": float(states[0, i]),
                "V1_climacteric_fraction": float(states[1, i]),
                "observed_minus_V1_nmol_kg_s": row["observed"] - baseline[i],
                "V2_supported": by_model[identifier, "V2"]["inside_support"],
                "outer_test_fold": name, "outer_training_folds": ",".join(n for n in primary if n != name),
                "V1_fit_barrels_for_this_prediction": row["training_barrels"],
                "temperature_test_fold": f"{barrel.temperature_C:g}C" if barrel.temperature_C in (10, 20) else "",
            })
    assert len(index(output, ("observation_id",))) == 30
    return output


def conditional_replay(ledger, coverage, primary, full):
    groups = observations(ledger, coverage, CONDITIONAL, "3")
    replay_rows = []
    for scenario in SCENARIOS:
        test = barrels(groups, coverage, CONDITIONAL, dict.fromkeys(CONDITIONAL, scenario))
        rows = predictions(test, full, coverage, "conditional_replay", scenario)
        for row in rows:
            info = coverage[row["barrel"]]
            row["forcing_note"] = info["decision"]
            row["nominal_inlet_uL_L"] = info["nominal_inlet_uL_L"]
            row["matched_temperature_and_inlet_in_training"] = any(
                b.temperature_C == row["temperature_C"] and b.inlet == row["nominal_inlet_uL_L"]
                for b in primary.values())
        replay_rows.extend(rows)

    # Earlier Step 2 scored eight combinations. Its V0 and V1 replay must match each reused history.
    key = ("forcing_scenario", "observation_id", "model")
    current = index([r for r in replay_rows if r["model"] in ("V0", "V1")], key)
    matched = 0
    for prior in read_csv(STEP2 / "development_predictions.csv"):
        if prior["scope"] != "heldout_conditional_from_primary" or prior["family"] != "capacity_only":
            continue
        row = current[tuple(prior[k] for k in key)]
        assert row["observed"] == float(prior["observed"]) and row["storage_day"] == float(prior["storage_day"])
        np.testing.assert_allclose(row["predicted"], float(prior["predicted"]), rtol=1e-12, atol=1e-12)
        matched += 1
    assert matched == 8 * 19 * 2 and len(replay_rows) == 2 * 19 * len(MODELS)
    largest_shift = audit_predictions(replay_rows, dict.fromkeys(SCENARIOS, full), {
        b.name: b for b in barrels(groups, coverage, CONDITIONAL, dict.fromkeys(CONDITIONAL, SCENARIOS[0]))}, coverage)

    barrel_scores, _ = scores(replay_rows)
    by_case = index(barrel_scores, ("fold", "barrel", "model"))
    macro = []
    for cases in product(SCENARIOS, repeat=len(CONDITIONAL)):
        case = "_".join(f"{name}-{variant.removeprefix('assumption_')}"
                        for name, variant in zip(CONDITIONAL, cases, strict=True))
        for label in MODELS:
            rows = [by_case[variant, name, label] for name, variant in zip(CONDITIONAL, cases, strict=True)]
            macro.append({"case": case, "model": label, "unit": "nmol/kg/s", "barrels": len(rows),
                          "points": sum(r["points"] for r in rows), "supported": sum(r["supported"] for r in rows),
                          "applied": sum(r["applied"] for r in rows),
                          **{f"macro_{k}": float(np.mean([r[k] for r in rows])) for k in ("mae", "rmse", "bias")}})
    check = {"distinct_conditional_observations": 19, "conditional_prediction_rows": len(replay_rows),
             "step2_conditional_rows_matched": matched, "max_conditional_log_shift": largest_shift}
    return replay_rows, barrel_scores, macro, check


def cap_sensitivity(rows, folds, primary, coverage):
    # Change only the cap at prediction time. All fits, scales and support rules stay fixed.
    baseline = [row for row in rows if row["scope"] != "locked" and row["model"] == "V1"]
    group = defaultdict(list)
    for row in rows:
        if row["scope"] != "locked" and row["model"] == "V2":
            group[(row["scope"], row["fold"], row["barrel"])].append(row)
    results = []
    for limit in (0., .05, .10, .25, .50):
        trial = list(baseline)
        for (scope, fold, name), values in group.items():
            fit = folds[fold]["models"]["V2"]
            model = dict(fit, cap=math.log1p(limit))
            base = np.array([r["v1_efflux"] for r in values])
            days = [r["storage_day"] for r in values]
            corrected, supported = predict(model, base, days, **protocol_context(primary[name], coverage))
            np.testing.assert_array_equal(supported, [r["inside_support"] for r in values])
            if limit == 0:
                np.testing.assert_array_equal(corrected, base)
            if limit == .25:
                np.testing.assert_array_equal(corrected, [r["predicted"] for r in values])
            shift = np.log1p(corrected / model["rate_scale"]) - np.log1p(base / model["rate_scale"])
            assert np.isfinite(corrected).all() and min(corrected) >= 0
            assert max(abs(shift)) <= model["cap"] + 1e-12
            for row, value, reference in zip(values, corrected, base, strict=True):
                trial.append(dict(row, predicted=float(value), correction_applied=bool(value != reference)))
        barrel_scores, macro_scores = scores(trial)
        for granularity, scored in (("barrel", barrel_scores), ("macro", macro_scores)):
            for row in (r for r in scored if r["model"] == "V2"):
                results.append({"cap_log1p": math.log1p(limit), "upper_factor_on_shifted_scale": 1 + limit,
                                "level": granularity, "scope": row["scope"], "fold": row["fold"],
                                "barrel": row.get("barrel", ""), "unit": row["unit"], "points": row["points"],
                                "supported": row["supported"], "applied": row["applied"],
                                **{k: row[k if granularity == "barrel" else "macro_" + k]
                                   for k in ("mae", "rmse", "bias")}})
    return results


def verify_figures(rows):
    saved = STEP3 / "figures/v2/comparison"
    with TemporaryDirectory(dir=HERE) as scratch:
        temporary = Path(scratch)
        plot(rows, temporary)
        figures = sorted(temporary.glob("*.png"))
        assert len(figures) == 2
        for figure in figures:
            assert digest(figure) == digest(saved / figure.name), figure.name
        return [figure.name for figure in figures]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    output = (HERE / args.run).resolve()
    if output.parent != HERE or output.exists():
        parser.error("Choose a fresh run name in brief_audit.")
    ledger, coverage, protocol, hashes = load_sources(args.audit_dir)
    frozen = read_json(SAVED / "frozen_model.json")
    assert hashes == frozen["source_sha256"]
    for name, checksum in frozen["development_sha256"].items():
        assert digest(SAVED / name) == checksum
    protected = {Path(path): value for path, value in hashes.items()}
    protected.update({path: digest(path) for path in HASS.rglob("*") if path.is_file() and HERE not in path.parents})
    protected[NOTEBOOK] = digest(NOTEBOOK)

    checks = {"notebook_parity": parity()}
    primary = primary_data(ledger, coverage)
    rows, folds, full, fit_audit = fit_checks(primary, coverage, protocol, frozen)
    checks.update(fit_audit)
    for case, test in locked_data(ledger, coverage, protocol).items():
        folds[case] = full
        rows.extend(predictions(test, full, coverage, "locked", case))
    checks["max_primary_and_stress_log_shift"] = audit_predictions(rows, folds, primary, coverage)
    checks["step2_baseline_rows_matched"] = compare_step2(rows)
    assert_csv(SAVED / "comparison/predictions.csv", rows, PREDICTION_KEY)
    barrel_scores, macro_scores = scores(rows)
    assert_csv(SAVED / "comparison/barrel_metrics.csv", barrel_scores, ("scope", "fold", "barrel", "model"))
    assert_csv(SAVED / "comparison/macro_metrics.csv", macro_scores, ("scope", "fold", "model"))
    checks.update(predictions_reproduced=len(rows), barrel_scores_reproduced=len(barrel_scores),
                  macro_scores_reproduced=len(macro_scores), figures_reproduced=verify_figures(rows))

    table = observation_table(ledger, coverage, primary, rows, folds)
    conditional, per_barrel, macro, scenario_audit = conditional_replay(ledger, coverage, primary, full)
    caps = cap_sensitivity(rows, folds, primary, coverage)
    checks.update(scenario_audit)
    assert all(digest(path) == checksum for path, checksum in protected.items())
    checks["protected_files_byte_identical"] = len(protected)
    output.mkdir()
    write_csv(output / "primary_observations.csv", table)
    write_csv(output / "conditional_predictions.csv", conditional)
    write_csv(output / "conditional_barrel_metrics.csv", per_barrel)
    write_csv(output / "conditional_macro_metrics.csv", macro)
    write_csv(output / "cap_sensitivity.csv", caps)
    write_json(output / "verification.json", checks)
    print(f"Verified Step 3 and wrote new results to {output}")


if __name__ == "__main__":
    main()
