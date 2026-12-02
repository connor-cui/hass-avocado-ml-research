"""Strict type, domain and plausibility gate in front of the Phase 4 external interface.

Added after the 2026-11-16 harsh-condition stress test, which showed that the Phase 4 checks accept
physically absurd but finite inputs (e.g. 1e6 uL/L inlet, 1e300 uL/L chamber gas: the ODE then hangs),
crash with raw tracebacks on wrong JSON types, and compare harvest identifiers as exact strings
(a leading space or different case bypassed the training-harvest overlap check). This gate runs BEFORE
the unchanged Phase 4 functions; it only rejects, it never alters inputs.
"""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime
from pathlib import Path

from .common import StageError

# Validated development domain (Gwanpua et al. 2018 Fig. 3 design) plus generous physical headroom.
INLET_RANGE = (0.0, 10.0)          # uL/L nominal exogenous ethylene (air .. 10 uL/L)
CHAMBER_RANGE = (0.0, 50.0)        # uL/L measured outlet gas
EMISSION_MAX = 50.0                # nmol/kg/s; observed development maximum is ~1.9
PREDICTION_MAX = 50.0
NUMERIC = ("storage_day", "temperature_C", "assay_temperature_C", "inlet_numeric_uL_L")
TEXT = ("observation_id", "study_id", "harvest_id", "group_id", "cultivar", "source_url", "barrel", "time_origin")
UNITS = ("nmol/kg/s", "uL/kg/h", "µL/kg/h")


def norm(value) -> str:
    """Canonical form for identity comparisons: collapse whitespace, case-fold, unify micro signs."""
    return " ".join(str(value).replace("μ", "µ").split()).casefold()


def _number(value, field, row) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise StageError(f"Row {row}: '{field}' must be a number, got {type(value).__name__}")
    if not math.isfinite(value):
        raise StageError(f"Row {row}: '{field}' must be finite")
    return float(value)


def _check_row(r, i, replay):
    if not isinstance(r, dict):
        raise StageError(f"Row {i}: each feature row must be a JSON object, got {type(r).__name__}")
    for field in TEXT:
        if field in r and not isinstance(r[field], str):
            raise StageError(f"Row {i}: '{field}' must be text, got {type(r[field]).__name__}")
    for field in NUMERIC:
        if field in r:
            _number(r[field], field, i)
    inlet = r.get("inlet_numeric_uL_L")
    if isinstance(inlet, (int, float)) and not INLET_RANGE[0] <= inlet <= INLET_RANGE[1]:
        raise StageError(f"Row {i}: inlet {inlet} uL/L is outside the validated exposure range "
                         f"{INLET_RANGE[0]:g}-{INLET_RANGE[1]:g} uL/L")
    if "temperature_schedule" in r and not isinstance(r["temperature_schedule"], list):
        raise StageError(f"Row {i}: 'temperature_schedule' must be a list of [day, temperature] pairs")
    for field in ("chamber_days", "chamber_ethylene_uL_L"):
        if field in r:
            if not isinstance(r[field], list) or not r[field]:
                raise StageError(f"Row {i}: '{field}' must be a non-empty list of numbers")
            values = [_number(v, field, i) for v in r[field]]
            if field == "chamber_ethylene_uL_L" and any(not CHAMBER_RANGE[0] <= v <= CHAMBER_RANGE[1] for v in values):
                raise StageError(f"Row {i}: chamber ethylene outside the plausible range "
                                 f"{CHAMBER_RANGE[0]:g}-{CHAMBER_RANGE[1]:g} uL/L")
    if replay and ("chamber_days" not in r or "chamber_ethylene_uL_L" not in r):
        raise StageError(f"Row {i}: replay requires chamber_days and chamber_ethylene_uL_L")


def check_features(features_path, manifest_path, freeze_manifest) -> dict:
    try:
        payload = json.loads(Path(features_path).read_text(encoding="utf-8-sig"))
        review = json.loads(Path(manifest_path).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise StageError(f"Cannot read features/review JSON: {error}") from error
    if not isinstance(review, dict):
        raise StageError("The review manifest must be a JSON object")
    task = review.get("task")
    if isinstance(payload, dict):
        unknown = set(payload) - {"rows", "prefix", "window_days"}
        if unknown:
            raise StageError(f"Unexpected keys in the feature envelope: {sorted(unknown)}")
        rows = payload.get("rows")
        prefix = payload.get("prefix", [])
        if not isinstance(prefix, list):
            raise StageError("'prefix' must be a list of rows")
        if "window_days" in payload:
            _number(payload["window_days"], "window_days", "envelope")
        for i, p in enumerate(prefix):
            _check_row(p, f"prefix {i}", False)
            if "emission_nmol_kg_s" not in p:
                raise StageError(f"Prefix row {i} lacks emission_nmol_kg_s")
            value = _number(p["emission_nmol_kg_s"], "emission_nmol_kg_s", f"prefix {i}")
            if not 0 <= value <= EMISSION_MAX:
                raise StageError(f"Prefix row {i}: emission {value} outside 0-{EMISSION_MAX:g} nmol/kg/s")
    elif isinstance(payload, list):
        rows = payload
    else:
        raise StageError("Features must be a JSON list of rows or an initialization envelope object")
    if not isinstance(rows, list) or not rows:
        raise StageError("No feature rows supplied")
    for i, r in enumerate(rows):
        _check_row(r, i, task == "replay")
    stamp = review.get("first_target_access_utc")
    if stamp is not None:
        try:
            parsed = datetime.fromisoformat(str(stamp))
        except ValueError as error:
            raise StageError(f"first_target_access_utc is not an ISO timestamp: {stamp!r}") from error
        if parsed.tzinfo is None:
            raise StageError("first_target_access_utc must include a time zone (e.g. +00:00)")
    if review.get("role") != "development_fixture":
        training_ids = {norm(v) for v in freeze_manifest.get("training_ids", [])}
        training_harvests = {norm(v) for v in freeze_manifest.get("training_harvests", [])}
        for i, r in enumerate(rows + (payload.get("prefix", []) if isinstance(payload, dict) else [])):
            if norm(r.get("observation_id", "")) in training_ids or norm(r.get("harvest_id", "")) in training_harvests:
                raise StageError(f"Row {i}: observation or harvest matches the development training data after "
                                 "normalising whitespace/case; it cannot be external evidence")
    return dict(rows=len(rows), task=task)


def check_predictions(receipt) -> None:
    for p in receipt["predictions"]:
        if not 0 <= p["prediction"] <= PREDICTION_MAX:
            raise StageError(f"Implausible prediction {p['prediction']:.4g} nmol/kg/s for {p['observation_id']}; "
                             "the inputs are outside what the frozen models can represent")


def check_targets(targets_path) -> int:
    try:
        with Path(targets_path).open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise StageError(f"Cannot read the target CSV: {error}") from error
    if not rows:
        raise StageError("The target CSV has no rows")
    for i, r in enumerate(rows, 2):
        unit = r.get("unit")
        if unit not in UNITS:
            hint = " (use 'uL/kg/h' instead of the Greek mu)" if unit and "μ" in unit else ""
            raise StageError(f"Line {i}: unit {unit!r} is not accepted; use one of {list(UNITS)} exactly{hint}")
        try:
            value = float(r.get("target", ""))
        except ValueError as error:
            raise StageError(f"Line {i}: target {r.get('target')!r} is not a number") from error
        if not math.isfinite(value) or not 0 <= value <= (EMISSION_MAX if unit == "nmol/kg/s" else EMISSION_MAX * 400):
            raise StageError(f"Line {i}: target {value} is outside the plausible range for {unit}")
    return len(rows)
