"""Test-B search step 2: list papers already in the project ("already inventoried") (AI-written, Claude, 2026-12-11).

Implements section 2 of `docs/ailsa_craig_testB_search_protocol.md`. Reads ONLY bibliographic columns:
`Ailsa_Craig_Integrated.csv` (Reference, Source URL, Dataset ID prefix), DOIs matched in the first 1,500 characters
of each `reviews/*.md` (held in memory, only the DOI kept: coordinator rule 3 of 2026-12-11 forbids reading these
files, whose first lines can hold digitised values) and `duplicates.csv` (Dataset ID and Duplicate of only). It
prints keys and DOIs only. Titles come from Crossref (bibliographic fields; no abstract).

Exposure status (coordinator rules of 2026-12-11, protocol section 1): every already-inventoried paper is
**exposed** (values digitised or seen), except MUR93, which is **cleared** (admissible: paywalled, not digitised,
no value or curve wording in its review). HU23 (Dryad data), YOK09/YOK09S, LIS18 and LIL17 are exposed by name.
KEV07 is not digitised but has a review file whose content this search may not read: treated as exposed (cautious).

Writes results/ailsa_craig_testB_search/already_inventoried.csv.
Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/known_inventory.py
"""
from __future__ import annotations

import csv
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, OUTDIR, crossref_meta  # noqa: E402

AC = os.path.join(ROOT, "data", "experimental", "ailsa_craig")
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s,;\]]+")
# Papers whose review header has no DOI, or whose DOI regex truncates (checked by hand from the header line).
MANUAL = {
    "MUR93": ("10.1016/0925-5214(93)90035-2", ""),
    "LUE10": ("", "Luengwilai & Beckles 2010, J Stored Prod Postharvest Res 1:1-8 (JSPPR, no DOI)"),
    "YOK09S": ("10.1093/jxb/erp185", "supplementary figure of YOK09"),
}
# Workbook dataset IDs in duplicates.csv that point to papers already keyed in the project.
DUP_MAP = {"CHE22": "CHH22", "OTHER": "LI20"}


CLEARED = {"MUR93"}
EXPOSED_WHY = {"HU23": "Dryad data seen; coordinator 2026-12-11", "YOK09": "coordinator 2026-12-11",
               "YOK09S": "supplement; coordinator 2026-12-11", "LIS18": "coordinator 2026-12-11",
               "LIL17": "its review holds an ethylene value; coordinator 2026-12-11",
               "KEV07": "cautious: review file exists, not digitised, content not checked"}


def clean(doi: str) -> str:
    doi = doi.strip().rstrip(".").lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)


def main() -> None:
    papers: dict[str, dict] = {}

    def add(key: str, doi: str, where: str, citation: str = "") -> None:
        p = papers.setdefault(key, {"key": key, "doi": "", "where": set(), "citation": ""})
        if doi and not p["doi"]:
            p["doi"] = clean(doi)
        p["where"].add(where)
        if citation and not p["citation"]:
            p["citation"] = citation

    with open(os.path.join(AC, "Ailsa_Craig_Integrated.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = r["Dataset ID"].split("-")[0]
            url = r["Source URL"] or ""
            m = DOI_RE.search(url)
            add(key, m.group(0) if m else "", "Ailsa_Craig_Integrated.csv", r["Reference"][:120])
    for path in sorted(glob.glob(os.path.join(AC, "reviews", "*.md"))):
        key = os.path.splitext(os.path.basename(path))[0]
        head = open(path, encoding="utf-8").read()[:1500]       # held in memory; only DOIs are kept, never printed
        dois = [d for d in DOI_RE.findall(head) if not d.startswith(("10.17632", "10.5061"))]   # skip data DOIs
        del head
        add(key, dois[0] if dois else "", "reviews/" + os.path.basename(path))
    with open(os.path.join(AC, "duplicates.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for ds in (r["Dataset ID"], r["Duplicate of"]):
                pre = ds.split("-")[0]
                add(DUP_MAP.get(pre, pre), "", "duplicates.csv")
    for k, (doi, note) in MANUAL.items():
        if k in papers:
            papers[k]["doi"] = doi or papers[k]["doi"]
            if note:
                papers[k]["citation"] = papers[k]["citation"] or note
    rows = []
    for k, p in sorted(papers.items()):
        title, year = "", ""
        if p["doi"]:
            meta = crossref_meta(p["doi"])
            title, year = meta.get("title", ""), meta.get("year", "")
        exp = ("cleared (admissible; coordinator 2026-12-11)" if k in CLEARED else
               "exposed (" + EXPOSED_WHY.get(k, "values digitised or seen in the project") + ")")
        rows.append({"key": k, "doi": p["doi"], "year": year, "title": title, "citation": p["citation"],
                     "listed_in": "; ".join(sorted(p["where"])), "exposure": exp})
    out = os.path.join(OUTDIR, "already_inventoried.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} already-inventoried papers; without DOI: {[r['key'] for r in rows if not r['doi']]}; "
          f"without Crossref title: {[r['key'] for r in rows if r['doi'] and not r['title']]}")


if __name__ == "__main__":
    main()
