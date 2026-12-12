"""Test-B search: cut out the Methods section of an open full text before anyone reads it (protocol sections 1.0
rule 2 and 1.1 rule 5) (AI-written, Claude, 2026-12-11).

For each PMCID given, the Europe PMC JATS XML is held in memory only. The script:
1. prints bibliographic design fields: title, journal, year, last author, corresponding author(s) (names only),
   affiliations, licence;
2. finds top-level body sections whose heading is a Methods heading (materials/methods/experimental procedures/
   plant material) and does NOT contain "result" or "discussion"; if none is found it prints "NO METHODS HEADING"
   and nothing else from the body;
3. prints, from those sections only, the sentences that name a design keyword and contain no outcome wording
   (outcome sentences are dropped unseen; the count of dropped sentences is printed). Figure captions, tables,
   abstract, Results, Discussion and supplements are never printed.
Nothing is saved.

Run from the repository root:
  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/methods_extract.py PMC1234567 [PMC...]
"""
from __future__ import annotations

import html
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import EPMC, fulltext_xml, get_text, normalise  # noqa: E402

METHODS_HEAD = re.compile(r"method|material|experimental (?:procedure|section|design)|plant growth|"
                          r"plant material", re.I)
BAD_HEAD = re.compile(r"result|discussion|conclusion|introduction|supplement|abstract|summary", re.I)
DESIGN = re.compile(r"ailsa|alisa|craig|cultivar|\bcv\b|fruit|harvest|detach|stor|temperature|°C|ºC|degrees|"
                    r"ethylene|C2H4|jar|container|seal|incubat|chamber|headspace|chromatograph|\bGC\b|"
                    r"photoacoustic|ETD|laser|\bdays?\b|\bhours?\b|\bh\b|mature[\s\-]green|breaker|\bMG\b|\bBr\b|"
                    r"\bDPA\b|anthesis|greenhouse|glasshouse|grown|1-MCP|methylcyclopropene|control|wild[\s\-]type|"
                    r"\bWT\b|vine|ventilat|desiccator|vial|syringe|weigh|fresh weight|replicate|nL|µL|μL|uL|"
                    r"ppm|ppb|scrub|KOH|soda lime|air[\s\-]?flow|flow[\s\-]through|plant material|seeds?", re.I)
OUTCOME = re.compile(r"higher|lower|increas|decreas|reduc|delay|peak|signific|\bthan\b|compared|similar|differ|"
                     r"enhanc|inhibit|suppress|acceler|promot|maxim|climacteric rise|burst|\bfold\b|earlier|later|"
                     r"result|showed|shown|reveal|indicat|observed|found that|exhibit", re.I)
MAX_SENT = 30
PRIORITY = re.compile(r"plant material|plant growth|growth condition|material|ethylene|storage|harvest|treatment|"
                      r"fruit|sampl|respiration|1-MCP|post[\s\-]?harvest|ripening|experimental design|gas", re.I)
NARROW = re.compile(r"ailsa|alisa|detach|stored|storage|ethylene|C2H4|headspace|jar|sealed|after harvest|"
                    r"harvested at|1-MCP", re.I)


def strip(x: str) -> str:
    x = re.sub(r"<(fig|table-wrap|caption|supplementary-material|disp-formula)\b.*?</\1>", " ", x, flags=re.S)
    x = re.sub(r"<[^>]+>", " ", x)
    return re.sub(r"\s+", " ", html.unescape(x)).strip()


def top_sections(body: str) -> list[tuple[str, str]]:
    """Top-level <sec> elements of <body> with their title (depth-aware scan)."""
    out, depth, start = [], 0, None
    for m in re.finditer(r"<sec\b[^>]*>|</sec>", body):
        if m.group(0).startswith("<sec"):
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and start is not None:
                sec = body[start:m.end()]
                t = re.search(r"<title>(.*?)</title>", sec, re.S)
                st = re.search(r'sec-type="([^"]+)"', sec[:200])
                out.append(((strip(t.group(1)) if t else "") + (f" [sec-type={st.group(1)}]" if st else ""), sec))
                start = None
    return out


LIMIT = 9
CRIT = re.compile(r"ethylene|C2H4|detach|after harvest|stored|storage|harvested|harvest at|jar|container|seal|"
                  r"headspace|incubat|°C|ºC|1-MCP|ailsa|alisa|vine|ventilat|scrub|KOH|flow", re.I)


FOCUS = False
CRIT_F = re.compile(r"control|untreated|mock|wild[\s\-]type|\bWT\b|\bdays?\b|interval|every|daily|sampled|"
                    r"measured|\bnl\b|µl|μl|\bh-1|per hour|g-1|kg", re.I)


def compact(pmcid: str) -> None:
    """Short design view: title, PI, first affiliation, licence, and up to 12 Methods sentences that name an
    ethylene assay, harvest/detachment, storage, enclosure or temperature (outcome sentences dropped unseen)."""
    try:
        txt = fulltext_xml(pmcid)
    except Exception:
        print(f"## {pmcid}: FETCH FAILED")
        return
    if not txt:
        print(f"## {pmcid}: NO FULL TEXT")
        return
    txt = normalise(txt)
    front = (re.search(r"<front\b[^>]*>(.*?)</front>", txt, re.S) or re.search(r"(.*)", "")).group(1)
    body = (re.search(r"<body\b[^>]*>(.*?)</body>", txt, re.S) or re.search(r"(.*)", "")).group(1)
    back = re.sub(r"<ref-list\b.*?</ref-list>", " ", (re.search(r"<back\b[^>]*>(.*?)</back>", txt, re.S) or re.search(r"(.*)", "")).group(1), flags=re.S)
    del txt
    title = strip((re.search(r"<article-title>(.*?)</article-title>", front, re.S) or re.search(r"(.*)", "")).group(1))
    contribs = re.findall(r'<contrib\b[^>]*contrib-type="author"[^>]*>.*?</contrib>', front, re.S)
    def nm(c):
        sn = re.search(r"<surname>(.*?)</surname>", c, re.S)
        gn = re.search(r"<given-names[^>]*>(.*?)</given-names>", c, re.S)
        return (strip(gn.group(1)) + " " if gn else "") + (strip(sn.group(1)) if sn else "")
    corr = [nm(c) for c in contribs if 'corresp="yes"' in c or 'ref-type="corresp"' in c]
    affs = [strip(a) for a in re.findall(r"<aff\b[^>]*>(.*?)</aff>", front, re.S)]
    lic = re.search(r'<license[^>]*xlink:href="([^"]+)"', front) or re.search(r"(creativecommons\.org/[a-z/.\-0-9]+)", front)
    print(f"## {pmcid} | {title[:110]}")
    print(f"   last={nm(contribs[-1]) if contribs else ''} | corr={'; '.join(corr)} | lic={lic.group(1) if lic else 'none'}")
    print(f"   aff1={(affs[0] if affs else '')[:150]}")
    secs = [(h, sx) for h, sx in top_sections(body) if METHODS_HEAD.search(h) and not BAD_HEAD.search(h)]
    if not secs:
        # fallback: Methods-titled <sec> at any depth in body or back matter (only the matched heading is printed)
        for m in re.finditer(r"<sec\b[^>]*>\s*(?:<label>.*?</label>\s*)?<title>(.*?)</title>", body + back, re.S):
            h = strip(m.group(1))
            if re.match(r"\s*(?:\d+\.?\s*)?(?:materials?\s+and\s+methods|methods|online methods|experimental procedures|"
                        r"star\W*methods|materials? and experimental)", h, re.I) and not BAD_HEAD.search(h):
                rest = (body + back)[m.start():]
                secs = [x for x in top_sections(rest)[:1]]
                if secs:
                    secs = [(h + " [nested/back fallback]", secs[0][1])]
                    break
    if not secs:
        print("   NO METHODS HEADING")
        return
    kept, dropped, drop_eth = [], 0, 0
    for h, sx in secs:
        inner = sx[sx.index(">") + 1:sx.rindex("</sec>")]
        for sh, sub in (top_sections(inner) or [(h, sx)]):
            if BAD_HEAD.search(sh):
                continue
            for s_ in re.split(r"(?<=[.;])\s+(?=[A-Z(])", strip(sub)):
                if OUTCOME.search(s_):
                    dropped += 1
                    drop_eth += bool(re.search(r"ethylene|C2H4", s_, re.I))
                elif CRIT.search(s_) or (FOCUS and CRIT_F.search(s_)):
                    kept.append(s_[:230])
    print(f"   [Methods: '{secs[0][0][:40]}'; {len(kept)} design sentences, {dropped} dropped unseen, of which {drop_eth} name ethylene; "
          f"kept ethylene sentences: {sum(bool(re.search(r'ethylene|C2H4', k, re.I)) for k in kept)}]")
    pri = lambda x: (0 if re.search(r"ailsa|alisa", x, re.I) else 1 if re.search(r"ethylene|C2H4", x, re.I)
                     else 2 if re.search(r"detach|after harvest|stored|storage|harvested", x, re.I) else 3)
    for s_ in sorted(kept, key=pri)[:LIMIT]:
        print("   *", s_)


def main(ids: list[str]) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    global LIMIT
    if ids and ids[0].startswith("--compact"):
        if "=" in ids[0]:
            LIMIT = int(ids[0].split("=")[1])
        global FOCUS
        if len(ids) > 1 and ids[1] == "--focus":
            FOCUS, ids = True, ids[:1] + ids[2:]
        for pmcid in ids[1:]:
            compact(pmcid)
        return
    for pmcid in ids:
        print("=" * 100)
        try:
            txt = fulltext_xml(pmcid)
        except Exception:
            txt = None
        if not txt:
            print(pmcid, "FULL TEXT NOT AVAILABLE")
            continue
        txt = normalise(txt)
        front = (re.search(r"<front\b[^>]*>(.*?)</front>", txt, re.S) or re.search(r"(.*)", "")).group(1)
        body = (re.search(r"<body\b[^>]*>(.*?)</body>", txt, re.S) or re.search(r"(.*)", "")).group(1)
        del txt
        title = strip((re.search(r"<article-title>(.*?)</article-title>", front, re.S) or re.search(r"(.*)", "")).group(1))
        journal = strip((re.search(r"<journal-title>(.*?)</journal-title>", front, re.S) or re.search(r"(.*)", "")).group(1))
        year = (re.search(r"<year>(\d{4})</year>", front) or re.search(r"(.*)", "")).group(1)
        contribs = re.findall(r'<contrib\b[^>]*contrib-type="author"[^>]*>.*?</contrib>', front, re.S)
        names = []
        for c in contribs:
            sn = re.search(r"<surname>(.*?)</surname>", c, re.S)
            gn = re.search(r"<given-names[^>]*>(.*?)</given-names>", c, re.S)
            corr = 'corresp="yes"' in c or 'ref-type="corresp"' in c
            names.append(((strip(gn.group(1)) + " " if gn else "") + (strip(sn.group(1)) if sn else strip(c)[:40]), corr))
        affs = [strip(a) for a in re.findall(r"<aff\b[^>]*>(.*?)</aff>", front, re.S)]
        lic = re.search(r'<license[^>]*xlink:href="([^"]+)"', front) or re.search(r"(creativecommons\.org/[a-z/.\-0-9]+)",
                                                                                 front)
        print(f"{pmcid} | {year} | {journal}\nTITLE: {title}")
        print("AUTHORS:", "; ".join(n + (" (corresp)" if c else "") for n, c in names))
        print("LAST AUTHOR:", names[-1][0] if names else "")
        for a in affs[:8]:
            print("AFF:", a[:220])
        print("LICENCE:", lic.group(1) if lic else "not stated in XML")
        secs = [(h, s) for h, s in top_sections(body) if METHODS_HEAD.search(h) and not BAD_HEAD.search(h)]
        if not secs:
            print("NO METHODS HEADING (headings present:",
                  " | ".join(re.sub(r"\[.*?\]", "", h).strip()[:40] for h, _ in top_sections(body)) + ")")
            continue
        for head, sec in secs:
            print(f"--- METHODS HEADING VERIFIED: '{head}'")
            inner = sec[sec.index(">") + 1:sec.rindex("</sec>")]
            subs = top_sections(inner) or [(head, sec)]
            for sub_head, sub in subs:
                if BAD_HEAD.search(sub_head):
                    print(f"  ## skipped subsection with a non-Methods heading")
                    continue
                prio = bool(PRIORITY.search(sub_head))
                text = strip(sub)
                sents = re.split(r"(?<=[.;])\s+(?=[A-Z(])", text)
                kept, dropped = [], 0
                for s_ in sents:
                    if OUTCOME.search(s_):
                        dropped += 1
                    elif (DESIGN if prio else NARROW).search(s_):
                        kept.append(s_[:320])
                print(f"  ## {re.sub(r'\[.*?\]', '', sub_head).strip()[:90]} ({'priority' if prio else 'other'}; "
                      f"{len(kept)} kept, {dropped} dropped unseen for outcome wording)")
                for s_ in kept[:MAX_SENT if prio else 6]:
                    print("    *", s_)


if __name__ == "__main__":
    main(sys.argv[1:])
