"""Paths and verified existing functions for the new Phase 4 experiment only."""

import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
HASS = HERE.parent
ROOT = HASS.parents[1]
PHASE3 = HASS / "research_phase_3_2026_11_11"
OLD = HASS / "direct_ml/multi_approach_augmentation"
sys.path[:0] = [str(HERE / "src"), str(PHASE3 / "src"), str(OLD / "src"), str(OLD / "src/research"), str(HASS)]
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from phase3_common import load_data, TARGET, group_names, group_weights, split, PUBLISHED, simulate
import numpy as np
sys.path.insert(0, str(HERE / "src"))


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""): digest.update(block)
    return digest.hexdigest()


def write_json(path, data):
    def scalar(value):
        if isinstance(value, np.generic): return value.item()
        if isinstance(value, Path): return str(value)
        raise TypeError(type(value).__name__)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False, default=scalar)+"\n",encoding="utf-8")


def write_rows(path, rows):
    rows = list(rows)
    if not rows: raise ValueError("Record an explicit missing-data decision, not an ambiguous empty table.")
    keys = list(dict.fromkeys(k for row in rows for k in row))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("w",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,keys)
        writer.writeheader(); writer.writerows(rows)


def read_rows(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as stream: return list(csv.DictReader(stream))


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def check_sources():
    record = json.loads((HERE / "audits/accepted_sources_v1.json").read_bytes())
    before = json.loads((PHASE3 / "audits/protected_files.json").read_bytes())
    accepted = {r["path"]:r["current_sha256"] for r in record["accepted_changes"]}
    changed = []
    for path, historical in before.items():
        if not Path(path).is_file() or sha256(path) != accepted.get(path,historical): changed.append(path)
    for path,expected in record["additional_protected_sources"].items():
        if not Path(path).is_file() or sha256(path) != expected: changed.append(path)
    if changed: raise AssertionError("Unexplained source change: "+repr(changed))
    return {"passed":True,"historical_files_checked":len(before),"accepted_changes":len(accepted),
            "additional_sources_checked":len(record["additional_protected_sources"])}
