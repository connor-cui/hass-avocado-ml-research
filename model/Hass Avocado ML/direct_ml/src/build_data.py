"""Join frozen Figure 3 outcomes to checked protocol and outlet histories."""

import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
DIRECT = Path(__file__).resolve().parents[1]
HASS = DIRECT.parent
ROOT = HASS.parents[1]
sys.path[:0] = [str(HASS / "step_3"), str(HASS / "step_2")]

from mechanism import simulate
from prepare_data import load_sources
from run_step_2 import CHAMBER, observations


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outlet_prefix(day, days, gas):
    if not days[0] <= day <= days[-1]:
        raise ValueError(f"Day {day:g} falls outside the verified outlet history.")
    last = np.searchsorted(days, day, side="right")
    return days[:last], gas[:last]


def gas_features(day, days, gas):
    known_days, known_gas = outlet_prefix(day, days, gas)
    # Hold each reading until the next reading arrives. The last term stops at this assay.
    duration = np.diff(np.r_[known_days, day])
    return known_days[-1], known_gas[-1], float(np.sum(known_gas * duration))


def causal_v0(day, temperature, days, gas):
    known_days, known_gas = outlet_prefix(day, days, gas)
    conversion = 1e-6 * 101325 / (8.314462618 * temperature)
    # At issue, interpolate between known points and hold the last reading to the assay.
    def chamber(query):
        return float(np.interp(query, known_days, known_gas)) * conversion

    return float(simulate([day], temperature, chamber)[1][0])


def verified_histories():
    grouped = {}
    for row in read_csv(CHAMBER / "histories.csv"):
        key = (row["barrel_id"], row["variant"])
        grouped.setdefault(key, []).append((float(row["day"]), float(row["outlet_uL_L"])))
    result = {}
    for key, rows in grouped.items():
        days, gas = np.array(rows).T
        assert days[0] == 0 and np.all(np.diff(days) > 0)
        assert np.isfinite(gas).all() and np.all(gas >= 0)
        result[key] = days, gas
    return result


def observation_rows(groups, coverage, histories, names, scenario=None):
    rows = []
    for name in names:
        barrel = coverage[name]
        inlet = barrel["nominal_inlet_uL_L"]
        temp = float(barrel["storage_temp_C"])
        variant = scenario if scenario else "measured_trace"
        key = (barrel["barrel_id"], variant)
        for source in groups[name]:
            day = float(source["source_day"])
            assert source["series"] == barrel["series_id"]
            assert source["live_storage_temp_C"] == temp == source["assay_temp_C"]
            assert str(source["supplied_ethylene_uL_L"]) == inlet
            assert source["original_unit"] == "nmol/kg/s" and source["original_value"] >= 0
            assert source["figure"] == "3" and source["live_time_origin"] == "Days in storage"
            if key in histories:
                days, gas = histories[key]
                last_day, outlet, area = gas_features(day, days, gas)
                mechanistic = causal_v0(day, temp + 273.15, days, gas)
            else:
                last_day = outlet = area = mechanistic = None
            rows.append({"observation_id": source["id"], "series_id": source["series"], "barrel": name,
                         "barrel_id": barrel["barrel_id"], "source": barrel["source_reference"], "figure": source["figure"],
                         "harvest": source["batch"], "source_day": source["source_day"],
                         "time_origin": source["live_time_origin"], "storage_day": day, "temperature_C": temp,
                         "assay_temperature_C": source["assay_temp_C"], "inlet_label_uL_L": inlet,
                         "inlet_numeric_uL_L": float(inlet.lstrip("<")), "inlet_is_upper_bound": inlet.startswith("<"),
                         "gas_scenario": variant if key in histories else "unavailable",
                         "gas_last_source_day": last_day, "outlet_last_uL_L": outlet,
                         "outlet_integral_uL_L_day": area, "outlet_log1p": math.log1p(outlet) if outlet is not None else None,
                         "thermal_day_20C": day * math.exp((59000 / 8.314) * (1 / 293.15 - 1 / (temp + 273.15))),
                         "v0_causal_nmol_kg_s": mechanistic,
                         "target_nmol_kg_s": float(source["original_value"]), "unit": source["original_unit"],
                         "response_quality": source["live_verification"], "response_uncertainty": source["uncertainty_kind"],
                         "trace_tolerance_nmol_kg_s": source["pixel_tolerance_nmol_kg_s"],
                         "forcing_readiness": barrel["readiness"], "forcing_note": barrel["decision"]})
    return rows


def audit_response_free_features(groups, coverage, histories, names, primary):
    changed = {name: [dict(r, original_value=1000 + i) for i, r in enumerate(group)]
               for name, group in groups.items()}
    repeated = observation_rows(changed, coverage, histories, names)
    for original, altered in zip(primary, repeated, strict=True):
        assert original["target_nmol_kg_s"] != altered["target_nmol_kg_s"]
        assert dict(original, target_nmol_kg_s=None) == dict(altered, target_nmol_kg_s=None)
    return len(repeated)


def read_baselines(rows):
    path = HASS / "step_3/results/v2/comparison/predictions.csv"
    published = {r["observation_id"]: r for r in rows}
    baselines = []
    for row in read_csv(path):
        if row["scope"] != "outer_barrel" or row["model"] not in ("V0", "V1", "V2"):
            continue
        source = published[row["observation_id"]]
        assert row["barrel"] == row["fold"] == source["barrel"] and row["series_id"] == source["series_id"]
        assert float(row["storage_day"]) == source["storage_day"] and float(row["temperature_C"]) == source["temperature_C"]
        assert float(row["observed"]) == source["target_nmol_kg_s"] and row["unit"] == source["unit"]
        baselines.append(row)
    assert len(baselines) == len({(r["observation_id"], r["model"]) for r in baselines}) == 90
    return baselines, path


def build(audit, config):
    ledger, coverage, _, hashes = load_sources(audit)
    primary_names = tuple(config["primary"])
    conditional_names = tuple(config["conditional"])
    all_names = (*primary_names, *conditional_names, "T07")
    groups = observations(ledger, coverage, all_names, "3")
    histories = verified_histories()
    primary = observation_rows(groups, coverage, histories, primary_names)
    conditional = {variant: observation_rows(groups, coverage, histories, conditional_names, variant)
                   for variant in config["conditional_scenarios"]}
    # Extra protocol rows are unique outcomes, even though the conditional replays have two histories.
    protocol_extra = observation_rows(groups, coverage, {}, (*conditional_names, "T07"))
    assert len(primary) == 30 and len(protocol_extra) == 25
    assert len({r["observation_id"] for r in primary + protocol_extra}) == 55
    assert all(len(rows) == 19 for rows in conditional.values())
    assert all(r["outlet_last_uL_L"] is not None for r in primary)
    assert all(r["outlet_last_uL_L"] is None for r in protocol_extra if r["barrel"] == "T07")
    response_free = audit_response_free_features(groups, coverage, histories, primary_names, primary)
    baselines, path = read_baselines(primary)
    hashes[str(path)] = sha256(path)
    return primary, protocol_extra, conditional, baselines, hashes, response_free
