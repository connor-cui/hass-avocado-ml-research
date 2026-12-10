"""Development data, weights (frozen protocol sections 4, 4a) and the locked external loader (brief Phase 4).

AI-written (Claude), 2026-12-10.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import ARM

C_LOG = 0.1
DEV_DIR = ARM / "data" / "development" / "final"
SEALED = Path(r"D:\Connor's_Drive\Codex_Editing\sealed\momotaro\final")
LOCK = ARM / "results" / "external" / "SCORING_LOCK.json"
TEST_IDS = ("GIF06-F2-CTRL", "MIE01-F5B-NA25")

# Development series (protocol section 4a). experiment = paper; f0 group = shared absolute f0 (section 7).
DEV_META = {
    **{f"A1-F2-T{i}": {"experiment": "A1", "temp_c": 25.0, "f0_group": f"A1-T{i}",
                       "weaknesses": ["enclosure unstated"]} for i in range(1, 6)},
    "A3-F2-15C": {"experiment": "A3", "temp_c": 15.0, "f0_group": "A3", "weaknesses": ["enclosure unstated"]},
    "A3-F2-20C": {"experiment": "A3", "temp_c": 20.0, "f0_group": "A3", "weaknesses": ["enclosure unstated"]},
    "A3-F2-25C": {"experiment": "A3", "temp_c": 25.0, "f0_group": "A3", "weaknesses": ["enclosure unstated"]},
}


def quality_label(n_points, weaknesses):
    """Section 4: A >= 6 points and no weakness; B 4-5 points or one weakness; C 2-3 points or >= 2 weaknesses."""
    if n_points <= 3 or len(weaknesses) >= 2:
        return "C"
    if n_points <= 5 or len(weaknesses) == 1:
        return "B"
    return "A"


QUALITY_WEIGHT = {"A": 1.0, "B": 1.0, "C": 0.5}


def add_weights(series, all_quality_one=False):
    """Series weights v_i (equal per experiment, then per series, times quality), scaled so that sum v_i = S;
    point weights w_j = nbar / n_i; total point weight sum_i v_i * sum_j w_j = N (protocol sections 4, 7)."""
    exps = sorted({s["experiment"] for s in series})
    n_in = {e: sum(1 for s in series if s["experiment"] == e) for e in exps}
    raw = []
    for s in series:
        q = 1.0 if all_quality_one else QUALITY_WEIGHT[s["quality"]]
        raw.append(q / (len(exps) * n_in[s["experiment"]]))
    raw = np.array(raw)
    S = len(series)
    v = raw * S / raw.sum()
    n = np.array([len(s["t"]) for s in series], float)
    nbar = n.sum() / S
    for s, vi, ni in zip(series, v, n):
        s["v"] = float(vi)
        s["w"] = np.full(int(ni), nbar / ni)
    return series


def load_development(ids=None, drop=(), all_quality_one=False):
    """Load the final (two-pass) development series. Each: id, experiment, temp_c, f0_group, t, y, z, sd_dig."""
    out = []
    for sid, meta in DEV_META.items():
        if (ids is not None and sid not in ids) or sid in drop:
            continue
        p = DEV_DIR / f"{sid}.csv"
        if not p.exists():
            continue
        df = pd.read_csv(p).sort_values("t_d")
        df = df[np.isfinite(df["y_uL_kg_h"])]
        t, y = df["t_d"].to_numpy(float), df["y_uL_kg_h"].to_numpy(float)
        t = np.clip(t, 0.0, None)        # day-0 points read at -0.01 by one pass average to -0.005 d
        s = {"id": sid, **meta, "t": t, "y": y, "z": np.log(y + C_LOG),
             "sd_dig": df["sd_dig_log"].to_numpy(float)}
        s["quality"] = quality_label(len(t), meta["weaknesses"])
        out.append(s)
    return add_weights(out, all_quality_one)


def load_external(series_id):
    """Sealed external series; refuses unless the scoring lock exists (brief Phase 4)."""
    if series_id in TEST_IDS and not LOCK.exists():
        raise PermissionError(f"{series_id} is a locked test series; scoring lock {LOCK} does not exist")
    lock = json.loads(LOCK.read_text())
    if series_id not in lock.get("series", []):
        raise PermissionError(f"{series_id} not listed in the scoring lock")
    df = pd.read_csv(SEALED / f"{series_id}.csv").sort_values("t_d")
    t, y = df["t_d"].to_numpy(float), df["y_uL_kg_h"].to_numpy(float)
    return {"id": series_id, "t": t, "y": y, "z": np.log(y + C_LOG), "sd_dig": df["sd_dig_log"].to_numpy(float)}
