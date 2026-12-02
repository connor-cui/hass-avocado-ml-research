"""Stage orchestration with explicit prerequisite gates, saved state and safe resume.

Each stage records status, timing, a summary and the code fingerprint it ran under in
results/RUN_ID/pipeline_state.json. A failed stage never deletes earlier outputs. `--resume`
skips a stage only if it passed under the identical code/config fingerprint AND its recorded
output files still exist with the recorded hashes. Preflight and integrity always rerun.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from .common import CONFIG, PROJECT, RESULTS, StageError, fingerprint, load_config, read_json, sha256, timestamp, \
    write_json, write_rows

STAGES = ("preflight", "data", "splits", "train", "evaluate", "verify", "freeze", "sensitivity", "robustness",
          "updating", "transfer", "external", "figures", "report", "integrity")
REQUIRES = {"data": ["preflight"], "splits": ["data"], "train": ["splits"], "evaluate": ["train"],
            "verify": ["train", "evaluate"], "freeze": ["verify"], "sensitivity": ["verify"], "robustness": ["verify"], "updating": ["verify"],
            "transfer": ["freeze"], "external": ["freeze"], "figures": ["evaluate"], "report": ["figures"],
            "integrity": []}
ALWAYS_RERUN = {"preflight", "integrity"}
OUTPUTS = {"data": ["audits/data_registry.csv"], "splits": ["splits/outer_splits.json"],
           "train": ["predictions/predictions.csv", "metrics/metrics.csv", "synthetic/training_rows.csv.gz",
                     "models/outer_models.json"],
           "evaluate": ["audits/phase4_reconciliation.json", "metrics/headline.json"],
           "verify": ["audits/verification.json"], "freeze": ["models/frozen/manifest.json"],
           "sensitivity": ["audits/sensitivity.json"], "robustness": ["audits/robustness.json"], "updating": ["audits/map_update.json"], "transfer": ["audits/exploratory_transfer.json"],
           "external": ["audits/external_summary.json"], "figures": ["figures/figure_index.json"],
           "report": ["report/REPORT.md"]}


def code_fingerprint() -> str:
    files = sorted((PROJECT / "src").rglob("*.py")) + sorted(CONFIG.glob("*.json")) + [PROJECT / "run_pipeline.py"]
    return fingerprint({str(p.relative_to(PROJECT)): sha256(p) for p in files if p.exists()})


class Tee(io.TextIOBase):
    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for s in self.streams:
            s.write(text)
        return len(text)

    def flush(self):
        for s in self.streams:
            s.flush()


class Run:
    def __init__(self, run_dir: Path, profile_name: str, command: str):
        self.dir = run_dir
        self.profile_name = profile_name
        self.profile = load_config("experiment_protocol")["profiles"][profile_name]
        self.state_path = run_dir / "pipeline_state.json"
        self.code = code_fingerprint()
        if self.state_path.exists():
            self.state = read_json(self.state_path)
            self.state.setdefault("commands", []).append(dict(command=command, utc=timestamp(), code=self.code))
        else:
            self.state = dict(run_id=run_dir.name, profile=profile_name, profile_settings=self.profile,
                              created_utc=timestamp(), commands=[dict(command=command, utc=timestamp(), code=self.code)],
                              stages={})
        self._primary = None
        self.redo_chain = False  # once a stage is redone on resume, every later stage is redone too
        self.save()

    @property
    def primary(self):
        if self._primary is None:
            from . import model_adapters as legacy
            self._primary = legacy.load_data()[0]
        return self._primary

    def save(self):
        write_json(self.state_path, self.state)

    def passed(self, stage):
        return self.state["stages"].get(stage, {}).get("status") == "passed"

    def _scan(self) -> dict:
        """Size and mtime of every run file except logs and the state file (cheap change detection)."""
        out = {}
        for path in self.dir.rglob("*"):
            rel = path.relative_to(self.dir).as_posix()
            if path.is_file() and not rel.startswith("logs/") and rel != "pipeline_state.json" \
                    and not rel.endswith((".tmp", ".partial")) and not path.name.startswith("pipeline.lock"):
                stat = path.stat()
                out[rel] = (stat.st_size, stat.st_mtime_ns)
        return out

    def outputs_intact(self, record) -> bool:
        return all((self.dir / rel).exists() and sha256(self.dir / rel) == digest
                   for rel, digest in record.get("outputs", {}).items())

    def recompute_flags(self):
        stages = self.state["stages"]
        self.state["all_stages_passed"] = all(stages.get(s, {}).get("status") == "passed" for s in STAGES)
        self.state["single_code_version"] = len({v.get("code") for v in stages.values()}) == 1
        self.save()

    def execute(self, stage, function, *, resume=False, force=False):
        record = self.state["stages"].get(stage, {})
        if resume and not force and stage not in ALWAYS_RERUN and record.get("status") == "passed"                 and not self.redo_chain:
            if record.get("code") == self.code and self.outputs_intact(record):
                print(f"[skip] {stage}: passed under identical code/config; outputs verified by hash", flush=True)
                return record["summary"]
            print(f"[redo] {stage}: code changed or recorded outputs missing/modified", flush=True)
        if resume and stage not in ALWAYS_RERUN:
            self.redo_chain = True
        missing = [r for r in REQUIRES.get(stage, []) if not self.passed(r)]
        if missing:
            raise StageError(f"Stage '{stage}' requires passed stage(s) {missing}; refusing to continue.")
        print(f"[run ] {stage} ...", flush=True)
        started = perf_counter()
        self.state["stages"][stage] = dict(status="running", started_utc=timestamp(), code=self.code)
        self.save()
        before = self._scan()
        log = self.dir / "logs" / f"{stage}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        try:
            with log.open("w", encoding="utf-8") as stream, contextlib.redirect_stdout(Tee(sys.__stdout__, stream)):
                summary = function(self)
        except BaseException as error:  # includes KeyboardInterrupt: record it, never leave "running"
            status = "interrupted" if isinstance(error, KeyboardInterrupt) else "failed"
            self.state["stages"][stage].update(status=status, finished_utc=timestamp(),
                                               seconds=perf_counter() - started, error=f"{type(error).__name__}: {error}",
                                               traceback=traceback.format_exc()[-4000:])
            # Downstream stages are no longer valid; mark them stale without deleting their files.
            for later in STAGES[STAGES.index(stage) + 1:]:
                if later in self.state["stages"]:
                    self.state["stages"][later]["status"] = "stale"
            self.recompute_flags()
            raise
        after = self._scan()
        written = {rel for rel, meta in after.items() if before.get(rel) != meta} |             {rel for rel in OUTPUTS.get(stage, []) if (self.dir / rel).exists()}
        outputs = {rel: sha256(self.dir / rel) for rel in sorted(written)}  # every file this stage wrote
        self.state["stages"][stage].update(status="passed", finished_utc=timestamp(),
                                           seconds=round(perf_counter() - started, 2), summary=summary,
                                           outputs=outputs)
        self.recompute_flags()
        print(f"[done] {stage} ({perf_counter() - started:.1f} s)", flush=True)
        return summary


# ------------------------------------------------------------------ stage functions

def stage_preflight(run: Run):
    from . import source_registry as sr
    baseline = sr.ensure_baseline()
    gates = sr.phase4_gates()
    if not gates["passed"]:
        raise StageError(f"Phase 4 source-integrity gate failed: {gates['checks']}")
    current = sr.snapshot_protected()
    comparison = sr.compare(baseline, current)
    tiers = sr.tiered(comparison)
    write_json(run.dir / "audits" / "protected_before.json",
               dict(comparison, tiers=tiers, baseline=sr.current_baseline_path().name,
                    snapshot_files=current["file_count"]))
    write_json(run.dir / "audits" / "protected_before_snapshot.json", current)
    if not tiers["dependency"]["passed"]:
        raise StageError("Files this pipeline depends on changed since the accepted baseline: "
                         f"{tiers['dependency']['changed'][:5]} removed: {tiers['dependency']['removed'][:5]}. "
                         "If the change was deliberate, run: run_pipeline.py rebaseline --reason <why>")
    watched = tiers["watched"]
    if watched["changed"] or watched["removed"]:
        print(f"WARNING: {len(watched['changed'])} changed / {len(watched['removed'])} removed files in watched "
              "(non-dependency) protected folders since the baseline; recorded in audits/protected_before.json. "
              "This pipeline never writes there.", flush=True)
    sr.snapshot_reference_code()
    reference = sr.verify_reference_code()
    env = sr.environment()
    write_json(run.dir / "audits" / "preflight.json", dict(gates=gates, environment=env, reference_code=reference))
    return dict(phase4_gates_passed=True, protected_files=current["file_count"],
                dependency_files_unchanged_since_baseline=True, baseline=sr.current_baseline_path().name,
                watched_drift_warning=dict(changed=len(watched["changed"]), removed=len(watched["removed"])),
                files_added_since_baseline=len(comparison["added"]),
                unreadable_protected_files=len(current["unreadable_files"]), reference_code_files=reference["files"],
                environment={k: env[k] for k in ("python", "numpy", "scipy", "scikit-learn", "joblib", "matplotlib")})


def stage_data(run: Run):
    from . import model_adapters as legacy
    from .data_compatibility import build_registry
    histories = legacy.verified_histories()
    registry = build_registry(run.primary, histories)
    records = registry["records"]
    flat = [{k: v for k, v in r.items() if k not in ("criteria", "criteria_evidence")} |
            {f"check_{k}": v for k, v in r["criteria"].items()} for r in records]
    write_rows(run.dir / "audits" / "data_registry.csv", flat)
    write_json(run.dir / "audits" / "data_registry_summary.json", registry["summary"])
    for name, rows in (("development_registry", [r for r in flat if r["admitted_to_development_training"]]),
                       ("excluded_registry", [r for r in flat if not r["admitted_to_development_training"]])):
        local = write_rows(run.dir / "audits" / f"{name}.csv", rows)
        shared = PROJECT / "data" / ("reviewed" if name.startswith("development") else "quarantined") / f"{name}.csv"
        if not shared.exists() or sha256(shared) != sha256(local):
            write_rows(shared, rows)  # shared copy refreshed only when the reviewed content changes
    write_rows(run.dir / "audits" / "primary_development_rows.csv",
               [{k: v for k, v in r.items()} for r in run.primary])
    # Task-specific eligible populations.
    windows = run.profile["initialization_windows"]
    eligibility = []
    for barrel in sorted({r["barrel"] for r in run.primary}):
        own = [r for r in run.primary if r["barrel"] == barrel]
        row = dict(barrel=barrel, temperature_C=own[0]["temperature_C"], inlet_uL_L=own[0]["inlet_numeric_uL_L"],
                   points=len(own), days=",".join(f"{r['storage_day']:g}" for r in own),
                   protocol_eligible=len(own), replay_eligible=sum((r["barrel_id"], r["gas_scenario"]) in histories
                                                                  for r in own))
        for w in windows:
            row[f"initialized_{w:g}d_prefix_points"] = sum(r["storage_day"] <= w for r in own)
            row[f"initialized_{w:g}d_suffix_points"] = sum(r["storage_day"] > w for r in own)
        eligibility.append(row)
    write_rows(run.dir / "audits" / "task_eligibility.csv", eligibility)
    synthetic = read_json(Path(legacy.PHASE4) / "data/inventory_summary_v2.json")
    synth_summary = {k: synthetic[k] for k in ("files", "synthetic_labeled_file_rows",
                                                 "synthetic_labeled_content_unique_file_rows",
                                                 "hass_directory_synthetic_labeled_file_rows",
                                                 "wt_directory_synthetic_labeled_file_rows", "synthetic_explicit_parent_rows")}
    synth_summary["historical_rows_admitted_to_training"] = 0
    synth_summary["policy"] = "Historical synthetic exports are inventory evidence only; regenerate inside each partition."
    write_json(run.dir / "audits" / "historical_synthetic_inventory.json", synth_summary)
    return dict(registry=registry["summary"], task_eligibility=eligibility, historical_synthetic=synth_summary)


def stage_splits(run: Run):
    from .split_groups import build_splits
    outer, inner = build_splits(run.primary, run.profile)
    write_json(run.dir / "splits" / "outer_splits.json", outer)
    write_rows(run.dir / "splits" / "outer_splits.csv", [{k: v for k, v in r.items() if not k.endswith("_ids")}
                                                         for r in outer])
    write_rows(run.dir / "splits" / "inner_splits.csv", inner)
    return dict(outer_folds=len(outer), inner_partitions=len(inner),
                folds=[f"{r['scope']}/{r['fold']} (test {r['test_groups']})" for r in outer])


def stage_train(run: Run):
    from .train_models import run_training
    summary = run_training(run.dir, run.primary, run.profile, run.dir.name, run.code)
    write_json(run.dir / "audits" / "training_execution.json", summary)
    return summary


def stage_evaluate(run: Run):
    from . import evaluate_models as ev
    from . import model_adapters as legacy
    from .common import read_rows as rr
    predictions = ev.typed_predictions(rr(run.dir / "predictions" / "predictions.csv"))
    metrics, per_barrel = legacy.calculate(predictions)
    saved = rr(run.dir / "metrics" / "metrics.csv")
    if len(saved) != len(metrics):
        raise StageError("Recomputed metric table differs in size from the training-stage table")
    generation = rr(run.dir / "synthetic" / "generation_summary.csv")
    splits = rr(run.dir / "splits" / "outer_splits.csv")
    tables = ev.build_tables(run.dir, metrics, per_barrel, predictions, generation, splits)
    reconciliation = ev.reconcile_with_phase4(metrics, predictions)
    tolerance = load_config("experiment_protocol")["reference_tolerance"]
    reconciliation["tolerance"] = tolerance
    reconciliation["passed"] = (reconciliation["max_abs_metric_difference"] <= tolerance["metric_abs"] and
                                reconciliation["max_abs_prediction_difference"] <= tolerance["prediction_abs"] and
                                reconciliation["prediction_rows_without_phase4_match"] == 0)
    write_json(run.dir / "audits" / "phase4_reconciliation.json", reconciliation)
    if run.profile["compare_to_phase4"] and not reconciliation["passed"]:
        raise StageError(f"Results differ from saved Phase 4 beyond tolerance: {reconciliation}")
    head = ev.headline(metrics, predictions)
    write_json(run.dir / "metrics" / "headline.json", head)
    return dict(metric_rows=len(metrics), tables=sorted(tables), phase4_reconciliation=reconciliation, headline=head)


def stage_verify(run: Run):
    from .verify_run import verify
    result = verify(run.dir, run.primary, run.profile)
    write_json(run.dir / "audits" / "verification.json", result)
    return {k: v for k, v in result.items() if k != "pretraining_poisoning"} | dict(
        pretraining_poisoning_refits=result["pretraining_poisoning"]["refits"])


def stage_freeze(run: Run):
    if not run.profile["freeze"]:
        return dict(skipped=True, reason="profile does not freeze models")
    from .freeze_models import freeze
    result = freeze(run.dir, run.primary)
    write_json(run.dir / "audits" / "freeze_comparison.json", result)
    if result["max_abs_prediction_difference_vs_phase4_freeze"] > 1e-9:
        raise StageError("New full-development freeze differs from the saved Phase 4 freeze")
    return {k: v for k, v in result.items() if k != "selections"}


def stage_sensitivity(run: Run):
    from .sensitivity import run_sensitivity
    result = run_sensitivity(run.dir, run.primary, run.profile)
    write_json(run.dir / "audits" / "sensitivity.json", result)
    return {k: v for k, v in result.items() if not isinstance(v, list)}


def stage_robustness(run: Run):
    if not run.profile.get("robustness", False):
        return dict(skipped=True)
    from .robustness import run_robustness
    return run_robustness(run.dir, run.primary, run.profile)


def stage_updating(run: Run):
    if run.profile["folds"] != "all":
        return dict(skipped=True, reason="needs every barrel fold")
    from .bayes_update import run as run_update
    summary = run_update(run.dir)
    return dict(rows=len(summary))


def stage_transfer(run: Run):
    from .sensitivity import exploratory_transfer
    folder = run.dir / "models" / "frozen"
    if not (folder / "manifest.json").exists():
        return dict(skipped=True, reason="no full-development freeze in this profile")
    from .sensitivity import paper_validation_check
    result = exploratory_transfer(run.dir, folder)
    check = paper_validation_check(folder)
    write_rows(run.dir / "metrics" / "tables" / "20_paper_fig8_validation_replay.csv", check["rows"])
    write_rows(run.dir / "predictions" / "paper_fig8_validation_replay_predictions.csv", check["scored"])
    result["paper_fig8_validation"] = {k: v for k, v in check.items() if k != "scored"}
    write_json(run.dir / "audits" / "exploratory_transfer.json", result)
    return {k: v for k, v in result.items() if not isinstance(v, (list, dict))} | dict(
        simulated_20C_peak=check["simulated_20C_peak"], simulated_20C_peak_day=check["simulated_20C_peak_day"])


def stage_external(run: Run):
    from . import external_validation as xv
    from .common import PATHS
    summary = dict(status=xv.external_check())
    if run.profile["external_fixture"]:
        for label, folder in (("phase4_freeze", PATHS["phase4_frozen"]), ("this_run_freeze", run.dir / "models" / "frozen")):
            if not (folder / "manifest.json").exists():
                continue
            result = xv.run_fixture(run.dir, run.primary, folder, label)
            summary[label] = dict(passed=result["passed"], combinations=result["frozen_interfaces_and_tasks_checked"],
                                  rejections=len(result["rejections"]), independent_confirmation=False)
    write_json(run.dir / "audits" / "external_summary.json", summary)
    write_json(run.dir / "audits" / "independent_confirmation_status.json", dict(
        status="BLOCKED" if not summary["status"]["independent_confirmation_available"] else "AVAILABLE",
        blocker=summary["status"]["blocker"], development_fixture_is_not_confirmation=True))
    return summary


def stage_figures(run: Run):
    from .make_figures import make_all
    return make_all(run.dir)


def stage_report(run: Run):
    from .make_report import write_report
    return write_report(run.dir)


def stage_integrity(run: Run):
    from . import source_registry as sr
    baseline = read_json(sr.current_baseline_path())
    current = sr.snapshot_protected()
    comparison = sr.compare(baseline, current)
    comparison["tiers"] = sr.tiered(comparison)
    phase4_added = [p for p in comparison["added"] if "research_phase_4_2026_11_14" in p]
    comparison["phase4_files_added"] = phase4_added
    before_path = run.dir / "audits" / "protected_before_snapshot.json"
    during = sr.compare(read_json(before_path), current) if before_path.exists() else None
    comparison["during_this_run"] = during and {k: during[k] for k in ("changed", "removed", "added")}
    write_json(run.dir / "audits" / "protected_after.json", comparison)
    dep = comparison["tiers"]["dependency"]
    if not dep["passed"] or phase4_added:
        raise StageError(f"Dependency files changed since the baseline: {dep['changed'][:5]} {phase4_added[:5]}")
    if during:
        during_tiers = sr.tiered(during)
        comparison["during_this_run_tiers"] = during_tiers
        write_json(run.dir / "audits" / "protected_after.json", comparison)
        d = during_tiers["dependency"]
        if d["changed"] or d["removed"] or d["added"]:
            raise StageError(f"Dependency folders were modified DURING this run: {d['changed'][:3]} "
                             f"{d['removed'][:3]} {d['added'][:3]}")
        w = during_tiers["watched"]
        if w["changed"] or w["removed"] or w["added"]:
            print(f"WARNING: watched folders changed during the run (another process?): {w['changed'][:3]} "
                  f"{w['added'][:3]}", flush=True)
    reference = sr.verify_reference_code()
    return dict(protected_unchanged=True, files_compared=comparison["files_compared"],
                no_change_add_or_remove_during_run=during is not None,
                files_added_anywhere=len(comparison["added"]), reference_code=reference)


FUNCTIONS = dict(preflight=stage_preflight, data=stage_data, splits=stage_splits, train=stage_train,
                 evaluate=stage_evaluate, verify=stage_verify, freeze=stage_freeze, sensitivity=stage_sensitivity, robustness=stage_robustness, updating=stage_updating,
                 transfer=stage_transfer, external=stage_external,
                 figures=stage_figures, report=stage_report, integrity=stage_integrity)


def new_run_dir(profile: str, suffix: str | None = None) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = RESULTS / f"{stamp}_{suffix or profile}"
    for attempt in range(2, 100):  # two runs started in the same second get distinct folders
        try:
            path.mkdir(parents=True, exist_ok=False)
            break
        except FileExistsError:
            path = RESULTS / f"{stamp}_{suffix or profile}_{attempt}"
    subs = ("logs", "audits") if suffix == "audit" else         ("logs", "splits", "synthetic", "models", "predictions", "metrics", "figures", "audits", "report")
    for sub in subs:
        (path / sub).mkdir(parents=True, exist_ok=True)
    return path


def _pid_alive(pid: int) -> bool:
    if sys.platform == "win32":
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        import os
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class RunLock:
    """Exclusive per-run lock: two processes can never execute stages of the same run at once."""

    def __init__(self, run_dir: Path):
        self.path = run_dir / "pipeline.lock"

    def __enter__(self):
        import os
        for _ in range(2):
            try:
                with open(self.path, "x", encoding="utf-8") as stream:
                    stream.write(json.dumps(dict(pid=os.getpid(), utc=timestamp())))
                return self
            except FileExistsError:
                try:
                    holder = json.loads(self.path.read_text(encoding="utf-8")).get("pid")
                except (OSError, ValueError):
                    holder = None
                if holder and _pid_alive(int(holder)):
                    raise StageError(f"Run {self.path.parent.name} is already being executed by process {holder}")
                stale = self.path.with_name(f"pipeline.lock.stale-{holder}")
                self.path.replace(stale)  # a killed process left the lock: keep it for the record, take over
        raise StageError("Could not acquire the run lock")

    def __exit__(self, *exc):
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass
        return False


def run_pipeline(profile: str | None, command: str, resume: str | None = None, stages=None,
                 suffix: str | None = None) -> Path:
    if resume:
        run_dir = RESULTS / resume
        if not (run_dir / "pipeline_state.json").exists():
            raise StageError(f"No run named {resume}")
        try:
            saved = read_json(run_dir / "pipeline_state.json")["profile"]
        except (ValueError, KeyError, TypeError) as error:
            raise StageError(f"Run {resume} has an unreadable pipeline_state.json ({type(error).__name__}); "
                             "start a new run instead of resuming it") from error
        if profile and profile != saved:
            raise StageError(f"Run {resume} used profile '{saved}'; --profile {profile} cannot change it on resume")
        profile = saved
    else:
        profile = profile or "grouped-development"
        run_dir = new_run_dir(profile, suffix)
    with RunLock(run_dir):
        run = Run(run_dir, profile, command)
        if suffix:
            run.state["kind"] = suffix
        print(f"Run {run_dir.name}  profile={profile}  folder={run_dir}", flush=True)
        for stage in stages or STAGES:
            run.execute(stage, FUNCTIONS[stage], resume=bool(resume))
        run.state["completed_utc"] = timestamp()
        run.recompute_flags()
        update_latest(run)
    return run_dir


def update_latest(run: Run):
    """LATEST_RUN.json names the most recent COMPLETE full-development run (all stages, one code version)."""
    if run.profile_name == "grouped-development" and not run.state.get("kind") and \
            run.state.get("all_stages_passed") and run.state.get("single_code_version"):
        write_json(RESULTS / "LATEST_RUN.json", dict(run_id=run.dir.name, profile=run.profile_name, utc=timestamp(),
                                                      all_stages_passed=True, single_code_version=True))


def rerun_stages(run_id: str, stages, command: str) -> Path:
    """Re-execute named stages of an existing run (e.g. verify or report) after checking prerequisites."""
    run_dir = RESULTS / run_id
    if not (run_dir / "pipeline_state.json").exists():
        raise StageError(f"No run named {run_id}")
    with RunLock(run_dir):
        run = Run(run_dir, read_json(run_dir / "pipeline_state.json")["profile"], command)
        for stage in stages:
            run.execute(stage, FUNCTIONS[stage], force=True)
        run.recompute_flags()
    if not run.state["single_code_version"]:
        print("NOTE: this run's stages now span more than one code version (see pipeline_state.json).", flush=True)
    latest = RESULTS / "LATEST_RUN.json"
    if latest.exists() and read_json(latest).get("run_id") == run_id and not (
            run.state["all_stages_passed"] and run.state["single_code_version"]):
        write_json(latest, dict(read_json(latest), all_stages_passed=run.state["all_stages_passed"],
                                single_code_version=run.state["single_code_version"],
                                warning=f"Stages were rerun at {timestamp()}; this run is no longer a single-code-"
                                        "version complete run. Start a new full run."))
    return run_dir
