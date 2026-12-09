"""Phase 1 documented search for Micro-Tom ethylene datasets (AI-written, Claude, 2026-12-08).

Implements sources S1-S4 of `docs/micro-tom_search_protocol.md`. It requests BIBLIOGRAPHIC FIELDS ONLY:
Europe PMC with resultType=lite (no abstract), OpenAlex with an explicit `select` that omits the abstract,
Crossref with `select` that omits the abstract. Writes one CSV per source plus a yield log; prints yields only.

Run:  python -I micro_tom/inventory_search.py   (from cultivar_models/micro-tom)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                  # cultivar_models/micro-tom
OUT = os.path.join(ROOT, "results", "inventory", "raw")
UA = {"User-Agent": "research-inventory-script/1.0"}          # generic client name (no personal data)

EPMC_Q = {
    "S1": '("Micro-Tom" OR "MicroTom" OR "Micro Tom") AND ethylene AND (fruit OR ripening) AND (postharvest OR '
          '"post-harvest" OR storage OR stored OR "after harvest" OR detached OR harvested) AND PUB_YEAR:[1995 TO 2026]',
    "S2": 'TITLE_ABS:("Micro-Tom" OR "MicroTom" OR "Micro Tom") AND TITLE_ABS:(ethylene OR ripening) '
          'AND PUB_YEAR:[1995 TO 2026]',
}
OPENALEX_Q = {"S3a": "Micro-Tom ethylene", "S3b": "MicroTom ethylene ripening"}
CROSSREF_Q = {"S4": "Micro-Tom tomato ethylene postharvest storage ripening"}
FIELDS = ["source_query", "doi", "pmid", "pmcid", "openalex", "title", "authors", "journal", "year", "type",
          "open_access"]


def get_json(url: str, tries: int = 8) -> dict:
    """GET with retries. OpenAlex rate-limits anonymous search (HTTP 401/429 with retryAfter); no API key is used,
    because getting one needs the user's email (an account action that needs the student's OK)."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception:                                      # rate limit or network hiccup: back off, retry
            if k == tries - 1:
                raise
            time.sleep(12 * (k + 1))
    return {}


def europepmc(tag: str, query: str) -> list[dict]:
    rows, cursor = [], "*"
    while True:
        url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": query, "format": "json", "resultType": "lite", "pageSize": 1000, "cursorMark": cursor}))
        js = get_json(url)
        for r in js.get("resultList", {}).get("result", []):
            rows.append({"source_query": tag, "doi": (r.get("doi") or "").lower(), "pmid": r.get("pmid", ""),
                         "pmcid": r.get("pmcid", ""), "openalex": "", "title": r.get("title", ""),
                         "authors": r.get("authorString", ""), "journal": r.get("journalTitle", ""),
                         "year": r.get("pubYear", ""), "type": r.get("pubType", ""),
                         "open_access": r.get("isOpenAccess", "")})
        nxt = js.get("nextCursorMark")
        if not nxt or nxt == cursor or not js.get("resultList", {}).get("result"):
            return rows
        cursor = nxt


def openalex(tag: str, query: str) -> list[dict]:
    rows, cursor = [], "*"
    sel = "id,doi,title,publication_year,authorships,primary_location,open_access,type"
    while cursor:
        url = ("https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"search": query, "filter": "publication_year:1995-2026", "per-page": 100, "cursor": cursor,
             "select": sel}))
        js = get_json(url)
        for w in js.get("results", []):
            src = ((w.get("primary_location") or {}).get("source") or {})
            rows.append({"source_query": tag, "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                         "pmid": "", "pmcid": "", "openalex": w.get("id", ""), "title": w.get("title") or "",
                         "authors": "; ".join((a.get("author") or {}).get("display_name", "")
                                              for a in (w.get("authorships") or [])),
                         "journal": src.get("display_name", ""), "year": w.get("publication_year", ""),
                         "type": w.get("type", ""), "open_access": (w.get("open_access") or {}).get("is_oa", "")})
        cursor = js.get("meta", {}).get("next_cursor")
        if not js.get("results"):
            break
    return rows


def crossref(tag: str, query: str, n: int = 200) -> list[dict]:
    url = ("https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query.bibliographic": query, "rows": n, "select": "DOI,title,author,container-title,issued,type"}))
    rows = []
    for w in get_json(url).get("message", {}).get("items", []):
        rows.append({"source_query": tag, "doi": w.get("DOI", "").lower(), "pmid": "", "pmcid": "", "openalex": "",
                     "title": (w.get("title") or [""])[0],
                     "authors": "; ".join(f"{a.get('given', '')} {a.get('family', '')}".strip()
                                          for a in w.get("author", [])),
                     "journal": (w.get("container-title") or [""])[0],
                     "year": ((w.get("issued") or {}).get("date-parts") or [[""]])[0][0], "type": w.get("type", ""),
                     "open_access": ""})
    return rows


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    log = []
    jobs = ([(t, "Europe PMC REST (lite)", q, europepmc) for t, q in EPMC_Q.items()]
            + [(t, "OpenAlex API", q, openalex) for t, q in OPENALEX_Q.items()]
            + [(t, "Crossref REST (top 200 by relevance)", q, crossref) for t, q in CROSSREF_Q.items()])
    for tag, src, q, fn in jobs:
        when = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        try:
            rows = fn(tag, q)
        except Exception as exc:                       # best effort: record the failure as a search gap
            log.append({"tag": tag, "source": src, "query": q, "run_utc": when, "records": f"FAILED: {exc}"})
            print(f"{tag}: FAILED ({exc})")
            continue
        with open(os.path.join(OUT, f"{tag}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        log.append({"tag": tag, "source": src, "query": q, "run_utc": when, "records": len(rows)})
        print(f"{tag}: {len(rows)} records")
    path = os.path.join(ROOT, "data", "micro-tom_search_log.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tag", "source", "query", "run_utc", "records"])
        w.writeheader()
        w.writerows(log)


if __name__ == "__main__":
    main()
