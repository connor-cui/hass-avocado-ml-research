
"""Run Step 2 development or score the frozen measured-input replay."""

import argparse
from bisect import bisect_right
import csv
from dataclasses import dataclass
import hashlib
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True

import numpy as np
import scipy

from calibration import FAMILIES, fit, sensitivity_and_profiles
from check_mechanism import parity
from mechanism import PUBLISHED, simulate

HERE = Path(__file__).resolve().parent
CHAMBER = HERE.parent / "chamber_ethylene"
sys.path.insert(0, str(CHAMBER))
from replay import load_history

READY = ("T02", "T03", "T05", "T06", "T08")
CONDITIONAL = ("T01", "T04", "T09")
LOCKED = ("T10", "T11")
SCENARIOS = ("assumption_low", "assumption_high")
UNIT = "nmol/kg/s"
TASK = "measured-input replay"
LEDGER_HASH = "bf4c3e887cfa02a3d6836c447314cd63ac83605d4f25deef529899786b1959b5"
SNAPSHOT_HASH = "f5a24412d0131ab077229acd11a9e93c4221ab3f47bc5d7662105c4973af41ca"


@dataclass
class Barrel:
    name: str
    series: str
    temperature_C: float
    inlet: str
    days: np.ndarray
    observed: np.ndarray
    ids: list
    scenario: str
    chamber: object

    @property
    def temperature(self):
        return self.temperature_C + 273.15


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(audit):
    step1 = json.loads((HERE.parent / "verification.json").read_bytes())
    for name, expected in step1["reference_sha256"].items():
        if digest(Path(name)) != expected:
            raise ValueError(f"Step 1 reference changed: {name}")
    chamber_record = json.loads((CHAMBER / "verification.json").read_bytes())
    for name, expected in chamber_record["files"].items():
        if digest(CHAMBER / name) != expected:
            raise ValueError(f"Step 1B chamber export changed: {name}")
    ledger = audit / "source_check_results.json"
    snapshot = audit / "live_snapshot.json"
    if digest(ledger) != LEDGER_HASH or digest(snapshot) != SNAPSHOT_HASH:
        raise ValueError("Frozen audit hash mismatch.")
    files = [ledger, snapshot, *map(Path, step1["reference_sha256"]), HERE.parent / "verification.json",
             CHAMBER / "verification.json", CHAMBER / "replay.py", *[CHAMBER / n for n in chamber_record["files"]],
             *sorted(HERE.glob("*.py")), HERE.parents[1] / "baseline/Synthetic_Data_Tomato.ipynb",
             HERE.parents[1] / "ethylene_model_core.py"]
    hashes = {str(p): digest(p) for p in files}
    with (CHAMBER / "coverage.csv").open(encoding="utf-8", newline="") as file:
        coverage = {r["barrel_id"].split("-")[-1]: r for r in csv.DictReader(file)}
    for names, status in ((READY, "ready"), (CONDITIONAL + LOCKED, "assumptions_required"), (("T07",), "not_ready")):
        if any(coverage[name]["readiness"] != status for name in names):
            raise ValueError(f"Chamber eligibility changed for {names}.")
    return ledger, coverage, hashes


def observations(ledger, coverage, names, figure):
    # A development call selects Figure 3 before it touches any response values.
    groups = {name: [] for name in names}
    by_series = {coverage[name]["series_id"]: name for name in names}
    for row in json.loads(ledger.read_bytes())["rows"]:
        if row["figure"] != figure or row["series"] not in by_series:
            continue
        name = by_series[row["series"]]
        if (row["original_unit"] != UNIT or row["live_time_origin"] != "Days in storage"
                or float(row["assay_temp_C"]) != float(coverage[name]["storage_temp_C"])):
            raise ValueError(f"Response units, time origin or temperature changed for {name}.")
        groups[name].append(row)
    for name, group in groups.items():
        group.sort(key=lambda r: r["source_day"])
        if not group or group[-1]["source_day"] != int(coverage[name]["required_last_day"]):
            raise ValueError(f"Missing or truncated response series for {name}.")
        if len({r["source_day"] for r in group}) != len(group):
            raise ValueError(f"Repeated response day for {name}.")
    return groups


@lru_cache(maxsize=None)
def chamber_function(barrel_id, scenario):
    # Validate with the Step 1B loader, then cache its knots for the many scalar solver calls.
    verified = load_history(barrel_id, scenario=scenario)
    variant = scenario or "measured_trace"
    with (CHAMBER / "histories.csv").open(encoding="utf-8", newline="") as file:
        days = [float(r["day"]) for r in csv.DictReader(file)
                if r["barrel_id"] == barrel_id and r["variant"] == variant]
    values = verified(days).tolist()

    def chamber(day):
        if not days[0] <= day <= days[-1]:
            raise ValueError(f"{barrel_id}: chamber input is outside its verified window.")
        if day == days[-1]:
            return values[-1]
        i = bisect_right(days, day) - 1
        share = (day - days[i]) / (days[i + 1] - days[i])
        return values[i] + share * (values[i + 1] - values[i])

    checks = [(a + b) / 2 for a, b in zip(days, days[1:])]
    np.testing.assert_allclose([chamber(day) for day in checks], verified(checks), rtol=2e-15)
    return chamber


def barrels(groups, coverage, names, scenarios=None):
    scenarios = scenarios or {}
    result = []
    for name in names:
        info = coverage[name]
        group = groups[name]
        scenario = scenarios.get(name)
        chamber = chamber_function(info["barrel_id"], scenario)
        result.append(Barrel(name, info["series_id"], float(info["storage_temp_C"]), info["nominal_inlet_uL_L"],
                            np.array([row["source_day"] for row in group], dtype=float),
                            np.array([row["original_value"] for row in group], dtype=float),
                            [row["id"] for row in group], scenario or "measured_trace", chamber))
    return result


def prediction_rows(collection, parameters, *, scope, case, family, model, fold="", train_names=()):
    if "heldout" in scope or scope.startswith("locked"):
        if set(train_names) & {b.name for b in collection}:
            raise ValueError("A held-out barrel was used in fitting.")
    predictions = []
    for barrel in collection:
        error = ""
        try:
            _, predicted = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)
        except (ValueError, RuntimeError) as failure:
            predicted = [None] * len(barrel.days)
            error = str(failure)
        for ident, day, observed, prediction in zip(barrel.ids, barrel.days, barrel.observed, predicted):
            predictions.append({"task": TASK, "scope": scope, "case": case, "fold": fold, "family": family,
                                "model": model, "barrel": barrel.name, "series_id": barrel.series,
                                "observation_id": ident, "storage_day": float(day), "temperature_C": barrel.temperature_C,
                                "nominal_inlet_uL_L": barrel.inlet, "forcing_scenario": barrel.scenario, "unit": UNIT,
                                "observed": float(observed), "predicted": float(prediction) if prediction is not None else None,
                                "error": float(prediction - observed) if prediction is not None else None,
                                "solver_status": "success" if not error else "failed",
                                "failure": error, "vmax": parameters[0], "kclim_ref": parameters[2]})
    return predictions


def scores(rows):
    groups = {}
    for row in rows:
        keys = ("scope", "case", "fold", "family", "model", "barrel")
        group = tuple(row[k] for k in keys)
        groups.setdefault(group, []).append(row)
    by_barrel = []
    for group, points in groups.items():
        errors = [p["error"] for p in points if p["error"] is not None]
        complete = len(errors) == len(points)
        row = dict(zip(keys, group))
        row.update(unit=UNIT, points=len(points), missing=len(points)-len(errors), solver_success=int(complete),
                   mae=float(np.mean(np.abs(errors))) if complete else None,
                   rmse=float(np.sqrt(np.mean(np.square(errors)))) if complete else None,
                   bias=float(np.mean(errors)) if complete else None)
        observed = np.array([p["observed"] for p in points])
        i = int(np.argmax(observed))
        # A bracket requires both a rising and a falling observed limb at the grid maximum.
        if complete and 0 < i < len(points) - 1 and np.sum(observed == observed[i]) == 1 and points[0]["temperature_C"] == 20:
            j = int(np.argmax([p["predicted"] for p in points]))
            row.update(observed_peak_day=points[i]["storage_day"], observed_peak=float(observed[i]),
                       observed_peak_bracket=f"{points[i-1]['storage_day']:g}–{points[i+1]['storage_day']:g}",
                       predicted_grid_peak_day=points[j]["storage_day"], predicted_grid_peak=points[j]["predicted"])
        else:
            row.update(observed_peak_day=None, observed_peak=None, observed_peak_bracket=None,
                       predicted_grid_peak_day=None, predicted_grid_peak=None)
        by_barrel.append(row)

    macro_groups = {}
    for row in by_barrel:
        keys = ("scope", "case", "family", "model")
        group = tuple(row[k] for k in keys)
        macro_groups.setdefault(group, []).append(row)
    macro = []
    for group, entries in macro_groups.items():
        row = dict(zip(keys, group))
        complete = all(e["solver_success"] for e in entries)
        row.update(unit=UNIT, barrels=len(entries), solver_successes=sum(e["solver_success"] for e in entries),
                   points=sum(e["points"] for e in entries), missing=sum(e["missing"] for e in entries))
        for metric in ("mae", "rmse", "bias"):
            row["macro_" + metric] = float(np.mean([e[metric] for e in entries])) if complete else None
        macro.append(row)
    return by_barrel, macro


def compare(test, fit_result, *, scope, case, fold=""):
    family = fit_result["family"]
    train = fit_result["train_barrels"]
    ref = prediction_rows(test, PUBLISHED, scope=scope, case=case, family=family, model="V0", fold=fold)
    new = prediction_rows(test, fit_result["parameters"], scope=scope, case=case, family=family,
                          model="V1", fold=fold, train_names=train)
    return ref + new


def scenarios_for(names):
    for choices in product(SCENARIOS, repeat=len(names)):
        case = "_".join(f"{name}-{choice.split('_')[-1]}" for name, choice in zip(names, choices))
        yield case, dict(zip(names, choices))


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def save_csv(path, data):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def write_results(output, rows, label):
    barrel_metrics, macro = scores(rows)
    lookup = {(r["scope"], r["case"], r["family"]): r["macro_mae"] for r in macro if r["model"] == "V0"}
    for row in macro:
        baseline = lookup[(row["scope"], row["case"], row["family"])]
        value = row["macro_mae"]
        row["mae_change_vs_v0"] = value - baseline if value is not None and baseline is not None else None
    for name, data in (("predictions", rows), ("barrel_metrics", barrel_metrics), ("macro_metrics", macro)):
        save_csv(output / f"{label}_{name}.csv", data)
    return macro


def develop(ledger, coverage, hashes, output):
    science = parity()
    groups = observations(ledger, coverage, READY + CONDITIONAL + ("T07",), "3")
    if sum(map(len, groups.values())) != 55 or sum(len(groups[name]) for name in READY) != 30:
        raise ValueError("Development response counts changed.")
    ready = barrels(groups, coverage, READY)
    by_name = {b.name: b for b in ready}
    rows, fits, cross_mae = [], {}, {}
    for family in FAMILIES:
        print(f"Primary multistart and five held-out barrels: {family}", flush=True)
        full_fit = fit(ready, family, more_starts=True)
        fits[family] = {"full": full_fit, "folds": {}}
        rows.extend(compare(ready, full_fit, scope="training_primary", case=family))
        fold_rows = []
        for name in READY:
            training = [b for b in ready if b.name != name]
            fitted = fit(training, family)
            fits[family]["folds"][name] = fitted
            fold_rows.extend(compare([by_name[name]], fitted, scope="heldout_barrel_primary", case=family, fold=name))
        rows.extend(fold_rows)
        _, macro = scores(fold_rows)
        cross_mae[family] = next(row["macro_mae"] for row in macro if row["model"] == "V1")
    if any(value is None for value in cross_mae.values()):
        raise RuntimeError("An internal fold failed. Review its prediction status before selection.")

    full_two = fits["two_rate"]["full"]
    diagnostics, profile = sensitivity_and_profiles(ready, full_two)
    fits["two_rate"]["wider_bounds"] = fit(ready, "two_rate", factor=4, more_starts=True)
    close_edge = any(p["touches_bound"] for p in diagnostics["near_optimum_5_percent_loss_grid"].values())
    identifiable = (not full_two["near_bound"] and not close_edge
                    and diagnostics["condition"] is not None and diagnostics["condition"] <= 100)
    smallest = min(("capacity_only", "ripening_only"), key=lambda f: cross_mae[f])
    # Give the second rate a place only if it adds held-out value beyond the native reported precision.
    selected = "two_rate" if identifiable and cross_mae["two_rate"] < cross_mae[smallest] - .001 else smallest
    print(f"Frozen development choice: {selected}", flush=True)
    selected_fit = fits[selected]["full"]

    # The 10 and 20 C tests each have two barrels at the same two inlet levels.
    temperature_fits = {}
    for temperature in (10, 20):
        training = [b for b in ready if b.temperature_C != temperature]
        test = [b for b in ready if b.temperature_C == temperature]
        fitted = fit(training, selected)
        case = f"hold_{temperature}C"
        temperature_fits[case] = fitted
        rows.extend(compare(test, fitted, scope="heldout_temperature_stress", case=case, fold=case))

    sensitivity_fits = {}
    for loss, weighting in (("squared", "barrel"), ("huber", "row")):
        case = f"{loss}_{weighting}"
        sensitivity_fits[case] = {}
        for name in READY:
            fitted = fit([b for b in ready if b.name != name], selected, loss=loss, weighting=weighting)
            sensitivity_fits[case][name] = fitted
            rows.extend(compare([by_name[name]], fitted, scope="heldout_loss_weight_stress", case=case, fold=name))

    condition_fits = {}
    for case, scenario in scenarios_for(CONDITIONAL):
        print(f"Conditional fit: {case}", flush=True)
        added = barrels(groups, coverage, CONDITIONAL, scenario)
        rows.extend(compare(added, selected_fit, scope="heldout_conditional_from_primary", case=case))
        fitted = fit(ready + added, selected)
        condition_fits[case] = {"scenarios": scenario, "fit": fitted}
        rows.extend(compare(ready + added, fitted, scope="training_conditional", case=case))

    # Check fitted and published predictions on all forcing variants under a stricter solve.
    maximum_change = 0.0
    numerical_solves = 0
    tolerance_runs = [(ready, PUBLISHED), (ready, selected_fit["parameters"])]
    for name in READY:
        tolerance_runs.append(([by_name[name]], fits[selected]["folds"][name]["parameters"]))
    for entry in condition_fits.values():
        added = barrels(groups, coverage, CONDITIONAL, entry["scenarios"])
        tolerance_runs.append((ready + added, entry["fit"]["parameters"]))
    for collection, parameters in tolerance_runs:
        for barrel in collection:
            _, normal = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)
            _, tighter = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters, tighter=True)
            maximum_change = max(maximum_change, float(np.max(np.abs(normal - tighter))))
            numerical_solves += 1
    if maximum_change > .0001:
        raise RuntimeError(f"Tolerance change {maximum_change:g} exceeds one tenth of reported precision.")
    science.update(development_tolerance_pairs=numerical_solves, max_development_tolerance_delta=maximum_change,
                   optimizer_failed_starts=count_failed_starts([fits, temperature_fits, sensitivity_fits, condition_fits]),
                   figure_8b_response_use="none in development")

    write_results(output, rows, "development")
    save_csv(output / "two_rate_profiles.csv", profile)
    save_json(output / "science_checks.json", science)
    save_json(output / "fit_attempts.json", {"primary": fits, "temperature_stress": temperature_fits,
                                            "loss_weight_stress": sensitivity_fits, "conditional": condition_fits})
    lock = {"task": TASK, "unit": UNIT, "selection": selected, "selected_primary_parameters": selected_fit["parameters"],
            "selection_rule": "Use two rates only if the optimum and 5% profile grid stay off bounds, sensitivity condition <=100, and LOBO MAE improves on the best one-rate fit by >.001. Otherwise use the one-rate fit with lower LOBO MAE.",
            "primary_lobo_mae": cross_mae, "two_rate_locally_supported": identifiable, "diagnostics": diagnostics,
            "primary_barrels": list(READY), "conditional_barrels": list(CONDITIONAL), "locked_barrels": list(LOCKED),
            "locked_scenarios": dict(scenarios_for(LOCKED)), "inputs_sha256": hashes,
            "blocked": {"T07": {"days": [r["source_day"] for r in groups["T07"]],
                                "reason": "No verified start or complete forcing through day 25."},
                        "T12": {"reason": "Forcing only; no retained response."}},
            "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__}
    lock["development_sha256"] = {p.name: digest(p) for p in sorted(output.iterdir()) if p.is_file()}
    save_json(output / "locked_protocol.json", lock)
    print(f"Development frozen at {output / 'locked_protocol.json'}", flush=True)


def count_failed_starts(item):
    if isinstance(item, dict):
        if "attempts" in item:
            return sum(not attempt["success"] for attempt in item["attempts"])
        return sum(count_failed_starts(value) for value in item.values())
    if isinstance(item, list):
        return sum(count_failed_starts(value) for value in item)
    return 0


def score_locked(ledger, coverage, hashes, output):
    protocol_path = output / "locked_protocol.json"
    protocol = json.loads(protocol_path.read_bytes())
    if protocol["inputs_sha256"] != hashes:
        raise ValueError("Inputs or code changed after the protocol was frozen.")
    for name, expected in protocol["development_sha256"].items():
        if digest(output / name) != expected:
            raise ValueError(f"Development record changed after the protocol was frozen: {name}")
    fits = json.loads((output / "fit_attempts.json").read_bytes())
    groups = observations(ledger, coverage, LOCKED, "8B")
    if sum(map(len, groups.values())) != 10:
        raise ValueError("Locked response counts changed.")
    selected_fit = fits["primary"][protocol["selection"]]["full"]
    if selected_fit["parameters"] != protocol["selected_primary_parameters"]:
        raise ValueError("Selected fit differs from the frozen protocol.")
    rows = []
    maximum_change = 0.0
    for locked_case, scenario in protocol["locked_scenarios"].items():
        test = barrels(groups, coverage, LOCKED, scenario)
        rows.extend(compare(test, selected_fit, scope="locked_primary", case=locked_case))
        for case, entry in fits["conditional"].items():
            rows.extend(compare(test, entry["fit"], scope="locked_conditional_fit_stress", case=case + "__" + locked_case))
        for barrel in test:
            for parameters in (PUBLISHED, selected_fit["parameters"]):
                _, ordinary = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)
                _, tighter = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters, tighter=True)
                maximum_change = max(maximum_change, float(np.max(np.abs(ordinary - tighter))))
    if maximum_change > .0001:
        raise RuntimeError("Locked replay tolerance check failed.")
    macro = write_results(output, rows, "locked")
    save_json(output / "locked_checks.json", {"protocol_sha256": digest(protocol_path),
              "max_locked_tolerance_delta": maximum_change, "all_cases_scored": all(r["missing"] == 0 for r in macro)})
    print(f"Scored {len(protocol['locked_scenarios'])} locked input combinations without refitting.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("develop", "locked"))
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--run", default="results", help="New run folder name inside Step 2.")
    args = parser.parse_args()
    output = (HERE / args.run).resolve()
    if output.parent != HERE or output == HERE:
        parser.error("--run must name a direct child of Step 2.")
    ledger, coverage, hashes = inputs(args.audit_dir.resolve())
    if args.phase == "develop":
        output.mkdir()
        develop(ledger, coverage, hashes, output)
    else:
        if (output / "locked_checks.json").exists():
            parser.error("This run already has locked results.")
        score_locked(ledger, coverage, hashes, output)


if __name__ == "__main__":
    main()

