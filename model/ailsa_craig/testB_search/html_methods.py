"""Test-B search: Methods-only view from an open HTML copy (protocol 5.2/5.3 for design_screen_record papers)
(AI-written, Claude, 2026-12-12).

For each DOI with an open copy (record_oa_lookup.csv), the open landing page (or a PMC page, through PMC OAI JATS)
is fetched into memory only. The script finds a heading element (h1-h4) whose text is a Methods heading (same
regexes as methods_extract.py), cuts the text up to the next heading of the same or higher level, and prints the
same compact view as `methods_extract.py --compact --focus`: verified heading, design sentences only, outcome
sentences dropped unseen with counts. Nothing else of the page is printed or saved. PDFs are not parsed (no PDF
library in the environment); such papers are reported as "open copy is PDF only".

Run from the repository root:
  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/html_methods.py DOI [DOI ...]
"""
from __future__ import annotations

import csv
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR, _get, normalise  # noqa: E402
import methods_extract as me  # noqa: E402

HEAD = re.compile(r"<h([1-4])\b[^>]*>(.*?)</h\1>", re.S | re.I)
METHODS_TITLE = re.compile(r"^\s*(?:\d+(?:\.\d+)*\.?\s*)?(?:materials?\s*(?:and|&)\s*methods|methods|experimental"
                           r"(?:\s+procedures?|\s+section)?|methodology|material\s+and\s+methods)\s*$", re.I)


def text_of(x: str) -> str:
    x = re.sub(r"<(script|style|figure|table|figcaption|nav|aside)\b.*?</\1>", " ", x, flags=re.S | re.I)
    x = re.sub(r"<[^>]+>", " ", x)
    return re.sub(r"\s+", " ", html.unescape(x)).strip()


def methods_from_html(page: str) -> tuple[str, str] | None:
    heads = list(HEAD.finditer(page))
    for k, m in enumerate(heads):
        title = text_of(m.group(2))
        if METHODS_TITLE.match(title) and not me.BAD_HEAD.search(title):
            lvl = int(m.group(1))
            end = len(page)
            for n in heads[k + 1:]:
                if int(n.group(1)) <= lvl:
                    end = n.start()
                    break
            return title, page[m.end():end]
    return None


def show(doi: str, row: dict) -> None:
    url = row.get("landing_url") or f"https://doi.org/{doi}"
    print(f"## {doi} | last={row.get('last_author', '')} | inst={row.get('last_author_institutions', '')[:90]} "
          f"| oa={row.get('oa_status', '')} {row.get('oa_licence', '')}")
    pmc = re.search(r"PMC\d+", url)
    if pmc:
        me.compact(pmc.group(0))
        return
    try:
        raw = _get(url, 60)
        page = raw.decode("utf-8", errors="ignore") if isinstance(raw, bytes) else str(raw)
    except Exception as e:
        print(f"   OPEN COPY NOT READABLE ({type(e).__name__}{': ' + str(e)[:40] if 'HTTP' in str(e) else ''})")
        return
    if page[:5] == "%PDF-":
        print("   OPEN COPY IS PDF ONLY (not parsed)")
        return
    page = normalise(page)
    got = methods_from_html(page)
    del page
    if not got:
        print("   NO METHODS HEADING IN OPEN HTML")
        return
    title, sec = got
    kept, dropped, drop_eth = [], 0, 0
    for s_ in re.split(r"(?<=[.;])\s+(?=[A-Z(])", text_of(sec)):
        if me.OUTCOME.search(s_):
            dropped += 1
            drop_eth += bool(re.search(r"ethylene|C2H4", s_, re.I))
        elif me.CRIT.search(s_) or me.CRIT_F.search(s_):
            kept.append(s_[:230])
    del sec
    print(f"   [Methods: '{title[:40]}' (HTML); {len(kept)} design sentences, {dropped} dropped unseen, of which "
          f"{drop_eth} name ethylene; kept ethylene sentences: {sum(bool(re.search(r'ethylene|C2H4', k, re.I)) for k in kept)}]")
    pri = lambda x: (0 if re.search(r"ailsa|alisa", x, re.I) else 1 if re.search(r"ethylene|C2H4", x, re.I)
                     else 2 if re.search(r"detach|after harvest|stored|storage|harvested", x, re.I) else 3)
    for s_ in sorted(kept, key=pri)[:25]:
        print("   *", s_)


def main(dois: list[str]) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    me.FOCUS = True
    look = {r["doi"]: r for r in csv.DictReader(open(os.path.join(OUTDIR, "record_oa_lookup.csv"), encoding="utf-8"))}
    for d in dois:
        show(d.lower(), look.get(d.lower(), {}))


if __name__ == "__main__":
    main(sys.argv[1:])
