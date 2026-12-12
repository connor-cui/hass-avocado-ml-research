"""Test-B search: presence check of new candidates in the project's own files (protocol section 2)
(AI-written, Claude, 2026-12-12).

For each candidate (design_screen.csv verdict eligible or unclear) the DOI and a title fragment are searched in
data/, docs/, reports/, research_notes/ and results/ (this search's own outputs excluded). Only file names, the
matched key and yes/no counts are printed; no line of any file is printed.

Clearing check (protocol: "treated as exposed unless a check that reads no value clears it"): for each hit, the
block that holds the mention (the CSV/TSV row, or the Markdown/text paragraph between blank lines, or for JSON the
2,000 characters around the mention) is tested in memory for value or curve wording (numbers with ethylene units,
peak/climacteric/fold/rise/maximum words, day-numbered timing). The block is never printed. A paper is cleared only
if every hit block is free of such wording AND no hit file is a digitised/extracted-data file.

Writes results/ailsa_craig_testB_search/presence_check.csv (key, doi, file, matched, value_words_in_block, status).
Run from the repository root: .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/presence_check.py
"""
from __future__ import annotations

import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR, ROOT  # noqa: E402

DIRS = ["data", "docs", "reports", "research_notes", "results"]
SKIP = re.compile(r"ailsa_craig_testB_search|testB_search_protocol", re.I)
TEXT_EXT = {".md", ".csv", ".tsv", ".txt", ".json", ".ndjson", ".py", ".yaml", ".yml", ".html", ".bib", ".ris"}
MAX_BYTES = 30_000_000
VALUE = re.compile(
    r"\d+(?:\.\d+)?\s*(?:nl|µl|μl|ul|ppm|ppb|pmol|nmol)\b|\bpeak|climacteric|\bfold\b|maxim|\bburst|\brise\b|"
    r"plateau|highest|lowest|\bday\s*\d|\bd\s?\d+\b|\bDAH\b|digitis|digitiz|curve", re.I)
DATA_FILE = re.compile(r"digitis|digitiz|extract|series|values|curves?", re.I)


def blocks(text: str, ext: str, pos: int) -> str:
    if ext in (".csv", ".tsv", ".ndjson"):
        a = text.rfind("\n", 0, pos) + 1
        b = text.find("\n", pos)
        return text[a:b if b >= 0 else len(text)]
    if ext == ".json":
        return text[max(0, pos - 1000):pos + 1000]
    a = text.rfind("\n\n", 0, pos)
    b = text.find("\n\n", pos)
    return text[(a + 2 if a >= 0 else 0):(b if b >= 0 else len(text))]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ds = list(csv.DictReader(open(os.path.join(OUTDIR, "design_screen.csv"), encoding="utf-8")))
    cands = [r for r in ds if r["verdict"] in ("eligible", "unclear")]
    keys = []
    for r in cands:
        pats = []
        if r["doi"]:
            pats.append(r["doi"].lower())
        t = re.sub(r"\s+", " ", r["title"]).strip()
        if len(t) > 20:
            pats.append(t[:40].lower())
        keys.append((r["key"], r["doi"], pats))
    out = []
    for d in DIRS:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                path = os.path.join(dp, f)
                rel = os.path.relpath(path, ROOT).replace("\\", "/")
                ext = os.path.splitext(f)[1].lower()
                if SKIP.search(rel) or ext not in TEXT_EXT or os.path.getsize(path) > MAX_BYTES:
                    continue
                try:
                    text = open(path, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                low = re.sub(r"[ \t]+", " ", text.lower())
                for key, doi, pats in keys:
                    for p in pats:
                        i = low.find(p)
                        if i < 0:
                            continue
                        n_val = 0
                        while i >= 0:
                            n_val += len(VALUE.findall(blocks(low, ext, i)))
                            i = low.find(p, i + 1)
                        out.append({"key": key, "doi": doi, "file": rel, "matched": "doi" if p == doi.lower() else "title",
                                    "value_words_in_block": n_val, "data_file": bool(DATA_FILE.search(f))})
                        break
                del text, low
    status = {}
    for key, doi, _ in keys:
        hits = [o for o in out if o["key"] == key]
        if not hits:
            status[key] = "no prior contact"
        elif all(o["value_words_in_block"] == 0 and not o["data_file"] for o in hits):
            status[key] = "prior contact, cleared (no value or curve wording in any mention block)"
        else:
            status[key] = "prior contact, treated as exposed"
    for o in out:
        o["status"] = status[o["key"]]
    with open(os.path.join(OUTDIR, "presence_check.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["key", "doi", "file", "matched", "value_words_in_block", "data_file", "status"])
        w.writeheader()
        w.writerows(out)
    for key, doi, _ in keys:
        hits = [o for o in out if o["key"] == key]
        print(f"{key} {doi}: {status[key]} | files: {len(hits)} | blocks with value/curve words: "
              f"{sum(o['value_words_in_block'] > 0 for o in hits)} | data files: {sum(o['data_file'] for o in hits)}")


if __name__ == "__main__":
    main()
