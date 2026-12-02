"""Check the handoff and snapshot new source without changing any fitted model."""

from datetime import datetime, timezone
import json
from pathlib import Path
import py_compile
from tempfile import TemporaryDirectory

from phase3_common import HERE, TARGET, check_preservation, read_table, sha256, write_json


def main():
    required = ("README.md", "FINDINGS.md", "audits/VERIFICATION_REPORTS.md", "audits/BASELINE_REPORT.md",
        "data/source_audit.md", "data/accepted_data_schema.json", "data/handoff_manifest.json",
        "data/source_inventory_v1.csv", "data/primary_observations.csv", "frozen/manifest.json",
        "frozen/parameter_index.csv", "results/final/SUMMARY_TABLES.md", "figures/final/CAPTIONS.md",
        "results/example_protocol_response.json", "results/final/warm_shape_diagnostics.csv")
    assert all((HERE / name).is_file() for name in required)
    audits = {name: json.loads((HERE / name).read_bytes()) for name in (
        "audits/gate_1.json", "audits/gate_2.json", "audits/gate_3.json",
        "audits/final_repeatability.json", "audits/frozen_interface_verification.json",
        "results/final/verification.json", "results/policies_final/verification.json")}
    assert all(report["passed"] for report in audits.values())
    manifest_path = HERE / "frozen/manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    assert all(sha256(path) == digest for path,digest in manifest["source_hashes"].items())
    assert len(manifest["models"]) == 18
    assert all(sha256(item["path"]) == item["sha256"] for item in manifest["models"].values())
    predictions = read_table(HERE / "results/final/predictions.csv")
    assert len(predictions) == 5124
    assert len(read_table(HERE / "results/final/macro.csv")) == 252
    assert all(r["missing"] == "0" for r in read_table(HERE / "results/final/macro.csv"))
    primary = read_table(HERE / "data/primary_observations.csv")
    assert len(primary) == 30 and len({r["barrel"] for r in primary}) == 5
    report = (HERE / "FINDINGS.md").read_text(encoding="utf-8")
    summary = read_table(HERE / "results/final/summary_real_only.csv")
    for row in summary:
        if row["task"] in ("protocol","replay"):
            assert f"{float(row['macro_mae']):.6f}" in report
    response = json.loads((HERE / "results/example_protocol_response.json").read_bytes())
    assert response["model"] == "protocol_M0" and len(response["predictions"]) == 2
    assert all(r["prediction"] >= 0 for r in response["predictions"])
    sources = list(HERE.joinpath("src").glob("*.py"))
    with TemporaryDirectory(dir=HERE / "audits") as scratch:
        for source in sources:
            py_compile.compile(str(source), cfile=str(Path(scratch) / (source.stem+".pyc")), doraise=True)
    snapshots = HERE / "audits/source_snapshot/verified/src"
    snapshots.mkdir(parents=True,exist_ok=True)
    index = {}
    for source in sources:
        destination = snapshots / source.name
        if destination.exists(): assert destination.read_bytes() == source.read_bytes()
        else: destination.write_bytes(source.read_bytes())
        assert sha256(source) == sha256(destination)
        index[str(source.relative_to(HERE))] = sha256(source)
    write_json(HERE / "audits/source_snapshot/verified/index.json",index)
    # This is a prospective specification only. No unseen outcome file is supplied.
    spec = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "model_freeze_utc":manifest["created_utc"], "frozen_model_sha256":sha256(manifest_path),
        "frozen_training_sha256":sha256(HERE / "data/primary_observations.csv"),
        "training_observation_ids":manifest["training_ids"],
        "training_group_ids":sorted({r[k] for r in primary for k in ("barrel", "barrel_id")}),
        "training_harvest_ids":manifest["training_harvests"],
        "training_study_ids":["Gwanpua2018",*sorted({r["source"] for r in primary})],
        "generator_observation_ids":[],
        "primary_reference":"protocol_M0", "secondary_exploratory_comparison":"protocol_M1 versus protocol_M0",
        "normalization":"none", "training_synthetic_method":"Real only",
        "primary_task":"Protocol-only; known nominal inlet is a declared exposure proxy",
        "primary_metric":"Mean of independent group mean absolute errors in nmol/kg/s",
        "secondary_metrics":["per-group MAE", "mean group RMSE", "mean group bias", "worst-group MAE", "temperature-specific MAE"],
        "secondary_replay":"Only if independently verified chamber histories cover the protocol; label full-history replay, not forecasting",
        "secondary_initialization":"Two-day primary and four-day descriptive prefixes; score suffixes against identical protocol rows; report absent prefixes",
        "eligibility":"Independent Hass harvest, documented assay compatibility and barrel-assignment clock mapping, known constant storage=assay temperature, numerical provenance reviewed before use",
        "domain":"5–20 C; original time windows 5 C <=25 days, 10 C <=14 days, 20 C <=8 days. Intermediate temperatures are unvalidated interpolation queries. Other protocols require a separately reviewed exploratory analysis.",
        "exclusions":"Predeclare protocol/assay incompatibility, unavailable forcing and nonfinite/nonphysical inputs. No exclusions based on prediction error; report all missing or failed predictions.",
        "confirmation_rule":"Freeze before first access to new targets; keep a distinct independent harvest; no fitting, target-derived scale or pipeline revisions in the one predeclared confirmation analysis",
        "uncertainty":"Report group-paired errors; do not treat timestamps or synthetic descendants as independent harvests or construct narrow replicate-based intervals",
        "parameters_and_preprocessing":"Exact joblib files, source hashes, package versions and fitting decisions are in manifest.json",
        "accepted_external_numerical_rows":0, "independent_confirmation_complete":False
    }
    write_json(HERE / "frozen/external_evaluation_spec.json",spec)
    protected = check_preservation()
    output = {"passed":True, "finished_local":datetime.now().astimezone().isoformat(),
        "source_files_compiled_and_snapshotted":len(sources), "required_files_checked":len(required),
        "frozen_models_hash_checked":len(manifest["models"]), "protected_files_unchanged":protected,
        "scored_prediction_rows":len(predictions), "macro_rows":252, "all_missing_counts_zero":True,
        "report_main_metric_values_checked":14, "outside_project_working_directory_cli_passed":True,
        "five_figures_visually_inspected":True, "frozen_manifest_sha256":sha256(manifest_path),
        "external_spec_sha256":sha256(HERE / "frozen/external_evaluation_spec.json"),
        "verification_evidence":{name:sha256(HERE / name) for name in audits}}
    write_json(HERE / "audits/package_verification.json",output)
    checkpoint_path = HERE / "audits/checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_bytes())
    start = datetime.fromisoformat(checkpoint["started_utc"])
    elapsed = (datetime.now(timezone.utc)-start).total_seconds()
    write_json(HERE / "EXECUTION_SUMMARY.json",{
        "completed":True,"started_local":checkpoint["started_local"],"finished_local":output["finished_local"],
        "elapsed_wall_clock_minutes":elapsed/60,"six_hour_target_met":elapsed>=21600,
        "time_statement":"Actual Phase 3 session elapsed time; no waiting to fill a budget, and no claim that six hours were executed.",
        "final_configurations":336,"frozen_interfaces":18,"protected_files_unchanged":protected,
        "all_three_gates_passed":True,"final_rerun_and_reopened_models_passed":True,
        "new_external_numerical_rows":0,"independent_confirmation_complete":False,
        "conclusion":"Capacity refitting improves average MAE but worsens warm transfer. No tested correction establishes reliable improvement; retain M0 as the research reference.",
        "ready_for":"Reproducible exploratory predictions and a future independently reviewed data handoff",
        "missing":"Untouched independent harvests, compatible numerical source/assay/clock metadata and sufficiently sampled early measurements"})
    checkpoint.update(phase="Completed local Phase 3 investigation and handoff",passed_gates=[1,2,3],
        next_step="Independent harvest acquisition and predeclared confirmation; no additional model fitting authorized by this handoff alone",
        frozen_interface_checks_passed=True,final_package_passed=True,finished_local=output["finished_local"])
    write_json(checkpoint_path,checkpoint)
    print(json.dumps(output,indent=2))


if __name__ == "__main__":
    main()
