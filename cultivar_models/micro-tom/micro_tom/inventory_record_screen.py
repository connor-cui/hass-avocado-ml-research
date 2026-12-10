"""Phase 1 record screen of records without open full text (search protocol section 3.1) (AI-written, Claude, 2026-12-10).

Reads data/micro-tom_screening.csv (written by inventory_screen.py) and adds two columns, `final_route` and
`screen_reason`, applying written rules fixed before any design-screen result was seen:

- design_screen rows (open full text flags Micro-Tom + ethylene + postharvest terms) -> "design_screen".
- exclude_no_design / exclude_R1_title rows keep their route.
- title_screen rows (no open full text):
  * S1/S2 records (query already required Micro-Tom and ethylene) -> "design_screen_record".
  * R2: other records whose title names no fruit, ripening, quality or ethylene term -> "exclude_R2_title"
    (title clearly not about tomato fruit).
  * R3: the abstract (Europe PMC, else Crossref) is fetched into memory only; if neither title nor abstract names
    Micro-Tom the record is "exclude_R3_closed" (Micro-Tom use not verifiable without full text: a recorded gap),
    otherwise "design_screen_record". Abstract text is never written or printed; only the yes/no flag is kept.

Run from cultivar_models/micro-tom:  python -I micro_tom/inventory_record_screen.py
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inventory_search import UA  # noqa: E402

PATH = os.path.join("data", "micro-tom_screening.csv")
FRUIT = re.compile(r"fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|climacteric|harvest|colou?r|soften|"
                   r"chill|1-MCP|methylcyclopropene|carotenoid|lycopene|micro[\s-]?tom|ACC|ACS|ACO|quality|flavou?r|"
                   r"aroma|volatile|pigment|pectin|antioxidant|phenolic|firmness|texture|sugar|acid", re.I)
MICROTOM = re.compile(r"micro[\s\-\u2010-\u2015\u2212\u00ad]?tom", re.I)


def fetch(url: str) -> dict:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA} if isinstance(UA, str) else UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except Exception:
        return {}


def abstract_mentions_microtom(row: dict) -> str:
    q = f'DOI:"{row["doi"]}"' if row.get("doi") else (f"EXT_ID:{row['pmid']} AND SRC:MED" if row.get("pmid") else "")
    text = ""
    if q:
        js = fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": q, "format": "json", "resultType": "core"}))
        res = js.get("resultList", {}).get("result", [])
        text = " ".join(x.get("abstractText", "") or "" for x in res)
    if not text and row.get("doi"):
        js = fetch("https://api.crossref.org/works/" + urllib.parse.quote(row["doi"]))
        text = js.get("message", {}).get("abstract", "") or ""
    if not text:
        return "no_abstract"
    return "yes" if MICROTOM.search(text) else "no"


def main() -> None:
    with open(PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    for c in ("final_route", "screen_reason"):
        if c not in fields:
            fields.append(c)
    counts: dict[str, int] = {}
    for r in rows:
        route = r["route"]
        if route != "title_screen":
            r["final_route"], r["screen_reason"] = route, {
                "design_screen": "open full text flags Micro-Tom and ethylene",
                "exclude_no_design": "open full text lacks a Micro-Tom or ethylene flag",
                "exclude_R1_title": "R1 (revised): S4/S6-only record, title names neither tomato nor a fruit/ripening/quality/ethylene term"}.get(route, "")
        else:
            srcs = {s.split(":")[0] for s in r["sources"].split(";")}
            if r.get("start_id") or srcs & {"S1", "S2"}:
                r["final_route"], r["screen_reason"] = "design_screen_record", "S1/S2 query match or starting row"
            elif not FRUIT.search(r.get("title") or "") and not re.search(r"tomato|lycopersic", r.get("title") or "", re.I):
                r["final_route"], r["screen_reason"] = "exclude_R2_title", "R2: title names no fruit/quality/ethylene term"
            else:
                m = "yes" if MICROTOM.search(r.get("title") or "") else abstract_mentions_microtom(r)
                if m == "yes":
                    r["final_route"], r["screen_reason"] = "design_screen_record", "R3: Micro-Tom named in title/abstract"
                else:
                    r["final_route"] = "exclude_R3_closed"
                    r["screen_reason"] = f"R3: no open full text; Micro-Tom not in title/abstract ({m})"
        counts[r["final_route"]] = counts.get(r["final_route"], 0) + 1
    with open(PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(counts)


if __name__ == "__main__":
    main()
