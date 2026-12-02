"""Hass avocado end-to-end research pipeline - the single entry point.

Run from this folder with the workspace virtual environment:

    ..\\..\\.venv\\Scripts\\python.exe -B run_pipeline.py status
    ..\\..\\.venv\\Scripts\\python.exe -B run_pipeline.py run --profile grouped-development

See START_HERE.md for every command.
"""

from __future__ import annotations

import argparse
import json
import sys

sys.dont_write_bytecode = True  # never write __pycache__ into protected folders
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from hass_e2e.common import RESULTS, StageError, read_json  # noqa: E402


def _print(value):
    print(json.dumps(value, indent=2, default=str))


def cmd_status(args):
    from hass_e2e.common import DATA, PATHS
    from hass_e2e.pipeline import STAGES, code_fingerprint
    runs = []
    current = code_fingerprint()
    for folder in sorted(p for p in RESULTS.iterdir() if (p / "pipeline_state.json").exists()):
        try:
            state = read_json(folder / "pipeline_state.json")
            stages = state["stages"]
        except (ValueError, KeyError, TypeError) as error:  # one corrupt state must not break status for all runs
            runs.append(dict(run=folder.name, error=f"unreadable pipeline_state.json: {type(error).__name__}"))
            continue
        status_extra = dict(current_code_matches=all(v.get("code") == current for v in stages.values()),
                            running_or_killed=[k for k, v in stages.items() if v.get("status") == "running"])
        runs.append(dict(run=folder.name, profile=state["profile"], kind=state.get("kind", "run"),
                         all_stages_passed=all(stages.get(s, {}).get("status") == "passed" for s in STAGES),
                         single_code_version=len({v.get("code") for v in stages.values()}) == 1,
                         stages={k: v["status"] for k, v in state["stages"].items()}, **status_extra))
    status_file = RESULTS / "external" / "external_status.json"
    _print(dict(project=str(RESULTS.parent), phase4_reference=str(PATHS["phase4"]),
                baseline_recorded=(DATA / "manifests" / "protected_baseline_2026_11_15.json").exists(),
                runs=runs, latest=read_json(RESULTS / "LATEST_RUN.json") if (RESULTS / "LATEST_RUN.json").exists() else None,
                independent_confirmation=read_json(status_file)["independent_confirmation_available"]
                if status_file.exists() else "run external-check",
                note="Development evidence only until an untouched independent harvest is scored."))


def cmd_run(args):
    from hass_e2e.pipeline import run_pipeline
    folder = run_pipeline(args.profile, " ".join(sys.argv), resume=args.resume)
    print(f"\nComplete. Report: {folder / 'report' / 'REPORT.md'}")


def cmd_audit(args):
    from hass_e2e.pipeline import run_pipeline
    folder = run_pipeline("grouped-development", " ".join(sys.argv), stages=("preflight", "data", "integrity"),
                          suffix="audit")
    print(f"\nAudit written to {folder / 'audits'}")


def cmd_verify(args):
    from hass_e2e.pipeline import rerun_stages
    rerun_stages(args.run, ("verify", "integrity"), " ".join(sys.argv))
    _print(read_json(RESULTS / args.run / "audits" / "verification.json") | {"pretraining_poisoning": "see file"})


def cmd_report(args):
    from hass_e2e.pipeline import rerun_stages
    rerun_stages(args.run, ("figures", "report", "integrity"), " ".join(sys.argv))
    print(RESULTS / args.run / "report" / "REPORT.md")


def cmd_external_check(args):
    from hass_e2e.external_validation import external_check
    _print(external_check())


def cmd_external_predict(args):
    from hass_e2e.external_validation import external_predict
    _print(external_predict(args.features, args.manifest, args.model, args.models_from, args.receipt_id))


def cmd_external_score(args):
    from hass_e2e.external_validation import external_score
    _print(external_score(args.prediction_receipt, args.targets, args.score_id))


def cmd_rebaseline(args):
    from hass_e2e.source_registry import rebaseline
    _print(rebaseline(args.reason))


def cmd_ml_benchmark(args):
    """Exhaustive nested grouped benchmark of ML placements on the clean Hass datasets (G55, E69)."""
    import time
    out = RESULTS / "ml_benchmark" / (args.run_id or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    if args.analyze_only:
        from hass_e2e.ml_benchmark_analysis import analyze
        _print(analyze(out))
        return
    if out.exists() and any(out.iterdir()):
        raise StageError(f"{out} already exists; pass --analyze-only or a new --run-id (nothing is overwritten)")
    from hass_e2e import ml_benchmark
    ml_benchmark.run(out, workers=args.workers, datasets=tuple(args.datasets), chunk=args.chunk,
                     round_number=args.round)
    from hass_e2e.ml_benchmark_analysis import analyze
    _print(analyze(out))


def cmd_eaks_5c_test(args):
    """Untouched test: models trained on the 7 E69 series predict the digitised Eaks 5 C series."""
    out = RESULTS / "ml_benchmark" / "untouched_5C_test"
    if out.exists() and any(out.iterdir()):
        raise StageError(f"{out} already exists; nothing is overwritten")
    from hass_e2e import eaks_5c_test
    _print(eaks_5c_test.run(out, workers=args.workers))


def cmd_ml_followup(args):
    """Luck checks (permutation, seeds, grid, noise, ablation, sanity) and follow-up ML applications."""
    out = RESULTS / "ml_benchmark" / (args.run_id or "luck_checks")
    if out.exists() and any(out.iterdir()):
        raise StageError(f"{out} already exists; pass a new --run-id (nothing is overwritten)")
    from hass_e2e import ml_followup
    _print({k: v for k, v in ml_followup.run(out, workers=args.workers).items()})


def cmd_research_dev(args):
    """Research-ready development phase: mechanism/hybrid versions, declared selection rule, intervals."""
    out = RESULTS / "ml_benchmark" / (args.run_id or "research_ready_dev")
    if out.exists() and any(out.iterdir()):
        raise StageError(f"{out} already exists; pass a new --run-id (nothing is overwritten)")
    from hass_e2e import research_ready
    summary = research_ready.run_development(out, workers=args.workers)
    summary["tc_sensitivity"] = research_ready.run_tc_sensitivity(out, workers=args.workers)
    _print({k: v for k, v in summary.items() if k != "sanity"})


def cmd_research_external(args):
    """Declared external test (results/ml_benchmark/EXTERNAL_TEST_DECLARATION.md); refuses to overwrite."""
    out = RESULTS / "ml_benchmark" / (args.run_id or "research_ready_external")
    if out.exists() and any(out.iterdir()):
        raise StageError(f"{out} already exists; nothing is overwritten")
    from hass_e2e import research_ready
    _print(research_ready.run_external(out))


def cmd_test(args):
    import unittest
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="Show runs, stage status and external-confirmation status").set_defaults(f=cmd_status)
    p = sub.add_parser("run", help="Run the complete workflow (or resume one)")
    p.add_argument("--profile", default=None, choices=("grouped-development", "smoke"),
                   help="default grouped-development; cannot be changed when resuming")
    p.add_argument("--resume", metavar="RUN_ID", help="Resume an interrupted run; passed stages are reused")
    p.set_defaults(f=cmd_run)
    sub.add_parser("audit", help="Integrity + data-compatibility audit only").set_defaults(f=cmd_audit)
    p = sub.add_parser("verify", help="Re-run leakage/lineage verification on a completed run")
    p.add_argument("--run", required=True)
    p.set_defaults(f=cmd_verify)
    p = sub.add_parser("report", help="Regenerate figures and REPORT.md for a run")
    p.add_argument("--run", required=True)
    p.set_defaults(f=cmd_report)
    sub.add_parser("external-check", help="List external candidates; report confirmation blocker").set_defaults(
        f=cmd_external_check)
    p = sub.add_parser("external-predict", help="Frozen prediction from accepted features (targets never opened)")
    p.add_argument("--features", required=True, help="Accepted feature JSON (no target fields)")
    p.add_argument("--manifest", required=True, help="Review manifest JSON (role, attestations, hashes)")
    p.add_argument("--model", default="M0", choices=("M0", "M1", "M2", "M2_S2", "M3", "M3_S2", "M4", "M4_S2"))
    p.add_argument("--models-from", default="phase4", help="'phase4' (saved Phase 4 freeze) or a RUN_ID")
    p.add_argument("--receipt-id", required=True, help="New folder name for the sealed prediction receipt")
    p.set_defaults(f=cmd_external_predict)
    p = sub.add_parser("external-score", help="Score a sealed prediction receipt against reviewed real targets")
    p.add_argument("--prediction-receipt", required=True, metavar="RECEIPT_ID")
    p.add_argument("--targets", required=True, help="Reviewed target CSV (hash must match the review manifest)")
    p.add_argument("--score-id", help="New folder name for scores (default: receipt id)")
    p.set_defaults(f=cmd_external_score)
    p = sub.add_parser("ml-benchmark", help="Exhaustive nested benchmark of ML placements (G55 + E69)")
    p.add_argument("--run-id", help="Folder name under results/ml_benchmark (default: UTC timestamp)")
    p.add_argument("--workers", type=int, default=10)
    p.add_argument("--chunk", type=int, default=24)
    p.add_argument("--datasets", nargs="+", default=["G55", "E69"], choices=("G55", "E69"))
    p.add_argument("--analyze-only", action="store_true", help="Re-analyze an existing --run-id")
    p.add_argument("--round", type=int, default=2, choices=(1, 2), help="1 = original, 2 = declared refinements")
    p.set_defaults(f=cmd_ml_benchmark)
    p = sub.add_parser("eaks-5c-test", help="Untouched test on digitised Eaks 5 C storage series")
    p.add_argument("--workers", type=int, default=11)
    p.set_defaults(f=cmd_eaks_5c_test)
    p = sub.add_parser("ml-followup", help="Luck checks and follow-up applications for the cold-storage ML")
    p.add_argument("--run-id", help="Folder under results/ml_benchmark (default luck_checks)")
    p.add_argument("--workers", type=int, default=11)
    p.set_defaults(f=cmd_ml_followup)
    p = sub.add_parser("research-dev", help="Research-ready development: versions, selection rule, intervals")
    p.add_argument("--run-id")
    p.add_argument("--workers", type=int, default=11)
    p.set_defaults(f=cmd_research_dev)
    p = sub.add_parser("research-external", help="Declared external test on independent Hass storage data")
    p.add_argument("--run-id")
    p.set_defaults(f=cmd_research_external)
    sub.add_parser("test", help="Run the automated test suite").set_defaults(f=cmd_test)
    p = sub.add_parser("rebaseline", help="Accept deliberate protected-file changes (new baseline version)")
    p.add_argument("--reason", required=True, help="Why the protected files legitimately changed")
    p.set_defaults(f=cmd_rebaseline)
    args = parser.parse_args(argv)
    external = args.command.startswith("external")
    try:
        args.f(args)
    except StageError as error:
        if external:  # every external-interface rejection uses exit code 3 (documented in START_HERE)
            print(f"\nREJECTED by the external-data interface: {error}", file=sys.stderr)
            sys.exit(3)
        print(f"\nSTOPPED by a scientific/integrity gate: {error}", file=sys.stderr)
        sys.exit(2)
    except (ValueError, FileExistsError, FileNotFoundError, KeyError, AssertionError, TypeError,
            AttributeError, IndexError) as error:
        if not external:
            raise
        print(f"\nREJECTED by the external-data interface: {type(error).__name__}: {error}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
