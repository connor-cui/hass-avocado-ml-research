"""Phase 1 snowballing, one round each way (search protocol S6) (AI-written, Claude, 2026-12-08).

Backward: references of each seed paper (Europe PMC /references by PMID; Crossref `reference` DOIs otherwise).
Forward: papers citing each seed (Europe PMC /citations by PMID). OpenAlex was unavailable (rate-limited), so it is
not used. Bibliographic fields only; no abstracts. Seeds are given as DOIs on the command line (the A, A- and B
rows of the inventory). Writes results/inventory/raw/S6_back.csv and S6_fwd.csv in the search-CSV format.

Run:  python -I micro_tom/inventory_snowball.py [--suffix=_2] DOI [DOI ...]
(2026-12-10: second run with --suffix=_2 from the A/A-/B papers that were not seeds in the first run.)
"""
from __future__ import annotations

import csv
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I does not add the script folder
from inventory_search import FIELDS, OUT, get_json  # noqa: E402

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def pmid_for(doi: str) -> str:
    js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
        {"query": f'DOI:"{doi}"', "format": "json", "resultType": "lite"}))
    res = js.get("resultList", {}).get("result", [])
    return next((r.get("pmid", "") for r in res if r.get("pmid")), "")


def epmc_links(pmid: str, kind: str, tag: str, seed: str) -> list[dict]:
    rows, page = [], 1
    while True:
        js = get_json(f"{EPMC}/MED/{pmid}/{kind}?" + urllib.parse.urlencode(
            {"format": "json", "pageSize": 1000, "page": page}))
        key = "referenceList" if kind == "references" else "citationList"
        sub = "reference" if kind == "references" else "citation"
        items = (js.get(key) or {}).get(sub, [])
        for r in items:
            rows.append({"source_query": f"{tag}:{seed}", "doi": (r.get("doi") or "").lower(),
                         "pmid": r.get("id", "") if r.get("source") == "MED" else "", "pmcid": "",
                         "openalex": "", "title": r.get("title", ""), "authors": r.get("authorString", ""),
                         "journal": r.get("journalAbbreviation", "") or r.get("journalTitle", ""),
                         "year": r.get("pubYear", ""), "type": "", "open_access": ""})
        if len(items) < 1000:
            return rows
        page += 1


def crossref_refs(doi: str, tag: str) -> list[dict]:
    js = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    rows = []
    for r in js.get("message", {}).get("reference", []) or []:
        title = r.get("article-title") or r.get("volume-title") or r.get("unstructured", "")[:200]
        rows.append({"source_query": f"{tag}:{doi}", "doi": (r.get("DOI") or "").lower(), "pmid": "", "pmcid": "",
                     "openalex": "", "title": title, "authors": r.get("author", ""),
                     "journal": r.get("journal-title", ""), "year": r.get("year", ""), "type": "",
                     "open_access": ""})
    return rows


def main(seeds: list[str], suffix: str = "") -> None:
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
    for name, rows in ((f"S6_back{suffix}.csv", back), (f"S6_fwd{suffix}.csv", fwd)):
        with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
    print(f"backward records: {len(back)}; forward records: {len(fwd)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    sfx = ""
    if args and args[0].startswith("--suffix="):
        sfx, args = args[0].split("=", 1)[1], args[1:]
    main(args, sfx)
