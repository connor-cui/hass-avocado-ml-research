"""Micro-Tom data loader with the scoring-lock guard (brief Phase 4; protocol v1.0 sections 3-7).

AI-written (Claude), 2026-12-13. New file (not a copy).

- Development series come from `data/experimental/micro_tom/Micro_Tom_Integrated.csv` (built by
  `scripts/micro_tom/build_integrated.py` from the agreed digitisations) and `series_meta.csv`.
- Every series ID listed in the test and secondary sections of `cultivar_models/micro-tom/docs/micro-tom_test_clusters.md`
  is refused unless the scoring lock `results/micro_tom_test/scoring.lock` exists. The lock is created only by the
  Phase 8 scorer, after the student's scoring approval. `tests/test_micro_tom_loader.py` proves the refusal.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "experimental" / "micro_tom"
INTEGRATED = DATA_DIR / "Micro_Tom_Integrated.csv"
META = DATA_DIR / "series_meta.csv"
TEST_CLUSTERS_DOC = ROOT / "cultivar_models" / "micro-tom" / "docs" / "micro-tom_test_clusters.md"
LOCK = ROOT / "results" / "micro_tom_test" / "scoring.lock"

# Hard-coded copy of the frozen list; the parsed list must contain it (both are checked).
SEALED_IDS_FROZEN = {"C017", "C022", "C132a", "C153", "C300", "C301a", "C301b", "C132b"}

C_FRESH = 0.1          # protocol section 7: log offset for fresh-weight uL kg-1 h-1 series
LABEL_WEIGHT = {"mock": 0.5, "dig-disagree": 0.5, "sparse": 0.5}   # protocol section 6 (product of labels)


class ScoringLockError(PermissionError):
    pass


def sealed_ids() -> set[str]:
    """Series IDs in the test and secondary sections of the frozen test-cluster file (everything before the
    'Development' heading), plus the hard-coded frozen set."""
    text = TEST_CLUSTERS_DOC.read_text(encoding="utf-8")
    head = text.split("## Development")[0]
    parsed = set(re.findall(r"\bC\d{3}[a-z]?\b", head))
    missing = SEALED_IDS_FROZEN - parsed
    if missing:
        raise RuntimeError(f"test-cluster file no longer lists {sorted(missing)}; it is frozen, check its hash")
    return parsed | SEALED_IDS_FROZEN


def lock_exists() -> bool:
    return LOCK.exists()


def guard(ids) -> None:
    bad = sorted(set(ids) & sealed_ids())
    if bad and not lock_exists():
        raise ScoringLockError(f"series {bad} are sealed test/secondary series; the scoring lock {LOCK} does not "
                               f"exist (Phase 8 only)")


def load_meta() -> pd.DataFrame:
    m = pd.read_csv(META, encoding="utf-8-sig", dtype=str).fillna("")
    guard(m["series_id"])          # the metadata table itself must hold development series only
    return m


def series_weight(labels: str) -> float:
    w = 1.0
    for lab in [x.strip() for x in labels.split(";") if x.strip()]:
        w *= LABEL_WEIGHT.get(lab, 1.0)
    return w


def digitisation_sd(t, y, tol, double=False, time_sd=0.0):
    """Per-point floor of model/ailsa_craig/fit_ac.py (fix 11), on the value scale (protocol section 7)."""
    fs = max(float(np.max(y)), 1e-9)
    sd = np.sqrt((0.03 * y) ** 2 + np.maximum(tol, 0.01 * fs) ** 2)
    if double:
        sd = 2.0 * sd
    if time_sd and len(t) > 1:
        sd = np.sqrt(sd ** 2 + (time_sd * np.abs(np.gradient(y, t))) ** 2)
    return sd


def load_series(ids, temp_override=None, sd_dig_mult=1.0, offset_rule="primary", unres_scale=1.0):
    """Return a list of series dicts for the fit code.

    temp_override: {series_id: temperature} used by the temperature-grid rule for unstated temperatures.
    offset_rule: 'primary' (0.1 for fresh weight, else 1 % of max) or 'one_percent' (1 % rule for every series).
    unres_scale: multiplies the printed values of units-unresolved series (scale sensitivity only; 1 = primary).
    """
    ids = list(ids)
    guard(ids)
    meta = load_meta().set_index("series_id")
    d = pd.read_csv(INTEGRATED, encoding="utf-8-sig")
    out = []
    for sid in ids:
        if sid not in meta.index:
            raise KeyError(f"{sid} not in series_meta.csv")
        r = meta.loc[sid]
        g = d[d["series_id"] == sid].copy()
        g["t"] = pd.to_numeric(g["time_days"], errors="coerce")
        g["y"] = pd.to_numeric(g["value"], errors="coerce")
        g = g.dropna(subset=["t", "y"]).sort_values("t")
        if g.empty:
            raise ValueError(f"{sid} has no rows in {INTEGRATED.name}")
        t, y = g["t"].to_numpy(float), g["y"].to_numpy(float)
        tol = pd.to_numeric(g["tol"], errors="coerce").fillna(0.0).to_numpy(float)
        if r["basis"] == "unresolved" and unres_scale != 1.0:
            y, tol = y * unres_scale, tol * unres_scale
        if temp_override and sid in temp_override:
            temp = float(temp_override[sid])
        elif r["temp_C"]:
            temp = float(r["temp_C"])
        else:
            temp = 22.0            # protocol section 8: 22 C if unstated (grid rule overrides in scoring)
        fresh = r["basis"] == "fresh"
        c = C_FRESH if (fresh and offset_rule == "primary") else 0.01 * float(np.max(y))
        sd_val = digitisation_sd(t, y, tol, double=r.get("double_floor", "") == "1",
                                 time_sd=float(r["time_sd"]) if r.get("time_sd", "") else 0.0)
        out.append({"id": sid, "lab": r["cluster"], "lab_basis": f"{r['cluster']}|{r['basis']}",
                    "t": t, "y": y, "temp": temp, "temp_stated": bool(r["temp_C"]),
                    "c": c, "sd_dig": sd_dig_mult * sd_val / (y + c),
                    "weight": series_weight(r["labels"]), "labels": r["labels"],
                    "stage": r["start_stage"], "role": r["role"], "basis": r["basis"]})
    return out


def dev_ids(role_filter=("scored", "fit")):
    m = load_meta()
    return m.loc[m["role"].isin(role_filter), "series_id"].tolist()
