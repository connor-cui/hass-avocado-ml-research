"""Rank the test-B papers that need access, by title only (AI-written, Claude, 2026-12-12).

Input: results/ailsa_craig_testB_search/needs_access.csv (bibliographic fields, no values).
Keeps only papers in labs not yet exposed, then assigns a priority from title words alone, using a rule written
before the ranking was looked at:
  A: title names ethylene (or C2H4) AND a postharvest/storage/detached-fruit word
  B: title names ethylene, climacteric or ripening (but not A)
  C: everything else
Within a priority, newer papers first. Writes results/ailsa_craig_testB_search/access_shortlist.csv and prints counts.

Run from the repository root:  python -I model/ailsa_craig/testB_search/prioritise_access.py
"""
from __future__ import annotations

import csv
import os
import re
from collections import Counter

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "results", "ailsa_craig_testB_search", "needs_access.csv")
OUT = os.path.join(ROOT, "results", "ailsa_craig_testB_search", "access_shortlist.csv")

ETH = re.compile(r"ethylene|C2H4|\bACC\b|1-aminocyclopropane", re.I)
POST = re.compile(r"post-?harvest|storage|stored|shelf|after harvest|detached|harvested|"
                  r"1-MCP|methylcyclopropene|room temperature|temperature", re.I)
RIPE = re.compile(r"climacteric|ripen", re.I)


def priority(title: str) -> str:
    if ETH.search(title) and POST.search(title):
        return "A"
    if ETH.search(title) or RIPE.search(title):
        return "B"
    return "C"


def main() -> None:
    with open(SRC, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["lab_exposure_primary"].strip() == "not exposed"]
    for r in rows:
        r["priority"] = priority(r["title"])
    rows.sort(key=lambda r: (r["priority"], -int(r["year"] or 0)))
    fields = ["priority", "key", "doi", "year", "title", "access", "cluster_primary"]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("unexposed-lab papers:", len(rows))
    print("by priority:", dict(sorted(Counter(r["priority"] for r in rows).items())))
    print("distinct clusters in A:", len({r["cluster_primary"] for r in rows if r["priority"] == "A"}))
    print("A by access route:", dict(Counter(r["access"].split(":")[0].split("(")[0].strip()
                                            for r in rows if r["priority"] == "A")))


if __name__ == "__main__":
    main()
