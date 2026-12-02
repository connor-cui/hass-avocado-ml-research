"""Protected-source integrity, Phase 4 gate checks and the byte-identical reference-code copy."""

from __future__ import annotations

import shutil
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .common import (DATA, DEPENDENCY_ROOTS, PATHS, PROJECT, PROTECTED_ROOTS, StageError, guard, read_json, sha256,
                     timestamp, write_json)

BASELINE_V1 = DATA / "manifests" / "protected_baseline_2026_11_15.json"  # first baseline (excluded __pycache__)
BASELINE = DATA / "manifests" / "protected_baseline_2026_11_15_v2.json"  # includes __pycache__ (critique fix)
REFERENCE = PROJECT / "reference_code"
SKIP_PARTS: set = set()  # nothing skipped: new bytecode in a protected folder must be detected


def snapshot_protected(roots=None) -> dict:
    """Hash every file under the protected roots (read-only)."""
    files = {}
    for root in roots or PROTECTED_ROOTS:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if path.is_file() and not SKIP_PARTS.intersection(path.parts):
                try:
                    digest = sha256(path)
                except PermissionError:
                    # OS/ACL-locked: content cannot be hashed; record size AND modification time instead.
                    digest = f"UNREADABLE:{path.stat().st_mtime_ns}"
                files[str(path)] = [path.stat().st_size, digest]
    unreadable = sorted(p for p, v in files.items() if str(v[1]).startswith("UNREADABLE"))
    return {"created_utc": timestamp(), "roots": [str(r) for r in roots or PROTECTED_ROOTS],
            "file_count": len(files), "total_bytes": sum(v[0] for v in files.values()),
            "unreadable_files": unreadable, "files": files}


def compare(before: dict, after: dict) -> dict:
    old, new = before["files"], after["files"]

    def same(a, b):
        # Locked files: size must match; mtime must match whenever both snapshots recorded one.
        if str(a[1]).startswith("UNREADABLE") or str(b[1]).startswith("UNREADABLE"):
            ta, tb = str(a[1]).partition(":")[2], str(b[1]).partition(":")[2]
            return a[0] == b[0] and (not ta or not tb or ta == tb) and str(a[1])[:10] == str(b[1])[:10]
        return a == b
    changed = sorted(p for p in old.keys() & new.keys() if not same(old[p], new[p]))
    removed = sorted(old.keys() - new.keys())
    added = sorted(new.keys() - old.keys())
    return {"passed": not (changed or removed), "changed": changed, "removed": removed, "added": added,
            "files_compared": len(old.keys() & new.keys()),
            "note": "Added files are reported but are not violations unless they appear inside Phase 4 outputs."}


def is_dependency(path: str) -> bool:
    resolved = Path(path)
    return any(resolved.is_relative_to(root) for root in DEPENDENCY_ROOTS)


def tiered(comparison: dict) -> dict:
    """Split a comparison into dependency roots (strict) and watched roots (warning only)."""
    out = {}
    for tier, keep in (("dependency", True), ("watched", False)):
        part = {k: [p for p in comparison[k] if is_dependency(p) == keep] for k in ("changed", "removed", "added")}
        part["passed"] = not (part["changed"] or part["removed"])
        out[tier] = part
    return out


def current_baseline_path() -> Path:
    """Newest accepted baseline version (v2 by default; `rebaseline` adds v3, v4, ...; none is ever overwritten)."""
    versions = sorted(DATA.joinpath("manifests").glob("protected_baseline_2026_11_15_v*.json"),
                      key=lambda p: int(p.stem.rsplit("_v", 1)[1]))
    return versions[-1] if versions else BASELINE


def rebaseline(reason: str) -> dict:
    """Accept deliberate protected-file changes by recording a NEW baseline version with the reason and diff."""
    if not reason or len(reason.strip()) < 10:
        raise StageError("Give a specific --reason (at least 10 characters) for accepting the changes")
    old_path = current_baseline_path()
    old = read_json(old_path)
    current = snapshot_protected()
    diff = compare(old, current)
    version = int(old_path.stem.rsplit("_v", 1)[1]) + 1
    new_path = DATA / "manifests" / f"protected_baseline_2026_11_15_v{version}.json"
    if new_path.exists():
        raise StageError(f"{new_path.name} already exists; baselines are never overwritten")
    tiers = tiered(diff)
    current.update(purpose=f"Re-baseline accepted by the user: {reason.strip()}", previous_baseline=old_path.name,
                   accepted_changes={k: diff[k] for k in ("changed", "removed", "added")},
                   accepted_tiers={t: {k: len(v[k]) for k in ("changed", "removed", "added")} for t, v in tiers.items()})
    write_json(new_path, current)
    return dict(new_baseline=str(new_path), previous=old_path.name, accepted=current["accepted_tiers"])


def ensure_baseline() -> dict:
    """Create the v2 baseline once (never overwritten). It is only created if every file recorded in the
    v1 baseline is still unchanged, so it inherits v1's guarantee."""
    if BASELINE.exists():
        return read_json(current_baseline_path())
    snapshot = snapshot_protected()
    if BASELINE_V1.exists():
        v1 = read_json(BASELINE_V1)
        drift = compare(v1, dict(files={k: v for k, v in snapshot["files"].items() if k in v1["files"]}))
        if drift["changed"] or drift["removed"]:
            raise StageError(f"Cannot create v2 baseline: protected files changed since v1: {drift['changed'][:5]}")
        snapshot["v1_baseline_verified"] = True
    snapshot["purpose"] = ("Protected-file state including __pycache__, recorded 2026-11-15 after verifying "
                           "the original baseline (protected_baseline_2026_11_15.json) still matched.")
    write_json(BASELINE, snapshot)
    return snapshot


def phase4_gates() -> dict:
    """Read-only checks that the Phase 4 implementation is the audited version."""
    from . import model_adapters as legacy

    phase4 = PATHS["phase4"]
    checks = {}
    cycle2 = read_json(phase4 / "audits/cycle_2.json")
    checks["cycle_2_passed"] = bool(cycle2["passed"])
    checks["protocol_hash_matches_cycle_2"] = cycle2["protocol_sha256"] == sha256(phase4 / "audits/protocol.json")
    checks["method_hashes_match_cycle_2"] = all(sha256(p) == h for p, h in cycle2["method_hashes"].items())
    cycle3 = read_json(phase4 / "audits/cycle_3.json")
    checks["cycle_3_passed"] = bool(cycle3["passed"])
    checks["experiment_source_matches_cycle_3"] = cycle3["current_experiment_source_sha256"] == sha256(
        phase4 / "src/experiment.py")
    verification = read_json(PATHS["phase4_final"] / "verification.json")
    checks["phase4_final_verification_passed"] = bool(verification["passed"])
    execution = read_json(PATHS["phase4_final"] / "execution.json")
    checks["phase4_execution_sources_unchanged"] = all(sha256(p) == h for p, h in execution["source_hashes"].items())
    frozen = read_json(PATHS["phase4_frozen"] / "manifest.json")
    checks["frozen_sources_unchanged"] = all(sha256(p) == h for p, h in frozen["source_hashes"].items())
    checks["frozen_models_unchanged"] = all(sha256(e["path"]) == e["sha256"] for e in frozen["models"].values())
    checks["frozen_package_versions_match"] = all(_version(p) == v for p, v in frozen["package_versions"].items())
    integrity = legacy.check_sources()
    checks["phase4_check_sources_passed"] = bool(integrity["passed"])
    passed = all(checks.values())
    return {"passed": passed, "checks": checks, "phase4_check_sources": integrity,
            "frozen_package_versions": frozen["package_versions"]}


def _version(package):
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def environment() -> dict:
    import numpy, scipy, sklearn, joblib, threadpoolctl
    try:
        import matplotlib
        mpl = matplotlib.__version__
    except ImportError:
        mpl = None
    return {"python": sys.version.split()[0], "executable": sys.executable,
            "numpy": numpy.__version__, "scipy": scipy.__version__, "scikit-learn": sklearn.__version__,
            "joblib": joblib.__version__, "threadpoolctl": threadpoolctl.__version__, "matplotlib": mpl,
            "sklearn_location": sklearn.__file__, "joblib_location": joblib.__file__,
            "note": "scikit-learn, joblib and threadpoolctl are loaded from the historical direct_ml/.deps folder "
                    "that the Phase 4 code places on sys.path; this is required for frozen-model compatibility."}


def reference_code_files() -> dict[str, Path]:
    """Map relative path (below the Hass project) -> original file for every module that executes,
    plus all Phase 4 sources and the original launcher."""
    from . import model_adapters as legacy

    hass = PATHS["hass_ml"].resolve()
    files = {Path(f) for f in legacy.loaded_protected_modules().values()}
    files |= set(PATHS["phase4_src"].glob("*.py"))
    files |= {PATHS["original_launcher"], hass / "Hass_Avocado_Models.py", PATHS["phase4"] / "audits/protocol.json"}
    return {str(Path(f).resolve().relative_to(hass)).replace("\\", "/"): Path(f).resolve() for f in sorted(files)}


def snapshot_reference_code() -> dict:
    """Create the byte-identical copy ONCE. Later calls never overwrite: drift is reported by verify."""
    path = REFERENCE / "reference_manifest.json"
    if path.exists():
        return read_json(path)
    entries = {}
    for relative, original in reference_code_files().items():
        target = guard(REFERENCE / "Hass Avocado ML" / relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
        entries[relative] = {"original": str(original), "copy": str(target), "sha256": sha256(original)}
    manifest = {"created_utc": timestamp(), "files": entries,
                "role": "Read-only, byte-identical duplicate of the historical Hass ML code that this pipeline "
                        "executes. The pipeline imports the originals (model_adapters.py) so frozen joblib module "
                        "paths and audited hashes stay valid. Created once; tests/test_model_equivalence.py and "
                        "every preflight check both originals and copies against these recorded hashes."}
    write_json(path, manifest)
    return manifest


def verify_reference_code() -> dict:
    """Fail if an original or a copy differs from the recorded hash, or if executed code is not covered."""
    manifest = read_json(REFERENCE / "reference_manifest.json")
    mismatched = [r for r, e in manifest["files"].items()
                  if sha256(e["original"]) != e["sha256"] or sha256(e["copy"]) != e["sha256"]]
    if mismatched:
        raise StageError(f"Executed historical code or its reference copy drifted from the recorded hash: {mismatched}")
    uncovered = sorted(set(reference_code_files()) - set(manifest["files"]))
    if uncovered:
        raise StageError(f"Historical modules executed but absent from reference_code/: {uncovered}")
    return {"passed": True, "files": len(manifest["files"])}
