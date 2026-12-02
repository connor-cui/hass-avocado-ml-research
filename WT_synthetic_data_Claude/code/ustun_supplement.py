"""Add the five Üstün et al. (2022) big-fruited cultivars to the four verified WT experiments.

The project's master table lists these 55 readings as "Not verified" with no storage
temperature. Since then the readings were checked point by point against Fig. 7 of the paper
(inputs/ustun_2022_evidence/Ethylene_corrections_ledger.csv, row 17), with three corrections.
The paper's ripening temperature is not stated in any source we could read, so it is set to an
assumed 20 °C, the temperature this lab uses in its other tomato studies
(inputs/ustun_2022_evidence/Ustun 2022 ripening temperature.md). Every row is labelled with
temperature_status = "assumed" so later work can leave them out of anything that needs a real
temperature.

The master table itself is not changed. This module reads its rows, replaces only the fields
listed below, and returns them next to the verified rows.
"""
from pathlib import Path

import numpy as np
import pandas as pd

FOLDER = Path(__file__).resolve().parents[1]
READINGS_FILE = FOLDER / "inputs" / "ustun_2022_readings.csv"

ORIGINAL_IDS = ["synthetic_data_#18", "synthetic_data_#42", "synthetic_data_#53", "synthetic_data_#54"]
USTUN_IDS = ["synthetic_data_#10", "synthetic_data_#49", "synthetic_data_#64",
             "synthetic_data_#79", "synthetic_data_#83"]
ASSUMED_TEMPERATURE_C = 20.0

# Kept in the noise, GP and fit outputs, but left out of the mechanistic Monte Carlo because its
# sampled curves don't match the readings (tested 23 Nov 2026: 86% of accepted curves peaked above
# twice the highest reading, up to 25 times it, and the median curve peaked near day 2 at about 14
# against readings of 1 to 2.65).
MONTE_CARLO_EXCLUDED = {
    "synthetic_data_#79": "Not simulated: sampled curves overshoot the Gülpembe readings (see ustun_supplement.py)",
}

# Fields replaced on every Üstün row. Everything else comes from the master table unchanged.
USTUN_LABELS = {
    "temperature_C": ASSUMED_TEMPERATURE_C,
    "temperature_status": "assumed",
    "clock_anchor": "after_harvest",
    "harvest_stage": "mature_green",
    "original_time_origin": "Days of ripening after mature-green harvest (Fig 7)",
    "eligibility": "Supplement",
    "eligibility_reason": ("Untreated mature-green WT cultivars; values verified against Fig 7; "
                           "storage temperature not reported in accessible sources, assumed 20 °C."),
    "verification_status": "Accepted numerical observation",
    "verification_scope": ("Fig 7 re-read point by point on 21 Nov 2026 (Ethylene_corrections_ledger.csv "
                           "row 17); three values corrected; temperature assumed."),
    "data_origin": "digitized_real",
    "primary_publication_url": "https://doi.org/10.1002/jsfa.12129",
    "source_figure": "Fig 7 (Üstün et al. 2022), mean of n=3 ± SD",
    "digitization_tolerance": "not stated; Fig 7 pixel re-read agreed with the sheet except the three corrections",
}


def add_ustun(selected, metadata):
    """Return the verified rows in `selected` plus the 55 Üstün rows built from `metadata`."""
    readings = pd.read_csv(READINGS_FILE, float_precision="round_trip")
    if len(readings) != 55 or readings.observation_id.duplicated().any():
        raise ValueError("ustun_2022_readings.csv should list 55 distinct readings.")
    rows = metadata.set_index("observation_id").loc[readings.observation_id].reset_index()

    # Stop if the master table no longer holds the rows this file was built from.
    for column in ["series_id", "synthetic_dataset_id", "time_days"]:
        if not np.array_equal(rows[column].to_numpy(), readings[column].to_numpy()):
            raise ValueError(f"Üstün rows changed in the master table ({column}).")
    if not np.array_equal(rows["ethylene_uL_kg_h"].to_numpy(float),
                          readings["sheet_ethylene_uL_kg_h"].to_numpy(float)):
        raise ValueError("Üstün sheet values changed in the master table; review the corrections.")
    if sorted(rows.synthetic_dataset_id.unique()) != sorted(USTUN_IDS):
        raise ValueError("Unexpected Üstün experiment IDs.")

    rows["sheet_ethylene_uL_kg_h"] = rows["ethylene_uL_kg_h"]
    rows["ethylene_uL_kg_h"] = readings["ethylene_uL_kg_h"].to_numpy(float)
    rows["value_note"] = readings["value_note"].to_numpy()
    for column, value in USTUN_LABELS.items():
        rows[column] = value

    selected = selected.copy()
    if not selected.synthetic_dataset_id.isin(ORIGINAL_IDS).all():
        raise ValueError("Expected only the four verified WT experiments before adding Üstün.")
    selected["temperature_status"] = "reported"
    selected["sheet_ethylene_uL_kg_h"] = selected["ethylene_uL_kg_h"]
    selected["value_note"] = "verified master value"
    combined = pd.concat([selected, rows[selected.columns]], ignore_index=True)
    return combined.sort_values(["synthetic_dataset_id", "time_days"]).reset_index(drop=True)
