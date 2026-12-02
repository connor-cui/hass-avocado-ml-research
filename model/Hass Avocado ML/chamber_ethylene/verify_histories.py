
"""Cross-check exported chamber inputs without reading any efflux targets."""

import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

from replay import load_history


HERE = Path(__file__).resolve().parent


def rows(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def reject(call, message):
    try:
        call()
    except ValueError:
        return
    raise ValueError(message)


def main():
    source_check = json.loads((HERE.parent / "verification.json").read_bytes())
    step1_series = {s["series_id"]: s for s in source_check["data"]["series"]}
    for path, digest in source_check["reference_sha256"].items():
        reference = Path(path)
        if reference.is_file():
            check(hashlib.sha256(reference.read_bytes()).hexdigest() == digest, f"Reference changed: {path}")
    record = json.loads((HERE / "verification.json").read_bytes())
    for name, digest in record["files"].items():
        check(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f"Export changed: {name}")

    coverage = {r["barrel_id"]: r for r in rows("coverage.csv")}
    check(list(coverage) == [f"GWA18-T{i:02d}" for i in range(1, 13)], "Missing or duplicated barrel.")
    check(Counter(r["readiness"] for r in coverage.values()) ==
          {"ready": 5, "assumptions_required": 6, "not_ready": 1}, "Readiness distribution changed.")
    points = rows("reconciled_points.csv")
    matched = rows("trace_comparison.csv")
    check(len(points) == len(matched) == 122, "Point count changed.")
    unpaired = {(r["barrel_id"], r["day"]) for r in matched if r["match"] != "paired"}
    check(unpaired == {("GWA18-T10", "0"), ("GWA18-T11", "0")}, "Unexpected unpaired markers.")
    counts = Counter((r["barrel_id"], r["day"]) for r in points)
    check({key for key, n in counts.items() if n > 1} == {("GWA18-T09", "19")}, "Unexpected duplicate day.")

    histories = defaultdict(list)
    for row in rows("histories.csv"):
        histories[(row["barrel_id"], row["variant"])].append(row)
    for barrel, row in coverage.items():
        series_id = row["series_id"]
        if series_id:
            source = step1_series[series_id]
            check(row["storage_temp_C"] == str(source["assay_temp_C"])
                  and row["nominal_inlet_uL_L"] == str(source["inlet_or_gas_context"])
                  and int(row["required_last_day"]) == max(source["source_days"]), f"Wrong series link for {barrel}.")
            check(source["figure"] == ("3" if row["experiment"] == "calibration" else "8B"),
                  f"Development and validation mixed for {barrel}.")
        else:
            check(barrel == "GWA18-T12", "Unexpected unlinked barrel.")
        if row["readiness"] != "ready":
            reject(lambda: load_history(barrel), f"Unsafe default replay for {barrel}.")
        if row["readiness"] == "not_ready":
            check(not any(key[0] == barrel for key in histories), f"Blocked barrel has knots: {barrel}.")
            reject(lambda: load_history(barrel, scenario="assumption_low"), f"Blocked scenario for {barrel} loaded.")
            continue
        variants = [v for name, v in histories if name == barrel]
        expected = {"measured_trace"} if row["readiness"] == "ready" else {"assumption_low", "assumption_high"}
        check(set(variants) == expected, f"Wrong scenario options for {barrel}.")
        for variant in variants:
            knots = histories[(barrel, variant)]
            times = np.array([float(k["day"]) for k in knots])
            gas = np.array([float(k["outlet_mol_m3"]) for k in knots])
            native = np.array([float(k["outlet_uL_L"]) for k in knots])
            temp = float(row["storage_temp_C"]) + 273.15
            np.testing.assert_allclose(gas * 8.314462618 * temp / 101325 * 1e6, native, rtol=1e-14)
            check(times[0] == 0 and times[-1] >= float(row["required_last_day"]), f"Coverage gap for {barrel}.")
            evaluate = load_history(barrel, scenario=None if variant == "measured_trace" else variant)
            np.testing.assert_array_equal(evaluate(times), gas)
            midpoint = (times[:-1] + times[1:]) / 2
            np.testing.assert_allclose(evaluate(midpoint), (gas[:-1] + gas[1:]) / 2, rtol=1e-14)
            reject(lambda: evaluate(-0.01), f"Start extrapolation allowed for {barrel}.")
            reject(lambda: evaluate(times[-1] + .01), f"End extrapolation allowed for {barrel}.")
        if row["readiness"] == "assumptions_required":
            low = histories[(barrel, "assumption_low")]
            high = histories[(barrel, "assumption_high")]
            diffs = [a["day"] for a, b in zip(low, high) if a["outlet_uL_L"] != b["outlet_uL_L"]]
            check(diffs == (["19"] if barrel == "GWA18-T09" else ["0"]), f"Scenario changes traced knots for {barrel}.")

    # A spot check from Figure 8A distinguishes the observed outlet from the 0.06 µL/L inlet.
    day_three, = [r for r in points if r["barrel_id"] == "GWA18-T10" and r["day"] == "3"]
    check(43 < float(day_three["outlet_uL_L"]) < 45, "Figure 8A day 3 outlet spot check failed.")
    print(f"Checked {len(coverage)} barrels, {len(histories)} replay variants and all {len(points)} marker rows.")


if __name__ == "__main__":
    main()

