"""Reproduction check for the Hass blind tests (holdouts 1-4 and the database test). AI-written (Claude), 12 Dec 2026.

What it does, without touching any committed file:
  1. Verifies every preregistration hash file against the current files. It checks the bytes as stored and with
     line endings normalised (CRLF<->LF), because Windows checkouts differ from git blobs.
  2. Copies the test folders into a fresh scratch folder on D:, reruns each scorer there from the committed frozen
     predictions and extractions, and compares its JSON output with the committed result (floats to 1e-9).
  3. Writes reports/reproduction_check.md.
It does NOT rerun the slow model freezes (those take hours). The frozen predictions are checked by hash instead
(their sha256 is recorded in each frozen_*.json at freeze time).

  .venv_dl/Scripts/python.exe scripts/reproduce_hass_tests.py [--scratch D:/hass_repro]
"""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "model"
# Scorers read across several folders (holdout 3 via hass_temperature_eval), so copy all of model/ except the large
# data/artifact trees no scorer reads.
SKIP_TOP = {"Hass Avocado ML", "Hass_Avocado_ML_End_to_End_2026_11_15", "__pycache__"}
SKIP_ANY = ("__pycache__", "artifacts", "*_chunks", "*.pt", "simbank*", "figures*", "*.png")
DATA_COPY = ["data/external/hass_xavier_2024"]   # read by holdout 3 via hass_temperature_eval
HASH_FILES = {
    "hass_blind_holdout": ["prerun_hashes_blind_holdout.json", "prerun_hashes_blind_holdout_amendment_1.json",
                           "prerun_hashes_hardest_baseline.json"],
    "hass_blind_holdout2": ["prerun_hashes_holdout2.json"],
    "hass_blind_holdout3": ["protocol_holdout3_hashes.json"],
    "hass_blind_holdout4": ["protocol_holdout4_hashes.json"],
    "hass_database_test": ["protocol_database_test_hashes.json"],
}
SCORERS = [  # (folder, script, committed output, extra args)
    ("hass_blind_holdout", "score_holdout_v2.py", "results/score.json", []),
    ("hass_blind_holdout2", "score_holdout2.py", "results/score2.json", []),
    ("hass_blind_holdout3", "score_holdout3.py", "results/score3.json", []),
    ("hass_blind_holdout4", "score_holdout4.py", "results/score4.json", []),
    ("hass_database_test", "score_database.py", "results/score_database.json", None),
]
FROZEN = [("hass_blind_holdout2", "frozen_holdout2.json"), ("hass_blind_holdout3", "frozen_holdout3.json"),
          ("hass_blind_holdout4", "frozen_holdout4.json"), ("hass_database_test", "frozen_database.json")]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def variants(p):
    b = p.read_bytes()
    lf = b.replace(b"\r\n", b"\n")
    return {"as stored": sha(b), "LF": sha(lf), "CRLF": sha(lf.replace(b"\n", b"\r\n"))}


def check_hashes():
    rows = []
    for folder, files in HASH_FILES.items():
        for hf in files:
            d = json.loads((M / folder / hf).read_text(encoding="utf-8"))
            table = d.get("sha256", d)
            for name, h in table.items():
                if not (isinstance(h, str) and len(h) == 64):
                    continue
                p = M / folder / name
                if not p.exists():
                    rows.append((folder, hf, name, "MISSING", "")); continue
                v = variants(p)
                hit = [k for k, x in v.items() if x == h]
                rows.append((folder, hf, name, "MATCH" if hit else "CHANGED", ", ".join(hit)))
    return rows


def check_frozen():
    rows = []
    for folder, js in FROZEN:
        meta = json.loads((M / folder / js).read_text(encoding="utf-8"))
        h = meta.get("npz_sha256")
        npz = M / folder / js.replace(".json", ".npz")
        if not h or not npz.exists():
            rows.append((folder, npz.name, "no recorded hash")); continue
        rows.append((folder, npz.name, "MATCH" if sha(npz.read_bytes()) == h else "CHANGED"))
    return rows


def same(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: key only in one"); continue
            same(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{path}[{i}]", out)
    elif isinstance(a, float) or isinstance(b, float):
        try:
            fa, fb = float(a), float(b)
            if not ((math.isnan(fa) and math.isnan(fb)) or abs(fa - fb) <= 1e-9 * max(1.0, abs(fa))):
                out.append(f"{path}: {a} vs {b}")
        except (TypeError, ValueError):
            out.append(f"{path}: {a!r} vs {b!r}")
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
    return out


def rerun(scratch):
    work = scratch / "model"
    for f in M.iterdir():
        if f.name in SKIP_TOP:
            continue
        if f.is_dir():
            shutil.copytree(f, work / f.name, ignore=shutil.ignore_patterns(*SKIP_ANY))
        else:
            work.mkdir(parents=True, exist_ok=True); shutil.copy2(f, work / f.name)
    for d in DATA_COPY:
        shutil.copytree(ROOT / d, scratch / d)
    an = ROOT / "data/hass_ripening_db/merged/ripening_times_analysis.csv"
    rows = []
    for folder, script, out, extra in SCORERS:
        args = extra if extra is not None else ["--analysis", str(an)]
        r = subprocess.run([sys.executable, script, *args], cwd=work / folder, capture_output=True, text=True)
        if r.returncode != 0:
            rows.append((folder, script, "FAILED", r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "")); continue
        new = json.loads((work / folder / out).read_text(encoding="utf-8"))
        old = json.loads((M / folder / out).read_text(encoding="utf-8"))
        for k in ("analysis_csv",):          # absolute path differs by design
            new.pop(k, None); old.pop(k, None)
        diff = same(new, old)
        rows.append((folder, script, "REPRODUCED" if not diff else f"DIFFERS ({len(diff)})", "; ".join(diff[:3])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default="D:/hass_repro")
    a = ap.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    scratch = Path(a.scratch) / stamp
    scratch.mkdir(parents=True, exist_ok=False)
    h, fz, rr = check_hashes(), check_frozen(), rerun(scratch)
    lines = ["# Reproduction check (Hass blind tests)", "",
             f"AI-written (Claude). Generated by `scripts/reproduce_hass_tests.py` at {stamp}. Scratch copy: `{scratch}`.", "",
             "## 1. Preregistration hashes", "", "| folder | hash file | file | status | matching form |", "|---|---|---|---|---|"]
    lines += [f"| {a_} | {b} | {c} | {d} | {e} |" for a_, b, c, d, e in h]
    lines += ["", "## 2. Frozen predictions (hash recorded at freeze time)", "", "| folder | file | status |", "|---|---|---|"]
    lines += [f"| {a_} | {b} | {c} |" for a_, b, c in fz]
    lines += ["", "## 3. Scorers rerun from committed inputs", "", "| folder | scorer | status | first differences |", "|---|---|---|---|"]
    lines += [f"| {a_} | {b} | {c} | {d} |" for a_, b, c, d in rr]
    lines += ["", "A CHANGED hash means the file was edited after hashing. The git history says when and why; corrections are "
              "logged in each folder's deviations file and README. Holdout 1 was scored with `score_holdout_v2.py` "
              "(amendment 1), so the original `score_holdout.py` result is superseded."]
    (ROOT / "reports" / "reproduction_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
