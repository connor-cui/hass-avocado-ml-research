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
    "C235": "MX-Sinaloa", "C252": "unv-C252",
    "C299": "CN-SUSTech-Biology", "C300": "TR-Akdeniz-Hort", "C301": "unv-C301",
}
DUPLICATES = {"C267": ("C114", "bioRxiv preprint of the published paper"),
              "C272": ("C266", "same study, second record (screener note)")}
# Prior-exposure class per starting-inventory paper (data/micro-tom_exposure_audit.md).
EXPOSURE = {"MT-01": "seen", "MT-02": "seen", "MT-03": "figure viewed", "MT-04": "figure viewed",
            "MT-05": "not opened", "MT-06": "partly exposed", "MT-07": "partly exposed", "MT-08": "not exposed",
            "MT-09": "not exposed", "MT-10": "not exposed", "MT-11": "not exposed", "MT-12": "seen",
            "MT-13": "partly exposed", "MT-14": "not exposed (design only)", "MT-15": "partly exposed",
            "MT-16": "20 C not exposed; 12.5 C partly exposed", "MT-17": "not exposed (full text read earlier)",
            "MT-18": "not exposed", "MT-19": "not exposed", "MT-20": "not exposed", "MT-21": "partly exposed"}


def norm(name: str) -> tuple[str, str]:
    """Return (family, given) lower-case, accents/hyphens removed. Accepts 'Given Family', 'Family G' or
    'Family, Given'. Given may be a full first name or initials only."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"\(.*?\)|unv\.?|metadata", "", s).strip().strip(".")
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
    return (clean(fam).replace(" ", ""), clean(giv).strip())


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


def crossref_authors(doi: str) -> list[str]:
    try:
        req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            msg = json.load(r)["message"]
        return [f"{a.get('family', '')}|{a.get('given', '')}" for a in msg.get("author", [])]
    except Exception:
        return []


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
            elif INSTITUTE.get(a["key"]) and INSTITUTE.get(a["key"]) == INSTITUTE.get(b["key"])                     and not INSTITUTE[a["key"]].startswith("unv"):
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
    rows = []
    for b in range(1, 7):
        with open(os.path.join(DS, f"batch_{b}_input.csv"), encoding="utf-8") as f:
            inp = {r["key"]: r for r in csv.DictReader(f)}
        with open(os.path.join(DS, f"batch_{b}_output.csv"), encoding="utf-8-sig") as f:
            for o in csv.DictReader(f):
                if o["include"] in ("yes", "unclear"):
                    i = inp[o["key"]]
                    o.update({k: i[k] for k in ("start_id", "title", "authors", "journal", "year", "pmid", "pmcid")})
                    o["doi"] = o["doi"] or i["doi"]
                    rows.append(o)
    for r in rows:
        auth = crossref_authors(r["doi"]) if r["doi"] else []        # full given names where Crossref has them
        if not auth:
            auth = [a for a in r["authors"].split(",") if a.strip()]
        r["authors_used"] = "crossref" if auth and "|" in auth[0] else "search record"
        r["auth"] = [norm(a) for a in auth]
        pis = [r["last_author"]] + re.split(r";", r["corresponding_authors"])
        r["pis"] = [norm(p) for p in pis if p and "unv" not in p.lower() and "n.s" not in p.lower()]
        r["pis"] = [p for p in r["pis"] if p[0]]
        r["auth"] = [a for a in r["auth"] if a[0]] + r["pis"]
    dup = {k for k in DUPLICATES}
    core = [r for r in rows if r["key"] not in dup]
    prim, strict = clusters(core, False), clusters(core, True)
    for k, (of, _) in DUPLICATES.items():
        prim[k], strict[k] = prim[of], strict[of]

    out_fields = ["key", "start_id", "doi", "year", "title", "journal", "include", "grade", "series_kind",
                  "control_type", "harvest_stage", "time_axis", "n_points", "storage_temp_C", "temp_stated",
                  "colour_measured_same_expt", "units", "figure_or_table", "replicates_and_error", "data_location",
                  "licence_open", "last_author", "corresponding_authors", "institute_of_measurement", "institute_key",
                  "country", "seed_source", "cluster_primary", "cluster_strict", "duplicate_of", "prior_exposure",
                  "outcome_stated", "fulltext_seen", "notes"]
    for r in rows:
        r["institute_key"] = INSTITUTE.get(r["key"], "unassigned")
        r["cluster_primary"], r["cluster_strict"] = prim[r["key"]], strict[r["key"]]
        r["duplicate_of"] = DUPLICATES.get(r["key"], ("", ""))[0]
        r["prior_exposure"] = EXPOSURE.get(r["start_id"], "not exposed (new in this search)")
    with open(os.path.join("data", "micro-tom_inventory.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join("data", "micro-tom_duplicates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "duplicate_of", "reason"])
        for k, (of, why) in DUPLICATES.items():
            w.writerow([k, of, why])
    with open(os.path.join("data", "micro-tom_clusters.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["structure", "key_a", "key_b", "link_reason"])
        for (a, b, s), why in sorted(((k[0][0], k[0][1], k[1]), v) for k, v in clusters.why.items()):
            w.writerow(["strict" if s else "primary", a, b, why])
    unassigned = [r["key"] for r in rows if r["institute_key"] == "unassigned"]
    print("rows", len(rows), "primary clusters", len(set(prim[r["key"]] for r in core)),
          "strict clusters", len(set(strict[r["key"]] for r in core)), "unassigned institutes", unassigned)


if __name__ == "__main__":
    main()
