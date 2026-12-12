"""Test-B search, sources S1-S4 (AI-written, Claude, 2026-12-11).

Adapted from the Micro-Tom arm's `inventory_search.py`. Implements section 3 of
`docs/ailsa_craig_testB_search_protocol.md`. BIBLIOGRAPHIC FIELDS ONLY: Europe PMC resultType=lite (no abstract),
OpenAlex with a `select` that omits the abstract, Crossref with a `select` that omits the abstract. Writes one CSV
per query under results/ailsa_craig_testB_search/raw/ and search_log.csv; prints yields only.

Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/search.py
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EPMC, FIELDS, OUTDIR, RAW, get_json  # noqa: E402

YEARS = "PUB_YEAR:[1980 TO 2026]"
EPMC_Q = {
    "S1": '("Ailsa Craig" OR "Alisa Craig" OR "Ailsa-Craig") AND ethylene AND (fruit OR ripening) AND (postharvest OR '
          '"post-harvest" OR storage OR stored OR "after harvest" OR detached OR harvested OR "shelf life") AND ' + YEARS,
    "S2": 'TITLE_ABS:("Ailsa Craig" OR "Alisa Craig") AND TITLE_ABS:(ethylene OR ripening OR postharvest OR storage '
          'OR fruit) AND ' + YEARS,
}
OPENALEX_Q = {"S3a": "Ailsa Craig ethylene", "S3b": "Ailsa Craig tomato postharvest storage"}
CROSSREF_Q = {"S4a": "Ailsa Craig tomato ethylene postharvest storage ripening",
              "S4b": "Ailsa Craig tomato fruit ethylene production detached"}


def europepmc(tag: str, query: str) -> list[dict]:
    rows, cursor = [], "*"
    while True:
        js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
            {"query": query, "format": "json", "resultType": "lite", "pageSize": 1000, "cursorMark": cursor}))
        res = js.get("resultList", {}).get("result", [])
        for r in res:
            rows.append({"source_query": tag, "doi": (r.get("doi") or "").lower(), "pmid": r.get("pmid", ""),
                         "pmcid": r.get("pmcid", ""), "openalex": "", "title": r.get("title", ""),
                         "authors": r.get("authorString", ""), "journal": r.get("journalTitle", ""),
                         "year": r.get("pubYear", ""), "type": r.get("pubType", ""),
                         "open_access": r.get("isOpenAccess", "")})
        nxt = js.get("nextCursorMark")
        if not nxt or nxt == cursor or not res:
            return rows
        cursor = nxt


def openalex(tag: str, query: str) -> list[dict]:
    """Basic paging (page=1, 2, ...) with a pause: anonymous cursor paging returned HTTP 401 on 2026-12-11."""
    import time
    rows, page = [], 1
    sel = "id,doi,title,publication_year,authorships,primary_location,open_access,type"
    while True:
        js = get_json("https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"search": query, "filter": "publication_year:1980-2026", "per-page": 100, "page": page,
             "select": sel}), tries=8, wait=15)
        for w in js.get("results", []):
            src = ((w.get("primary_location") or {}).get("source") or {})
            rows.append({"source_query": tag, "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                         "pmid": "", "pmcid": "", "openalex": w.get("id", ""), "title": w.get("title") or "",
                         "authors": "; ".join((a.get("author") or {}).get("display_name", "")
                                              for a in (w.get("authorships") or [])),
                         "journal": src.get("display_name", ""), "year": w.get("publication_year", ""),
                         "type": w.get("type", ""), "open_access": (w.get("open_access") or {}).get("is_oa", "")})
        count = js.get("meta", {}).get("count") or 0
        print(f"  {tag}: {len(rows)} of {count}", flush=True)
        if not js.get("results") or len(rows) >= count:
            return rows
        page += 1
        time.sleep(3)


def crossref(tag: str, query: str, n: int = 200) -> list[dict]:
    js = get_json("https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query.bibliographic": query, "rows": n, "select": "DOI,title,author,container-title,issued,type",
         "filter": "from-pub-date:1980-01-01,until-pub-date:2026-12-31"}))
    rows = []
    for w in js.get("message", {}).get("items", []):
        rows.append({"source_query": tag, "doi": w.get("DOI", "").lower(), "pmid": "", "pmcid": "", "openalex": "",
                     "title": (w.get("title") or [""])[0],
                     "authors": "; ".join(f"{a.get('given', '')} {a.get('family', '')}".strip()
                                          for a in w.get("author", [])),
                     "journal": (w.get("container-title") or [""])[0],
                     "year": ((w.get("issued") or {}).get("date-parts") or [[""]])[0][0], "type": w.get("type", ""),
                     "open_access": ""})
    return rows


def main() -> None:
    os.makedirs(RAW, exist_ok=True)
    only = set(sys.argv[1:])                    # optional: re-run named tags only (e.g. after an outage)
    path = os.path.join(OUTDIR, "search_log.csv")
    log = list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []
    jobs = ([(t, "Europe PMC REST (lite)", q, europepmc) for t, q in EPMC_Q.items()]
            + [(t, "OpenAlex API", q, openalex) for t, q in OPENALEX_Q.items()]
            + [(t, "Crossref REST (top 200 by relevance)", q, crossref) for t, q in CROSSREF_Q.items()])
    for tag, src, q, fn in jobs:
        if only and tag not in only:
            continue
        when = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        try:
            rows = fn(tag, q)
        except Exception as exc:
            log.append({"tag": tag, "source": src, "query": q, "run_utc": when, "records": f"FAILED: {exc}"})
            print(f"{tag}: FAILED ({exc})")
            continue
        with open(os.path.join(RAW, f"{tag}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        log.append({"tag": tag, "source": src, "query": q, "run_utc": when, "records": len(rows)})
        print(f"{tag}: {len(rows)} records", flush=True)
        with open(path, "w", newline="", encoding="utf-8") as f:          # log written after every job
            w = csv.DictWriter(f, fieldnames=["tag", "source", "query", "run_utc", "records"])
            w.writeheader()
            w.writerows(log)


if __name__ == "__main__":
    main()
