"""Dry-run manifest for a public release of the Ailsa Craig work (2026-12-08; default-deny revision after critique).

AI-written (Claude). Writes lists; copies, publishes or deletes nothing. A public release needs the student's
explicit OK and the personal-data scrub listed in manifest_personal_data.txt.
Rules (default deny):
  * scope: Ailsa Craig code, docs, tests, results, digitised data (prefix list below); nothing Hass;
  * never: PDFs, archives (.zip etc.), publisher article files (.html/.xml), supplementary spreadsheets under
    source_figures/, the whole data/experimental/ailsa_craig/source_figures/ folder, the test-A lock file,
    superseded pre_bugfix outputs;
  * images under data/experimental/ailsa_craig/ only if their exact path is listed for a source whose licence is
    "CC BY" in source_licences.csv (overlays copy publisher artwork; CC BY allows reuse with attribution);
  * generated model figures under results/ are included.
Outputs: results/ailsa_craig_release/manifest_{include,exclude,personal_data}.txt
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INCLUDE_PREFIX = ("model/ailsa_craig/", "docs/ailsa_craig_", "docs/protocol_versions/testA/",
                  "docs/protocol_versions/testB/", "tests/test_ailsa_craig_", "results/ailsa_craig_fit/",
                  "results/ailsa_craig_testA/", "data/experimental/ailsa_craig/", "scripts/ailsa_craig/",
                  "reports/Ailsa Craig ", "research_notes/Ailsa Craig ", "requirements.txt", "scripts/setup.ps1",
                  "model/ethylene_model_core.py")
IMG = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".gif", ".bmp")
NEVER_EXT = (".pdf", ".zip", ".7z", ".gz", ".tar", ".rar", ".html", ".htm", ".xml", ".docx", ".doc")
PERSONAL = re.compile(r"Connor|cslha|David Cui|noreply@|@gmail|@users\.noreply", re.I)


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    lic = pd.read_csv(ROOT / "data/experimental/ailsa_craig/source_licences.csv")
    ok_imgs = set()
    for s in lic.loc[lic["Licence"] == "CC BY", "Figure images in git"].dropna():
        if s != "none":
            ok_imgs.update(s.split(";"))
    inc, exc = [], []
    for f in files:
        low = f.lower()
        if not f.startswith(INCLUDE_PREFIX):
            continue
        why = None
        if "hass" in low:
            why = "Hass work, out of scope"
        elif low.endswith(NEVER_EXT):
            why = "PDF / archive / publisher article file"
        elif "/source_figures/" in f:
            why = "publisher source material (figures, supplements)"
        elif "/pre_bugfix/" in low:
            why = "superseded output"
        elif low.endswith("scored.lock"):
            why = "test-A lock token"
        elif f.startswith("data/experimental/ailsa_craig/") and low.endswith(IMG) and f not in ok_imgs:
            why = "image not cleared as CC BY (default deny)"
        (exc.append((f, why)) if why else inc.append(f))
    personal = []
    for f in inc:
        try:
            txt = (ROOT / f).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        hits = sorted({m.group(0) for m in PERSONAL.finditer(txt)})
        if hits:
            personal.append(f"{f}\t{', '.join(hits)}")
    out = ROOT / "results" / "ailsa_craig_release"
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest_include.txt").write_text("\n".join(inc) + "\n", encoding="utf-8")
    (out / "manifest_exclude.txt").write_text("\n".join(f"{f}\t{r}" for f, r in exc) + "\n", encoding="utf-8")
    (out / "manifest_personal_data.txt").write_text(
        "Files in the include list that contain a name, username or email (scrub before any release):\n"
        + "\n".join(personal) + "\n", encoding="utf-8")
    print(f"include {len(inc)}; exclude {len(exc)}; included files needing a personal-data scrub: {len(personal)}")
    for r in sorted({r for _, r in exc}):
        print(f"  excluded ({r}): {sum(1 for _, x in exc if x == r)}")


if __name__ == "__main__":
    main()
