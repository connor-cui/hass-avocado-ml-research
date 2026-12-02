"""Load the separate audited Eaks conditions and reuse the shared WT draw calculation."""

import json
import re
from common import AUDIT, TARGET, group_names, group_weights, sha256, weights
import numpy as np
from gaussian_kernel import gaussian_values
from augmentation import synthetic_record

URL = "https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf"
# This conversion is bookkeeping for the shared learner; reported errors are restored to native units.
CONVERSION = 101325 / (8.314462618 * 293.15 * 3600)


def load_eaks(audit=AUDIT):
    from run_step_2 import LEDGER_HASH
    ledger = audit / "source_check_results.json"
    assert sha256(ledger) == LEDGER_HASH
    source = [r for r in json.loads(ledger.read_bytes())["rows"]
              if r["reference"].startswith("Eaks (1983)")]
    assert len(source) == len({r["id"] for r in source}) == 69
    numbers = {name: i for i, name in enumerate(sorted({r["series"] for r in source}), 1)}
    output = []
    for row in source:
        assert row["original_unit"] == "µL/kg/h" and row["assay_temp_C"] == 20
        assert row["supplied_ethylene_uL_L"] == "Ethylene-scrubbed flow-through air"
        cold = re.search(r"(\d+) weeks at (\d+)", row["experiment"])
        assert cold or "direct 20" in row["experiment"]
        weeks, temperature = (int(cold[1]), int(cold[2])) if cold else (0, None)
        assert row["live_time_origin"].startswith("Days after transfer" if cold else "Days after harvest")
        rate = float(row["original_value"])
        output.append({"observation_id": row["id"], "barrel": row["series"], "barrel_id": row["series"],
            "series_id": row["series"], "series_number": numbers[row["series"]], "study_tag": "Eaks1983",
            "source": URL, "figure": row["figure"], "harvest": row["batch"], "source_row": row["sheet_row"],
            "condition": row["experiment"], "group_type": "pooled two-year condition mean curve",
            "time_origin": row["live_time_origin"], "storage_day": float(row["source_day"]),
            "temperature_C": 20., "assay_temperature_C": 20., "cold_days": weeks * 7,
            "cold_at_10C": temperature == 10, "cold_temperature_C": temperature,
            "inlet_label_uL_L": "ethylene-scrubbed flow-through air", "inlet_numeric_uL_L": 0.,
            "inlet_numeric_role": "constant protocol code; no measured inlet concentration supplied",
            "thermal_day_20C": float(row["source_day"]), "unit": "nmol/kg/s", TARGET: rate * CONVERSION,
            "original_rate_uL_kg_h": rate, "original_unit": row["original_unit"], "conversion_Pa_assumed": 101325,
            "conversion_temperature_C": 20., "data_origin": "digitized_real", "include": row["sheet_row"] != 76,
            "near_scan_baseline": row["near_scan_baseline"]})
    assert len(numbers) == 7 and sum(r["include"] for r in output) == 68
    assert all(r[TARGET] >= 0 and np.isfinite(r[TARGET]) for r in output)
    return output


def generate_eaks(real, method, share, seed_offset):
    if method not in ("Real only", "Repeat x8", "Gaussian 2% x8", "Gaussian 5% x8", "Amplitude"):
        raise ValueError("This separate study uses only Gaussian, amplitude and unchanged controls.")
    if any(r.get("study_tag") != "Eaks1983" or r["source"] != URL or r["unit"] != "nmol/kg/s"
           or "synthetic_id" in r or not r["include"] for r in real):
        raise ValueError("Use only eligible real rows from one Eaks training partition.")
    result = []
    if method == "Real only":
        return result, group_weights(real)
    for name in group_names(real):
        group = sorted((r for r in real if r["barrel"] == name), key=lambda r: r["storage_day"])
        measured = [r[TARGET] for r in group]
        seed = 2026 + group[0]["series_number"] + seed_offset
        if method == "Amplitude":
            curves, fraction = [np.array(measured) * f for f in (.9, 1.1)], None
        else:
            fraction = .02 if method == "Gaussian 2% x8" else .05 if method == "Gaussian 5% x8" else 0.
            curves = gaussian_values(measured, 8, fraction, seed).reshape(8, len(group))
        for i, curve in enumerate(curves, 1):
            amplitude = (.9, 1.1)[i - 1] if method == "Amplitude" else 1.
            result.extend(synthetic_record(parent, method, i, parent["storage_day"], value, seed=seed,
                          fraction=fraction, amplitude=amplitude) for parent, value in zip(group, curve, strict=True))
    return result, weights(real, result, share)
