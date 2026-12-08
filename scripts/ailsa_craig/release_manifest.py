"""Dry-run manifest for a public release of the Ailsa Craig work (2026-12-08). Writes a list; copies nothing.

AI-written (Claude). Includes the Ailsa Craig code, docs, tests, results and digitised data; excludes publisher
figure images whose source is not CC BY (data/experimental/ailsa_craig/source_licences.csv), everything Hass,
virtual environments, scratch/tmp folders and any PDF. A public release needs the student's explicit OK.
Output: results/ailsa_craig_release/manifest_{include,exclude}.txt and a summary printed to the console.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INCLUDE_PREFIX = ("model/ailsa_craig/", "docs/ailsa_craig_", "docs/protocol_versions/testA/",
                  "docs/protocol_versions/testB/", "tests/test_ailsa_craig_", "results/ailsa_craig_fit/",
                  "results/ailsa_craig_testA/", "data/experimental/ailsa_craig/", "scripts/ailsa_craig/",
                  "reports/Ailsa Craig ", "research_notes/Ailsa Craig ", "requirements.txt", "scripts/setup.ps1",
                  "model/ethylene_model_core.py")
IMG = (".png", ".jpg", ".jpeg", ".tif", ".tiff")


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    lic = pd.read_csv(ROOT / "data/experimental/ailsa_craig/source_licences.csv")
    bad = set()
    for s in lic.loc[lic["Licence"] != "CC BY", "Figure images in git"].dropna():
        if s != "none":
            bad.update(s.split(";"))
    inc, exc = [], []
    for f in files:
        low = f.lower()
        if not f.startswith(INCLUDE_PREFIX):
            continue
        if "hass" in low or low.endswith(".pdf") or "/pre_bugfix/" in low:
            exc.append((f, "out of scope / PDF / superseded"))
        elif f in bad:
            exc.append((f, "publisher figure, source not CC BY"))
        elif f.startswith("data/experimental/ailsa_craig/") and low.endswith(IMG) and "/source_figures/" in f:
            exc.append((f, "publisher figure crop; include only if its source is CC BY (check by hand)"))
        else:
            inc.append(f)
    out = ROOT / "results" / "ailsa_craig_release"
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest_include.txt").write_text("\n".join(inc) + "\n", encoding="utf-8")
    (out / "manifest_exclude.txt").write_text("\n".join(f"{f}\t{r}" for f, r in exc) + "\n", encoding="utf-8")
    print(f"include {len(inc)} files; exclude {len(exc)} files "
          f"({sum(1 for _, r in exc if 'not CC BY' in r)} non-CC-BY figures)")


if __name__ == "__main__":
    main()
