"""Test-B search: open-copy lookup for design_screen_record papers (protocol 5.2, last paragraph)
(AI-written, Claude, 2026-12-12).

OpenAlex `filter=doi:a|b|...` (50 DOIs per call, `select` without abstract): open-access status, best open location
(landing page / PDF URL, host type, licence) and authorships (names, institutions, corresponding flags) for the
cluster rule. Bibliographic fields only; no page is opened here.

Input: DOIs, one per line (file path as argument). Output: results/ailsa_craig_testB_search/record_oa_lookup.csv
Run from the repository root: .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/oa_copies.py DOIFILE
"""
from __future__ import annotations

import csv
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR, get_json  # noqa: E402

COLS = ["doi", "is_oa", "oa_status", "landing_url", "pdf_url", "host_type", "oa_licence", "version",
        "authors", "last_author", "last_author_institutions", "corresponding_authors", "lookup"]


def main(path: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dois = sorted({l.strip().lower() for l in open(path, encoding="utf-8") if l.strip()})
    out = {d: {"doi": d, "lookup": "not found"} for d in dois}
    for i in range(0, len(dois), 50):
        ch = dois[i:i + 50]
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": "doi:" + "|".join(ch), "per-page": 50,
            "select": "doi,open_access,best_oa_location,authorships"})
        try:
            js = get_json(url, tries=4, wait=5, timeout=90)
        except Exception:
            for d in ch:
                out[d]["lookup"] = "fetch_failed"
            continue
        for w in js.get("results", []):
            d = (w.get("doi") or "").lower().replace("https://doi.org/", "")
            if d not in out:
                continue
            oa, loc = w.get("open_access") or {}, w.get("best_oa_location") or {}
            auths = w.get("authorships") or []
            names = [(a.get("author") or {}).get("display_name", "") for a in auths]
            last = auths[-1] if auths else {}
            out[d].update({
                "is_oa": oa.get("is_oa"), "oa_status": oa.get("oa_status"),
                "landing_url": loc.get("landing_page_url") or "", "pdf_url": loc.get("pdf_url") or "",
                "host_type": (loc.get("source") or {}).get("type", "") if loc else "",
                "oa_licence": loc.get("license") or "", "version": loc.get("version") or "",
                "authors": "; ".join(names), "last_author": names[-1] if names else "",
                "last_author_institutions": "; ".join(x.get("display_name", "") for x in (last.get("institutions") or [])),
                "corresponding_authors": "; ".join(n for n, a in zip(names, auths) if a.get("is_corresponding")),
                "lookup": "ok"})
        print(f"  {time.strftime('%H:%M:%S')} batch {i // 50 + 1}/{(len(dois) + 49) // 50}", flush=True)
        time.sleep(2)
    with open(os.path.join(OUTDIR, "record_oa_lookup.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out.values())
    rows = list(out.values())
    print("looked up:", len(rows), "| open:", sum(r.get("is_oa") is True for r in rows),
          "| with pdf url:", sum(bool(r.get("pdf_url")) for r in rows),
          "| failed:", sum(r["lookup"] == "fetch_failed" for r in rows),
          "| not found:", sum(r["lookup"] == "not found" for r in rows))


if __name__ == "__main__":
    main(sys.argv[1])
