"""Check the project, or execute every current notebook with --full.

Historical snapshots are inspected without running their obsolete workflows.
All commands use this interpreter; no packages or editor settings are installed.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data/metadata/project_workflows.json"


def check_sources(registry):
    """Catch missing paths and syntax errors before a long notebook run."""
    import nbformat
    checked = []
    folders = ["model", "image_detection", "synthetic_data", "scripts", "tests", "archive/notebooks"]
    for folder in folders:
        for path in sorted((ROOT / folder).rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.suffix == ".py":
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            elif path.suffix == ".ipynb":
                document = nbformat.read(path, as_version=4)
                nbformat.validate(document)
                source = "\n\n".join(c.source for c in document.cells if c.cell_type == "code")
                compile(source, str(path), "exec")
            else:
                continue
            checked.append(path.relative_to(ROOT).as_posix())
    for entry in registry["notebooks"]:
        path = (ROOT / entry["path"]).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Missing or external workflow: {entry['path']}")
    actual = {p.relative_to(ROOT).as_posix() for folder in folders[:3] for p in (ROOT / folder).rglob("*.ipynb")}
    registered = {entry["path"] for entry in registry["notebooks"]}
    if actual != registered:
        raise ValueError(f"Notebook registry differs from current source files: {actual ^ registered}")
    return checked


def run_command(label, command, output, report, *, cwd=ROOT, timeout=14400):
    """Save complete output; keep console progress readable during long fits."""
    log = output / f"{label}.log"
    started = time.monotonic()
    print(f"RUN {label} (log: {log.relative_to(ROOT)})", flush=True)
    with log.open("w", encoding="utf-8") as stream:
        process = subprocess.Popen(command, cwd=cwd, env=os.environ.copy(), stdout=stream, stderr=subprocess.STDOUT)
        last_update = started
        while process.poll() is None:
            time.sleep(.25)
            now = time.monotonic()
            if now - started > timeout:
                process.kill()
                process.wait()
                report.append(dict(check=label, status="timeout", seconds=now-started, log=str(log.relative_to(ROOT))))
                return False
            if now - last_update >= 30:
                print(f"  {label}: still running ({now-started:.0f}s); full output is in the log.", flush=True)
                last_update = now
    success = process.returncode == 0
    report.append(dict(check=label, status="passed" if success else "failed", returncode=process.returncode,
                       seconds=time.monotonic()-started, log=str(log.relative_to(ROOT)), command=command))
    print(f"{'PASS' if success else 'FAIL'} {label} ({report[-1]['seconds']:.1f}s)", flush=True)
    if not success:
        print(log.read_text(encoding="utf-8", errors="replace")[-4000:], flush=True)
    return success


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Also execute all eight notebooks and image/runtime comparisons; regenerates normal result files.")
    parser.add_argument("--report-dir", default="results/verification/current", help="Project-relative folder for logs and the verification summary.")
    args = parser.parse_args()
    output = (ROOT / args.report_dir).resolve()
    if not output.is_relative_to(ROOT):
        parser.error("The report directory must stay inside the project.")
    output.mkdir(parents=True, exist_ok=True)
    os.environ.pop("PYTHONPATH", None)
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    os.environ["MPLCONFIGDIR"] = str(ROOT / "tmp/matplotlib")
    # Publish an in-progress report immediately. This also makes the report link
    # valid on a first-ever run, before the navigation regression checks it.
    (output / "verification.json").write_text(json.dumps(dict(mode="full" if args.full else "quick",
        interpreter=sys.executable, checks=[], complete=False), indent=2), encoding="utf-8")
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    checked = check_sources(registry)
    print(f"PASS syntax/format: {len(checked)} source files; {len(registry['notebooks'])} current notebooks registered.", flush=True)
    # Notebooks run in memory: the protected reference and all source files stay byte-identical.
    hashes = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in checked}
    commands = [("regression_tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"]),
                ("baseline_syntax", [sys.executable, "tests/check_model.py", "--syntax-only"]),
                ("helper_imports", [sys.executable, "-c", "from model import ethylene_model_core; from synthetic_data import synthetic_data_io, notebook_workflow, gwanpua2018_ode_parameter_sampling; print('All helper imports passed.')"]),
                ("runner_help", [sys.executable, "scripts/run_notebooks.py", "--help"])]
    # Check dependencies directly with Python. Windows PowerShell can block
    # .ps1 execution even when the project and packages are otherwise healthy.
    commands.insert(0, ("environment_check", [sys.executable, "-m", "pip", "check"]))
    if args.full:
        for index, entry in enumerate(registry["notebooks"], 1):
            commands.append((f"notebook_{index:02d}_{Path(entry['path']).stem}",
                             [sys.executable, "scripts/run_notebooks.py", "--no-save", entry["path"]]))
        commands.extend([("image_comparison", [sys.executable, "tests/check_image_alternatives.py"]),
                         ("standalone_runtime_checks", [sys.executable, "tests/verify_synthetic_runtimes.py"])])
    report = []
    for label, command in commands:
        run_command(label, command, output, report)
        (output / "verification.json").write_text(json.dumps(dict(mode="full" if args.full else "quick", interpreter=sys.executable,
            syntax_checked=checked, checks=report, complete=False), indent=2), encoding="utf-8")
    for name in registry["guarded_historical_scripts"]:
        run_command(f"archive_guard_{Path(name).stem}", [sys.executable, str(ROOT/name)], output, report)
    changed = [name for name, value in hashes.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != value]
    report.append(dict(check="source_files_preserved", status="passed" if not changed else "failed", changed=changed))
    success = all(row["status"] == "passed" for row in report)
    payload = dict(mode="full" if args.full else "quick", interpreter=sys.executable, syntax_checked=checked,
                   checks=report, complete=True, passed=success,
                   historical_policy="Archive notebooks and audit snapshots are retained records, not active workflows; archive notebook syntax and guarded script behavior are checked.")
    (output / "verification.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"{'PASS' if success else 'FAIL'} project verification: {output/'verification.json'}", flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
