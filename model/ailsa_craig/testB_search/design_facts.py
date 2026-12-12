"""Test-B search: manual design screen record (protocol sections 5.3 and 6) (AI-written, Claude, 2026-12-11).

The design facts below were read by the search session from script-extracted Methods text only
(`methods_extract.py`: heading verified, outcome sentences dropped unseen, no captions, no Results). They are
DESIGN FACTS ONLY: no ethylene value, peak, curve shape or treatment effect is recorded. Papers without an open
full text are listed with "not read (needs paywalled access)" and verdict "unclear".

Rule verdicts: pass / fail / unclear (X7: "n/a (no extraction)"). Paper verdict: eligible (all pass), unclear
(none fail, >= 1 unclear), ineligible (any fail).

Writes results/ailsa_craig_testB_search/design_screen.csv.
Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/design_facts.py
"""
from __future__ import annotations

import csv
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR  # noqa: E402

COLS = ["key", "doi", "pmcid", "year", "title", "journal", "screened_from", "institute_of_measurement",
        "institute_key", "country", "last_author", "corresponding_authors", "detached", "untreated_wt_ac_arm",
        "enclosure", "storage_temp_C", "time_origin", "n_time_points", "units", "open_access", "licence",
        "X1", "X2", "X3", "X5", "X6", "X7", "verdict", "reason", "exposure", "notes"]

# One dict per screened paper; filled in by hand from the Methods extracts (design facts only).
FACTS: list[dict] = []

# Short form for papers that fail on design facts: (pmcid, doi, X1, X2, X3, X5, reason). Read 2026-12-11.
INELIGIBLE_SHORT = [
    ("PMC13046590", "10.1007/s10886-026-01703-9", "fail", "pass", "unclear", "fail", "flooding study; leaves/plant volatiles; no fruit ethylene time course in Methods"),
    ("PMC10444710", "10.1007/s44154-023-00106-0", "fail", "fail", "unclear", "fail", "detached leaves inoculated with Botrytis; no fruit ethylene assay"),
    ("PMC7459340", "10.1038/s41438-020-00353-6", "fail", "unclear", "unclear", "fail", "genotyping study; no fruit ethylene assay"),
    ("PMC7603502", "10.1038/s41438-020-00397-8", "fail", "unclear", "unclear", "fail", "review (no Methods, no own data)"),
    ("PMC10409745", "10.1038/s41467-023-40472-x", "fail", "fail", "unclear", "fail", "nematode/root study; no fruit ethylene assay"),
    ("PMC10556095", "10.1038/s41467-023-41916-0", "fail", "unclear", "unclear", "fail", "Brassica male sterility; Ailsa Craig only as a transformation host"),
    ("PMC12343845", "10.1038/s41467-025-62850-3", "unclear", "fail", "unclear", "fail", "apple genomics; tomato ethylene only after infection at 2 time points"),
    ("PMC12177070", "10.1038/s41538-025-00477-w", "fail", "unclear", "unclear", "fail", "review (no Methods, no own data)"),
    ("PMC5561264", "10.1038/s41598-017-08806-0", "fail", "unclear", "unclear", "fail", "circRNA study; no ethylene assay in Methods"),
    ("PMC5578996", "10.1038/s41598-017-10399-7", "fail", "fail", "unclear", "fail", "leaf stress study; no fruit ethylene assay"),
    ("PMC6368595", "10.1038/s41598-018-38170-6", "fail", "pass", "pass", "fail", "fruit harvested at Br and Br+5 for 3 h jar assays (stage series, 2 points)"),
    ("PMC7713427", "10.1038/s42003-020-01474-3", "fail", "unclear", "unclear", "fail", "carotenoid study; fruit harvested at stages; no ethylene assay in Methods"),
    ("PMC9714257", "10.1093/hr/uhac198", "fail", "fail", "unclear", "fail", "drought study; no fruit ethylene assay"),
    ("PMC9832867", "10.1093/hr/uhac236", "fail", "pass", "pass", "fail", "ethylene measured on fruit harvested at B+4 only (single time point, 3 h open-bottle/jar assay)"),
    ("PMC10500152", "10.1093/hr/uhad158", "fail", "unclear", "unclear", "fail", "peach study; Ailsa Craig only as a transformation host; no tomato ethylene assay"),
    ("PMC11233857", "10.1093/hr/uhae145", "pass", "unclear", "unclear", "fail", "cell-wall study; fruit stored 23 C after B+3 but no ethylene assay in Methods"),
]
# Unclear after the Methods read (design facts that the Methods do not settle): full rows filled in build step.
UNCLEAR_SHORT = [
    ("PMC3688073", "10.1016/j.cub.2013.04.072", "unclear", "unclear", "unclear", "unclear", "no Methods section in the main text (Methods in the supplement, not read); cultivar not confirmed"),
    ("PMC8166902", "10.1038/s41438-021-00563-6", "unclear", "unclear", "unclear", "unclear", "fruit ethylene 'based on previous methods'; detachment, storage and time points not stated in Methods"),
    ("PMC5527083", "10.1038/s41598-017-06622-0", "unclear", "unclear", "unclear", "unclear", "MG fruit in sealed jars for ethylene/1-MCP treatment; whether an air control's ethylene production is followed over time not stated in kept Methods"),
    ("PMC12184660", "10.1073/pnas.2503732122", "unclear", "unclear", "unclear", "unclear", "ethylene methods only in the supplement (not read); Micro-Tom and Ailsa Craig; stage sampling"),
]
# Read but awaiting a re-extraction with dropped-sentence counts (first extractor version had no counts).
RECHECK = ["PMC8374504", "PMC9788949", "PMC12536594", "PMC12785153", "PMC6370854"]


NOTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_screen_notes.tsv")


def expand() -> None:
    """Short rows from the lists above plus design_screen_notes.tsv (pmcid, doi, X1, X2, X3, X5, reason);
    later rows for the same PMCID override earlier ones; full FACTS rows override short rows."""
    short = {}
    for items in (INELIGIBLE_SHORT, UNCLEAR_SHORT):
        for it in items:
            short[it[0]] = it
    if os.path.exists(NOTES):
        for row in csv.reader(open(NOTES, encoding="utf-8"), delimiter="	"):
            if row and not row[0].startswith("#"):
                short[row[0]] = tuple(row[:7])
    full = {f["key"] for f in FACTS}
    scr = {r["pmcid"]: r for r in csv.DictReader(open(os.path.join(OUTDIR, "screening.csv"), encoding="utf-8"))
           if r.get("pmcid")}
    for pmcid, doi, x1, x2, x3, x5, why in short.values():
        # the DOI, year, title and journal always come from screening.csv (typed DOIs are only placeholders)
        meta = scr.get(pmcid, {})
        doi = meta.get("doi") or ("" if doi.startswith("PMC") else doi)
        if pmcid in full:
            continue
        FACTS.append({"key": pmcid, "pmcid": pmcid, "doi": doi, "year": meta.get("year", ""),
                      "title": meta.get("title", ""), "journal": meta.get("journal", ""),
                      "screened_from": "Methods (script-extracted, compact)",
                      "X1": x1, "X2": x2, "X3": x3, "X5": x5, "X6": "pass", "reason": why})


def _old_expand() -> None:
    for group, items in (("ineligible", INELIGIBLE_SHORT), ("unclear", UNCLEAR_SHORT)):
        for pmcid, doi, x1, x2, x3, x5, why in items:
            FACTS.append({"key": pmcid, "pmcid": pmcid, "doi": doi, "screened_from": "Methods (script-extracted, compact)",
                          "X1": x1, "X2": x2, "X3": x3, "X5": x5, "X6": "pass", "reason": why})


FULL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_facts_candidates.tsv")


def add_full_facts() -> None:
    """Design facts for eligible/unclear papers (design_facts_candidates.tsv, header = COLS names); non-empty
    fields override the short rows. Bibliographic fields (DOI, title, year) are never typed here."""
    if not os.path.exists(FULL):
        return
    by = {f["key"]: f for f in FACTS}
    for row in csv.DictReader((l for l in open(FULL, encoding="utf-8") if not l.startswith("#")), delimiter=chr(9)):
        f = by.get(row["key"])
        if f is None:
            raise SystemExit(f"design_facts_candidates.tsv: unknown key {row['key']}")
        f.update({k: v for k, v in row.items() if v and k not in ("doi", "title", "year", "journal")})


HTML_READ = {   # design_screen_record papers whose Methods were read from an open HTML copy (html_methods.py)
    "10.1007/s11756-022-01229-x": ("unclear", "fail", "unclear", "fail", "cultivar Fen Gui Fei 455, not Ailsa Craig; no ethylene assay"),
    "10.3390/agronomy13123069": ("fail", "fail", "unclear", "fail", "root/irrigation plant study"),
    "10.3390/crops5060077": ("fail", "fail", "unclear", "fail", "leaf photosynthesis study"),
    "10.3390/horticulturae8010045": ("fail", "fail", "unclear", "fail", "leaf and root ethylene; no fruit series"),
    "10.5772/58239": ("fail", "unclear", "unclear", "fail", "organic production fruit quality; no ethylene assay"),
    "10.1007/s10725-022-00863-4": ("unclear", "unclear", "unclear", "unclear", "Methods heading found in open HTML but its text is not in the page (not readable by script)"),
    "10.5010/jpb.2020.47.2.172": ("unclear", "unclear", "unclear", "unclear", "Methods heading found in open HTML but its text is not in the page (not readable by script)"),
}
ACCESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "record_route_access.tsv")


def add_record_route() -> None:
    """design_screen_record papers (no open JATS): Methods read from an open HTML copy where possible (HTML_READ);
    all others are 'unclear' with their access status (protocol 5.2: needs paywalled access, DOI recorded)."""
    scr = [r for r in csv.DictReader(open(os.path.join(OUTDIR, "screening.csv"), encoding="utf-8"))
           if r.get("final_route") == "design_screen_record"]
    look = {r["doi"]: r for r in csv.DictReader(open(os.path.join(OUTDIR, "record_oa_lookup.csv"), encoding="utf-8"))}
    acc = {}
    if os.path.exists(ACCESS):
        for row in csv.DictReader((l for l in open(ACCESS, encoding="utf-8") if not l.startswith("#")), delimiter=chr(9)):
            acc[row["doi"]] = row["access"]
    for i, r in enumerate(scr, 1):
        doi = (r.get("doi") or "").lower()
        lk = look.get(doi, {})
        if r.get("pmcid"):
            access = "PMC website copy, not in the PMC open-access subset (not retrieved by script)"
        elif not doi:
            access = "no DOI (thesis, chapter or report); full text not located"
        elif doi in acc:
            access = acc[doi]
        elif lk.get("is_oa") == "False" or lk.get("lookup") == "ok":
            access = "no open copy: needs paywalled access"
        else:
            access = "not found in OpenAlex: needs paywalled access"
        x = HTML_READ.get(doi, ("unclear", "unclear", "unclear", "unclear", access))
        x6 = "pass"
        if re.search(r"/v\d+/(?:review|decision|author-response)", doi):
            x6, x = "fail", (x[0], x[1], x[2], x[3], "peer-review record attached to another DOI, not a paper")
        FACTS.append({"key": f"R{i:03d}", "doi": doi, "pmcid": r.get("pmcid", ""), "year": r.get("year", ""),
                      "title": r.get("title", ""), "journal": r.get("journal", ""),
                      "screened_from": ("Methods (open HTML, script-extracted)" if doi in HTML_READ else
                                        "record only (" + r.get("screen_reason", "")[:60] + ")"),
                      "institute_of_measurement": lk.get("last_author_institutions", ""),
                      "institute_key": ("OA:" + lk["last_author_institutions"].split(";")[0].strip())
                                       if lk.get("last_author_institutions") else "",
                      "last_author": lk.get("last_author", ""), "corresponding_authors": lk.get("corresponding_authors", ""),
                      "open_access": {"True": "yes", "False": "no"}.get(lk.get("is_oa", ""), "unknown"),
                      "licence": lk.get("oa_licence", ""),
                      "X1": x[0], "X2": x[1], "X3": x[2], "X5": x[3], "X6": x6, "reason": x[4], "notes": access})


def verdict(f: dict) -> str:
    rules = [f[k] for k in ("X1", "X2", "X3", "X5", "X6")]
    if "fail" in rules:
        return "ineligible"
    return "unclear" if "unclear" in rules else "eligible"


def main() -> None:
    expand()
    add_record_route()
    add_full_facts()
    pc = os.path.join(OUTDIR, "presence_check.csv")       # written by presence_check.py from a previous run
    if os.path.exists(pc):
        st = {r["key"]: r["status"] for r in csv.DictReader(open(pc, encoding="utf-8"))}
        for f in FACTS:
            if not f.get("exposure") and st.get(f["key"], "").endswith("treated as exposed"):
                f["exposure"] = "prior contact (presence check: DOI or title in project files near value/curve wording), treated as exposed"
    rows = []
    for f in FACTS:
        r = {c: f.get(c, "") for c in COLS}
        r["X7"] = r["X7"] or "n/a (no extraction)"
        r["verdict"] = verdict(r)
        r["exposure"] = r["exposure"] or "not exposed"
        rows.append(r)
    with open(os.path.join(OUTDIR, "design_screen.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "papers screened:", dict(Counter(r["verdict"] for r in rows)))


if __name__ == "__main__":
    main()
