"""Shared paths, configuration and safe writers for the end-to-end Hass project.

Every writer in this project refuses to write outside this project folder. The
protected historical projects are opened read-only.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
CONFIG = PROJECT / "config"
RESULTS = PROJECT / "results"
DATA = PROJECT / "data"

for _key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_key, "1")


def load_config(name: str) -> dict:
    return json.loads((CONFIG / f"{name}.json").read_text(encoding="utf-8"))


def resolve(relative: str) -> Path:
    """Resolve a path from config/project_paths.json relative to this project."""
    path = Path(relative)
    return path if path.is_absolute() else (PROJECT / path).resolve()


PATHS = {k: resolve(v) for k, v in load_config("project_paths")["paths"].items()}
PROTECTED_ROOTS = [resolve(p) for p in load_config("project_paths")["protected_roots"]]
DEPENDENCY_ROOTS = [resolve(p) for p in load_config("project_paths").get("dependency_roots", [])]


def sha256(path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fingerprint(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=_scalar).encode()).hexdigest()


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _scalar(value):
    try:
        import numpy as np
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, np.ndarray):
            return value.tolist()
    except ImportError:  # pragma: no cover
        pass
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (set, tuple)):
        return list(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def guard(path) -> Path:
    """Refuse any write outside this project or inside a protected root."""
    path = Path(path).resolve()
    if not path.is_relative_to(PROJECT):
        raise PermissionError(f"Refusing to write outside the end-to-end project: {path}")
    for root in PROTECTED_ROOTS:
        if path.is_relative_to(root):
            raise PermissionError(f"Refusing to write inside a protected root: {path}")
    return path


def write_json(path, data) -> Path:
    path = guard(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False, default=_scalar) + "\n",
                         encoding="utf-8")
    temporary.replace(path)
    return path


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_rows(path, rows, *, compress: bool = False) -> Path:
    rows = list(rows)
    if not rows:
        raise ValueError(f"Record an explicit decision instead of writing an empty table: {path}")
    path = guard(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for row in rows for k in row))
    opener = (lambda p: gzip.open(p, "wt", encoding="utf-8", newline="")) if compress else \
             (lambda p: open(p, "w", encoding="utf-8", newline=""))
    temporary = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    with opener(temporary) as stream:
        writer = csv.DictWriter(stream, keys)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _cell(v) for k, v in row.items()})
    temporary.replace(path)
    return path


def _cell(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, default=_scalar)
    if value is None:
        return ""
    try:
        import numpy as np
        if isinstance(value, np.generic):
            return value.item()
    except ImportError:  # pragma: no cover
        pass
    return value


def read_rows(path):
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class StageError(RuntimeError):
    """A scientific or integrity gate refused to continue."""
