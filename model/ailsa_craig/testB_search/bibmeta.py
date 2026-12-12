"""Test-B search: author lists and affiliations for the cluster rule (AI-written, Claude, 2026-12-11).

For each DOI, Europe PMC `resultType=core` is requested and ONLY `authorList` (names, affiliations) and the
licence field are kept; the rest of the record (including the abstract) is discarded in memory, never printed or
saved. Falls back to Crossref (`common.crossref_meta`). Successful lookups are cached in epmc_authors.json; failed
lookups are not cached and are reported.

Used by build.py; can be run to pre-fill the cache:
  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/bibmeta.py DOI [DOI ...]
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EPMC, OUTDIR, crossref_meta, get_json, save_json  # noqa: E402

FILE = os.path.join(OUTDIR, "epmc_authors.json")
_C: dict[str, dict] = {}
FAILED: list[str] = []


def authors(doi: str) -> dict:
    """{'authors': [{'family','given','aff'}], 'licence': str, 'source': 'epmc'|'crossref'} or {} on failure."""
    doi = doi.lower()
    if not _C and os.path.exists(FILE):
        _C.update(json.load(open(FILE, encoding="utf-8")))
    if doi in _C:
        return _C[doi]
    out: dict = {}
    try:
        js = get_json(f"{EPMC}/search?" + urllib.parse.urlencode(
            {"query": f'DOI:"{doi}"', "format": "json", "resultType": "core"}), tries=4, wait=4)
        res = js.get("resultList", {}).get("result", [])
        if res and (res[0].get("authorList") or {}).get("author"):
            a_list = res[0]["authorList"]["author"]
            out = {"authors": [{"family": a.get("lastName", "") or a.get("collectiveName", ""),
                                "given": a.get("firstName", "") or a.get("initials", ""),
                                "aff": "; ".join(x.get("affiliation", "") for x in
                                                 ((a.get("authorAffiliationDetailsList") or {}).get(
                                                     "authorAffiliation") or []))}
                               for a in a_list],
                   "licence": res[0].get("license", ""), "source": "epmc"}
        del js, res                                             # abstract discarded unseen
    except Exception:
        pass
    if not out:
        cr = crossref_meta(doi)
        if cr.get("author"):
            out = {"authors": cr["author"], "licence": cr.get("license", ""), "source": "crossref"}
    if not out:
        FAILED.append(doi)
        return {}
    _C[doi] = out
    save_json(FILE, _C)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for d in sys.argv[1:]:
        a = authors(d)
        last = a.get("authors", [{}])[-1] if a.get("authors") else {}
        print(d, a.get("source", "FAILED"), len(a.get("authors", [])), "last:", last.get("given", ""),
              last.get("family", ""), "|", (last.get("aff") or "")[:160])
