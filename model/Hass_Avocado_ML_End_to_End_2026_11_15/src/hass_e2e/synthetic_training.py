"""Training-partition-local synthetic generation, explicit lineage records and weight checks.

Generation itself is the verified Phase 4 generator (methods.generate, which wraps the shared
Gaussian kernel, the unchanged-copy control and the replay-only train-calibrated mechanism).
This module adds the lineage schema the Phase 5 protocol requires and independent checks.
"""

from __future__ import annotations

import json

import numpy as np

from . import model_adapters as legacy
from .common import StageError

GENERATOR_TYPES = {
    "Real only": "none",
    "Repeat x8": "unchanged-copy control (8 copies/parent)",
    "Gaussian 2% x8": "Gaussian relative target perturbation, SD 2% (assumed, not measured assay error)",
    "Gaussian 5% x8": "Gaussian relative target perturbation, SD 5% (assumed, not measured assay error)",
    "Train-calibrated mechanism": "restricted mechanistic replay scenarios: training-only capacity refit, "
                                  "then +/-10% capacity or climacteric rate (designed perturbations)",
}


def generator_parameters(row: dict) -> dict:
    method = row.get("augmentation_method")
    if method == "Train-calibrated mechanism":
        return {"parameters": json.loads(row["generator_parameters"]), "case": row.get("deterministic_case")}
    return {"noise_fraction": row.get("noise_fraction"), "amplitude": row.get("amplitude"),
            "time_scale": row.get("time_scale"), "replicate": row.get("replicate")}


def lineage_rows(real, copies, weights, ancestors, context: dict, run_id: str) -> list[dict]:
    """One row per training-matrix row (measured or synthetic) with the full Phase 5 lineage schema."""
    partition = f"{context['scope']}/{context['fold']} training groups={','.join(legacy.group_names(real))}"
    rows = []
    for row, weight in zip(real + copies, weights, strict=True):
        synthetic = "synthetic_id" in row
        method = row.get("augmentation_method", "Real only") if synthetic else "measured"
        ancestry = ancestors if method == "Train-calibrated mechanism" else ([row["parent_observation_id"]]
                                                                              if synthetic else [])
        rows.append(dict(
            run_id=run_id, **context,
            record_id=(f"{run_id}/{context['scope']}/{context['fold']}/{context['task']}/{context['model']}/"
                       f"{context['arm']}/{row['synthetic_id']}") if synthetic else row["observation_id"],
            training_status="synthetic" if synthetic else "measured",
            parent_observation_id=row.get("parent_observation_id", row["observation_id"]),
            source_study=row["source"], harvest=row["harvest"], barrel=row["barrel"],
            storage_day=row["storage_day"], temperature_C=row["temperature_C"],
            inlet_numeric_uL_L=row["inlet_numeric_uL_L"], target_nmol_kg_s=row[legacy.TARGET],
            generator_type=GENERATOR_TYPES.get(method, method) if synthetic else "none",
            generator_parameters=json.dumps(generator_parameters(row)) if synthetic else "",
            random_seed=row.get("seed") if synthetic else "",
            calibration_ancestors=json.dumps(ancestry) if synthetic else "",
            training_partition=partition, sample_weight=float(weight),
            fit_role="emission estimator" if context["model"] in ("M2", "M3", "M4") else
            "mechanism fixed or calibrated on real rows only"))
    return rows


def verify_lineage(real, test, copies, weights, ancestors) -> dict:
    """Independent checks; raise StageError on any violation."""
    training_ids = {r["observation_id"] for r in real}
    test_ids = {r["observation_id"] for r in test}
    if training_ids & test_ids:
        raise StageError("Test observations appear in the training partition")
    parents = {r["parent_observation_id"] for r in copies}
    if not parents <= training_ids:
        raise StageError("Synthetic parent outside the training partition")
    if parents & test_ids:
        raise StageError("Synthetic descendant of a test observation")
    if not set(ancestors) <= training_ids or set(ancestors) & test_ids:
        raise StageError("Generator calibration ancestor outside the training partition")
    test_groups = {r["barrel"] for r in test}
    if {r["barrel"] for r in copies} & test_groups:
        raise StageError("Synthetic row carries a held-out biological group")
    ids = [r["synthetic_id"] for r in copies]
    if len(ids) != len(set(ids)):
        raise StageError("Duplicate synthetic identifiers")
    mass = {i: 0.0 for i in training_ids}
    for row, weight in zip(real + copies, weights, strict=True):
        mass[row.get("parent_observation_id", row["observation_id"])] += float(weight)
    expected = dict(zip([r["observation_id"] for r in real], legacy.group_weights(real), strict=True))
    worst = max(abs(mass[i] - expected[i]) for i in training_ids)
    if worst > 1e-10:
        raise StageError(f"Parent-normalized weight not conserved (max error {worst})")
    synthetic_mass = float(np.sum(weights[len(real):]))
    return dict(real_rows=len(real), synthetic_rows=len(copies), parents=len(parents),
                total_weight=float(np.sum(weights)), synthetic_weight=synthetic_mass,
                synthetic_share=synthetic_mass / float(np.sum(weights)) if len(weights) else 0.0,
                max_parent_mass_error=worst)
