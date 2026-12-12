"""Test-B search: merge, de-duplication, already-inventoried marking and programmatic design screen
(AI-written, Claude, 2026-12-11). Adapted from the Micro-Tom arm's `inventory_screen.py`.

Implements sections 2, 4 and 5.1 of `docs/ailsa_craig_testB_search_protocol.md`:
1. merge results/ailsa_craig_testB_search/raw/*.csv; de-duplicate by DOI, PMID or normalised title + year; merge
   near-duplicates (title ratio >= 0.95, year +/- 1) with an audit file;
2. mark records matching already_inventoried.csv (DOI, or normalised title + year) as R0 "already_inventoried";
3. for records with open full text in Europe PMC, fetch the JATS XML IN MEMORY ONLY (never saved, never printed)
   and compute yes/no flags; no text, number or sentence leaves `flags_for`;
4. write screening.csv (one row per unique record: sources, flags, route). The record screen adds final routes.

PMCIDs are looked up in Europe PMC by PMID, else by DOI, before flagging.
Routes: already_inventoried (R0); exclude_R1_title (S4/S6-only record whose title names neither tomato nor a
fruit/ripening/quality/ethylene term); design_screen (f_ac, f_ethylene, f_postharv); exclude_X1_programmatic
(f_ac and f_ethylene, no postharvest/detached wording anywhere); exclude_no_design (f_ac or f_ethylene missing);
title_screen (no open full text read).

Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/screen.py
"""
from __future__ import annotations

import csv
import difflib
import glob
import os
import re
import sys
import time
import urllib.parse
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import AC_RE, EPMC, OUTDIR, RAW, FetchFailed, get_json, get_text, norm_title, normalise, save_json  # noqa: E402

OUT = os.path.join(OUTDIR, "screening.csv")

PATS = {
    "f_ac": AC_RE,
    "f_ethylene": re.compile(r"gas chromatograph|GC[\s\-]?FID|GC[\s\-]?\d{4}|ETD[\s\-]?300|photoacoustic|"
                             r"laser[\s\-]based|ethylene (?:production|emission|evolution|release|content|"
                             r"concentration|rate|level|measurement|determination|analys[ie]s|synthesis rate)|"
                             r"(?:production|emission|evolution|release|rate) of ethylene|"
                             r"ethylene (?:was|were) (?:measured|determined|quantified|analy[sz]ed|detected)|C2H4|"
                             r"[nµμu]L\s*[·./]?\s*(?:C2H4\s*)?(?:g|kg)", re.I),
    "f_postharv": re.compile(r"after harvest|days? of storage|stored at|storage at|kept at|held at|"
                             r"post[\s\-]?harvest|detached|\bDAH\b|days? after harvest|shelf[\s\-]life|"
                             r"off[\s\-]the[\s\-]vine|off[\s\-]vine|harvested fruit", re.I),
    "f_mg": re.compile(r"mature[\s\-]green|\bMG\b|breaker", re.I),
}
TITLE_R1 = re.compile(r"tomato|lycopersic|ailsa|fruit|ripen|postharvest|post-harvest|storage|shelf|ethylene|"
                      r"climacteric|harvest|colou?r|soften|chill|1-MCP|methylcyclopropene|carotenoid|lycopene|"
                      r"\bACC\b|\bACS|\bACO|quality|flavou?r|aroma|volatile|pigment|pectin|firmness|texture|"
                      r"\bRIN\b|\bNOR\b|never[\s\-]ripe|\bSl[A-Z]", re.I)


def merge() -> list[dict]:
    recs: dict[str, dict] = {}
    alias: dict[str, str] = {}
    for path in sorted(glob.glob(os.path.join(RAW, "*.csv"))):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            r["doi"] = (r["doi"] or "").lower().strip()
            keys = [k for k in (("doi:" + r["doi"]) if r["doi"] else "",
                                ("pmid:" + r["pmid"]) if r["pmid"] else "",
                                ("t:" + norm_title(r["title"]) + str(r["year"])) if norm_title(r["title"]) else "")
                    if k]
            hit = next((alias[k] for k in keys if k in alias), None)
            if hit is None:
                hit = keys[0] if keys else f"row{len(recs)}"
                recs[hit] = {**r, "sources": r["source_query"]}
            else:
                rec = recs[hit]
                if r["source_query"] not in rec["sources"].split(";"):
                    rec["sources"] += ";" + r["source_query"]
                for f in ("doi", "pmid", "pmcid", "openalex", "journal", "authors", "title", "year"):
                    if not rec.get(f) and r.get(f):
                        rec[f] = r[f]
            for k in keys:
                alias[k] = hit
    out = list(recs.values())
    pairs, gone = [], set()
    by = sorted(range(len(out)), key=lambda i: norm_title(out[i].get("title"))[:25])
    for a_i, a in enumerate(by):
        for b in by[a_i + 1:a_i + 15]:
            ra, rb = out[a], out[b]
            if a in gone or b in gone or not ra.get("title") or not rb.get("title"):
                continue
            ya, yb = str(ra.get("year") or "0")[:4], str(rb.get("year") or "0")[:4]
            if not (ya.isdigit() and yb.isdigit() and abs(int(ya) - int(yb)) <= 1):
                continue
            if ra.get("doi") and rb.get("doi") and ra["doi"] != rb["doi"] and \
                    not any(x in (ra["doi"] + rb["doi"]) for x in ("10.1101/", "10.21203/", "10.20944/")):
                continue                     # two different DOIs that are not a preprint: keep both
            if difflib.SequenceMatcher(None, norm_title(ra["title"]), norm_title(rb["title"])).ratio() >= 0.95:
                pre = lambda r: any(x in (r.get("doi") or "") for x in ("10.1101/", "10.21203/", "10.20944/"))
                keep, drop = (rb, ra) if pre(ra) else (ra, rb)
                keep["sources"] += ";" + drop["sources"]
                for f in ("doi", "pmid", "pmcid"):
                    if not keep.get(f) and drop.get(f):
                        keep[f] = drop[f]
                pairs.append([keep.get("doi"), keep.get("title"), drop.get("doi"), drop.get("title")])
                gone.add(b if drop is rb else a)
    with open(os.path.join(OUTDIR, "near_duplicates_merged.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kept_doi", "kept_title", "merged_doi", "merged_title"])
        w.writerows(pairs)
    return [r for i, r in enumerate(out) if i not in gone]


def known() -> tuple[dict, dict]:
    by_doi, by_title = {}, {}
    for r in csv.DictReader(open(os.path.join(OUTDIR, "already_inventoried.csv"), encoding="utf-8")):
        if r["doi"]:
            by_doi[r["doi"].lower()] = r["key"]
        if r["title"]:
            by_title[norm_title(r["title"]) + r["year"]] = r["key"]
    return by_doi, by_title


def pmcid_for(pmid: str, doi: str = "") -> str:
    q = f"EXT_ID:{pmid} AND SRC:MED" if pmid else f'DOI:"{doi}"'
    try:
        js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
            {"query": q, "format": "json", "resultType": "lite"}), tries=4, wait=5, timeout=60)
    except Exception:
        return "FAILED"
    return next((x.get("pmcid", "") for x in js.get("resultList", {}).get("result", []) if x.get("pmcid")), "")


def flags_for(pmcid: str) -> dict | None:
    txt = get_text(f"{EPMC}/{pmcid}/fullTextXML")
    if not txt or "<body" not in txt:
        return None                                            # no body (abstract-only XML) counts as not read
    txt = normalise(re.sub(r"<ref-list.*?</ref-list>", " ", txt, flags=re.S))
    out = {f: bool(p.search(txt)) for f, p in PATS.items()}
    lic = re.search(r'<license[^>]*xlink:href="([^"]+)"', txt) or re.search(r"(creativecommons\.org/[a-z/.\-0-9]+)",
                                                                           txt)
    out["licence"] = lic.group(1) if lic else ""
    del txt                                                    # nothing is kept
    return out


CACHE = os.path.join(OUTDIR, "screen_flag_cache.json")     # yes/no flags and PMCIDs only (resumable runs)


def batch_pmcids(recs: list[dict]) -> tuple[dict, set]:
    """Batched Europe PMC lookups (50 DOIs or PMIDs per OR-query; one call per batch instead of one per record:
    single lookups took up to 60 s each on 2026-12-11). Returns {doi or pmid: pmcid} and the set of IDs whose
    batch failed after retries (those fall back to single lookups)."""
    found, failed = {}, set()
    dois = sorted({r["doi"] for r in recs if r.get("doi") and not r.get("pmcid")})
    pmids = sorted({r["pmid"] for r in recs if r.get("pmid") and not r.get("doi") and not r.get("pmcid")})
    chunks = [("doi", dois[i:i + 50]) for i in range(0, len(dois), 50)] +              [("pmid", pmids[i:i + 50]) for i in range(0, len(pmids), 50)]
    for n, (kind, ch) in enumerate(chunks, 1):
        q = " OR ".join(f'DOI:"{d}"' for d in ch) if kind == "doi" else             "(" + " OR ".join(f"EXT_ID:{p}" for p in ch) + ") AND SRC:MED"
        try:
            js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
                {"query": q, "format": "json", "resultType": "lite", "pageSize": 1000}), tries=4, wait=5, timeout=90)
        except Exception:
            failed.update(ch)
            continue
        for x in js.get("resultList", {}).get("result", []):
            key = (x.get("doi") or "").lower() if kind == "doi" else x.get("pmid", "")
            if key in ch:
                found[key] = x.get("pmcid", "") or found.get(key, "")
        for c in ch:
            found.setdefault(c, "")
        print(f"  {time.strftime('%H:%M:%S')} batch {n}/{len(chunks)}", flush=True)
    return found, failed


def work(r: dict) -> dict:
    """PMCID lookup and in-memory flags for one record. Returns only IDs and yes/no flags."""
    pmcid = r.get("pmcid") or ""
    if not pmcid and (r.get("pmid") or r.get("doi")):
        pmcid = pmcid_for(r.get("pmid", ""), r.get("doi", ""))
    if pmcid == "FAILED":
        return {"pmcid": "", "status": "lookup_failed"}
    if not pmcid:
        return {"pmcid": "", "status": "no_pmcid"}
    try:
        fl = flags_for(pmcid)
    except FetchFailed:
        return {"pmcid": pmcid, "status": "fetch_failed"}
    return {"pmcid": pmcid, "status": "no_fulltext" if fl is None else "read", "flags": fl}


def main() -> None:
    import json
    from concurrent.futures import ThreadPoolExecutor, as_completed
    recs = merge()
    by_doi, by_title = known()
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    todo = []
    for r in recs:
        r["known_key"] = by_doi.get(r.get("doi", "")) or by_title.get(norm_title(r.get("title")) + str(r.get("year")),
                                                                       "")
        srcs = {t.split(":")[0] for t in r["sources"].split(";")}
        for f in PATS:
            r[f] = ""
        r["licence"] = ""
        r["_id"] = r.get("doi") or r.get("pmid") or ("t:" + norm_title(r.get("title")) + str(r.get("year")))
        if r["known_key"]:
            r["fulltext_read_by_script"], r["route"] = "no", "already_inventoried"
            continue
        only_s4_s6 = all(t.startswith(("S4", "S6")) for t in srcs)          # protocol 5.2 R1: S4/S6-only records
        if only_s4_s6 and not TITLE_R1.search(normalise(r.get("title"))):
            r["fulltext_read_by_script"], r["route"] = "no", "exclude_R1_title"
            continue
        if cache.get(r["_id"], {}).get("status") not in ("read", "no_pmcid", "no_fulltext"):
            todo.append(r)
    print(f"{len(recs)} unique records; {len(todo)} need a Europe PMC lookup ({len(cache)} cached)", flush=True)
    found, bfail = batch_pmcids(todo)
    for r in todo:
        key = r.get("doi") or r.get("pmid")
        if not r.get("pmcid") and key in found and key not in bfail:
            r["pmcid"] = found[key]
            if not found[key]:
                cache[r["_id"]] = {"pmcid": "", "status": "no_pmcid"}
    todo = [r for r in todo if cache.get(r["_id"], {}).get("status") != "no_pmcid"]
    print(f"after batched lookup: {len(todo)} records need a full-text fetch or a single lookup", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(work, r): r for r in todo}
        for fu in as_completed(futs):
            cache[futs[fu]["_id"]] = fu.result()
            done += 1
            if done % 25 == 0 or done == len(todo):
                save_json(CACHE, cache)
                print(f"  {time.strftime('%H:%M:%S')} {done}/{len(todo)} looked up", flush=True)
    failed = 0
    for r in recs:
        if r.get("route"):
            continue
        c = cache.get(r["_id"], {})
        r["pmcid"] = r.get("pmcid") or c.get("pmcid", "")
        fl = c.get("flags")
        r["fulltext_read_by_script"] = "yes" if fl else "no"
        if c.get("status") in ("lookup_failed", "fetch_failed"):
            r["route"] = "title_screen"
            r["lookup_note"] = c["status"]
            failed += 1
        elif fl is None:
            r["route"] = "title_screen"
        else:
            for f in PATS:
                r[f] = "yes" if fl[f] else "no"
            r["licence"] = fl["licence"]
            if fl["f_ac"] and fl["f_ethylene"]:
                r["route"] = "design_screen" if fl["f_postharv"] else "exclude_X1_programmatic"
            else:
                r["route"] = "exclude_no_design"
    print("lookups or full-text fetches that failed after retries (sent to the record screen):", failed)
    cols = ["known_key", "doi", "pmid", "pmcid", "openalex", "title", "authors", "journal", "year", "type",
            "open_access", "sources", "fulltext_read_by_script", *PATS, "licence", "lookup_note", "route"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(recs, key=lambda x: (x["route"], str(x.get("year")), x.get("doi") or "")))
    print("unique records:", len(recs), dict(Counter(r["route"] for r in recs)))
    print("already-inventoried papers found by the search:", sorted({r["known_key"] for r in recs if r["known_key"]}))


if __name__ == "__main__":
    main()
