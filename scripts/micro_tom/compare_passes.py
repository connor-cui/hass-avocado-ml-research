"""Compare two (or three) digitisation passes under docs/micro-tom_digitisation_agreement_rule.md.

AI-written (Claude), 2026-12-13. Used for development series (in the worktree) and by the sealed comparator for test
series (run inside the sealed folder). It prints ONLY counts, agreement statistics and SHA-256 values, never data
values, so its console output is safe to pass out of the sealed folder.

Usage:
  python -I scripts/micro_tom/compare_passes.py <passA.csv> <passB.csv> <out_final.csv> [--passC <passC.csv>]
      [--basis fresh|other] [--json <agreement.json>]

Pass CSVs follow data/experimental/micro_tom/DIGITISATION_SPEC.md: columns time_days, ethylene_uL_kg_h (or
value_original when the basis is not fresh weight), tolerance_original (same units as the value column).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def stage_keys(d):
    """Category key for stage-axis series: curve label + stage (column `stage`, else `time_value`)."""
    st = d["stage"] if "stage" in d.columns else d["time_value"]
    cl = d["curve_label"] if "curve_label" in d.columns else pd.Series([""] * len(d))
    return (cl.fillna("").astype(str).str.strip() + " | " + st.fillna("").astype(str).str.strip()).tolist()


KEYMAP = {}


def load(p: Path, basis: str, key: str = "time"):
    d = pd.read_csv(p, encoding="utf-8-sig")
    col = "ethylene_uL_kg_h" if basis == "fresh" else "value_original"
    if key == "stage":
        t = np.array([float(KEYMAP.setdefault(k, len(KEYMAP))) for k in stage_keys(d)])
    else:
        t = pd.to_numeric(d["time_days"], errors="coerce").to_numpy(float)
    y = pd.to_numeric(d[col], errors="coerce").to_numpy(float)
    tol = pd.to_numeric(d.get("tolerance_original", pd.Series([0.0] * len(d))), errors="coerce").fillna(0.0)
    tol = tol.to_numpy(float)
    if basis == "fresh" and "unit_original" in d.columns:
        # tolerance is reported in original units; scale it by the row's conversion ratio y / value_original
        vo = pd.to_numeric(d["value_original"], errors="coerce").to_numpy(float)
        ratio = np.where(np.isfinite(vo) & (vo != 0), y / vo, 1.0)
        tol = tol * np.abs(ratio)
    keep = np.isfinite(t) & np.isfinite(y)
    o = np.argsort(t[keep])
    return t[keep][o], y[keep][o], tol[keep][o], d


def offset(yA, yB, basis):
    if basis == "fresh":
        return 0.1
    return 0.01 * float(np.nanmax(np.r_[yA, yB]))


def z(y, c):
    return np.log(np.maximum(y, 0.0) + c)


def ztol(y, tol, c):
    # carry a value tolerance to the z scale: d ln(y + c) = dy / (y + c)
    return tol / (np.maximum(y, 0.0) + c)


def pair(tA, tB):
    """Greedy nearest-time pairing (each point used at most once)."""
    # smallest gap between consecutive points WITHIN a pass (not across passes)
    gaps = np.r_[np.diff(np.unique(tA)), np.diff(np.unique(tB))]
    min_gap = float(gaps[gaps > 1e-9].min()) if np.any(gaps > 1e-9) else 1.0
    t_tol = max(0.25, 0.5 * min_gap)
    cand = sorted((abs(a - b), i, j) for i, a in enumerate(tA) for j, b in enumerate(tB))
    usedA, usedB, pairs = set(), set(), []
    for dt, i, j in cand:
        if dt > t_tol or i in usedA or j in usedB:
            continue
        usedA.add(i); usedB.add(j); pairs.append((i, j))
    return sorted(pairs), t_tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("passA"); ap.add_argument("passB"); ap.add_argument("out")
    ap.add_argument("--passC", default=None)
    ap.add_argument("--basis", choices=["fresh", "other"], default="fresh")
    ap.add_argument("--json", default=None)
    ap.add_argument("--key", choices=["time", "stage"], default="time",
                    help="stage: pair rows on curve label + stage (categorical axes; exact match)")
    a = ap.parse_args()
    pA, pB = Path(a.passA), Path(a.passB)
    if a.key == "stage":    # one shared, order-free category code for both passes
        for k in sorted(set(stage_keys(pd.read_csv(pA, encoding="utf-8-sig"))) |
                        set(stage_keys(pd.read_csv(pB, encoding="utf-8-sig")))):
            KEYMAP.setdefault(k, len(KEYMAP))
    tA, yA, tolA, dA = load(pA, a.basis, a.key)
    tB, yB, tolB, _ = load(pB, a.basis, a.key)
    c = offset(yA, yB, a.basis)
    pairs, t_tol = pair(tA, tB)
    zA, zB = z(yA, c), z(yB, c)
    sA, sB = ztol(yA, tolA, c), ztol(yB, tolB, c)
    rows, disputed, diffs = [], [], []
    for i, j in pairs:
        lim = max(0.05, 2.0 * np.hypot(sA[i], sB[j]))
        d = abs(zA[i] - zB[j])
        diffs.append(d)
        if d <= lim:
            zf = 0.5 * (zA[i] + zB[j])
            rows.append({"time_days": 0.5 * (tA[i] + tB[j]), "value": float(np.exp(zf) - c), "status": "agree",
                         "tol": float(max(tolA[i], tolB[j]))})
        else:
            disputed.append({"tA": tA[i], "tB": tB[j], "i": i, "j": j, "lim": lim})
    unpairedA = sorted(set(range(len(tA))) - {i for i, _ in pairs})
    unpairedB = sorted(set(range(len(tB))) - {j for _, j in pairs})
    n_disp_before = len(disputed) + len(unpairedA) + len(unpairedB)

    still = 0
    if a.passC and n_disp_before:
        tC, yC, tolC, _ = load(Path(a.passC), a.basis, a.key)
        zC, sC = z(yC, c), ztol(yC, tolC, c)
        for dsp in disputed:
            tm = 0.5 * (dsp["tA"] + dsp["tB"])
            k = int(np.argmin(np.abs(tC - tm))) if len(tC) else -1
            if k < 0 or abs(tC[k] - tm) > t_tol:
                still += 1; rows.append({"time_days": tm, "value": float(np.exp(0.5 * (zA[dsp["i"]] + zB[dsp["j"]])) - c),
                                         "status": "disputed", "tol": float(max(tolA[dsp["i"]], tolB[dsp["j"]]))})
                continue
            trio = np.array([zA[dsp["i"]], zB[dsp["j"]], zC[k]])
            agrees = (abs(zC[k] - zA[dsp["i"]]) <= max(0.05, 2 * np.hypot(sC[k], sA[dsp["i"]])) or
                      abs(zC[k] - zB[dsp["j"]]) <= max(0.05, 2 * np.hypot(sC[k], sB[dsp["j"]])))
            if not agrees:
                still += 1
            rows.append({"time_days": float(np.median([dsp["tA"], dsp["tB"], tC[k]])),
                         "value": float(np.exp(np.median(trio)) - c),
                         "status": "median3" if agrees else "disputed", "tol": float(max(tolA[dsp["i"]], tolB[dsp["j"]], tolC[k]))})
        for i in unpairedA:
            k = int(np.argmin(np.abs(tC - tA[i]))) if len(tC) else -1
            ok = k >= 0 and abs(tC[k] - tA[i]) <= t_tol and abs(zC[k] - zA[i]) <= max(0.05, 2 * np.hypot(sC[k], sA[i]))
            if ok:
                rows.append({"time_days": 0.5 * (tA[i] + tC[k]), "value": float(np.exp(0.5 * (zA[i] + zC[k])) - c),
                             "status": "A+C", "tol": float(max(tolA[i], tolC[k]))})
            else:
                still += 1
        for j in unpairedB:
            k = int(np.argmin(np.abs(tC - tB[j]))) if len(tC) else -1
            ok = k >= 0 and abs(tC[k] - tB[j]) <= t_tol and abs(zC[k] - zB[j]) <= max(0.05, 2 * np.hypot(sC[k], sB[j]))
            if ok:
                rows.append({"time_days": 0.5 * (tB[j] + tC[k]), "value": float(np.exp(0.5 * (zB[j] + zC[k])) - c),
                             "status": "B+C", "tol": float(max(tolB[j], tolC[k]))})
            else:
                still += 1
    else:
        still = n_disp_before
        for dsp in disputed:   # keep the A/B mean, labelled
            rows.append({"time_days": 0.5 * (dsp["tA"] + dsp["tB"]),
                         "value": float(np.exp(0.5 * (zA[dsp["i"]] + zB[dsp["j"]])) - c), "status": "disputed",
                         "tol": float(max(tolA[dsp["i"]], tolB[dsp["j"]]))})

    out = pd.DataFrame(rows).sort_values("time_days")
    if a.key == "stage":
        inv = {v: k for k, v in KEYMAP.items()}
        out.insert(0, "stage_key", [inv.get(int(round(v)), "") for v in out["time_days"]])
        out["time_days"] = np.nan
    out.insert(0, "basis", a.basis)
    out["offset_c"] = c
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    stats = {"n_passA": int(len(tA)), "n_passB": int(len(tB)), "matched_pairs": int(len(pairs)),
             "time_tolerance_days": round(t_tol, 4),
             "disputed_before_passC": int(n_disp_before), "disputed_after_passC": int(still),
             "passC_used": bool(a.passC), "median_abs_dz": round(float(np.median(diffs)), 4) if diffs else None,
             "max_abs_dz": round(float(np.max(diffs)), 4) if diffs else None,
             "n_final_rows": int(len(out)), "label": "dig-disagree" if still else "none",
             "sha256": {"passA": sha(pA), "passB": sha(pB), "final": sha(Path(a.out))}}
    if a.passC:
        stats["sha256"]["passC"] = sha(Path(a.passC))
    if a.json:
        Path(a.json).write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
