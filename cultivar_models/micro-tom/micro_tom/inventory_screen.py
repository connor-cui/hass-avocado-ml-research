"""Phase 1 merge, de-duplication and programmatic design screen (AI-written, Claude, 2026-12-08).

Implements section 3 of `docs/micro-tom_search_protocol.md`:
1. merge the raw search CSVs (S1-S4, S6), de-duplicate by DOI, PMID, or normalised title + year;
2. for records with open full text in Europe PMC, fetch the XML IN MEMORY ONLY (never saved, never printed) and
   compute yes/no DESIGN flags from keyword patterns; no text, number or sentence leaves this function;
3. write `data/micro-tom_screening.csv` with one row per unique record, its sources, flags and a provisional
   screening route. Final decisions (record screen reasons, subagent design screen) are added later.

Flags (design facts only):
  f_microtom  - "Micro-Tom" / "MicroTom" / "Micro Tom" appears in the text
  f_ethylene  - an ethylene measurement method or unit appears (gas chromatograph, GC-FID, ETD-300, photoacoustic,
                laser detector, "ethylene production", nL/µL ... h-1)
  f_postharv  - postharvest design wording (after harvest, days of storage, stored at, postharvest, detached,
                DAH, shelf life)
  f_mg        - harvest at mature green or breaker is mentioned
Route: "design_screen" if f_microtom and f_ethylene (f_postharv recorded only, since 2026-12-10); "exclude_no_design" if full text was read and a
flag is missing; "title_screen" if no open full text.

Record-screen title rule (R1, added 2026-12-08 before any snowball record was screened): records found ONLY by
snowballing (S6) or Crossref (S4) go on only if the title names tomato (tomato, lycopersicum, Micro-Tom); otherwise
route "exclude_R1_title". S1/S2 records (whose query already requires Micro-Tom and ethylene) are not title-filtered.
For records with a PMID but no PMCID, the PMCID is looked up in Europe PMC before flagging.
"""
from __future__ import annotations

import csv
import glob
import html
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "results", "inventory", "raw")
OUT = os.path.join(ROOT, "data", "micro-tom_screening.csv")
UA = {"User-Agent": "research-inventory-script/1.0"}


def _get(url: str, deadline: float = 120.0) -> bytes:
    """Fetch url with a hard wall-clock deadline (2026-12-11 repair: a 4-hour run hung on one Europe PMC response
    that trickled bytes, which the 60 s socket timeout does not catch). Reads in chunks; raises TimeoutError."""
    t0 = time.monotonic()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        buf = bytearray()
        while chunk := r.read(65536):
            buf += chunk
            if time.monotonic() - t0 > deadline:
                raise TimeoutError(url)
    return bytes(buf)

# Unicode hyphens (U+2010-U+2015, minus sign, soft hyphen, and their XML entities) are turned into "-" before
# matching (correction 2026-12-10 after the independent check found "Micro‐Tom" missed).
UHYPH = re.compile(r"[\u2010-\u2015\u2212\u00ad]|&#x?(?:2010|2011|2012|2013|2014|2015|2212|8208|8209|8210|8211|8212|8213|8722|xad|173);",
                   re.I)


def dehyphen(t: str) -> str:
    return UHYPH.sub("-", t or "")


PATS = {
    "f_microtom": re.compile(r"(?<![a-z])micro[\s\-]?tom(?!e)", re.I),   # not "ultramicrotome" / "microtome"
    # Broadened 2026-12-11 after the second independent check (release/content/concentration, Greek mu U+03BC,
    # "uL·kg" with a middle dot or slash, instrument model numbers such as GC-2014, passive "ethylene was measured").
    "f_ethylene": re.compile(r"gas chromatograph|GC[\s\-]?FID|GC[\s\-]?\d{4}|ETD[\s\-]?300|photoacoustic|"
                             r"laser[\s\-]based|ethylene (?:production|emission|evolution|release|content|"
                             r"concentration|rate|level|measurement|determination|analys[ie]s)|"
                             r"(?:production|emission|evolution|release|rate) of ethylene|"
                             r"ethylene (?:was|were) (?:measured|determined|quantified|analy[sz]ed|detected)|C ?2 ?H ?4|"
                             r"[nµμu]L\s*[·./]?\s*(?:C ?2 ?H ?4\s*)?(?:g|kg)", re.I),
    "f_postharv": re.compile(r"after harvest|days? of storage|stored at|post[\s\-]?harvest|detached|\bDAH\b|"
                             r"shelf[\s\-]life|storage at", re.I),
    "f_mg": re.compile(r"mature[\s\-]green|\bMG\b|breaker", re.I),
}

# Starting-inventory DOIs (micro_tom_inventory.md rows MT-01..MT-21) so every known row is traced in the flow.
START = {
    "10.3389/fpls.2023.1227349": "MT-01", "10.3389/fpls.2021.765897": "MT-02", "10.3389/fpls.2018.01370": "MT-03",
    "10.1038/s41598-017-08448-2": "MT-04", "10.1111/ijfs.16971": "MT-05", "10.1186/s12870-015-0495-4": "MT-06",
    "10.1371/journal.pgen.1005649": "MT-07", "10.3389/fpls.2019.01054": "MT-08", "10.1038/s41438-020-0239-y": "MT-09",
    "10.1093/plphys/kiac464": "MT-10", "10.1073/pnas.2503732122": "MT-11", "10.1093/plcell/koac146": "MT-12",
    "10.1093/hr/uhad019": "MT-13", "10.1007/s00425-020-03345-x": "MT-14", "10.1071/fp12272": "MT-15",
    "10.1093/hr/uhae095": "MT-16", "10.1007/s13580-025-00740-9": "MT-17", "10.1021/acs.jafc.3c02031": "MT-18",
    "10.1111/nph.70127": "MT-19", "10.3389/fpls.2024.1429321": "MT-20", "10.1093/plphys/kiad425": "MT-21",
}


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:120]


def merge() -> list[dict]:
    recs: dict[str, dict] = {}
    alias: dict[str, str] = {}
    for path in sorted(glob.glob(os.path.join(RAW, "*.csv"))):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            keys = [k for k in (("doi:" + r["doi"].lower()) if r["doi"] else "",
                                ("pmid:" + r["pmid"]) if r["pmid"] else "",
                                ("t:" + norm_title(r["title"]) + str(r["year"])) if r["title"] else "") if k]
            hit = next((alias[k] for k in keys if k in alias), None)
            if hit is None:
                hit = keys[0] if keys else f"row{len(recs)}"
                recs[hit] = {**r, "sources": r["source_query"]}
            else:
                rec = recs[hit]
                if r["source_query"] not in rec["sources"].split(";"):
                    rec["sources"] += ";" + r["source_query"]
                for f in ("doi", "pmid", "pmcid", "openalex", "journal", "authors"):
                    if not rec.get(f) and r.get(f):
                        rec[f] = r[f]
            for k in keys:
                alias[k] = hit
    out = list(recs.values())
    # Near-duplicates (preprint/paper, two records of one paper): same normalised title start within one year,
    # difflib ratio >= 0.95 on full normalised titles. Merged pairs are written for audit.
    import difflib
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
            ta, tb = norm_title(ra["title"]) , norm_title(rb["title"])
            if difflib.SequenceMatcher(None, ta, tb).ratio() >= 0.95:
                keep, drop = (ra, rb) if ("biorxiv" not in (ra.get("journal") or "").lower() and ra.get("pmid")) else (rb, ra)
                keep["sources"] += ";" + drop["sources"]
                for f in ("doi", "pmid", "pmcid"):
                    if not keep.get(f) and drop.get(f):
                        keep[f] = drop[f]
                pairs.append([keep.get("doi"), keep.get("title"), drop.get("doi"), drop.get("title")])
                gone.add(b if drop is rb else a)
    with open(os.path.join(ROOT, "results", "inventory", "near_duplicates_merged.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kept_doi", "kept_title", "merged_doi", "merged_title"])
        w.writerows(pairs)
    return [r for i, r in enumerate(out) if i not in gone]


# R1 (revised 2026-12-10): an S4/S6-only record is excluded only if its title names neither tomato nor any fruit,
# ripening, quality or ethylene term (protocol 3.1: exclude only when clearly not about tomato fruit).
TITLE_R1 = re.compile(r"tomato|lycopersic|micro[\s\-]?tom|fruit|ripen|postharvest|post-harvest|storage|shelf|"
                      r"ethylene|climacteric|harvest|colou?r|soften|chill|1-MCP|methylcyclopropene|carotenoid|"
                      r"lycopene|\bACC\b|\bACS|\bACO|quality|flavou?r|aroma|volatile|pigment|pectin|firmness|"
                      r"texture|\bRIN\b|\bNOR\b|\bSl[A-Z]", re.I)


def pmcid_for(pmid: str) -> str:
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:" + pmid +
           "%20AND%20SRC:MED&format=json&resultType=lite")
    try:
        # 2026-12-12 repair: NCBI's PMC ID converter first (same PMC IDs; fast), Europe PMC search second. On
        # 2026-12-11 the Europe PMC lookup failed silently for 133 records that had a PMCID in the previous screen.
        for k in range(3):
            try:
                with _NCBI_LOCK:
                    wait = 0.34 - (time.monotonic() - _NCBI_LAST[0])
                    if wait > 0:
                        time.sleep(wait)
                    _NCBI_LAST[0] = time.monotonic()
                recs_ = json.loads(_get("https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?format=json"
                                        "&tool=research-inventory-script&ids=" + pmid, 30)).get("records", [])
                if recs_ and recs_[0].get("pmcid"):
                    return recs_[0]["pmcid"]
                if recs_ and "not found" in (recs_[0].get("errmsg") or "").lower():
                    return ""                                          # PMC has no copy (same IDs at Europe PMC)
            except Exception:
                time.sleep(2 * (k + 1))
        res = __import__("json").loads(_get(url, 60)).get("resultList", {}).get("result", [])
        return next((x.get("pmcid", "") for x in res if x.get("pmcid")), "")
    except Exception:
        return ""


import hashlib
import json
import threading

# 2026-12-11 repair (Europe PMC returned HTTP 500 after ~65 s per call that night):
# - source order: NCBI PMC efetch (the same PMC JATS XML; throttled to <= 3 requests/s, NCBI's keyless limit),
#   then Europe PMC fullTextXML. An NCBI response without an article <body> (publisher does not allow full-text
#   download) is NOT used, so abstract-only XML can never count as a full text; Europe PMC is tried instead.
# - a cache of the boolean flags only (no text) per PMCID, keyed by a hash of this file's flag patterns, kept
#   outside the repository, so a crash or rerun does not refetch finished records.
_NCBI_LOCK = threading.Lock()
_NCBI_LAST = [0.0]
_CACHE_LOCK = threading.Lock()
CACHE_PATH = r"D:\Connor's_Drive\Codex_Editing_downloads\micro-tom\logs\screen_flag_cache.json"
SOURCE_COUNT: dict[str, int] = {}
NO_BODY: set[str] = set()      # NCBI answered with XML but no <body> (publisher disallows full-text download)


RIPEN_TITLE = re.compile(r"ripen|post[\s\-]?harvest|shelf[\s\-]?life|softening|climacteric|"
                         r"fruit (?:quality|development|colou?r)|storage", re.I)


def _pattern_key() -> str:
    return hashlib.sha256(json.dumps({f: p.pattern for f, p in PATS.items()}, sort_keys=True).encode()
                          + b"v2-tagstrip").hexdigest()[:16]


def _load_cache() -> dict:
    try:
        c = json.load(open(CACHE_PATH, encoding="utf-8"))
        return c["flags"] if c.get("key") == _pattern_key() else {}
    except Exception:
        return {}


_CACHE: dict = {}


def _save_cache() -> None:
    with _CACHE_LOCK:
        tmp = CACHE_PATH + ".tmp"
        json.dump({"key": _pattern_key(), "flags": _CACHE}, open(tmp, "w", encoding="utf-8"))
        os.replace(tmp, CACHE_PATH)


def _fetch_fulltext(pmcid: str) -> tuple[str, str] | None:
    num = pmcid.upper().removeprefix("PMC")
    for k in range(3):
        with _NCBI_LOCK:
            wait = 0.34 - (time.monotonic() - _NCBI_LAST[0])
            if wait > 0:
                time.sleep(wait)
            _NCBI_LAST[0] = time.monotonic()
        try:
            txt = _get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&rettype=xml&id=" + num,
                       60).decode("utf-8", "replace")
            if re.search(r"<body[\s>]", txt):
                return txt, "ncbi"
            NO_BODY.add(pmcid)
            break                                                      # no body: try Europe PMC once
        except Exception:
            time.sleep(2 * (k + 1))
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    for k in range(1 if pmcid in NO_BODY else 2):
        try:
            return _get(url, 60 if pmcid in NO_BODY else 120).decode("utf-8", "replace"), "europepmc"
        except Exception:
            time.sleep(4 * (k + 1))
    return None


def flags_for(pmcid: str) -> dict | None:
    if pmcid in _CACHE:
        SOURCE_COUNT["cache"] = SOURCE_COUNT.get("cache", 0) + 1
        return _CACHE[pmcid]
    got = _fetch_fulltext(pmcid)
    if got is None:
        return None
    txt, src = got
    SOURCE_COUNT[src] = SOURCE_COUNT.get(src, 0) + 1
    txt = dehyphen(re.sub(r"<ref-list.*?</ref-list>", " ", txt, flags=re.S))   # ignore reference lists
    # Third-check fix (2026-12-11): match on text, not raw XML. Tags and line breaks inside phrases such as
    # "ethylene <italic>production</italic>" or a line break between "ethylene" and "production" blocked the flag.
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt)))
    out = {f: bool(p.search(txt)) for f, p in PATS.items()}
    del txt                                                               # nothing is kept
    with _CACHE_LOCK:
        _CACHE[pmcid] = out
    return out


def main() -> None:
    recs = merge()
    _CACHE.update(_load_cache())
    print(f"flag cache: {len(_CACHE)} PMCIDs reused", flush=True)
    todo = []
    for r in recs:
        r["start_id"] = START.get(r.get("doi", "").lower(), "")
        srcs = set(t.split(":")[0] for t in r["sources"].split(";"))
        if not r["start_id"] and not (srcs & {"S1", "S2"}) and not TITLE_R1.search(dehyphen(r.get("title"))):
            r["fulltext_read_by_script"] = "no"
            r["route"] = "exclude_R1_title"
            for f in PATS:
                r[f] = ""
            continue
        todo.append(r)

    # 2026-12-11 repair: Europe PMC full-text calls took ~19 s each, so the serial loop needed ~4 h. Fetch in
    # parallel (8 workers; same per-record logic and results), then retry every failed fetch once, serially, and
    # print the remaining failures, so a slow server cannot silently move records to the title route.
    from concurrent.futures import ThreadPoolExecutor

    def fetch_one(r: dict):
        if not r.get("pmcid") and r.get("pmid"):
            r["pmcid"] = pmcid_for(r["pmid"])
        return flags_for(r["pmcid"]) if r.get("pmcid") else None

    done = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r, fl in zip(todo, ex.map(fetch_one, todo)):
            r["_fl"] = fl
            done += 1
            if done % 25 == 0:
                _save_cache()
                print(f"{time.strftime('%H:%M:%S')} {done}/{len(todo)} fetched {SOURCE_COUNT}", flush=True)
    # 2026-12-12: a definite NCBI "no body" answer plus a failed Europe PMC try is final (none of these had a
    # full text in the earlier Europe PMC screen either); only network failures at NCBI are retried serially.
    nob = sorted(r["pmcid"] for r in todo if r.get("pmcid") and r["_fl"] is None and r["pmcid"] in NO_BODY)
    print(f"no full text (NCBI no body, Europe PMC unavailable or none): {len(nob)} {nob}", flush=True)
    failed = [r for r in todo if r.get("pmcid") and r["_fl"] is None and r["pmcid"] not in NO_BODY]
    print(f"full-text fetch failures after first pass: {len(failed)}; retrying serially", flush=True)
    for r in failed:
        r["_fl"] = flags_for(r["pmcid"])
    still = [r["pmcid"] for r in failed if r["_fl"] is None]
    print(f"full-text fetch failures after retry: {len(still)} {still}", flush=True)
    _save_cache()
    print(f"full-text sources: {SOURCE_COUNT}", flush=True)

    n = 0
    for r in todo:
        fl = r.pop("_fl")
        r["fulltext_read_by_script"] = "yes" if fl else "no"
        for f in PATS:
            r[f] = "" if fl is None else ("yes" if fl[f] else "no")
        if fl is None:
            r["route"] = "title_screen"
        elif fl["f_microtom"] and fl["f_ethylene"]:      # postharvest flag recorded only (on-vine series are kept)
            r["route"] = "design_screen"
        elif fl["f_microtom"] and RIPEN_TITLE.search(dehyphen(r.get("title") or "")):
            # R4 (third-check fix 1, 2026-12-12): a Micro-Tom full text with a ripening/postharvest/storage title but
            # no ethylene flag goes to the metadata-only design screen, which decides whether ethylene was measured.
            r["route"] = "design_screen_R4"
        else:
            r["route"] = "exclude_no_design"
        n += 1
        if n % 25 == 0:
            print(f"{time.strftime('%H:%M:%S')} {n} records flagged", flush=True)
    for r in recs:                                     # starting-inventory rows always go to the design screen
        if r["start_id"]:
            r["route"] = "design_screen"
    cols = ["start_id", "doi", "pmid", "pmcid", "openalex", "title", "authors", "journal", "year", "type",
            "open_access", "sources", "fulltext_read_by_script", *PATS, "route"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(recs, key=lambda x: (x["route"], str(x.get("year")))))
    from collections import Counter
    print("unique records:", len(recs), dict(Counter(r["route"] for r in recs)))
    print("starting-inventory rows found by the search:", sorted(r["start_id"] for r in recs if r["start_id"]))
    sys.stdout.flush()


if __name__ == "__main__":
    main()
