"""Rebuild and audit the frozen Hass V2 runs, then write Step 4 diagnostics."""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
HASS = HERE.parent
sys.path.insert(0, str(HASS / "step_3"))
sys.path.insert(0, str(HASS / "step_2"))

import numpy as np
import scipy

import mechanism
from check_mechanism import NOTEBOOK, parity
from evaluate_v2 import read_csv
from hybrid_v2 import predict
from prepare_data import digest, load_sources, locked_data, primary_data, protocol_context, write_csv, write_json
from run_step_2 import CHAMBER
from train_v2 import CAP, MODELS, Training, predictions

SAVED = HASS / "step_3/results/v2"
STEP2 = HASS / "step_2/results"


def read_json(path):
    return json.loads(path.read_bytes())


def index(rows, columns):
    result = {tuple(row[column] for column in columns): row for row in rows}
    assert len(result) == len(rows), f"Duplicate key in {columns}"
    return result


def assert_csv(path, rows, key):
    expected = index(read_csv(path), key)
    actual = index([{k: "" if v is None else str(v) for k, v in r.items()} for r in rows], key)
    assert actual == expected, f"Recomputed rows differ from {path.name}"


PREDICTION_KEY = ("scope", "fold", "observation_id", "model")


def compare_step2(rows):
    """Match each baseline prediction and source row to its frozen Step 2 counterpart."""
    scopes = {"heldout_barrel_primary": "outer_barrel", "heldout_temperature_stress": "temperature_stress",
              "locked_primary": "locked"}
    source = read_csv(STEP2 / "development_predictions.csv") + read_csv(STEP2 / "locked_predictions.csv")
    old = index([dict(r, scope=scopes[r["scope"]], fold=(r["case"] if r["scope"] == "locked_primary"
                 else r["fold"].removeprefix("hold_"))) for r in source
                 if r["scope"] in scopes and r["family"] == "capacity_only"], PREDICTION_KEY)
    count = 0
    for row in rows:
        if row["model"] not in ("V0", "V1"):
            continue
        prior = old[tuple(row[k] for k in PREDICTION_KEY)]
        for key in ("barrel", "series_id", "storage_day", "temperature_C", "observed", "unit", "forcing_scenario"):
            assert str(row[key]) == prior[key], (key, row, prior)
        np.testing.assert_allclose(row["predicted"], float(prior["predicted"]), atol=1e-12, rtol=1e-12)
        count += 1
    assert count == len(old)
    return count


def audit_predictions(rows, folds, data, coverage):
    """Recheck support, cap and response mapping from the frozen definitions."""
    groups = defaultdict(dict)
    max_shift = 0.
    for row in rows:
        key = tuple(row[k] for k in PREDICTION_KEY[:-1])
        assert row["model"] not in groups[key]
        groups[key][row["model"]] = row
        assert math.isfinite(row["predicted"]) and row["predicted"] >= 0
        assert row["unit"] == "nmol/kg/s" and row["task"] == "measured-input replay"
        if row["scope"] != "locked":
            barrel = data[row["barrel"]]
            pos = barrel.ids.index(row["observation_id"])
            assert (row["series_id"], row["storage_day"], row["observed"]) == (
                barrel.series, barrel.days[pos], barrel.observed[pos])

    for (scope, fold, _), group in groups.items():
        assert set(group) == set(MODELS)
        base = group["V1"]["predicted"]
        assert group["V2_zero"]["predicted"] == base
        for label in ("V2", "V2_intercept", "V2_zero"):
            row = group[label]
            fitted = folds[fold]
            model = fitted["models"][label]
            assert row["barrel"] not in fitted["training_barrels"]
            assert row["training_barrels"].split(",") == fitted["training_barrels"]
            assert row["v1_efflux"] == base and model["cap"] == CAP
            z = math.log1p(base / model["rate_scale"])
            context = coverage[row["barrel"]]
            support = model["support"]
            supported = (support["temperature"][0] <= row["temperature_C"] <= support["temperature"][1]
                         and context["nominal_inlet_uL_L"] in support["inlets"]
                         and context["flow_mL_min"] in support["flows"] and bool(support["hull"])
                         and all(a * z + b * row["storage_day"] + c <= 1e-10 for a, b, c in support["hull"]))
            assert row["inside_support"] == supported
            assert row["correction_applied"] == (row["predicted"] != base)
            if not supported or label == "V2_zero":
                assert row["predicted"] == base
            if scope == "locked":
                assert not supported
            shift = abs(math.log1p(row["predicted"] / model["rate_scale"]) - z)
            assert shift <= CAP + 1e-12
            max_shift = max(max_shift, shift)
    return max_shift


def check_residual_fits(training, folds, names):
    """Verify lineage and solve the weighted Ridge problem a second way."""
    lineage = [row for key in sorted(training.cross_fits) for row in training.cross_fits[key]]
    assert_csv(SAVED / "cross_fitted_residual_inputs.csv", lineage, ("partition", "observation_id"))
    for partition, rows in training.cross_fits.items():
        for name in partition:
            test = training.data[name]
            parents = tuple(n for n in partition if n != name)
            subset = [r for r in rows if r["residual_barrel"] == name]
            assert [r["observation_id"] for r in subset] == test.ids
            assert all(r["base_fit_barrels"].split(",") == list(parents) for r in subset)
            assert training.fits[parents]["train_barrels"] == list(parents)
            _, out_of_fold = mechanism.simulate(test.days, test.temperature, test.chamber,
                                                 training.fits[parents]["parameters"])
            np.testing.assert_array_equal([r["cross_fitted_v1"] for r in subset], out_of_fold)
            np.testing.assert_array_equal([r["observed"] for r in subset], test.observed)
            np.testing.assert_allclose(sum(r["weight"] for r in subset), 1 / len(partition))

    # Inner test scores choose the penalty. Each inner correction has its own residual fold.
    for fitted in folds:
        partition = tuple(fitted["training_barrels"])
        trials = defaultdict(list)
        for trial in fitted["inner_trials"]:
            kind, penalty = trial["kind"], trial["penalty"]
            errors = []
            for name in partition:
                test = training.data[name]
                parents = tuple(n for n in partition if n != name)
                correction = training.correction(parents, kind, penalty)
                _, base = mechanism.simulate(test.days, test.temperature, test.chamber,
                                             training.fits[parents]["parameters"])
                corrected, _ = predict(correction, base, test.days, **protocol_context(test, training.coverage))
                errors.append(np.mean(np.abs(corrected - test.observed)))
            np.testing.assert_allclose(np.mean(errors), trial["inner_macro_mae"], rtol=1e-13)
            trials[kind].append(trial)
        rows = training.cross_fits[partition]
        base, day, observed, weights = (np.array([r[key] for r in rows]) for key in
                                        ("cross_fitted_v1", "storage_day", "observed", "weight"))
        scale = max(.001, np.median(observed))
        x = np.column_stack((np.log1p(base / scale), day))
        center = weights @ x / sum(weights)
        spread = np.sqrt(weights @ (x - center)**2 / sum(weights))
        spread[spread == 0] = 1
        for label, kind in (("V2", "ridge"), ("V2_intercept", "intercept")):
            model = fitted["models"][label]
            best = min(trials[kind], key=lambda r: (round(r["inner_macro_mae"], 12), -r["penalty"]))
            assert sorted(t["penalty"] for t in trials[kind]) == [.1, 1., 10.]
            assert model["penalty"] == best["penalty"] and model["rate_scale"] == scale
            np.testing.assert_allclose(model["center"], center, atol=1e-12)
            np.testing.assert_allclose(model["spread"], spread, atol=1e-12)
            design = np.ones((len(rows), 1))
            if kind == "ridge":
                design = np.column_stack((design, (x - center) / spread))
            # Solve the same objective by adding one penalty row per coefficient.
            matrix = np.vstack((np.sqrt(weights[:, None]) * design, np.sqrt(model["penalty"]) * np.eye(design.shape[1])))
            target = (np.log1p(observed / scale) - x[:, 0]) * np.sqrt(weights)
            coefficients = np.linalg.lstsq(matrix, np.r_[target, np.zeros(design.shape[1])], rcond=None)[0]
            np.testing.assert_allclose(model["coefficients"], coefficients, atol=1e-13)
    assert tuple(folds[-1]["training_barrels"]) == names
    return len(lineage)


def fit_checks(data, coverage, protocol, frozen):
    saved = read_json(SAVED / "fit_log.json")
    names = tuple(data)
    splits = {name: (name,) for name in names}
    splits.update({f"{t}C": tuple(name for name, b in data.items() if b.temperature_C == t) for t in (10, 20)})
    clean = Training(data, coverage)
    rows, poison_log = [], {}
    for fold, held in splits.items():
        scope = "outer_barrel" if fold in data else "temperature_stress"
        train = tuple(name for name in names if name not in held)
        fitted = clean.train(train)
        assert fitted == saved["folds"][fold]
        original = predictions([data[name] for name in held], fitted, coverage, scope, fold)
        poisoned = {**data, **{name: replace(data[name], observed=data[name].observed[::-1].copy() + 100)
                               for name in held}}
        again = Training(poisoned, coverage).train(train)
        assert fitted == again
        changed = predictions([poisoned[name] for name in held], again, coverage, scope, fold)
        for a, b in zip(original, changed, strict=True):
            assert a["observed"] != b["observed"]
            assert dict(a, observed=None) == dict(b, observed=None)
        rows.extend(original)
        poison_log[fold] = {"held": held, "training": train, "target_values_changed": len(original) // len(MODELS),
                            "prediction_rows_unchanged": len(original), "fitted_pipeline_unchanged": True}
        print(f"{fold}: saved fit reproduced and held-out target changes had no effect", flush=True)
    full = clean.train(names)
    assert full == frozen["models"] and full["v1_parameters"] == protocol["selected_primary_parameters"]
    assert list(clean.fits.values()) == saved["base_fits"]
    count = check_residual_fits(clean, [*saved["folds"].values(), full], names)
    assert_csv(SAVED / "development_predictions.csv", rows, PREDICTION_KEY)
    return rows, saved["folds"], full, {"target_perturbations": poison_log, "cross_fitted_rows": count,
                                       "mechanistic_fits_rebuilt": len(clean.fits)}


def scores(rows):
    """Compute each barrel score first, then give each barrel equal weight."""
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["scope"], r["fold"], r["barrel"], r["model"])].append(r)
    barrels = []
    for (scope, fold, barrel, model), group in grouped.items():
        errors = np.array([r["predicted"] - r["observed"] for r in group])
        barrels.append(dict(scope=scope, fold=fold, barrel=barrel, model=model, unit="nmol/kg/s",
                            points=len(errors), mae=float(np.mean(np.abs(errors))),
                            rmse=float(np.sqrt(np.mean(errors**2))), bias=float(np.mean(errors)),
                            supported=sum(r["inside_support"] is True for r in group),
                            applied=sum(r["correction_applied"] is True for r in group)))
    grouped.clear()
    for r in barrels:
        fold = "all_barrels" if r["scope"] == "outer_barrel" else r["fold"]
        grouped[(r["scope"], fold, r["model"])].append(r)
    macro = []
    for (scope, fold, model), group in grouped.items():
        macro.append(dict(scope=scope, fold=fold, model=model, unit="nmol/kg/s", barrels=len(group),
                          **{k: sum(r[k] for r in group) for k in ("points", "supported", "applied")},
                          **{f"macro_{k}": float(np.mean([r[k] for r in group])) for k in ("mae", "rmse", "bias")}))
    baseline = {(r["scope"], r["fold"]): r["macro_mae"] for r in macro if r["model"] == "V1"}
    for r in macro:
        r["mae_change_vs_v1"] = r["macro_mae"] - baseline[r["scope"], r["fold"]]
    return barrels, macro


def trace_inputs(barrel, trace_rows):
    group = [r for r in trace_rows if r["barrel_id"].endswith(barrel.name)]
    days = np.array([float(r["day"]) for r in group])
    assert days[0] == 0 and days[-1] >= barrel.days[-1] and np.all(np.diff(days) > 0)
    assert all(r["match"] == "paired" for r in group)
    conversion = 1e-6 * 101325 / (8.314462618 * barrel.temperature)
    for trace in ("A", "B"):
        concentration = np.array([float(r[f"trace_{trace}_outlet_uL_L"]) for r in group])
        yield lambda day, values=concentration * conversion: float(np.interp(day, days, values))


def state_sensitivity(barrel, parameters):
    original = mechanism.initial_state

    def with_start(fraction):
        def initial(diffusion):
            state = original(diffusion)
            state[1] = fraction
            return state

        with patch.object(mechanism, "initial_state", initial):
            return mechanism.simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)[1]

    logit = math.log(.24 / .76)
    step = .01
    start_slopes = (with_start(1 / (1 + math.exp(-logit - step)))
                    - with_start(1 / (1 + math.exp(-logit + step)))) / (2 * step)
    rate_slopes = []
    for i in (0, 2):
        shifted = list(parameters)
        shifted[i] *= math.exp(step)
        up = mechanism.simulate(barrel.days, barrel.temperature, barrel.chamber, shifted)[1]
        shifted[i] = parameters[i] * math.exp(-step)
        down = mechanism.simulate(barrel.days, barrel.temperature, barrel.chamber, shifted)[1]
        rate_slopes.append((up - down) / (2 * step))
    matrix = np.column_stack((start_slopes, *rate_slopes))
    early = matrix[:2]
    singular = np.linalg.svd(matrix, compute_uv=False)
    early_singular = np.linalg.svd(early, compute_uv=False)
    return with_start(.18), with_start(.30), {
        "barrel": barrel.name, "first_two_days": barrel.days[:2].tolist(),
        "all_days_rank": int(np.linalg.matrix_rank(matrix)), "first_two_days_rank": int(np.linalg.matrix_rank(early)),
        "all_days_singular_values": singular.tolist(), "first_two_days_singular_values": early_singular.tolist(),
        "logit_start_sensitivity_first_two_days": start_slopes[:2].tolist(),
    }


def peak_info(group, key):
    values = [r[key] for r in group]
    pos = int(np.argmax(values))
    bracketed = 0 < pos < len(group) - 1 and values.count(values[pos]) == 1
    return group[pos]["storage_day"], values[pos], bracketed


def diagnostics(output, data, rows, folds, coverage, barrels, check):
    primary = [r for r in rows if r["scope"] == "outer_barrel"]
    by_id = index(primary, ("observation_id", "model"))
    trace_rows = read_csv(CHAMBER / "trace_comparison.csv")
    state_checks, residual_rows, sensitivity_rows, peaks, trace_scores = [], [], [], [], []
    for name, barrel in data.items():
        fitted = folds[name]
        parameters = fitted["v1_parameters"]
        context = protocol_context(barrel, coverage)
        states, base = mechanism.simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)
        _, tighter = mechanism.simulate(barrel.days, barrel.temperature, barrel.chamber, parameters, tighter=True)
        np.testing.assert_allclose(base, tighter, rtol=1e-5, atol=5e-7)
        check.setdefault("tighter_solver_max_difference", {})[name] = float(max(abs(base - tighter)))
        start_low, start_high, state_check = state_sensitivity(barrel, parameters)
        state_checks.append(state_check)
        trace_predictions = []
        for case, trace in zip(("A", "B"), trace_inputs(barrel, trace_rows), strict=True):
            _, shifted_base = mechanism.simulate(barrel.days, barrel.temperature, trace, parameters)
            _, reference = mechanism.simulate(barrel.days, barrel.temperature, trace)
            shifted_v2, supported = predict(fitted["models"]["V2"], shifted_base, barrel.days, **context)
            intercept, _ = predict(fitted["models"]["V2_intercept"], shifted_base, barrel.days, **context)
            trace_predictions.append(shifted_v2)
            trace_scores.append({"trace": case, "barrel": name, "unit": "nmol/kg/s",
                                 **{f"{label}_mae": float(np.mean(abs(curve - barrel.observed))) for label, curve in
                                    (("V0", reference), ("V1", shifted_base), ("V2_intercept", intercept), ("V2", shifted_v2))},
                                 "V2_supported": int(supported.sum())})
        # These are fixed-input sensitivity runs, with no fitting to the test responses.
        for i, (oid, day) in enumerate(zip(barrel.ids, barrel.days, strict=True)):
            values = {label: by_id[oid, label]["predicted"] for label in MODELS}
            v2 = by_id[oid, "V2"]
            assert base[i] == values["V1"]
            outlet = barrel.chamber(day)
            conversion = 1e-6 * 101325 / (8.314462618 * barrel.temperature)
            residual_rows.append({"barrel": name, "series_id": barrel.series, "observation_id": oid,
                                  "temperature_C": barrel.temperature_C, "nominal_inlet_uL_L": barrel.inlet,
                                  "storage_day": day, "chamber_outlet_uL_L": outlet / conversion,
                                  "V1_internal_ethylene_mol_m3": states[0, i], "V1_climacteric_fraction": states[1, i],
                                  "observed_nmol_kg_s": v2["observed"],
                                  **{f"{label}_predicted_nmol_kg_s": value for label, value in values.items()},
                                  **{f"{label}_error_nmol_kg_s": value - v2["observed"] for label, value in values.items()},
                                  "V2_inside_support": v2["inside_support"]})
            sensitivity_rows.append({"barrel": name, "observation_id": oid, "storage_day": day,
                                     "V2_center_trace": values["V2"], "V2_trace_A": trace_predictions[0][i],
                                     "V2_trace_B": trace_predictions[1][i], "V1_start_0_18": start_low[i],
                                     "V1_start_0_24": base[i], "V1_start_0_30": start_high[i], "unit": "nmol/kg/s"})

        reference = [by_id[oid, "V0"] for oid in barrel.ids]
        day, value, supported = peak_info(reference, "observed")
        for label in MODELS:
            group = [by_id[oid, label] for oid in barrel.ids]
            peak_day, peak_value, peak_supported = peak_info(group, "predicted")
            peaks.append(dict(barrel=name, model=label, observed_high_day=day, observed_high=value,
                              observed_peak_bracketed=supported, predicted_high_day=peak_day, predicted_high=peak_value,
                              predicted_peak_bracketed=peak_supported,
                              peak_day_error=peak_day - day if supported and peak_supported else None, unit="nmol/kg/s"))

    primary_scores = index([r for r in barrels if r["scope"] == "outer_barrel"], ("barrel", "model"))
    contrasts = []
    for dropped in (None, *data):
        subset = [name for name in data if name != dropped]
        means = {model: float(np.mean([primary_scores[n, model]["mae"] for n in subset])) for model in MODELS}
        contrasts.append({"omitted_from_score": dropped or "none", "barrels": len(subset), **means,
                          **{f"V2_minus_{model}": means["V2"] - means[model] for model in ("V0", "V1", "V2_intercept")}})
    write_csv(output / "barrel_influence.csv", contrasts)
    write_csv(output / "sampled_peaks.csv", peaks)
    write_csv(output / "residuals.csv", residual_rows)
    write_csv(output / "input_sensitivity.csv", sensitivity_rows)
    write_csv(output / "trace_metrics.csv", trace_scores)
    check["initial_state_local_sensitivity"] = state_checks
    plot(output, data, residual_rows)


def plot(output, data, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    teal, blue, orange = "#00786d", "#305c86", "#a35224"
    for kind in ("predictions", "residuals"):
        figure, axes = plt.subplots(2, 3, figsize=(11.8, 6.7), layout="constrained", squeeze=False)
        for axis, (name, barrel) in zip(axes.flat, data.items()):
            group = [row for row in rows if row["barrel"] == name]
            days = barrel.days
            axis.set(title=f"{name}  |  {barrel.temperature_C:g} °C, inlet {barrel.inlet} µL/L",
                     xlabel="Storage day", ylabel="Efflux (nmol/kg/s)" if kind == "predictions" else "Error (nmol/kg/s)")
            axis.grid(axis="y", alpha=.18)
            if kind == "predictions":
                axis.scatter(days, barrel.observed, label="Observed", color="#222222", zorder=5, s=25)
                key = "predicted"
            else:
                axis.axhline(0, color=".65", linewidth=.8)
                key = "error"
            for model, color, style, width in (("V0", orange, "--", 1.5), ("V2", teal, "-", 2.4), ("V1", blue, ":", 1.6)):
                axis.plot(days, [r[f"{model}_{key}_nmol_kg_s"] for r in group], label=model,
                          color=color, linestyle=style, linewidth=width)
        axes[1, 2].axis("off")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        axes[1, 2].legend(handles, labels, loc="center", frameon=False)
        figure.suptitle("Held-out barrels: observed and predicted ethylene" if kind == "predictions"
                        else "Held-out barrels: prediction minus observation")
        figure.savefig(output / f"{kind}.png", dpi=155)
        plt.close(figure)

    t03 = [row for row in rows if row["barrel"] == "T03"]
    days = [r["storage_day"] for r in t03]
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.8, 6.4), sharex=True, layout="constrained")
    top.plot(days, [r["chamber_outlet_uL_L"] for r in t03], "o-", color=blue)
    top.set(ylabel="Outlet ethylene (µL/L)", title="T03  |  20 °C, inlet 10 µL/L")
    bottom.axhline(0, color=".65", linewidth=.8)
    bottom.plot(days, [r["V2_error_nmol_kg_s"] for r in t03], "o-", color=teal, label="V2 error")
    supported = [r for r in t03 if r["V2_inside_support"]]
    bottom.scatter([r["storage_day"] for r in supported], [r["V2_error_nmol_kg_s"] for r in supported],
                   s=94, facecolors="none", edgecolors="#222222", label="Ridge in support")
    bottom.set(xlabel="Storage day", ylabel="Error (nmol/kg/s)")
    bottom.legend(frameon=False)
    figure.savefig(output / "t03.png", dpi=155)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--run", default="verified")
    args = parser.parse_args()
    output = (HERE / args.run).resolve()
    if output.parent != HERE or output.exists():
        parser.error("Choose a new run name inside Step 4.")
    ledger, coverage, protocol, hashes = load_sources(args.audit_dir)
    frozen = read_json(SAVED / "frozen_model.json")
    assert hashes == frozen["source_sha256"]
    for name, checksum in frozen["development_sha256"].items():
        assert digest(SAVED / name) == checksum
    protected = {Path(path): value for path, value in hashes.items()}
    protected.update({p: digest(p) for p in HASS.rglob("*") if p.is_file() and HERE not in p.parents})
    protected[NOTEBOOK] = digest(NOTEBOOK)

    check = {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
             "notebook_parity": parity()}
    ledger_rows = read_json(ledger)["rows"]
    assert (len(ledger_rows), len({r["id"] for r in ledger_rows}), len({r["series"] for r in ledger_rows})) == (140, 140, 24)
    data = primary_data(ledger, coverage)
    rows, folds, full, fit_log = fit_checks(data, coverage, protocol, frozen)
    check.update(fit_log)
    for fold, held in locked_data(ledger, coverage, protocol).items():
        folds[fold] = full
        rows.extend(predictions(held, full, coverage, "locked", fold))
    check["max_abs_log1p_shift"] = audit_predictions(rows, folds, data, coverage)
    assert_csv(SAVED / "comparison/predictions.csv", rows, PREDICTION_KEY)
    check["predictions_reproduced"] = len(rows)
    check["step2_baseline_rows_matched"] = compare_step2(rows)
    barrels, macro = scores(rows)
    assert_csv(SAVED / "comparison/barrel_metrics.csv", barrels, ("scope", "fold", "barrel", "model"))
    assert_csv(SAVED / "comparison/macro_metrics.csv", macro, ("scope", "fold", "model"))
    check.update(barrel_scores_recomputed=len(barrels), macro_scores_recomputed=len(macro))

    output.mkdir()
    write_csv(output / "barrel_metrics.csv", barrels)
    write_csv(output / "macro_metrics.csv", macro)
    diagnostics(output, data, rows, folds, coverage, barrels, check)
    assert all(digest(path) == before for path, before in protected.items())
    check["protected_files_byte_identical"] = len(protected)
    write_json(output / "verification.json", check)
    print(f"Audit passed. Results saved to {output}")


if __name__ == "__main__":
    main()
