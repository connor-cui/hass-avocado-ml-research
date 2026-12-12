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
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inventory_search import UA  # noqa: E402

PATH = os.path.join("data", "micro-tom_screening.csv")
FRUIT = re.compile(r"fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|climacteric|harvest|colou?r|soften|"
                   r"chill|1-MCP|methylcyclopropene|carotenoid|lycopene|micro[\s-]?tom|ACC|ACS|ACO|quality|flavou?r|"
                   r"aroma|volatile|pigment|pectin|antioxidant|phenolic|firmness|texture|sugar|acid|locul|pericarp|"
                   r"\bSl[A-Z]", re.I)   # Sl-gene names and locular/pericarp added 2026-12-11 (same terms as R1)
MICROTOM = re.compile(r"(?<![a-z])micro[\s\-\u2010-\u2015\u2212\u00ad]?tom(?!e)", re.I)
# R3b (2026-12-11, after the second independent check): when no abstract can be read (none exists, or the fetch
# failed after a retry), Micro-Tom use cannot be judged from the record, so a tomato-fruit title goes to the design
# screen instead of being excluded. The independent check found C301 (a test-cluster paper) excluded this way.
TOMATO_FRUIT = re.compile(r"tomato|lycopersic", re.I)
FRUIT_CORE = re.compile(r"fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|climacteric|harvest|soften|"
                        r"chill|1-MCP|methylcyclopropene|carotenoid|lycopene|colou?r|firmness|quality", re.I)


FETCH_FAILED: list[str] = []


def fetch(url: str) -> dict:
    """JSON from url; one retry; a failure is recorded in FETCH_FAILED (never silently read as 'no abstract')."""
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA} if isinstance(UA, str) else UA)
            # 2026-12-11 repair: hard wall-clock deadline (a trickling response can outlive the socket timeout)
            t0, buf = time.monotonic(), bytearray()
            with urllib.request.urlopen(req, timeout=30) as r:
                while chunk := r.read(65536):
                    buf += chunk
                    if time.monotonic() - t0 > 90:
                        raise TimeoutError(url)
            return json.loads(bytes(buf))
        except Exception:
            time.sleep(3)
    FETCH_FAILED.append(url)
    return {"_failed": True}


def abstract_mentions_microtom(row: dict) -> str:
    q = f'DOI:"{row["doi"]}"' if row.get("doi") else (f"EXT_ID:{row['pmid']} AND SRC:MED" if row.get("pmid") else "")
    text, failed = "", False
    if q:
        js = fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": q, "format": "json", "resultType": "core"}))
        failed |= bool(js.get("_failed"))
        res = js.get("resultList", {}).get("result", [])
        text = " ".join(x.get("abstractText", "") or "" for x in res)
    if not text and row.get("doi"):
        js = fetch("https://api.crossref.org/works/" + urllib.parse.quote(row["doi"]))
        failed |= bool(js.get("_failed"))
        text = js.get("message", {}).get("abstract", "") or ""
    if not text and failed and row.get("pmid"):
        # 2026-12-12 repair: PubMed efetch as a fallback when a fetch above failed (Europe PMC took 6-65 s or
        # returned HTTP 500 on 2026-12-11/12). PubMed is where Europe PMC's MED abstracts come from.
        try:
            t0, buf = time.monotonic(), bytearray()
            with urllib.request.urlopen(urllib.request.Request(
                    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&tool="
                    "research-inventory-script&id=" + row["pmid"], headers={"User-Agent": "research-inventory-script/1.0"}),
                    timeout=30) as r:
                while chunk := r.read(65536):
                    buf += chunk
                    if time.monotonic() - t0 > 60:
                        raise TimeoutError
            text = " ".join(re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", buf.decode("utf-8", "replace"), re.S))
            if text:
                failed = False
        except Exception:
            pass
    if not text:
        return "fetch_failed" if failed else "no_abstract"
    return "yes" if MICROTOM.search(text) else "no"


def main() -> None:
    with open(PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    for c in ("final_route", "screen_reason"):
        if c not in fields:
            fields.append(c)
    counts: dict[str, int] = {}
    # 2026-12-12 repair: abstract checks run in parallel (6 workers) before the routing loop, with the same
    # per-record logic; results (yes / no / no_abstract only, never text) are cached outside the repository.
    import json
    from concurrent.futures import ThreadPoolExecutor
    cache_path = r"D:\Connor's_Drive\Codex_Editing_downloads\micro-tom\logs\record_screen_abstract_cache.json"
    try:
        cache = json.load(open(cache_path, encoding="utf-8"))
    except Exception:
        cache = {}
    def rkey(r):
        return (r.get("doi") or "").lower() or ("pmid:" + (r.get("pmid") or "")) or r.get("title", "")
    need = []
    for r in rows:
        if r["route"] != "title_screen":
            continue
        srcs = {s_.split(":")[0] for s_ in r["sources"].split(";")}
        if r.get("start_id") or srcs & {"S1", "S2"}:
            continue
        t = r.get("title") or ""
        if not FRUIT.search(t) and not re.search(r"tomato|lycopersic", t, re.I):
            continue
        if MICROTOM.search(t) or rkey(r) in cache:
            continue
        need.append(r)
    print(f"abstract checks needed: {len(need)} (cached: {len(cache)})", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for r, m in zip(need, ex.map(abstract_mentions_microtom, need)):
            r["_m"] = m
            if m != "fetch_failed":
                cache[rkey(r)] = m
            done += 1
            if done % 25 == 0:
                json.dump(cache, open(cache_path, "w", encoding="utf-8"))
                print(f"{time.strftime('%H:%M:%S')} {done}/{len(need)} abstracts checked", flush=True)
    json.dump(cache, open(cache_path, "w", encoding="utf-8"))
    for r in rows:
        route = r["route"]
        if route != "title_screen":
            r["final_route"], r["screen_reason"] = route, {
                "design_screen": "open full text flags Micro-Tom and ethylene",
                "design_screen_R4": "R4: open full text flags Micro-Tom; ripening/postharvest/storage title; no ethylene flag",
                "exclude_no_design": "open full text lacks a Micro-Tom or ethylene flag",
                "exclude_R1_title": "R1 (revised): S4/S6-only record, title names neither tomato nor a fruit/ripening/quality/ethylene term"}.get(route, "")
        else:
            srcs = {s.split(":")[0] for s in r["sources"].split(";")}
            if r.get("start_id") or srcs & {"S1", "S2"}:
                r["final_route"], r["screen_reason"] = "design_screen_record", "S1/S2 query match or starting row"
            elif not FRUIT.search(r.get("title") or "") and not re.search(r"tomato|lycopersic", r.get("title") or "", re.I):
                r["final_route"], r["screen_reason"] = "exclude_R2_title", "R2: title names no fruit/quality/ethylene term"
            else:
                m = ("yes" if MICROTOM.search(r.get("title") or "")
                     else r.pop("_m", None) or cache.get(rkey(r)) or abstract_mentions_microtom(r))
                title = r.get("title") or ""
                if m == "yes":
                    r["final_route"], r["screen_reason"] = "design_screen_record", "R3: Micro-Tom named in title/abstract"
                elif m in ("no_abstract", "fetch_failed") and TOMATO_FRUIT.search(title) and FRUIT_CORE.search(title):
                    r["final_route"], r["screen_reason"] = "design_screen_record", f"R3b: {m}; tomato-fruit title, Micro-Tom use not judgeable"
                else:
                    r["final_route"] = "exclude_R3_closed"
                    r["screen_reason"] = f"R3: no open full text; Micro-Tom not in title/abstract ({m})"
        counts[r["final_route"]] = counts.get(r["final_route"], 0) + 1
    with open(PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(counts)
    print("abstract fetches failed after retry:", len(FETCH_FAILED))


if __name__ == "__main__":
    main()
