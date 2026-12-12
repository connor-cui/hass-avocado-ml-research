"""Test-B search: manual design screen record (protocol sections 5.3 and 6) (AI-written, Claude, 2026-12-11).

The design facts below were read by the search session from script-extracted Methods text only
(`methods_extract.py`: heading verified, outcome sentences dropped unseen, no captions, no Results). They are
DESIGN FACTS ONLY: no ethylene value, peak, curve shape or treatment effect is recorded. Papers without an open
full text are listed with "not read (needs paywalled access)" and verdict "unclear".

Rule verdicts: pass / fail / unclear (X7: "n/a (no extraction)"). Paper verdict: eligible (all pass), unclear
(none fail, >= 1 unclear), ineligible (any fail).

Writes results/ailsa_craig_testB_search/design_screen.csv.
Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/design_facts.py
"""
from __future__ import annotations

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR  # noqa: E402

COLS = ["key", "doi", "pmcid", "year", "title", "journal", "screened_from", "institute_of_measurement",
        "institute_key", "country", "last_author", "corresponding_authors", "detached", "untreated_wt_ac_arm",
        "enclosure", "storage_temp_C", "time_origin", "n_time_points", "units", "open_access", "licence",
        "X1", "X2", "X3", "X5", "X6", "X7", "verdict", "reason", "exposure", "notes"]

# One dict per screened paper; filled in by hand from the Methods extracts (design facts only).
FACTS: list[dict] = []


def verdict(f: dict) -> str:
    rules = [f[k] for k in ("X1", "X2", "X3", "X5", "X6")]
    if "fail" in rules:
        return "ineligible"
    return "unclear" if "unclear" in rules else "eligible"


def main() -> None:
    rows = []
    for f in FACTS:
        r = {c: f.get(c, "") for c in COLS}
        r["X7"] = r["X7"] or "n/a (no extraction)"
        r["verdict"] = verdict(r)
        r["exposure"] = r["exposure"] or "not exposed"
        rows.append(r)
    with open(os.path.join(OUTDIR, "design_screen.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "papers screened:", dict(Counter(r["verdict"] for r in rows)))


if __name__ == "__main__":
    main()
