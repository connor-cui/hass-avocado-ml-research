"""Test-B search: record screen of records without open full text (protocol section 5.2)
(AI-written, Claude, 2026-12-11). Adapted from the Micro-Tom arm's `inventory_record_screen.py`, with its R3b fix.

Adds `final_route` and `screen_reason` to screening.csv:
- non-title_screen routes keep their route;
- title_screen rows: S1/S2 records -> design_screen_record; R2: title names no fruit/quality/ethylene term and not
  tomato -> exclude_R2_title; R3: abstract (Europe PMC, else Crossref) held IN MEMORY ONLY for one flag (Ailsa Craig
  named) -> design_screen_record or exclude_R3_closed; R3b: no abstract or fetch failed after retry, and the title
  names tomato and a fruit term -> design_screen_record (never read as "no").
The abstract text is never printed or saved; only the yes/no/no_abstract/fetch_failed flag is kept.

Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/record_screen.py
"""
from __future__ import annotations

import csv
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import AC_RE, EPMC, OUTDIR, get_json, normalise  # noqa: E402

PATH = os.path.join(OUTDIR, "screening.csv")
FRUIT = re.compile(r"fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|climacteric|harvest|colou?r|soften|"
                   r"chill|1-MCP|methylcyclopropene|carotenoid|lycopene|ailsa|\bACC\b|\bACS|\bACO|quality|"
                   r"flavou?r|aroma|volatile|pigment|pectin|antioxidant|phenolic|firmness|texture|sugar|locul|"
                   r"pericarp|never[\s\-]ripe|\bRIN\b|\bNOR\b|\bSl[A-Z]", re.I)
TOMATO = re.compile(r"tomato|lycopersic", re.I)
FRUIT_CORE = re.compile(r"fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|climacteric|harvest|soften|"
                        r"chill|1-MCP|methylcyclopropene|carotenoid|lycopene|colou?r|firmness|quality", re.I)
FETCH_FAILED: list[str] = []


def fetch(url: str) -> dict:
    try:
        return get_json(url, tries=3, wait=4, timeout=90)       # 90 s wall-clock deadline per try
    except Exception:
        FETCH_FAILED.append(url)
        return {"_failed": True}


PREFLAG: dict[str, str] = {}
BATCHED: set[str] = set()
FLAGFILE = os.path.join(OUTDIR, "record_screen_ac_flags.json")   # yes/no/no_abstract flags only, never text


def batch_epmc_flags(dois: list[str]) -> None:
    """Batched Europe PMC 'core' lookups (25 DOIs per OR-query). The abstract is held in memory only; only the
    yes/no flag 'names Ailsa Craig' is kept. DOIs without an abstract in Europe PMC are left for the single path."""
    import json
    import time
    from common import save_json
    if os.path.exists(FLAGFILE):
        PREFLAG.update(json.load(open(FLAGFILE, encoding="utf-8")))
    dois = [d for d in dois if d not in PREFLAG]
    for i in range(0, len(dois), 25):
        ch = dois[i:i + 25]
        js = fetch(f"{EPMC}/search?" + urllib.parse.urlencode(
            {"query": " OR ".join(f'DOI:"{d}"' for d in ch), "format": "json", "resultType": "core",
             "pageSize": 100}))
        for x in js.get("resultList", {}).get("result", []):
            d, text = (x.get("doi") or "").lower(), x.get("abstractText") or ""
            if d in ch and text:
                PREFLAG[d] = "yes" if AC_RE.search(normalise(text)) else PREFLAG.get(d, "no")
            del text
        if not js.get("_failed"):
            BATCHED.update(ch)
        save_json(FLAGFILE, PREFLAG)
        print(f"  {time.strftime('%H:%M:%S')} abstract batch {i // 25 + 1}/{(len(dois) + 24) // 25}", flush=True)


def abstract_names_ac(row: dict) -> str:
    if row.get("doi") and row["doi"].lower() in PREFLAG:
        return PREFLAG[row["doi"].lower()]
    q = f'DOI:"{row["doi"]}"' if row.get("doi") else (f"EXT_ID:{row['pmid']} AND SRC:MED" if row.get("pmid") else "")
    text, failed = "", False
    if q and not (row.get("doi") and row["doi"].lower() in BATCHED):   # batch already asked Europe PMC
        js = fetch(f"{EPMC}/search?" + urllib.parse.urlencode({"query": q, "format": "json", "resultType": "core"}))
        failed |= bool(js.get("_failed"))
        text = " ".join(x.get("abstractText", "") or "" for x in js.get("resultList", {}).get("result", []))
    if not text and row.get("doi"):
        js = fetch("https://api.crossref.org/works/" + urllib.parse.quote(row["doi"]))
        failed |= bool(js.get("_failed"))
        text = js.get("message", {}).get("abstract", "") or ""
    if not text:
        return "fetch_failed" if failed else "no_abstract"
    flag = "yes" if AC_RE.search(normalise(text)) else "no"
    del text                                                     # nothing is kept
    if row.get("doi"):
        PREFLAG[row["doi"].lower()] = flag
    return flag


def main() -> None:
    rows = list(csv.DictReader(open(PATH, encoding="utf-8")))
    need = sorted({r["doi"].lower() for r in rows if r["route"] == "title_screen" and r.get("doi")
                   and not ({s.split(":")[0] for s in r["sources"].split(";")} & {"S1", "S2"})
                   and (FRUIT.search(normalise(r.get("title") or "")) or TOMATO.search(r.get("title") or ""))
                   and not AC_RE.search(normalise(r.get("title") or ""))})
    print(f"{len(need)} records need an abstract flag; batched Europe PMC first", flush=True)
    batch_epmc_flags(need)
    fields = list(rows[0].keys()) + [c for c in ("final_route", "screen_reason") if c not in rows[0]]
    counts: dict[str, int] = {}
    import time
    for i, r in enumerate(rows, 1):
        if i % 25 == 0:
            print(f"  {time.strftime('%H:%M:%S')} {i}/{len(rows)} records", flush=True)
            from common import save_json
            save_json(FLAGFILE, PREFLAG)
        route, title = r["route"], normalise(r.get("title") or "")
        if route != "title_screen":
            r["final_route"] = route
            r["screen_reason"] = {
                "already_inventoried": f"R0: already in the project ({r['known_key']})",
                "design_screen": "open full text flags Ailsa Craig, ethylene assay and postharvest/detached wording",
                "exclude_X1_programmatic": "open full text flags Ailsa Craig and ethylene but has no postharvest or "
                                           "detached wording anywhere (X1)",
                "exclude_no_design": "open full text lacks the Ailsa Craig or ethylene flag",
                "exclude_R1_title": "R1: S4/S6-only record; title names neither tomato nor a fruit/ripening/"
                                    "quality/ethylene term"}.get(route, "")
        else:
            srcs = {s.split(":")[0] for s in r["sources"].split(";")}
            if srcs & {"S1", "S2"}:
                r["final_route"], r["screen_reason"] = "design_screen_record", "S1/S2 query match, no open full text"
            elif not FRUIT.search(title) and not TOMATO.search(title):
                r["final_route"], r["screen_reason"] = "exclude_R2_title", "R2: title names no fruit/quality/ethylene term"
            else:
                m = "yes" if AC_RE.search(title) else abstract_names_ac(r)
                if m == "yes":
                    r["final_route"], r["screen_reason"] = "design_screen_record", "R3: Ailsa Craig named in title/abstract"
                elif m in ("no_abstract", "fetch_failed") and TOMATO.search(title) and FRUIT_CORE.search(title):
                    r["final_route"] = "design_screen_record"
                    r["screen_reason"] = f"R3b: {m}; tomato-fruit title, cultivar not judgeable"
                else:
                    r["final_route"] = "exclude_R3_closed"
                    r["screen_reason"] = f"R3: no open full text; Ailsa Craig not in title/abstract ({m})"
        counts[r["final_route"]] = counts.get(r["final_route"], 0) + 1
    with open(PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(counts)
    print("abstract fetches failed after retry:", len(FETCH_FAILED))


if __name__ == "__main__":
    main()
