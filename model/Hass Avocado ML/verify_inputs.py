
"""Verify the frozen Hass inputs and original mechanism without fitting a model."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import platform
import sys

import numpy as np
from scipy.integrate import solve_ivp


ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "model/baseline/Model_Final.ipynb"
PAPER = ROOT / "papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf"
EXPECTED = {
    "source_check_results.json": "bf4c3e887cfa02a3d6836c447314cd63ac83605d4f25deef529899786b1959b5",
    "live_snapshot.json": "f5a24412d0131ab077229acd11a9e93c4221ab3f47bc5d7662105c4973af41ca",
}
FIGURE_COUNTS = {"3": 55, "8B": 10, "4": 33, "6": 36, "Table 1": 6}
# The figure and study dictate the clock. Keep the sheet's temperature separate from the assay.
SHEET_FIELDS = {
    "Observation ID": "id", "Series ID": "series", "Synthetic dataset ID": "dataset_id",
    "Time (days)": "source_day", "Time Origin": "live_time_origin", "Temp (°C)": "live_storage_temp_C",
    "Ethylene (µL/kg/h)": "live_uL_kg_h", "Reference": "reference", "Experiment": "experiment",
    "Eligibility": "live_eligibility", "Verification status": "live_verification",
    "Instrument hue (deg)": "instrument_hue_deg",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def sheet_row(cells, headers):
    values = [next(iter(cell.get("userEnteredValue", {}).values()), None) for cell in cells]
    return dict(zip(headers, values + [None] * (len(headers) - len(values))))


def audit_data(audit_dir):
    actual = {name: sha256(audit_dir / name) for name in EXPECTED}
    require(actual == EXPECTED, "Frozen audit hash mismatch. Stop and record the release and row changes.")
    data = {name: json.loads((audit_dir / name).read_bytes()) for name in EXPECTED}
    ledger = data["source_check_results.json"]
    snapshot = data["live_snapshot.json"]
    require(ledger["live_snapshot_sha256"] == actual["live_snapshot.json"], "Audit links to another snapshot.")
    tab, = [s for s in snapshot["sheets"] if s["properties"]["title"] == "Integrated Data"]
    header, *records = tab["data"][0]["rowData"]
    headers = list(sheet_row(header["values"], range(len(header["values"]))).values())
    require(len(records) == 536 and len(headers) == 18, "Frozen sheet dimensions changed.")
    hass = {}
    for index, record in enumerate(records, 2):
        row = sheet_row(record.get("values", []), headers)
        if any(term in (row["Fruit"] or "").lower() for term in ("hass", "avocado")):
            identifier = row["Observation ID"]
            require(identifier and identifier not in hass, f"Missing or duplicate observation ID at row {index}.")
            hass[identifier] = (index, row)

    rows = ledger["rows"]
    require(len(rows) == len(hass) == len({r["id"] for r in rows}) == 140, "Hass count or IDs changed.")
    require({r["id"] for r in rows} == hass.keys(), "Frozen snapshot and ledger contain different Hass IDs.")
    require(len({(r["series"], r["source_day"]) for r in rows}) == 140, "Repeated day within a series.")
    require(Counter(r["figure"] for r in rows) == FIGURE_COUNTS, "Unexpected study or panel counts.")

    grouped = defaultdict(list)
    conversion_errors = []
    for row in rows:
        index, sheet = hass[row["id"]]
        require(index == row["sheet_row"], f"Row provenance mismatch for {row['id']}.")
        require(all(sheet[field] == row[key] for field, key in SHEET_FIELDS.items()),
                f"Frozen ledger disagrees with sheet at row {index}.")
        require(math.isfinite(row["source_day"]) and row["source_day"] >= 0, f"Invalid source day at row {index}.")
        require(math.isfinite(row["original_value"]) and row["original_value"] >= 0, f"Invalid efflux at row {index}.")
        grouped[row["series"]].append(row)
        if row["figure"] in ("3", "8B"):
            require(row["source_url"] == "https://doi.org/10.1016/j.postharvbio.2017.10.002"
                    and row["original_unit"] == "nmol/kg/s" and row["live_time_origin"] == "Days in storage"
                    and row["assay_temp_C"] == row["live_storage_temp_C"] and row["n"] == 5,
                    f"Gwanpua units, assay, or clock mismatch at row {index}.")
            temperature = row["assay_temp_C"] + 273.15
            rate = row["original_value"] * 3600 * 8.314462618 * temperature / 101325
            conversion_errors.append(abs(rate - row["live_uL_kg_h"]))
            require(abs(row["source_day"] - row["independent_axis_day"]) < 0.21
                    and abs(row["original_value"] - row["figure_axis_recomputed_rate"]) <= 0.00051,
                    f"Digitized point alignment differs at row {index}.")
        else:
            require(row["original_unit"] == "µL/kg/h" and row["original_value"] == row["live_uL_kg_h"],
                    f"Native volume-based rate mismatch at row {index}.")
    require(max(conversion_errors) < 0.005, "Gwanpua reporting-unit conversion exceeds rounding.")
    require(len(grouped) == 24 and len({r["source_url"] for r in rows}) == 3, "Series or source count changed.")
    require(sum(r["instrument_hue_deg"] is not None and r["figure"] == "8B" for r in rows) == 8,
            "Linked instrumental validation hue count changed.")
    series = [series_summary(key, group) for key, group in sorted(grouped.items())]
    require(Counter(s["figure"] for s in series) == {"3": 9, "8B": 2, "4": 4, "6": 3, "Table 1": 6},
            "Study series counts changed.")
    cal = [s for s in series if s["figure"] == "3"]
    val = [s for s in series if s["figure"] == "8B"]
    design = {(s["assay_temp_C"], s["inlet_or_gas_context"]) for s in cal}
    require(design == {(t, dose) for t in (5, 10, 20) for dose in ("<0.05", 1, 10)}, "Calibration design changed.")
    require({(s["assay_temp_C"], tuple(s["source_days"])) for s in val} == {(10, (7, 10, 12, 14)), (20, (2, 3, 4, 6, 7, 8))}
            and all(s["inlet_or_gas_context"] == 0.06 for s in val), "Locked validation series changed.")
    require(Counter(r["assay_temp_C"] for r in rows if r["figure"] == "3") == {5: 20, 10: 16, 20: 19},
            "Development counts by temperature changed.")
    eaks = [s for s in series if s["figure"] in ("4", "6")]
    require(Counter((s["cold_storage_temp_C"], s["cold_storage_days"]) for s in eaks)
            == Counter([(None, 0), *((t, day) for t in (0, 10) for day in (14, 28, 42))]), "Eaks groups changed.")
    flagged, = [r for r in rows if r.get("scan_difference_uL_kg_h", 0) > 10]
    require(flagged["sheet_row"] == 76 and flagged["source_day"] == 10, "Eaks redigitization flag changed.")
    require(sum(r.get("near_scan_baseline", False) for r in rows) == 37, "Eaks low-resolution count changed.")
    mena = {(r["batch"], r["source_day"]): (r["original_value"], r["published_plus_minus"])
            for r in rows if r["figure"] == "Table 1"}
    require(mena == {
        ("2021-10-07 low DM", 0): (0.70, 0.10), ("2021-10-07 low DM", 7): (0.42, 0.58),
        ("2021-10-07 low DM", 14): (0.46, 0.58), ("2021-11-25 high DM", 0): (0.42, 0.10),
        ("2021-11-25 high DM", 7): (0.62, 0.58), ("2021-11-25 high DM", 14): (3.81, 0.58),
    }, "Mena-Chacón Table 1 interaction/endpoints changed.")
    return {"frozen_sha256": actual, "observations": len(rows), "series_count": len(series),
            "figure_counts": FIGURE_COUNTS, "maximum_conversion_rounding_uL_kg_h": max(conversion_errors),
            "eaks_second_trace_id": flagged["id"], "series": series}


def series_summary(series_id, rows):
    first = rows[0]
    panel = first["figure"]
    fields = ("figure", "batch", "assay_temp_C", "live_storage_temp_C", "source_url", "experiment",
              "live_time_origin", "supplied_ethylene_uL_L", "original_unit", "dataset_id")
    require(all(r[k] == first[k] for r in rows for k in fields), f"Mixed conditions in {series_id}.")
    days = sorted(r["source_day"] for r in rows)
    storage_temp = first["live_storage_temp_C"]
    result = {"series_id": series_id, "registry_label": first["dataset_id"], "figure": panel,
              "source_url": first["source_url"], "batch": first["batch"], "experiment": first["experiment"],
              "source_days": days, "source_time_unit": "day", "clock": first["live_time_origin"],
              "storage_or_observation_temp_C": storage_temp, "assay_temp_C": first["assay_temp_C"],
              "inlet_or_gas_context": first["supplied_ethylene_uL_L"], "rate_unit": first["original_unit"]}
    if panel in ("3", "8B"):
        last_day = {5: 25, 10: 14, 20: 8}[storage_temp]
        require(0 < days[0] <= days[-1] == last_day, f"Unexpected Gwanpua follow-up in {series_id}.")
        result["role"] = "development pending forcing" if panel == "3" else "locked same-harvest check"
    elif panel in ("4", "6"):
        require(first["source_url"] == "https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf"
                and first["assay_temp_C"] == storage_temp == 20
                and first["supplied_ethylene_uL_L"] == "Ethylene-scrubbed flow-through air"
                and days == list(range(1, days[-1] + 1)), f"Eaks assay or days differ in {series_id}.")
        direct = "direct 20°C control" in first["experiment"]
        require(first["live_time_origin"] == ("Days after harvest at 20°C" if direct else "Days after transfer to 20°C"),
                f"Eaks clock mismatch in {series_id}.")
        result["cold_storage_temp_C"] = None if direct else 10 if panel == "4" else 0
        result["cold_storage_days"] = 0 if direct else 7 * int(first["experiment"].split(" | ")[-1][0])
        result["role"] = "external transfer with flow-through assay" if direct else "external cold-history stress test"
    else:
        day, = days
        require("pid=S1027-152X2025000100012" in first["source_url"]
                and first["live_time_origin"] == "Days in cold storage; 0 = harvest"
                and first["uncertainty_kind"] == "Unspecified published ±"
                and first["supplied_ethylene_uL_L"] == "Pre-dose endpoint, ambient not quantified"
                and (storage_temp, first["assay_temp_C"]) == ((None, 20) if day == 0 else (5, None)),
                f"Mena-Chacón endpoint context mismatch in {series_id}.")
        result["role"] = "pre-dose endpoint only"
    return result


def check_original_model():
    book = json.loads(MODEL.read_bytes())
    code = "\n\n".join("".join(c["source"]) for c in book["cells"] if c["cell_type"] == "code")
    # Run the original definitions and example inputs. Stop before the optimizer and plotting cells.
    prefix, separator, _ = code.partition("\nresult = least_squares")
    require(separator and "def fruit_model" in prefix, "Original notebook layout changed. Review before running.")
    tree = ast.parse(prefix)
    # The numerical definitions need NumPy and the solver only. Exclude plotting and optimizer imports.
    tree.body = [node for node in tree.body if not isinstance(node, (ast.Import, ast.ImportFrom))]
    scope = {"np": np, "solve_ivp": solve_ivp}
    exec(compile(tree, str(MODEL), "exec"), scope)
    p = [0.49, 1.36, 0.35, 0.09, 0.10]
    np.testing.assert_array_equal(scope["p0"], p)
    table_constants = {
        "Tref": 283, "rho": 956, "R": 8.314, "Eadiff": 19000, "Eaclim": 59000,
        "EaEsoft": 136000, "EaEHue": 275000, "Km_clim": 0.016, "Km_Esoft": 0.0019,
        "Km_EHue": 0.00047, "kF_ref": 0.0045, "kHue_ref": 0.0021, "Ffix": 5, "Huefix": 29.5,
        "kEsoft_deg": 0, "kEHue_deg": 0, "phi_eff_0": 2.2e-5, "fclim_0": 0.24,
        "Esoft_0": 0.5, "Esoft_pre_0": 99.5, "F_0": 64.3, "EHue_0": 1.4,
        "EHue_pre_0": 98.6, "Hue_0": 109.4,
    }
    require(all(scope[name] == value for name, value in table_constants.items()), "Table 2 constants changed.")
    rhs = scope["fruit_model"]
    state = [0.01, 0.25, 10, 90, 60, 20, 80, 100]
    reference_rates = p[1:]
    energies = [19000, 59000, 136000, 275000]
    temperatures = [278.15, 283, 283.15, 293.15]
    for temperature in temperatures:
        kd, kc, ks, kh = [ref * math.exp(energy / 8.314 * (1 / 283 - 1 / temperature))
                          for ref, energy in zip(reference_rates, energies)]
        gas, fraction, soft, soft_pre, firmness, hue_enzyme, hue_pre, hue = state
        progress = kc * gas * fraction * (1 - fraction) / (0.016 + gas)
        soften = ks * soft_pre * gas / (0.0019 + gas)
        color = kh * hue_pre * gas / (0.00047 + gas)
        for chamber in (0.0, 0.01, 0.02):
            expected = [0.49 * progress - kd * (gas - chamber), progress, soften, -soften,
                        -0.0045 * soft * (firmness - 5), color, -color, -0.0021 * hue_enzyme * (hue - 29.5)]
            np.testing.assert_allclose(rhs(0, state, temperature, chamber, *p), expected, rtol=1e-13, atol=1e-15)
        # With biosynthesis off and greater chamber gas, diffusion moves gas into the fruit.
        require(rhs(0, state, temperature, 0.02, 0, *p[1:])[0] > 0, "Storage gas exchange has the wrong sign.")
    require(scope["arrhenius_rate"](1.36, 19000, 283) == 1.36, "Reference rate is not preserved at 283 K.")
    temperature = 293.0
    chamber = scope["ethylene_microliter_per_L_to_molm3"](1, temperature)
    np.testing.assert_allclose(chamber, 101325e-6 / (8.314 * temperature), rtol=1e-14)
    kd = scope["arrhenius_rate"](p[1], 19000, temperature)
    # Equation 4 neglects gas in the assay jar. Storage gas remains in the fruit balance.
    np.testing.assert_allclose(scope["ethylene_efflux"](0.01, kd), kd * 0.01 * 1e9 / (86400 * 956), rtol=1e-14)
    seed_gas = scope["initial_C2H4_from_efflux"](2.2e-5, kd)
    np.testing.assert_allclose(scope["ethylene_efflux"](seed_gas, kd), 2.2e-5, rtol=1e-14)
    initial = [seed_gas, 0.24, 0.5, 99.5, 64.3, 1.4, 98.6, 109.4]
    # The example is a smoke check using Table 2 starting values. No optimizer is invoked.
    t = np.linspace(0, 8, 400)
    solve = solve_ivp(rhs, (0, 8), initial, t_eval=t, args=(temperature, chamber, *p))
    require(solve.success and solve.y.shape == (8, 400) and np.isfinite(solve.y).all(), "Fixed-input solve failed.")
    np.testing.assert_array_equal(solve.t, t)
    np.testing.assert_allclose(solve.y[2] + solve.y[3], 100, rtol=1e-12)
    np.testing.assert_allclose(solve.y[5] + solve.y[6], 100, rtol=1e-12)
    require(np.all(solve.y[0] >= 0) and np.all((0 <= solve.y[1]) & (solve.y[1] <= 1))
            and np.min(solve.y[4]) >= 5 and np.min(solve.y[7]) >= 29.5, "Physical bounds failed.")
    residuals = scope["residuals"](p)
    require(residuals.shape == (21,) and np.isfinite(residuals).all(), "Supplied example residuals changed.")
    return {"states": int(solve.y.shape[0]), "fixed_input": {"temperature_K": temperature, "chamber_uL_L": 1},
            "rhs_cases": len(temperatures) * 3, "checks": ["Table 2", "Eqs. 1–11", "seed inverse",
            "pool conservation", "physical bounds", "fixed-input solve", "example residual evaluation"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, required=True, help="Directory containing the original frozen audit.")
    args = parser.parse_args()
    audit_dir = args.audit_dir.resolve()
    audit_files = [audit_dir / name for name in (*EXPECTED, "Hass_Avocado_Data_Audit_and_Model_Readiness.md")]
    plans = [audit_dir.parent / name for name in ("Hass_Avocado_Hybrid_ML_Research_Plan.md",
                                                "Hass_Avocado_ML_Codex_Implementation_Brief.md")]
    references = [MODEL, PAPER, *audit_files, *plans]
    before = {str(path): sha256(path) for path in references}
    data_check = audit_data(audit_dir)
    mechanism_check = check_original_model()
    require({str(path): sha256(path) for path in references} == before, "Reference files changed during verification.")
    print(json.dumps({
        "status": "frozen audit and local fixed-input checks passed",
        "paper_replay": "blocked pending verified measured chamber histories",
        "machine_learning": "deferred",
        "environment": {"python": platform.python_version(), "executable": sys.executable,
                        "numpy": version("numpy"), "scipy": version("scipy")},
        "reference_sha256": before, "data": data_check, "mechanism": mechanism_check,
    }, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

