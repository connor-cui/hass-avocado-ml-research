"""Phase 1: build the Micro-Tom inventory, duplicates and lab clusters (AI-written, Claude, 2026-12-10).

Inputs (design facts only): results/inventory/design_screen/batch_*_{input,output}.csv, data/micro-tom_exposure_audit.md
(classes copied into EXPOSURE below). Outputs:
  data/micro-tom_inventory.csv   one row per included/unclear paper (design facts, grade, clusters, exposure)
  data/micro-tom_duplicates.csv  duplicate records and the row they duplicate
  data/micro-tom_clusters.csv    clusters under the primary rule and the "strict clusters" sensitivity

Cluster rule (search protocol section 4, fixed before the inventory): papers are linked by (a) a shared PI (last or
corresponding author), (b) the same institute of measurement, (c) >= 2 shared authors, (d) shared seed lot/plants/
chamber (none stated in any row, so unused). Strict: also linked when a PI of one paper is an author of the other.
Clusters are connected components. Institute keys are assigned by hand in INSTITUTE from the screeners'
`institute_of_measurement` cells (department-level; a university counts once when departments are not named);
where a unit sits inside another (e.g. a national key lab inside a college) they are merged, the cautious choice.
Author lists missing from the search records are fetched from Crossref (bibliographic fields only).

Run from cultivar_models/micro-tom:  python -I micro_tom/inventory_build.py
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inventory_search import UA  # noqa: E402

DS = os.path.join("results", "inventory", "design_screen")

# Hand-assigned institute-of-measurement keys (from the design-screen cells; reasons in docs/micro-tom_inventory.md).
INSTITUTE = {
    "C008": "AR-Rosario-CEFOBI", "C201": "AR-Rosario-unv", "C234": "AR-Rosario-IBR",
    "C063": "AR-LaPlata-INFIVE", "C266": "AR-LaPlata-INFIVE", "C272": "AR-LaPlata-INFIVE",
    "C009": "UK-JohnInnes",
    "C017": "CN-NWAFU-Hort", "C022": "CN-NWAFU-Hort", "C054": "CN-NWAFU-Hort",
    "C018": "FR-Toulouse-GBF", "C020": "FR-Toulouse-GBF", "C040": "FR-Toulouse-GBF", "C057": "FR-Toulouse-GBF",
    "C117": "FR-Toulouse-GBF",
    "C027": "BR-USP-IB-Botanica", "C035": "BR-USP-IB-Botanica",
    "C064": "BR-USP-FCF-FoodNutrition", "C298": "BR-USP-FCF-FoodNutrition",
    "C029": "CN-CAU-Hort", "C038": "CN-CAU-Hort", "C177": "CN-CAU-FoodSci",
    "C042": "CN-Chongqing-LifeSci", "C085": "CN-Chongqing-LifeSci",
    "C077": "CN-SCAU-Hort", "C091": "CN-SCAU-Hort",
    "C094": "CN-Shenzhen-LifeSci",
    "C106": "JP-Tsukuba", "C151": "JP-Tsukuba", "C302": "JP-Tsukuba",
    "C111": "IT-Pisa-SantAnna",
    "C114": "ES-Valencia-IBMCP", "C267": "ES-Valencia-IBMCP",
    "C115": "CN-Tianjin-ChemEng",
    "C116": "CN-Hefei-FoodBio",
    "C120": "CN-Sichuan-LifeSci", "C138": "CN-Sichuan-LifeSci", "C142": "CN-Sichuan-LifeSci",
    "C154": "CN-Sichuan-LifeSci", "C278": "CN-Sichuan-LifeSci",
    "C131": "US-UCDavis-PlantSci", "C132": "US-UCDavis-PlantSci", "C224": "US-UCDavis-PlantSci",
    "C225": "US-UCDavis-PlantSci", "C231": "US-UCDavis-PlantSci",
    "C133": "CN-HenanAU-Hort",
    "C141": "CN-GansuAU-Hort", "C176": "CN-GansuAU-Hort", "C293": "CN-GansuAU-Hort",
    "C150": "CN-HZAU-Hort", "C283": "CN-HZAU-Hort",
    "C153": "IL-Volcani-Postharvest",
    "C156": "CN-ShenyangAU-Hort", "C159": "CN-ShandongAU-Hort",
    "C162": "CN-NJAU-Hort", "C289": "CN-NJAU-LifeSci",
    "C179": "JP-Shizuoka-Agr", "C185": "CN-GDAAS-FruitTree",
    "C208": "FR-Bordeaux-INRA-unv", "C217": "TN-Tunis-Sciences",
    "C235": "MX-Sinaloa", "C252": "CN-HZAU-Hort",   # C252: Europe PMC affiliation = MOE Key Lab of Horticultural Plant Biology (HZAU)
    "C299": "CN-SUSTech-Biology", "C300": "TR-Akdeniz-Hort", "C301": "JP-Meijo-Agr",   # C301 from the paywalled full text (corresponding address)
    "C316": "CN-NWAFU-Hort", "C324": "CN-Chongqing-LifeSci", "C350": "CN-ZJU-Hort",   # batches 7-8
    "C390": "BR-USP-IB-Botanica", "C391": "BR-USP-FCF-FoodNutrition",   # batch 9 theses (C390 = thesis of C035)
    "C442": "BR-UFPel",   # batch 11: screener could not verify the department; Toulouse co-authors (links by authors, not by key)
}
DUPLICATES = {"C267": ("C114", "bioRxiv preprint of the published paper"),
              "C272": ("C266", "same study, second record (screener note)"),
              "C390": ("C035", "PhD thesis version of the published paper (batch 9 screener note)")}
# Why some institute keys merge units (one line each; the cautious choice is to merge):
INSTITUTE_REASONS = {
    "FR-Toulouse-GBF": "GBF (INP-ENSAT/INRAE UMR990) and LRSV share the Castanet-Tolosan campus and staff (Pirrello, Bouzayen)",
    "CN-NWAFU-Hort": "College of Horticulture and its state key laboratory are one unit at Northwest A&F University",
    "CN-HZAU-Hort": "the National Key Lab of Horticultural Crop Genetic Improvement and the MOE Key Lab of Horticultural Plant Biology sit in HZAU's College of Horticulture and Forestry",
    "BR-USP-IB-Botanica": "two USP institutes kept apart under rule (b); they are linked by rule (c) anyway",
}
# Spelling variants of one person (same affiliation and co-author network), mapped to one form.
NAME_VARIANTS = {("zouine", "mohammed"): ("zouine", "mohamed"), ("ariizumi", "toru"): ("ariizumi", "tohru")}
# Relatedness that is NOT a link under the rule (recorded per protocol section 6).
RELATEDNESS = {
    "C300": "a Toulouse-affiliated co-author (single non-PI co-author: no link)",
    "C299": "Micro-Tom seed from the Bouzayen lab, Toulouse (seed from another lab: no link)",
    "C040": "seed from the Peres lab, ESALQ-USP (no link)",
    "C151": "WT-B line from Brazil (USP) beside NBRP WT-J (no link)",
    "C231": "seed from the Weiss lab, Hebrew University (no link)",
    "C027": "ESALQ-USP mutant collection (no link)",
    "C035": "ESALQ-USP mutant collection (no link)",
}
# Papers with more than one Micro-Tom WT/control series (from the screeners' cells): key -> [(suffix, label, temp)].
SERIES = {
    "C132": [("a", "20 C arm", "20"), ("b", "12.5 C arm", "12.5"), ("c", "5 then 20 C arm", "5->20")],
    "C106": [("a", "20 C control", "20"), ("b", "5 then 20 C control", "5->20")],
    "C018": [("a", "postharvest bench series", "room temp"), ("b", "on-vine stage series", "n.a.")],
    "C064": [("a", "block 1 (Fig 1C)", "22"), ("b", "block 2 (Fig 6B)", "22")],
    "C301": [("a", "mature-green harvest, stage axis", "20"), ("b", "breaker harvest, stage axis", "20")],
}
SERIES_STAGE = {"C301a": "mature green", "C301b": "breaker"}   # per-series start stage where a paper has two
# Prior exposure of rows that are not starting-inventory papers, from the four-source presence check of
# 2026-12-11 (search protocol section 5; hits classified by a metadata-only subagent). Rows not listed: no hit.
NEW_EXPOSURE: dict[str, str] = {
    "C390": "not exposed (listed in research_notes Micro-Tom inventory from Crossref metadata only; no outcome; content not opened)",
    "C391": "not exposed (listed in research_notes Micro-Tom inventory from Crossref metadata only; no outcome; content not opened)",
    "C176": "partly exposed (a treatment-effect conclusion is stated in a project note; full text read earlier)",
    "C017": "not exposed (full text downloaded and hashed 2026-10-25 for a WT image queue, QUEUE12; no note on its content; not digitised)",
    "C156": "not exposed (article HTML downloaded 2026-10-25, QUEUE01; design noted only; not digitised)",
    "C224": "not exposed (listed as a lead only; not opened)",
    "C038": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C094": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C116": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C133": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C138": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C150": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C151": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C177": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
    "C350": "not exposed (full text screened for design in an earlier session; no outcome in any note; not digitised)",
}
NO_HIT = "not exposed (new in this search; four-source presence check 2026-12-11: no hit)"
SERIES_EXPOSURE = {"C132a": "not exposed (claim page rule: knowing a 20 C peak occurred cannot separate the models)",
                   "C132b": "partly exposed (12.5 C outcome stated in a note)", "C132c": "not exposed",
                   "C106a": "seen", "C106b": "seen (pixel-read earlier)",
                   "C064a": "seen (Fig 1C digitised)", "C064b": "figure viewed (Fig 6 not digitised)"}
EXPOSED_WORDS = ("seen", "partly exposed", "figure viewed")
# Prior-exposure class per starting-inventory paper (data/micro-tom_exposure_audit.md).
EXPOSURE = {"MT-01": "seen", "MT-02": "seen", "MT-03": "figure viewed", "MT-04": "figure viewed",
            "MT-05": "not opened", "MT-06": "partly exposed", "MT-07": "partly exposed", "MT-08": "not exposed",
            "MT-09": "not exposed", "MT-10": "not exposed", "MT-11": "not exposed", "MT-12": "seen",
            "MT-13": "partly exposed", "MT-14": "not exposed (design only)", "MT-15": "partly exposed",
            "MT-16": "20 C not exposed; 12.5 C partly exposed", "MT-17": "not exposed (abstract states no control outcome; full text read earlier)",
            "MT-18": "not exposed", "MT-19": "not exposed (full text read for design)", "MT-20": "not exposed", "MT-21": "partly exposed"}


def norm(name: str) -> tuple[str, str]:
    """Return (family, given) lower-case, accents/hyphens removed. Accepts 'Given Family', 'Family G' or
    'Family, Given'. Given may be a full first name or initials only."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"\(.*?\)|\bunv\.?|metadata", "", s).strip().strip(".")
    if not s:
        return ("", "")
    if "|" in s:                                                     # 'Family|Given' from Crossref
        fam, giv = s.split("|", 1)
    else:
        parts = s.replace(",", " ").split()
        if len(parts) >= 2 and parts[-1].replace(".", "").isupper() and len(parts[-1].replace(".", "")) <= 3:
            fam, giv = " ".join(parts[:-1]), parts[-1]                # 'Family AB'
        elif len(parts) >= 2:
            fam, giv = parts[-1], " ".join(parts[:-1])                # 'Given Family'
        else:
            fam, giv = parts[0], ""
    clean = lambda t: re.sub(r"[^a-z ]", "", t.lower().replace("-", ""))
    out = (clean(fam).replace(" ", ""), clean(giv).strip())
    first = (out[0], out[1].split()[0]) if out[1] else out
    return NAME_VARIANTS.get(first, out)


def same_person(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Same family name and compatible given names. Full first names must match exactly; an initials-only name
    matches on initials only when the other side is also initials-only (so common surnames with one initial,
    e.g. 'Li Y', do not link people whose full names are known to differ)."""
    if not a[0] or a[0] != b[0] or not a[1] or not b[1]:
        return False
    fa, fb = a[1].split()[0], b[1].split()[0]
    full_a, full_b = len(fa) > 2 and not fa.isupper(), len(fb) > 2 and not fb.isupper()
    if full_a and full_b:
        return fa == fb
    ia = "".join(w[0] for w in a[1].split()) if full_a else a[1].replace(" ", "")
    ib = "".join(w[0] for w in b[1].split()) if full_b else b[1].replace(" ", "")
    if full_a != full_b:                                         # one full, one initials: initials must match fully
        return ia == ib and len(ia) >= 2
    return ia == ib


def overlap(xs: list, ys: list) -> list[str]:
    return sorted({f"{x[0]} {x[1]}" for x in xs for y in ys if same_person(x, y)})


CR_CACHE: dict[str, dict] = {}


CR_FILE = os.path.join("results", "inventory", "crossref_authors.json")   # committed, so rebuilds are reproducible
CR_FAILED: list[str] = []


def crossref(doi: str) -> dict:
    """Crossref author list for a DOI. Successful lookups are stored in CR_FILE; a failed lookup is retried once,
    never stored, and reported, so a network error cannot silently change the clusters."""
    if not CR_CACHE and os.path.exists(CR_FILE):
        CR_CACHE.update(json.load(open(CR_FILE, encoding="utf-8")))
    if doi not in CR_CACHE:
        for attempt in range(2):
            try:
                req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers=UA)
                with urllib.request.urlopen(req, timeout=60) as r:
                    msg = json.load(r)["message"]
                CR_CACHE[doi] = {"author": [{"family": a.get("family", ""), "given": a.get("given", "")}
                                            for a in msg.get("author", [])]}
                with open(CR_FILE, "w", encoding="utf-8") as f:
                    json.dump(CR_CACHE, f, ensure_ascii=False, indent=0, sort_keys=True)
                break
            except Exception:
                time.sleep(3)
        else:
            CR_FAILED.append(doi)
            return {}
    return CR_CACHE[doi]


def crossref_authors(doi: str) -> list[str]:
    return [f"{a.get('family', '')}|{a.get('given', '')}" for a in crossref(doi).get("author", [])]


def temp_value(cell: str):
    m = re.match(r"\s*(\d+(?:\.\d+)?)\b", cell or "")
    return float(m.group(1)) if m else None


def domain(r: dict, temp: str, stage: str | None = None) -> str:
    """Claim page section 3 domain, from design cells only. A series that passes the fruit, control and temperature
    rows but starts at another stage than mature green, or uses a ripening-stage axis, is 'conditional': claim page
    section 3 leaves those to a protocol rule, so they are not counted as in domain (fix after the second check)."""
    base = _domain_base(r, temp)
    if not base.startswith("in domain"):
        return base
    stage = (stage if stage is not None else r["harvest_stage"]) or ""
    cond = []
    if not re.search(r"(?<!im)mature[\s\-]?green|\bMG\b", stage, re.I):
        cond.append(f"start stage '{stage}' is not mature green")
    # C301 is listed by key: its time-axis cell mentions storage days, so the general test misses its stage axes
    # (axis type from the 2026-12-11 axis check; protocol draft section 3). Needed, not redundant.
    if re.search(r"stage|score", r["time_axis"] or "", re.I) and not re.search(r"days", r["time_axis"] or "", re.I)             or (r["key"] == "C301"):
        cond.append("ripening-stage axis, not days")
    return f"conditional (protocol rule): {'; '.join(cond)} [{base}]" if cond else base


def _domain_base(r: dict, temp: str) -> str:
    kind, ctrl = r["series_kind"].lower(), r["control_type"].lower()
    if temp == "n.a.":                                   # the on-vine half of a split paper
        kind = "on_vine_stages"
    if r.get("include") == "unclear" or kind.startswith("unv") or not kind or not ctrl or "unv" in ctrl             or r.get("grade") == "D" and r.get("fulltext_seen") != "yes":
        return "unverified design"
    if "on_vine" in kind and "postharvest" not in kind:
        return "out: on-vine stage series"
    if "single" in kind:
        return "out: single time"
    if "->" in temp or "then" in temp or "chill" in (r["notes"] + r["storage_temp_C"]).lower() and "then" in r["storage_temp_C"]:
        return "out: chilling or step temperature"
    t = temp_value(temp)
    if t is None:
        return "temperature unstated: robustness only"
    if t == 12.5:
        return "secondary: 12.5 C extrapolation check"
    if not 20 <= t <= 26:
        return "out: temperature outside 20-26 C"
    if any(w in ctrl for w in ("mock", "buffer", "injected")):
        return "in domain (mock-injected: quality-labelled)"
    if any(w in ctrl for w in ("water spray", "water dip")):
        return "in domain? (water-treated control: protocol to decide)"
    return "in domain"


class DSU:
    def __init__(self, keys):
        self.p = {k: k for k in keys}

    def find(self, k):
        while self.p[k] != k:
            self.p[k] = self.p[self.p[k]]
            k = self.p[k]
        return k

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def clusters(rows, strict: bool) -> dict[str, str]:
    keys = [r["key"] for r in rows]
    d = DSU(keys)
    why: dict[tuple, str] = {}
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            reason = ""
            pi = overlap(a["pis"], b["pis"])
            pa_b, pb_a = overlap(a["pis"], b["auth"]), overlap(b["pis"], a["auth"])
            sh = overlap(a["auth"], b["auth"])
            if pi:
                reason = "a: shared PI " + ", ".join(pi)
            elif INSTITUTE.get(a["key"]) and INSTITUTE.get(a["key"]) == INSTITUTE.get(b["key"]) \
                    and not INSTITUTE[a["key"]].startswith("unv"):
                reason = "b: same institute " + INSTITUTE[a["key"]]
            elif len(sh) >= 2:
                reason = "c: shared authors " + ", ".join(sh)
            elif strict and (pa_b or pb_a):
                reason = "strict: PI of one is author of the other " + ", ".join(sorted(set(pa_b + pb_a)))
            if reason:
                d.union(a["key"], b["key"])
                why[(a["key"], b["key"])] = reason
    comp: dict[str, list[str]] = {}
    for k in keys:
        comp.setdefault(d.find(k), []).append(k)
    label = {}
    for n, members in enumerate(sorted(comp.values(), key=lambda m: m[0]), 1):
        for k in members:
            label[k] = f"{'S' if strict else 'P'}{n:02d}"
    clusters.why = getattr(clusters, "why", {}) | {(k, strict): v for k, v in why.items()}
    return label


def main() -> None:
    import glob
    by_key: dict[str, dict] = {}       # later batches (e.g. batch_paywalled, re-screens) override earlier rows
    def _order(p):                     # numbered batches in numeric order, then named re-screens (batch_paywalled)
        m = re.search(r"batch_(\d+)_output", p)
        return (0, int(m.group(1)), p) if m else (1, 0, p)
    for out_path in sorted(glob.glob(os.path.join(DS, "batch_*_output.csv")), key=_order):
        with open(out_path.replace("_output", "_input"), encoding="utf-8") as f:
            inp = {r["key"]: r for r in csv.DictReader(f)}
        with open(out_path, encoding="utf-8-sig") as f:
            for o in csv.DictReader(f):
                i = inp[o["key"]]
                o.update({k: i[k] for k in ("start_id", "title", "authors", "journal", "year", "pmid", "pmcid")})
                o["doi"] = o["doi"] or i["doi"]
                by_key[o["key"]] = o
    # Cultivar-only recheck (batches 9-12 unclear rows and lab-habit exclusions), rule fixed before its output was seen:
    # confirmed Micro-Tom -> kept; confirmed other cultivar -> excluded; still unverified -> listed apart, not counted.
    # 2026-12-12: every recheck file is read (cultivar_check_output.csv for batches 9-12, cultivar_check_2 for 13-14).
    unverified = []
    for cc_path in sorted(glob.glob(os.path.join(DS, "cultivar_check*_output.csv"))):
        with open(cc_path, encoding="utf-8-sig") as f:
            for c in csv.DictReader(f):
                o = by_key[c["key"]]
                verdict = c["is_microtom"].strip().lower().rstrip(".")
                if verdict == "no":
                    o["include"], o["exclude_reason"] = "no", f"not Micro-Tom (cultivar check: {c['cultivar_found']})"
                elif verdict == "unv":
                    unverified.append({"key": o["key"], "doi": o["doi"], "year": o["year"], "title": o["title"],
                                       "screen_include": o["include"], "evidence_kind": c["evidence_kind"],
                                       "notes": c["notes"]})
                    o["include"] = "cultivar unverified"
                elif verdict == "yes" and o["include"] == "no":
                    o["include"], o["exclude_reason"] = "unclear", ""       # design not yet screened as Micro-Tom
                    o["notes"] = (o["notes"] + "; cultivar check: Micro-Tom confirmed, design to re-screen").strip("; ")
    with open(os.path.join("data", "micro-tom_cultivar_unverified.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["key", "doi", "year", "title", "screen_include", "evidence_kind", "notes"])
        w.writeheader()
        w.writerows(unverified)
    rows = [o for o in by_key.values() if o["include"] in ("yes", "unclear")]
    kept = {o["key"] for o in rows}
    rows = [o for o in rows if o["key"] not in DUPLICATES or DUPLICATES[o["key"]][0] in kept]   # a duplicate follows its paper
    for r in rows:
        cr = crossref(r["doi"]) if r["doi"] else {}
        if not r["title"] and cr.get("title"):
            r["title"] = cr["title"][0]
        if not r["journal"] and cr.get("container-title"):
            r["journal"] = cr["container-title"][0]
        if not r["year"]:
            dp = (cr.get("issued") or {}).get("date-parts") or [[""]]
            r["year"] = str(dp[0][0] or "")
        auth = crossref_authors(r["doi"]) if r["doi"] else []        # full given names where Crossref has them
        if not auth:
            auth = [a for a in r["authors"].split(",") if a.strip()]
        r["auth"] = [norm(a) for a in auth]
        pis = [r["last_author"]] + re.split(r";", r["corresponding_authors"])
        r["pis"] = [norm(p) for p in pis if p and "unv" not in p.lower() and "n.s" not in p.lower()]
        r["pis"] = [p for p in r["pis"] if p[0]]
        r["auth"] = [a for a in r["auth"] if a[0]] + r["pis"]
    dup = set(DUPLICATES)
    core = [r for r in rows if r["key"] not in dup]
    prim, strict = clusters(core, False), clusters(core, True)
    for k, (of, _) in DUPLICATES.items():
        if k in {r["key"] for r in rows}:
            prim[k], strict[k] = prim[of], strict[of]

    series = []
    for r in rows:
        r["institute_key"] = INSTITUTE.get(r["key"], "unassigned")
        r["cluster_primary"], r["cluster_strict"] = prim[r["key"]], strict[r["key"]]
        r["duplicate_of"] = DUPLICATES.get(r["key"], ("", ""))[0]
        r["relatedness"] = RELATEDNESS.get(r["key"], "")
        paper_exp = EXPOSURE.get(r["start_id"]) or NEW_EXPOSURE.get(r["key"], NO_HIT)
        for suf, label, temp in SERIES.get(r["key"], [("", "single WT/control series", r["storage_temp_C"])]):
            s_ = dict(r)
            s_["series_id"] = r["key"] + suf
            s_["series_label"] = label
            s_["series_temp"] = temp
            s_["prior_exposure"] = SERIES_EXPOSURE.get(s_["series_id"], paper_exp)
            if s_["series_id"] in SERIES_STAGE:
                s_["harvest_stage"] = SERIES_STAGE[s_["series_id"]]
            s_["domain"] = "duplicate record" if r["duplicate_of"] else domain(r, temp, s_["harvest_stage"])
            m_pts = re.match(r"\s*(\d+)\b", r["n_points"] or "")
            ok_pts = (bool(m_pts) and int(m_pts.group(1)) >= 4 and "~" not in (r["n_points"] or "")
                      and "unv" not in (r["n_points"] or "").lower())
            # Third check: the 4-point rule applies to every claim-domain series, not only to A/A- rows.
            claim_row = s_["domain"].startswith(("in domain", "conditional"))
            if ok_pts or not (r["grade"] in ("A", "A-") or claim_row):
                s_["grade_points_check"] = r["grade"]
            elif r["grade"] in ("A", "A-"):
                s_["grade_points_check"] = f"{r['grade']} -> B: >= 4 points not verified"
            else:
                s_["grade_points_check"] = f"{r['grade']}: >= 4 points not verified"
            cells = " ".join((r["units"], r["notes"], r["replicates_and_error"])).lower()
            s_["basis"] = ("fresh weight" if re.search(r"\bfw\b|fresh", cells) else
                           "dry weight" if re.search(r"\bdw\b|dry weight", cells) else "unv. (Phase 4)")
            s_["enclosure"] = ("closed container (screener cells)" if re.search(r"jar|sealed|container|airtight|"
                               r"closed(?!\s*access)|chamber|vial|bag", cells) else "unv. (Phase 4)")
            s_["colour_metric"] = r["colour_measured_same_expt"]
            series.append(s_)

    out_fields = ["series_id", "key", "start_id", "doi", "year", "title", "journal", "include", "grade",
                  "grade_points_check", "series_label", "series_kind", "series_temp", "domain", "control_type", "harvest_stage", "time_axis",
                  "n_points", "storage_temp_C", "temp_stated", "colour_measured_same_expt", "units", "figure_or_table",
                  "replicates_and_error", "basis", "enclosure", "colour_metric", "data_location", "licence_open", "last_author", "corresponding_authors",
                  "institute_of_measurement", "institute_key", "country", "seed_source", "cluster_primary",
                  "cluster_strict", "duplicate_of", "relatedness", "prior_exposure", "outcome_stated",
                  "fulltext_seen", "notes"]
    with open(os.path.join("data", "micro-tom_inventory.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(series)
    with open(os.path.join("data", "micro-tom_duplicates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "duplicate_of", "reason", "status"])
        kept_keys = {r["key"] for r in rows}
        for k, (of, why) in DUPLICATES.items():
            w.writerow([k, of, why, "in inventory, counted once" if k in kept_keys
                        else "dropped: the paper it duplicates was excluded at the design screen"])
    with open(os.path.join("data", "micro-tom_cluster_links.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["structure", "key_a", "key_b", "link_reason"])
        for (a, b, st), why in sorted(((k[0][0], k[0][1], k[1]), v) for k, v in clusters.why.items()):
            w.writerow(["strict" if st else "primary", a, b, why])
    # Cluster table (protocol section 6): PIs, institutes, relatedness, in-domain series and two exposure readings.
    table = []
    for struct, col in (("primary", "cluster_primary"), ("strict", "cluster_strict")):
        for cid in sorted({x[col] for x in series}):
            mem = [x for x in series if x[col] == cid and not x["duplicate_of"]]
            if not mem:
                continue
            indom = [x for x in mem if x["domain"].startswith("in domain")]
            any_exp = any(x["prior_exposure"].startswith(EXPOSED_WORDS) for x in mem)
            indom_exp = any(x["prior_exposure"].startswith(EXPOSED_WORDS) for x in indom)
            table.append({
                "structure": struct, "cluster": cid, "n_papers": len({x["key"] for x in mem}), "n_series": len(mem),
                "papers": " ".join(sorted({x["key"] + ("/" + x["start_id"] if x["start_id"] else "") for x in mem})),
                "pis": "; ".join(sorted({x["last_author"] for x in mem if x["last_author"]})),
                "institutes": "; ".join(sorted({x["institute_key"] for x in mem})),
                "countries": "; ".join(sorted({x["country"] for x in mem if x["country"]})),
                "grades": " ".join(sorted(x["grade"] for x in mem if x["grade"])),
                "in_domain_series": " ".join(x["series_id"] for x in indom),
                "conditional_series": " ".join(x["series_id"] for x in mem if x["domain"].startswith("conditional")),
                "exposed_any_series": "yes" if any_exp else "no",
                "exposed_in_domain_series": "yes" if indom_exp else "no",
                "relatedness": "; ".join(f"{x['key']}: {x['relatedness']}" for x in mem if x["relatedness"]),
            })
    with open(os.path.join("data", "micro-tom_clusters.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    unassigned = [r["key"] for r in rows if r["institute_key"] == "unassigned"]
    for struct in ("primary", "strict"):
        t = [x for x in table if x["structure"] == struct]
        usable_arm = [x["cluster"] for x in t if x["in_domain_series"] and x["exposed_in_domain_series"] == "no"]
        usable_any = [x["cluster"] for x in t if x["in_domain_series"] and x["exposed_any_series"] == "no"]
        cond_only = [x["cluster"] for x in t if not x["in_domain_series"] and x["conditional_series"]
                     and x["exposed_any_series"] == "no"]
        print(struct, "unexposed clusters with only conditional series", cond_only)
        print(struct, "clusters", len(t), "with in-domain series", sum(1 for x in t if x["in_domain_series"]),
              "unexposed (series rule)", usable_arm, "unexposed (any-series rule)", usable_any)
    print("Crossref lookups failed (screener author cells used instead):", sorted(set(CR_FAILED)))
    print("papers", len(rows), "series", len(series), "unassigned institutes", unassigned)


if __name__ == "__main__":
    main()
