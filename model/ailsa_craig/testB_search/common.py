"""Shared helpers for the Ailsa Craig test-B literature search (AI-written, Claude, 2026-12-11).

Adapted from the Micro-Tom arm (`claude/micro-tom-f6191f:cultivar_models/micro-tom/micro_tom/inventory_*.py`).
Bibliographic fields only. Network calls retry with back-off (Europe PMC 503 outages, OpenAlex rate limits); a
failure raises or is reported, never read as an empty result. Crossref metadata (title, year, journal, authors;
never the abstract) is cached in results/ailsa_craig_testB_search/crossref_authors.json; failed calls are not cached.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))          # repository root
OUTDIR = os.path.join(ROOT, "results", "ailsa_craig_testB_search")
RAW = os.path.join(OUTDIR, "raw")
UA = {"User-Agent": "research-inventory-script/1.0"}                    # generic client name, no personal data
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
FIELDS = ["source_query", "doi", "pmid", "pmcid", "openalex", "title", "authors", "journal", "year", "type",
          "open_access"]

# Unicode hyphens/minus/soft hyphen (and XML entities) -> "-"; non-breaking and thin spaces -> " " (Micro-Tom lesson).
UHYPH = re.compile(r"[‐-―−­]|&#x?(?:2010|2011|2012|2013|2014|2015|2212|8208|8209|8210|8211|"
                   r"8212|8213|8722|xad|173);", re.I)
USPACE = re.compile(r"[  -​  　]|&#x?(?:a0|160|2009|8201|202f|8239);|&nbsp;", re.I)
AC_RE = re.compile(r"(?<![a-z])(?:ailsa|alisa|aisla)\s*-?\s*crai?g", re.I)


def normalise(t: str) -> str:
    return USPACE.sub(" ", UHYPH.sub("-", t or ""))


def _get(url: str, deadline: float = 120.0) -> bytes:
    """Fetch url with a hard wall-clock deadline (fix copied from the Micro-Tom arm, commit 90a1867): the socket
    timeout only limits each read, so a response that trickles in could run for hours (a 5-hour hang on
    2026-12-11). Reads in chunks; raises TimeoutError once the deadline is passed."""
    t0 = time.monotonic()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        buf = bytearray()
        while chunk := r.read(65536):
            buf += chunk
            if time.monotonic() - t0 > deadline:
                raise TimeoutError(url)
    return bytes(buf)


def get_json(url: str, tries: int = 8, wait: float = 6.0, timeout: float = 60) -> dict:
    """GET JSON with back-off retries and a wall-clock deadline of `timeout` s per try; raises after the last try."""
    for k in range(tries):
        try:
            return json.loads(_get(url, timeout))
        except urllib.error.HTTPError as e:
            print(f"  [retry {k + 1}/{tries}: HTTP {e.code}]", file=sys.stderr, flush=True)
            if e.code == 404 or k == tries - 1:
                raise
        except Exception as e:
            print(f"  [retry {k + 1}/{tries}: {type(e).__name__}]", file=sys.stderr, flush=True)
            if k == tries - 1:
                raise
        time.sleep(wait * (k + 1))
    return {}


class FetchFailed(Exception):
    """Raised by get_text when every try failed (never read as 'no full text')."""


def get_text(url: str, tries: int = 4, timeout: float = 120) -> str | None:
    """GET text into memory (never saved). None for 403/404 (no open full text); FetchFailed after the last
    failed try (timeouts, 5xx), so an outage is reported rather than read as 'not available'."""
    for k in range(tries):
        try:
            return _get(url, timeout).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
        except Exception:
            pass
        time.sleep(4 * (k + 1))
    raise FetchFailed(url)


def save_json(path: str, obj) -> None:
    """Write JSON via a temporary file and os.replace, retrying (Windows can briefly lock a file being rewritten)."""
    tmp = path + ".tmp"
    for k in range(6):
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=0, sort_keys=True)
            os.replace(tmp, path)
            return
        except OSError:
            time.sleep(1 + k)
    raise OSError(f"could not write {path}")


CR_FILE = os.path.join(OUTDIR, "crossref_authors.json")
_CR: dict[str, dict] = {}
CR_FAILED: list[str] = []


def crossref_meta(doi: str) -> dict:
    """Crossref title/year/journal/authors (with affiliations if deposited). Cached; failures not cached."""
    doi = doi.lower()
    if not _CR and os.path.exists(CR_FILE):
        _CR.update(json.load(open(CR_FILE, encoding="utf-8")))
    if doi in _CR:
        return _CR[doi]
    try:
        msg = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi), tries=3, wait=3)["message"]
    except Exception:
        CR_FAILED.append(doi)
        return {}
    dp = ((msg.get("issued") or {}).get("date-parts") or [[""]])[0]
    _CR[doi] = {"title": (msg.get("title") or [""])[0], "year": str(dp[0] or ""),
                "journal": (msg.get("container-title") or [""])[0],
                "author": [{"family": a.get("family", ""), "given": a.get("given", ""),
                            "aff": "; ".join(x.get("name", "") for x in a.get("affiliation", []))}
                           for a in msg.get("author", [])],
                "license": "; ".join(sorted({x.get("URL", "") for x in msg.get("license", []) or []}))}
    os.makedirs(OUTDIR, exist_ok=True)
    save_json(CR_FILE, _CR)
    return _CR[doi]


def norm_title(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", normalise(t or ""))            # drop markup such as <i>...</i>
    return re.sub(r"[^a-z0-9]", "", t.lower())[:120]


PMC_OAI = "https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&metadataPrefix=pmc&identifier=oai:pubmedcentral.nih.gov:"


def fulltext_xml(pmcid: str) -> str | None:
    """JATS full text held in memory only: PMC OAI-PMH first (fast; open-access subset), then Europe PMC
    fullTextXML (added 2026-12-11 because Europe PMC served each full text in about 20 s). None if neither has a
    body; FetchFailed if both failed after retries."""
    failed = False
    for url in (PMC_OAI + pmcid.upper().replace("PMC", ""), f"{EPMC}/{pmcid}/fullTextXML"):
        try:
            txt = get_text(url, tries=3, timeout=120)
        except FetchFailed:
            failed = True
            continue
        if txt and "<body" in txt:
            return txt
    if failed:
        raise FetchFailed(pmcid)
    return None
