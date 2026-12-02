"""Compatibility utilities for earlier exports and their regression tests.

The current self-contained notebooks do not import these helpers. Keep this API
for historical export verification; importing it never fits or writes anything.
"""
import json
import os
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from synthetic_data.synthetic_data_io import (
    COLUMNS, EMISSION, ROOT, _json_value, inside_project, positive_integer, write_result,
)


def requested_rows(block_size):
    """Complete time courses only: reject partial trajectories and invalid counts."""
    block_size = positive_integer(block_size, "block_size")
    count = int(os.environ.get("SYNTHETIC_ROWS", "5000"))
    if count < block_size or count % block_size:
        raise ValueError(f"SYNTHETIC_ROWS must be a positive multiple of {block_size}.")
    return count


def tomato_inputs():
    """Read protected measured values; do not infer cultivar, errors or image pairs."""
    from model import ethylene_model_core as model
    data = pd.DataFrame({"Fruit": "Cherry tomato", "Time (days)": model.t_obs.copy(),
        "Ethylene (ppm)": np.nan, EMISSION: model.ethylene_obs.copy(), "Temp (°C)": 25.,
        "Std Dev": np.nan, "Reference": "Supplied five-day tomato series; protected model arrays",
        "Image": None}, columns=COLUMNS)
    metadata = pd.DataFrame([dict(source_record_id=f"tomato-day-{day:g}",
        study_id="supplied-tomato-series", group_id="supplied-tomato-series",
        leakage_group="supplied-five-day-calibration", cultivar="unknown", genotype="unknown",
        treatment="control in air", time_origin="unknown", temperature_role="fruit_storage",
        partition="unassigned", source_status="measured", image_match_level="none", error_kind="none")
        for day in model.t_obs])
    return data, metadata


def export_or_verify(result, name):
    """Reruns reuse byte-identical exports; conflicting files are never replaced.

    The existing IO writer creates new pairs exclusively. On a repeat run, verify
    both the primary CSV and the complete provenance payload before accepting it.
    """
    directory = ROOT / "data/synthetic"
    csv_path = inside_project(directory / f"{name}.csv")
    manifest_path = inside_project(directory / f"{name}.manifest.json")
    payload = dict(schema=COLUMNS, canonical_emission_unit="µL/kg/h", settings=result.settings,
                   records=result.records.to_dict(orient="records"),
                   diagnostics=result.diagnostics.to_dict(orient="records"))
    if csv_path.exists() or manifest_path.exists():
        if not (csv_path.is_file() and manifest_path.is_file()):
            raise FileExistsError("Incomplete export pair; choose a different run ID.")
        if (csv_path.read_bytes() != result.data.to_csv(index=False).encode("utf-8") or
                json.loads(manifest_path.read_text(encoding="utf-8")) != _json_value(payload)):
            raise FileExistsError("Existing export differs. Choose a new run ID; no files were overwritten.")
        return csv_path, manifest_path
    return write_result(result, directory, name=name)


def record_notebook_provenance(result, filename, seed):
    """Fingerprint code/explanations, excluding mutable saved cell outputs."""
    path = ROOT / "synthetic_data" / filename
    notebook = json.loads(path.read_text(encoding="utf-8"))
    sources = [(cell["cell_type"], "".join(cell["source"])) for cell in notebook["cells"]]
    result.settings["notebook"] = filename
    result.settings["notebook_source_sha256"] = hashlib.sha256(
        json.dumps(sources, ensure_ascii=False).encode("utf-8")).hexdigest()
    result.settings["workflow_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result.records["seed"] = seed
    for attempt, detail in enumerate(result.settings.get("trajectories", [])):
        detail.update(seed=seed, proposal_index=attempt)
