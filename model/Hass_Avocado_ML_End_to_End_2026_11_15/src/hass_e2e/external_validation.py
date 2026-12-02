"""Frozen target-blind prediction, separate scoring, and the external fixture verification.

The Phase 4 interface (research_phase_4_2026_11_14/src/external.py: review_features,
predict_external, score_external) is executed unchanged. Only two location functions are
redirected so nothing is written inside Phase 4:
  * external.new_output -> must be a NEW folder inside this project's results area;
  * external.open_freeze -> opens a named freeze folder (Phase 4 'frozen', read-only, or a freeze
    produced by this pipeline) with the same source/package/protocol/model hash checks.
The pending Phase 4 fixture script (src/check_external.py) writes into Phase 4, so it was not run
in place. Its exact 24 model/task combinations and rejection cases are re-executed here with the
original feature builder (check_external.feature), plus additional adversarial cases.
"""

from __future__ import annotations

import contextlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

from . import model_adapters as legacy
from .common import DATA, PATHS, PROJECT, RESULTS, StageError, guard, read_json, read_rows, sha256, timestamp, \
    write_json, write_rows

ext = legacy.p4_external
TARGET = legacy.TARGET


def _open_freeze_factory():
    def open_freeze(name):
        folder = Path(name).resolve()
        path = folder / "manifest.json"
        if folder != PATHS["phase4_frozen"].resolve():
            run_dir = folder.parents[1] if len(folder.parents) > 1 else folder
            state_path = run_dir / "pipeline_state.json"
            if not (folder.name == "frozen" and folder.parent.name == "models" and run_dir.parent == RESULTS.resolve()
                    and state_path.exists()):
                raise ValueError("Choose the Phase 4 frozen folder or results/<RUN_ID>/models/frozen of a pipeline run")
            freeze_stage = json.loads(state_path.read_bytes())["stages"].get("freeze", {})
            recorded = freeze_stage.get("outputs", {}).get("models/frozen/manifest.json")
            if freeze_stage.get("status") != "passed" or recorded != sha256(path):
                raise ValueError("This freeze did not pass its pipeline stage, or its manifest changed afterwards")
        manifest = json.loads(path.read_bytes())
        if any(not Path(e["path"]).resolve().is_relative_to(folder) for e in manifest["models"].values()) \
                and folder != PATHS["phase4_frozen"].resolve():
            raise ValueError("Frozen model files must live inside the freeze folder that is being opened")
        if not all(sha256(p) == h for p, h in manifest["source_hashes"].items()):
            raise ValueError("Frozen model source changed")
        if not all(version(p) == v for p, v in manifest["package_versions"].items()):
            raise ValueError("Frozen package versions changed")
        if sha256(PATHS["phase4"] / "audits/protocol.json") != manifest["protocol_sha256"]:
            raise ValueError("Protocol changed since this freeze")
        if sha256(PATHS["phase4"] / "audits/accepted_sources_v1.json") != manifest["accepted_sources_sha256"]:
            raise ValueError("Accepted-source record changed since this freeze")
        # Phase 4 also re-hashes ~9,800 protected files here; this wrapper does that once per session
        # (start and end of every fixture/external command) instead of once per prediction.
        return path, manifest
    return open_freeze


@contextmanager
def redirected(output_root: Path):
    output_root = guard(output_root)

    def new_output(value):
        path = Path(value)
        if not path.is_absolute():
            path = output_root / path
        path = guard(path)
        if not path.is_relative_to(output_root) or path == output_root:
            raise ValueError("Write external outputs inside this project's external results folder")
        if path.exists():
            raise FileExistsError("Preserve existing prediction/scoring output")
        return path

    with patch.object(ext, "new_output", new_output), patch.object(ext, "open_freeze", _open_freeze_factory()):
        yield


def seal(folder: Path):
    """Make every file of a prediction receipt or score folder read-only (its hashes are the real seal)."""
    for target in folder.iterdir():
        if target.is_file():
            os.chmod(target, stat.S_IREAD)


# ---------------------------------------------------------------- fixture test

def _fixture_inputs(folder: Path, primary):
    feature = legacy.p4_check_external.feature
    folder.mkdir(parents=True, exist_ok=True)
    for task in ("protocol", "replay", "initialized"):
        if task == "initialized":
            selected = [r for r in primary if r["barrel"] in ("T02", "T03") and r["storage_day"] > 2]
            prefix = [dict(feature(r), emission_nmol_kg_s=r[TARGET]) for r in primary
                      if r["barrel"] in ("T02", "T03") and r["storage_day"] <= 2]
            payload = dict(rows=[feature(r) for r in selected], prefix=prefix, window_days=2)
        else:
            selected = primary
            payload = [feature(r, task == "replay") for r in selected]
        features, targets = folder / f"{task}_features.json", folder / f"{task}_targets.csv"
        write_json(features, payload)
        write_rows(targets, [dict(observation_id=r["observation_id"], study_id="Gwanpua2018", harvest_id=r["harvest"],
                                  group_id=r["barrel"], storage_day=r["storage_day"], target=r[TARGET],
                                  unit="nmol/kg/s", data_origin="measured_real") for r in selected])
        review = dict(role="development_fixture", status="Accepted for development", fixture_not_confirmation=True,
                      task=task, numerical_source_verified=True, assay_compatibility_reviewed=True,
                      clock_mapping_reviewed=True, no_target_based_exclusions=True,
                      reviewer_decision="Known original audited means and verified chamber histories; interface "
                                        "demonstration only, no independent confirmation",
                      source_kind="verified_audited_means", features_sha256=sha256(features),
                      targets_sha256=sha256(targets), outcomes_previously_viewed=True, independent_harvest_verified=False)
        write_json(folder / f"{task}_review.json", review)


def _expect_rejection(label, function, rejections, failures):
    try:
        function()
    except (ValueError, AssertionError, KeyError, FileExistsError) as error:
        rejections.append(dict(case=label, rejected=True, error=f"{type(error).__name__}: {str(error)[:160]}"))
    else:
        failures.append(label)


def run_fixture(run_dir: Path, primary, freeze_dir: Path, label: str) -> dict:
    """Execute every frozen model x task through predict -> seal -> separate score, then adversarial cases."""
    integrity_start = legacy.check_sources()
    root = run_dir / "external" / f"fixture_{label}"
    inputs = root / "inputs"
    _fixture_inputs(inputs, primary)
    manifest = read_json(freeze_dir / "manifest.json")
    checks, rejections, failures = [], [], []
    with redirected(root):
        for task in ("protocol", "replay", "initialized"):
            base = "protocol" if task == "initialized" else task
            for identifier in sorted(k for k in manifest["models"] if k.startswith(base + "_")):
                name = identifier[len(base) + 1:]
                features, review, targets = (inputs / f"{task}_features.json", inputs / f"{task}_review.json",
                                             inputs / f"{task}_targets.csv")
                original_open = Path.open

                def forbid_targets(path, *args, _t=targets, **kwargs):
                    if Path(path).resolve() == _t.resolve():
                        raise AssertionError("Prediction attempted to read target outcomes")
                    return original_open(path, *args, **kwargs)

                with patch.object(Path, "open", forbid_targets), \
                        patch("builtins.open", side_effect=_guarded_builtin_open(targets)):
                    receipt = ext.predict_external(features, review, root / f"{task}_{name}_predict", str(freeze_dir), name)
                seal(root / f"{task}_{name}_predict")
                metrics = ext.score_external(root / f"{task}_{name}_predict/predictions.json", targets, review,
                                             root / f"{task}_{name}_score")
                seal(root / f"{task}_{name}_score")
                if receipt["role"] != "development_fixture" or receipt["targets_opened_by_prediction"]:
                    failures.append(f"receipt {task}/{name}")
                if metrics[0]["coverage"] != 1 or metrics[0]["missing"] != 0:
                    failures.append(f"coverage {task}/{name}")
                checks.append(dict(task=task, model=name, rows=len(receipt["predictions"]),
                                   target_file_access_blocked=True, sealed=True, scoring_passed=True,
                                   equal_barrel_mae=metrics[0]["macro_mae"], unit="nmol/kg/s"))
        _adversarial(root, inputs, manifest, freeze_dir, rejections, failures)
    integrity_end = legacy.check_sources()
    result = dict(passed=not failures, finished_utc=timestamp(), freeze=str(freeze_dir), label=label,
                  frozen_interfaces_and_tasks_checked=len(checks), checks=checks, rejections=rejections,
                  failures=failures, hidden_future_target_poisoning_passed="poisoned_targets" not in failures,
                  all_scored_targets_are_existing_development_means=True, new_external_measurements=0,
                  independent_confirmation=False, freeze_manifest_sha256=sha256(freeze_dir / "manifest.json"),
                  source_integrity_start=integrity_start, source_integrity_end=integrity_end,
                  interpretation="SOFTWARE FUNCTIONALITY ONLY: the fixture scores known development observations. "
                                 "It is not independent biological validation.")
    write_json(run_dir / "audits" / f"external_fixture_{label}.json", result)
    if failures:
        raise StageError(f"External fixture failures: {failures}")
    return result


def _guarded_builtin_open(targets: Path):
    import builtins
    real_open = builtins.open.__wrapped__ if hasattr(builtins.open, "__wrapped__") else builtins.open

    def guarded(file, *args, **kwargs):
        if isinstance(file, (str, os.PathLike)) and Path(file).resolve() == targets.resolve():
            raise AssertionError("Prediction attempted to read target outcomes")
        return real_open(file, *args, **kwargs)
    return guarded


def _adversarial(root, inputs, manifest, freeze_dir, rejections, failures):
    freeze = str(freeze_dir)
    review = read_json(inputs / "protocol_review.json")
    rows = read_json(inputs / "protocol_features.json")
    # Hidden future target poisoning: changing the target file (and its declared hash) must not change predictions.
    altered = read_rows(inputs / "protocol_targets.csv")
    for row in altered:
        row["target"] = 9999.0
    write_rows(inputs / "poisoned_future_targets.csv", altered)
    write_json(inputs / "poisoned_review.json", dict(review, targets_sha256=sha256(inputs / "poisoned_future_targets.csv")))
    first = read_json(root / "protocol_M2_predict/predictions.json")
    second = ext.predict_external(inputs / "protocol_features.json", inputs / "poisoned_review.json",
                                  root / "poisoned_targets_predict", freeze, "M2")
    if first["predictions"] != second["predictions"]:
        failures.append("poisoned_targets")
    # Intake-review rejections (original Phase 4 cases + additional cases).
    viewed = dict(review, role="untouched_confirmation", status="Reserved for untouched confirmation",
                  fixture_not_confirmation=False, outcomes_previously_viewed=False, independent_harvest_verified=True,
                  first_target_access_utc="2099-01-01T00:00:00+00:00")
    other = [dict(r, observation_id="NEW-" + r["observation_id"], harvest_id="2020-other") for r in rows]
    cases = {
        "candidate_status": (rows, dict(review, status="Candidate")),
        "assay_not_reviewed": (rows, dict(review, assay_compatibility_reviewed=False)),
        "wrong_cultivar": ([dict(rows[0], cultivar="tomato")], review),
        "target_bearing_field": ([dict(rows[0], observed=123.0)], review),
        "development_ids_as_exploratory": (rows, dict(review, role="exploratory_external", fixture_not_confirmation=False,
                                                     status="Exploratory external transfer")),
        "training_harvest_as_exploratory": ([dict(r, observation_id="NEW-" + r["observation_id"]) for r in rows],
                                            dict(review, role="exploratory_external", fixture_not_confirmation=False,
                                                 status="Exploratory external transfer")),
        "previously_viewed_study_as_untouched": (other, viewed),
        "targets_opened_before_freeze": ([dict(r, source_url="https://example.org/new") for r in other],
                                         dict(viewed, first_target_access_utc="2000-01-01T00:00:00+00:00")),
        "untouched_without_independent_harvest": ([dict(r, source_url="https://example.org/new") for r in other],
                                                  dict(viewed, independent_harvest_verified=False)),
        "group_not_barrel": ([dict(rows[0], group_id="other")], review),
        "missing_lineage": ([dict(rows[0], source_url="")], review),
        "fixture_not_labelled": (rows, dict(review, fixture_not_confirmation=False)),
    }
    for label, (candidate, decision) in cases.items():
        _expect_rejection(label, lambda c=candidate, d=decision: ext.review_features(c, d, manifest), rejections, failures)
    # Interface-level rejections that go through predict_external.
    bad = {
        "clock_days_after_harvest": [dict(rows[0], time_origin="Days after harvest")],
        "unsupported_temperature_30C": [dict(rows[0], temperature_C=30.0, assay_temperature_C=30.0)],
        "assay_differs_from_storage": [dict(rows[0], assay_temperature_C=20.0, temperature_C=10.0)],
        "duplicate_ids": [rows[0], rows[0]],
        "negative_day": [dict(rows[0], storage_day=-1.0)],
        "outside_time_window": [dict(rows[0], storage_day=60.0)],
    }
    for index, (label, payload) in enumerate(bad.items()):
        path, rp = inputs / f"bad_features_{index}.json", inputs / f"bad_review_{index}.json"
        write_json(path, payload)
        write_json(rp, dict(review, features_sha256=sha256(path)))
        _expect_rejection(label, lambda p=path, q=rp, i=index: ext.predict_external(
            p, q, root / f"should_not_exist_{i}", freeze, "M0"), rejections, failures)
    replay_review = read_json(inputs / "replay_review.json")
    replay_rows = read_json(inputs / "replay_features.json")
    path, rp = inputs / "bad_replay_history.json", inputs / "bad_replay_review.json"
    write_json(path, [{k: v for k, v in replay_rows[0].items() if k not in ("chamber_days", "chamber_ethylene_uL_L")}])
    write_json(rp, dict(replay_review, features_sha256=sha256(path)))
    _expect_rejection("replay_without_measured_history", lambda: ext.predict_external(
        path, rp, root / "should_not_exist_replay", freeze, "M0"), rejections, failures)
    _expect_rejection("features_changed_after_review", lambda: ext.predict_external(
        inputs / "protocol_features.json", inputs / "replay_review.json", root / "should_not_exist_hash", freeze, "M0"),
        rejections, failures)
    prefix = read_json(inputs / "initialized_features.json")
    prefix["prefix"][0]["storage_day"] = 9.0
    path, rp = inputs / "bad_prefix.json", inputs / "bad_prefix_review.json"
    write_json(path, prefix)
    write_json(rp, dict(read_json(inputs / "initialized_review.json"), features_sha256=sha256(path)))
    _expect_rejection("prefix_outside_time_window_day9", lambda: ext.predict_external(
        path, rp, root / "should_not_exist_prefix", freeze, "M0"), rejections, failures)
    # Day 3 is inside the protocol window but after the 2-day initialization window: the future-prefix rule must fire.
    prefix = read_json(inputs / "initialized_features.json")
    prefix["prefix"][0]["storage_day"] = 3.0
    path, rp = inputs / "bad_prefix_day3.json", inputs / "bad_prefix_day3_review.json"
    write_json(path, prefix)
    write_json(rp, dict(read_json(inputs / "initialized_review.json"), features_sha256=sha256(path)))
    _expect_rejection("future_prefix_value_day3", lambda: ext.predict_external(
        path, rp, root / "should_not_exist_prefix3", freeze, "M0"), rejections, failures)
    # Scoring-side rejections.
    damaged = root / "tampered_prediction_fixture"
    damaged.mkdir()
    receipt = read_json(root / "protocol_M0_predict/predictions.json")
    receipt["predictions"][0]["prediction"] += 1.0
    write_json(damaged / "predictions.json", receipt)
    (damaged / "prediction_manifest.json").write_bytes((root / "protocol_M0_predict/prediction_manifest.json").read_bytes())
    _expect_rejection("tampered_prediction", lambda: ext.score_external(
        damaged / "predictions.json", inputs / "protocol_targets.csv", inputs / "protocol_review.json",
        root / "should_not_score_tampered"), rejections, failures)
    targets = read_rows(inputs / "protocol_targets.csv")
    tp = inputs / "targets_edited_after_review.csv"
    write_rows(tp, [dict(targets[0], target=0.5)] + targets[1:])
    _expect_rejection("targets_changed_after_review", lambda: ext.score_external(
        root / "protocol_M0_predict/predictions.json", tp, inputs / "protocol_review.json",
        root / "should_not_score_edited"), rejections, failures)
    for label, changed in (("unmatched_ids", targets[1:]),
                           ("synthetic_target", [dict(targets[0], data_origin="synthetic")] + targets[1:]),
                           ("concentration_unit", [dict(targets[0], unit="uL/L")] + targets[1:]),
                           ("time_mismatch", [dict(targets[0], storage_day=99)] + targets[1:]),
                           ("provenance_mismatch", [dict(targets[0], harvest_id="other")] + targets[1:])):
        # Each case gets its own consistent review + receipt so the deeper scoring checks are exercised,
        # not just the target-hash check.
        tp, rp = inputs / f"targets_{label}.csv", inputs / f"review_{label}.json"
        write_rows(tp, changed)
        write_json(rp, dict(review, targets_sha256=sha256(tp)))
        ext.predict_external(inputs / "protocol_features.json", rp, root / f"predict_{label}", freeze, "M0")
        _expect_rejection(label, lambda t=tp, r=rp, l=label: ext.score_external(
            root / f"predict_{l}/predictions.json", t, r, root / f"should_not_score_{l}"), rejections, failures)
    _expect_rejection("unknown_volume_convention", lambda: legacy.native_to_nmol(1.0, "uL/kg/h"), rejections, failures)
    _expect_rejection("overwrite_existing_receipt", lambda: ext.predict_external(
        inputs / "protocol_features.json", inputs / "protocol_review.json", root / "protocol_M0_predict", freeze, "M0"),
        rejections, failures)


# ---------------------------------------------------------------- user-facing commands

EXTERNAL = RESULTS / "external"


def resolve_freeze(model_source: str) -> Path:
    if model_source in ("phase4", "phase4_frozen"):
        return PATHS["phase4_frozen"]
    path = RESULTS / model_source / "models" / "frozen"
    if not (path / "manifest.json").exists():
        raise StageError(f"No freeze found for {model_source!r}; use 'phase4' or a completed RUN_ID")
    return path


def external_check() -> dict:
    """Report the registered external candidates and whether any untouched confirmation set exists."""
    folder = DATA / "external_candidates"
    reviews = sorted(folder.glob("**/*review*.json"))
    accepted = []
    for path in reviews:
        review = read_json(path)
        if review.get("role") == "untouched_confirmation" and review.get("status") == "Reserved for untouched confirmation":
            accepted.append(str(path))
    leads = read_rows(folder / "candidate_leads.csv") if (folder / "candidate_leads.csv").exists() else []
    status = dict(checked_utc=timestamp(), candidate_leads=len(leads),
                  leads_by_classification={c: sum(1 for l in leads if l.get("proposed_classification", "")[:1] == c)
                                           for c in "ABCDE"},
                  review_manifests=[str(p) for p in reviews], accepted_untouched_confirmation=accepted,
                  independent_confirmation_available=bool(accepted),
                  blocker=None if accepted else (
                      "No reviewed, untouched, independent-harvest Hass dataset with compatible conditions "
                      "(constant 5-20 C storage = assay temperature, continuous 1-10 uL/L exogenous ethylene or a "
                      "measured chamber history, ethylene production in nmol/kg/s or a verified volume convention, "
                      "time origin = days in storage) is registered."))
    target = EXTERNAL / "external_status.json"
    previous = read_json(target) if target.exists() else None
    if previous is None or {k: v for k, v in previous.items() if k != "checked_utc"} != \
            {k: v for k, v in status.items() if k != "checked_utc"}:
        write_json(target, status)  # rewritten only when the registered evidence changes
    return status


def _simple(name: str, what: str) -> str:
    if not name or Path(name).name != name or name in (".", ".."):
        raise StageError(f"{what} must be a plain folder name, not a path: {name!r}")
    return name


def _quarantine_partial(folder: Path) -> str | None:
    """A failed predict/score must not leave a half-written folder that blocks a retry: rename it (never delete)."""
    if folder.exists():
        target = folder.with_name(f"{folder.name}.FAILED-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}")
        folder.rename(target)
        return str(target)
    return None


def external_predict(features, manifest, model, model_source, receipt_id) -> dict:
    from .input_gate import check_features, check_predictions
    _simple(receipt_id, "--receipt-id")
    freeze = resolve_freeze(model_source)
    check_features(features, manifest, read_json(freeze / "manifest.json"))
    legacy.check_sources()
    root = EXTERNAL / "predictions"
    try:
        with redirected(root), contextlib.redirect_stdout(sys.stderr):  # keep stdout clean JSON
            receipt = ext.predict_external(Path(features), Path(manifest), root / receipt_id, str(freeze), model)
        check_predictions(receipt)
    except BaseException:
        if (root / receipt_id).exists() and not (root / receipt_id / "prediction_manifest.json").exists():
            _quarantine_partial(root / receipt_id)
        elif (root / receipt_id).exists():
            moved = _quarantine_partial(root / receipt_id)  # implausible predictions: never leave a usable receipt
            print(f"Receipt withdrawn to {moved}", file=sys.stderr)
        raise
    seal(root / receipt_id)
    return dict(receipt=str(root / receipt_id / "predictions.json"), rows=len(receipt["predictions"]),
                role=receipt["role"], targets_opened_by_prediction=receipt["targets_opened_by_prediction"])


def external_score(receipt_id, targets, score_id=None) -> dict:
    _simple(receipt_id, "--prediction-receipt")
    if score_id:
        _simple(score_id, "--score-id")
    legacy.check_sources()
    receipt_path = EXTERNAL / "predictions" / receipt_id / "predictions.json"
    if not receipt_path.exists():
        raise StageError(f"No sealed prediction receipt '{receipt_id}' under {EXTERNAL / 'predictions'}")
    from .input_gate import check_targets
    check_targets(targets)
    receipt = read_json(receipt_path)
    root = EXTERNAL / "scores"
    try:
        with redirected(root), contextlib.redirect_stdout(sys.stderr):
            metrics = ext.score_external(receipt_path, Path(targets), Path(receipt["review_manifest_path"]),
                                         root / (score_id or receipt_id))
    except BaseException:
        _quarantine_partial(root / (score_id or receipt_id))  # allows a corrected retry under the same id
        raise
    seal(root / (score_id or receipt_id))
    return dict(score_folder=str(root / (score_id or receipt_id)), metrics=metrics,
                independent_confirmation=receipt["role"] == "untouched_confirmation")
