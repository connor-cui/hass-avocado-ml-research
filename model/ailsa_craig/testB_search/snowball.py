"""Test-B search: snowballing, one round each way (protocol S6) (AI-written, Claude, 2026-12-11).
Adapted from the Micro-Tom arm's `inventory_snowball.py`.

Backward: references of each seed (Europe PMC /references by PMID; Crossref `reference` otherwise).
Forward: works citing each seed (Europe PMC /citations by PMID). Bibliographic fields only; no abstracts.
Seeds: DOIs of the NEW candidates whose design-screen verdict is eligible or unclear.
Writes raw/S6_back.csv and raw/S6_fwd.csv in the search-CSV format.

Run from the repository root:
  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/snowball.py DOI [DOI ...]
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EPMC, FIELDS, OUTDIR, RAW, get_json  # noqa: E402


def pmid_for(doi: str) -> str:
    js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
        {"query": f'DOI:"{doi}"', "format": "json", "resultType": "lite"}))
    return next((r.get("pmid", "") for r in js.get("resultList", {}).get("result", []) if r.get("pmid")), "")


def epmc_links(pmid: str, kind: str, tag: str, seed: str) -> list[dict]:
    rows, page = [], 1
    key, sub = ("referenceList", "reference") if kind == "references" else ("citationList", "citation")
    while True:
        js = get_json(f"{EPMC}/MED/{pmid}/{kind}?" + urllib.parse.urlencode(
            {"format": "json", "pageSize": 1000, "page": page}))
        items = (js.get(key) or {}).get(sub, [])
        for r in items:
            rows.append({"source_query": f"{tag}:{seed}", "doi": (r.get("doi") or "").lower(),
                         "pmid": r.get("id", "") if r.get("source") == "MED" else "", "pmcid": "", "openalex": "",
                         "title": r.get("title", ""), "authors": r.get("authorString", ""),
                         "journal": r.get("journalAbbreviation", "") or r.get("journalTitle", ""),
                         "year": r.get("pubYear", ""), "type": "", "open_access": ""})
        if len(items) < 1000:
            return rows
        page += 1


def crossref_refs(doi: str, tag: str) -> list[dict]:
    js = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    rows = []
    for r in js.get("message", {}).get("reference", []) or []:
        title = r.get("article-title") or r.get("volume-title") or (r.get("unstructured", "") or "")[:200]
        rows.append({"source_query": f"{tag}:{doi}", "doi": (r.get("DOI") or "").lower(), "pmid": "", "pmcid": "",
                     "openalex": "", "title": title, "authors": r.get("author", ""),
                     "journal": r.get("journal-title", ""), "year": r.get("year", ""), "type": "",
                     "open_access": ""})
    return rows


def main(seeds: list[str]) -> None:
    back, fwd = [], []
    for doi in seeds:
        pmid = pmid_for(doi)
        if pmid:
            b = epmc_links(pmid, "references", "S6back", doi)
            back += b if b else crossref_refs(doi, "S6back")
            fwd += epmc_links(pmid, "citations", "S6fwd", doi)
        else:
            back += crossref_refs(doi, "S6back")
        print(f"{doi}: pmid={pmid or '-'} back={len(back)} fwd={len(fwd)}", flush=True)
    for name, rows in (("S6_back.csv", back), ("S6_fwd.csv", fwd)):
        with open(os.path.join(RAW, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
    path = os.path.join(OUTDIR, "search_log.csv")
    log = list(csv.DictReader(open(path, encoding="utf-8")))
    when = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    log += [{"tag": "S6back", "source": "Europe PMC references / Crossref reference", "query": "seeds: " + " ".join(seeds),
             "run_utc": when, "records": len(back)},
            {"tag": "S6fwd", "source": "Europe PMC citations", "query": "seeds: " + " ".join(seeds),
             "run_utc": when, "records": len(fwd)}]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tag", "source", "query", "run_utc", "records"])
        w.writeheader()
        w.writerows(log)
    print(f"backward records: {len(back)}; forward records: {len(fwd)}")


if __name__ == "__main__":
    main(sys.argv[1:])
