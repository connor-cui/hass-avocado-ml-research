"""Source registry and explicit scientific-compatibility checks for every audited Hass record.

The Phase 4 audit classified 140 source records (A matched / B qualified / C out-of-domain /
D incompatible). This module does NOT trust those labels blindly: it re-applies explicit,
written admission criteria to every record and refuses to continue if any record that would be
admitted to the main training population fails a criterion, or if the counts disagree with the
saved Phase 4 manifests. New candidate leads (class E) are read from data/external_candidates.
"""

from __future__ import annotations

import re
from collections import Counter

from .common import DATA, PATHS, StageError, load_config, read_rows

PRIMARY_HARVEST = "2017-01-09 NZ shared harvest"
PRIMARY_DOI = "https://doi.org/10.1016/j.postharvbio.2017.10.002"
CLASS_NAMES = {"A": "A matched primary", "B": "B qualified", "C": "C out-of-domain", "D": "D incompatible",
               "E": "E unverified lead"}
PERMITTED_USE = {"A": "development", "B": "exploratory transfer only (not main training)",
                 "C": "excluded from canonical training; separate native-unit review only",
                 "D": "excluded (incompatible endpoints for the trajectory task)",
                 "E": "excluded until source, numerical and experimental review are complete"}


def _exposure(treatment: str):
    match = re.search(r"supplied\s+([0-9.]+|Air)\s*(?:ppm)?", treatment or "")
    if not match:
        return None
    return 0.0 if match.group(1) == "Air" else float(match.group(1))


def _criteria(record: dict, audited: dict, primary_ids: set, histories: set, primary_by_id: dict) -> dict:
    """Return {criterion: (status, evidence)} with status pass / fail / unknown."""
    treatment = record.get("treatment", "")
    exposure = _exposure(treatment)
    storage, assay = record.get("storage_temperature_C"), record.get("assay_temperature_C")
    primary = primary_by_id.get(record["observation_id"])
    c = {}
    c["cultivar_hass"] = ("pass", "Hass named in source/treatment") if (
        "hass" in (treatment + record["source"] + audited.get("experiment", "")).lower()
        or record["source_url"] == PRIMARY_DOI) else ("unknown", "cultivar not stated in record")
    c["source_study_identified"] = ("pass", record["source"]) if record.get("source_url") else ("fail", "no URL/DOI")
    c["harvest_identified"] = ("pass", record["harvest"]) if record.get("harvest") else ("fail", "no harvest")
    c["primary_harvest"] = ("pass", PRIMARY_HARVEST) if record["harvest"] == PRIMARY_HARVEST else (
        "fail", f"different harvest/pool: {record['harvest']}")
    group = (primary or {}).get("barrel") or audited.get("original_group_id")
    c["biological_group_identified"] = ("pass", group) if group else ("fail", "no barrel/fruit group identifier")
    c["storage_temperature_known"] = ("pass", storage) if storage not in ("", None) else ("fail", "missing")
    c["assay_equals_storage_temperature"] = ("pass", f"{storage}={assay}") if storage not in ("", None) and \
        assay not in ("", None) and float(storage) == float(assay) else ("fail", f"storage {storage!r} vs assay {assay!r}")
    c["constant_temperature_history"] = ("pass", record["time_origin"]) if record["time_origin"] == "Days in storage" \
        else ("fail", f"time origin/temperature history differs: {record['time_origin']}")
    c["exposure_concentration_known"] = ("pass", f"{exposure} uL/L supplied (exposure, not a rate)") if exposure \
        is not None else ("fail", "exposure not parsed")
    c["exposure_within_primary_design"] = ("pass", exposure) if exposure in (1.0, 10.0) else (
        "fail", f"supplied {exposure} uL/L is outside the 1/10 uL/L primary design")
    has_history = primary is not None and (primary["barrel_id"], primary["gas_scenario"]) in histories
    c["measured_chamber_history"] = ("pass", "verified measured outlet trace") if has_history else (
        "fail", "no verified measured chamber history for this record")
    c["time_origin_days_in_storage"] = ("pass", "Days in storage") if record["time_origin"] == "Days in storage" \
        else ("fail", record["time_origin"])
    c["assay_type_jar_efflux"] = ("pass", "jar-assay ethylene efflux") if record["source_url"] == PRIMARY_DOI else (
        "fail", "different assay design (e.g., flow-through) or unverified")
    c["native_unit_flux"] = ("pass", record["native_unit"]) if record["native_unit"] == "nmol/kg/s" else (
        "fail", f"{record['native_unit']}: conversion needs a verified gas-volume convention")
    try:
        canonical = float(record["canonical_value_nmol_kg_s"])
        c["canonical_conversion_accepted"] = ("pass", "native nmol/kg/s, no conversion")
    except ValueError:
        canonical = None
        c["canonical_conversion_accepted"] = ("fail", record["canonical_value_nmol_kg_s"])
    c["value_present"] = ("pass", record["native_value"]) if record.get("native_value") not in ("", None) else (
        "fail", "missing value")
    c["group_averaging_documented"] = ("pass", record["n_description"]) if record.get("n_description") else (
        "unknown", "n not stated")
    c["uncertainty_documented"] = ("pass", record["uncertainty"]) if record.get("uncertainty") else (
        "unknown", "not stated")
    c["atmosphere_flow_documented"] = ("unknown", record["humidity_transport_detection_limit"])
    c["in_verified_primary_load"] = ("pass", "matches load_data() primary row") if record["observation_id"] in \
        primary_ids else ("fail", "not in the verified 30-row primary load")
    if primary is not None and canonical is not None:
        same = abs(primary["target_nmol_kg_s"] - canonical) <= 1e-12
        c["value_matches_primary_load"] = ("pass", canonical) if same else (
            "fail", f"registry {canonical} vs load {primary['target_nmol_kg_s']}")
    return c


# Criteria every record must pass before entering the main development training population.
ADMISSION_REQUIRED = ("cultivar_hass", "source_study_identified", "primary_harvest", "biological_group_identified",
                      "assay_equals_storage_temperature", "constant_temperature_history",
                      "exposure_within_primary_design", "measured_chamber_history", "time_origin_days_in_storage",
                      "assay_type_jar_efflux", "native_unit_flux", "canonical_conversion_accepted", "value_present",
                      "in_verified_primary_load", "value_matches_primary_load")


def build_registry(primary: list[dict], histories: dict) -> dict:
    policy = load_config("data_policy")
    data = PATHS["phase4_data"]
    compatibility = read_rows(data / "compatibility.csv")
    audited = {r["id"]: r for r in read_rows(data / "audited_hass_source_records.csv")}
    primary_by_id = {r["observation_id"]: r for r in primary}
    records, failures = [], []
    for record in compatibility:
        checks = _criteria(record, audited.get(record["observation_id"], {}), set(primary_by_id), set(histories),
                           primary_by_id)
        cls = record["classification"]
        failed = [k for k in ADMISSION_REQUIRED if checks.get(k, ("fail",))[0] != "pass"]
        admitted = not failed
        if (cls == "A") != admitted:
            failures.append(dict(observation_id=record["observation_id"], classification=cls, failed=failed))
        primary_row = primary_by_id.get(record["observation_id"], {})
        records.append(dict(
            source_id=record["observation_id"], source_study=record["source"], doi_or_url=record["source_url"],
            original_series=record["original_series"],
            original_file=str(data / "compatibility.csv"), harvest=record["harvest"],
            biological_group=primary_row.get("barrel") or audited.get(record["observation_id"], {}).get(
                "original_group_id", ""),
            storage_temperature_C=record["storage_temperature_C"], assay_temperature_C=record["assay_temperature_C"],
            time_origin=record["time_origin"], treatment=record["treatment"],
            exposure_uL_L=_exposure(record["treatment"]), native_value=record["native_value"],
            native_unit=record["native_unit"], canonical_value_nmol_kg_s=record["canonical_value_nmol_kg_s"],
            accepted_conversion="none (native nmol/kg/s)" if record["native_unit"] == "nmol/kg/s" else
            "not accepted: gas-volume reference conditions unverified",
            group_averaging=record["n_description"], uncertainty=record["uncertainty"],
            classification=cls, classification_name=CLASS_NAMES[cls], permitted_tasks=record["eligible_tasks"],
            permitted_use=PERMITTED_USE[cls], phase4_reason=record["reason"],
            admitted_to_development_training=admitted,
            failed_admission_criteria=";".join(failed), review_status="re-checked 2026-11-15 by data_compatibility.py",
            criteria={k: v[0] for k, v in checks.items()}, criteria_evidence={k: str(v[1]) for k, v in checks.items()}))
    counts = Counter(r["classification"] for r in records)
    expected = policy["expected_phase4_counts"]
    count_ok = dict(counts) == expected
    candidates = _candidate_leads()
    summary = dict(
        records=len(records), class_counts=dict(sorted(counts.items())), expected_counts=expected,
        counts_match_phase4=count_ok, admitted_to_training=sum(r["admitted_to_development_training"] for r in records),
        admitted_groups=sorted({r["biological_group"] for r in records if r["admitted_to_development_training"]}),
        admitted_harvests=sorted({r["harvest"] for r in records if r["admitted_to_development_training"]}),
        classification_disagreements=failures, new_candidate_leads=len(candidates),
        by_source={f"{s} | {c}": n for (s, c), n in sorted(Counter((r["source_study"], r["classification"])
                                                                    for r in records).items())},
        warning="140 source records are not 140 interchangeable training observations. The 30 admitted rows are "
                "graph-derived means of 5 barrels from ONE harvest; time points within a barrel are correlated.")
    if failures:
        raise StageError(f"Registry criteria disagree with Phase 4 classifications: {failures[:3]}")
    if not count_ok:
        raise StageError(f"Class counts {dict(counts)} differ from saved Phase 4 counts {expected}")
    return dict(records=records, summary=summary, candidates=candidates)


def _candidate_leads() -> list[dict]:
    path = DATA / "external_candidates" / "candidate_leads.csv"
    if not path.exists():
        return []
    return [dict(r, classification="E" if r.get("proposed_classification", "").startswith("E") else
                 r.get("proposed_classification", "E")[:1], review_stage="Candidate -> source review (not admitted)")
            for r in read_rows(path)]
