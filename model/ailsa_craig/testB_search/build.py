"""Test-B search: candidates, lab clusters and exposure (protocol sections 6-8) (AI-written, Claude, 2026-12-11).
Adapted from the Micro-Tom arm's `inventory_build.py` (person matching, cluster rule, cached author lists).

Inputs: design_screen.csv (written by design_facts.py: design facts and rule verdicts only), already_inventoried.csv,
author lists from bibmeta.py (Europe PMC authorList or Crossref; no abstracts).
Outputs (results/ailsa_craig_testB_search/):
  candidates.csv     one row per NEW paper whose verdict is eligible or unclear, with design facts, verdict per rule,
                     cluster under both rules, and exposure (paper level and lab level)
  clusters.csv       one row per cluster that contains a new candidate (both structures)
  cluster_links.csv  every link with its reason
Cluster rule (protocol section 7): (a) shared PI (last or corresponding author), (b) same institute of measurement,
(c) >= 2 shared authors; strict: also a PI of one paper who is an author of the other. Computed over the new
candidates together with the already-inventoried papers. Lab-level exposure (protocol 1.0 rule 1): a cluster with
any exposed member (every already-inventoried paper except MUR93, or a new paper logged as exposed) is excluded.

Run from the repository root:  .venv/Scripts/python.exe -I model/ailsa_craig/testB_search/build.py
"""
from __future__ import annotations

import csv
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR  # noqa: E402
from bibmeta import FAILED, authors  # noqa: E402

# Institute-of-measurement keys of already-inventoried papers (from the last author's Europe PMC/Crossref
# affiliation; department level where printed). Used only for rule (b) against new candidates.
KNOWN_INSTITUTE = {
    "ADA21": "US-UCDavis-PlantSci", "CAN09": "US-UCDavis-PlantSci", "LUE10": "US-UCDavis-PlantSci",
    "BAR05": "US-Cornell-BTI", "BAR12": "US-Cornell-BTI", "CHU20": "US-Cornell-BTI", "CHY24": "US-Cornell-BTI",
    "CHY25": "US-Cornell-BTI", "MCQ20": "US-Cornell-BTI", "WAN19": "US-Cornell-BTI",
    "SAL07": "US-Cornell-SIPS", "SHI18": "US-Cornell-SIPS", "GAR24": "US-Cornell-SIPS",
    "GAO18": "CN-CAU-FoodSci", "GAO20": "CN-CAU-FoodSci", "LIS18": "CN-CAU-FoodSci", "MA16": "CN-CAU-FoodSci",
    "DON13": "CN-Chongqing-Bioeng", "DON14": "CN-Chongqing-Bioeng", "GUO17": "CN-Chongqing-Bioeng",
    "HU23": "CN-Chongqing-Bioeng", "XIE14": "CN-Chongqing-Bioeng", "YIN18": "CN-Chongqing-Bioeng",
    "ZHA18": "CN-Chongqing-Bioeng", "ZHA18B": "CN-Chongqing-Bioeng",
    "HU20": "CN-ZJU-Hort", "LI20": "CN-ZJU-Hort", "WU26": "CN-ZJU-Hort",
    "QIN16": "CN-IBCAS", "WAN17": "CN-IBCAS", "WAN21A": "CN-IBCAS", "WAN21B": "CN-IBCAS",
    "BOD16": "IN-Hyderabad-PlantSci", "KIL13": "IN-Hyderabad-PlantSci", "KIL17": "IN-Hyderabad-PlantSci",
    "CIG22": "IT-CNR-IBBR", "ELS16": "CA-Guelph-Vineland", "GAM20": "IL-MIGAL", "ITO21": "JP-NARO-Tsukuba",
    "CHH22": "JP-Tsukuba-LifeEnv", "KEV07": "US-Florida-Hort", "LIL17": "CN-TianjinAU-FoodSci",
    "LIU16": "CN-ShandongAU-Hort", "LU01": "UK-Nottingham-Biosci", "THO99": "UK-Nottingham-Biosci",
    "MUR93": "UK-Nottingham-Biosci?", "NIU25": "CN-SUSTech", "VRE09": "US-Yale-MCDB", "WAN14": "CN-HZAU-Hort",
    "XU25": "CN-SJTU-AgriBio", "YOK09": "JP-Okayama-Agr", "YOK09S": "JP-Okayama-Agr", "ZHO24": "CN-SCBG",
}
NAME_VARIANTS: dict[tuple, tuple] = {}


def norm(name: str) -> tuple[str, str]:
    """(family, given) lower-case ASCII. Accepts 'Family|Given', 'Given Family' or 'Family AB'."""
    s = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode()
    s = re.sub(r"\(.*?\)", "", s).strip().strip(".")
    if not s:
        return ("", "")
    if "|" in s:
        fam, giv = s.split("|", 1)
    else:
        parts = s.replace(",", " ").split()
        if len(parts) >= 2 and parts[-1].replace(".", "").isupper() and len(parts[-1].replace(".", "")) <= 3:
            fam, giv = " ".join(parts[:-1]), parts[-1]
        elif len(parts) >= 2:
            fam, giv = parts[-1], " ".join(parts[:-1])
        else:
            fam, giv = parts[0], ""
    clean = lambda t: re.sub(r"[^a-z ]", "", t.lower().replace("-", " ").replace(".", " "))
    out = (clean(fam).replace(" ", ""), re.sub(r"\s+", " ", clean(giv)).strip())
    return NAME_VARIANTS.get(out, out)


def same_person(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Micro-Tom rule: same family name; full first names must match; initials match only initials (>= 2 letters
    when one side is a full name)."""
    if not a[0] or a[0] != b[0] or not a[1] or not b[1]:
        return False
    fa, fb = a[1].split()[0], b[1].split()[0]
    full_a, full_b = len(fa) > 2, len(fb) > 2
    if full_a and full_b:
        return a[1].replace(" ", "") == b[1].replace(" ", "") or (fa == fb and len(a[1].split()) == 1 or
                                                                 fa == fb and len(b[1].split()) == 1)
    ia = "".join(w[0] for w in a[1].split()) if full_a else a[1].replace(" ", "")
    ib = "".join(w[0] for w in b[1].split()) if full_b else b[1].replace(" ", "")
    if full_a != full_b:
        return ia == ib and len(ia) >= 2
    return ia == ib


def overlap(xs: list, ys: list) -> list[str]:
    return sorted({f"{x[1]} {x[0]}" for x in xs for y in ys if same_person(x, y)})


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


def cluster(nodes: list[dict], strict: bool, links: list) -> dict[str, str]:
    d = DSU([n["key"] for n in nodes])
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if a["known"] and b["known"]:
                continue                         # links among known papers are not this search's business
            pi = overlap(a["pis"], b["pis"])
            sh = overlap(a["auth"], b["auth"])
            pab = overlap(a["pis"], b["auth"]) + overlap(b["pis"], a["auth"])
            reason = ""
            if pi:
                reason = "a: shared PI " + ", ".join(pi)
            elif a["inst"] and a["inst"].rstrip("?") == (b["inst"] or "").rstrip("?"):
                reason = "b: same institute " + a["inst"]
            elif len(sh) >= 2:
                reason = "c: >= 2 shared authors " + ", ".join(sh)
            elif strict and pab:
                reason = "strict: PI of one is an author of the other " + ", ".join(sorted(set(pab)))
            if reason:
                d.union(a["key"], b["key"])
                links.append(["strict" if strict else "primary", a["key"], b["key"], reason])
    comp: dict[str, list[str]] = {}
    for n in nodes:
        comp.setdefault(d.find(n["key"]), []).append(n["key"])
    return {k: tuple(sorted(m)) for m in comp.values() for k in m}


OA_AUTH: dict[str, dict] = {}


def load_oa_authors() -> None:
    """Author lists of design_screen_record papers from record_oa_lookup.csv (OpenAlex display names), so the
    cluster rule does not need one Europe PMC call per record-route paper."""
    path = os.path.join(OUTDIR, "record_oa_lookup.csv")
    if not os.path.exists(path):
        return
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r.get("authors"):
            OA_AUTH[r["doi"]] = {"authors": [{"family": n.split()[-1], "given": " ".join(n.split()[:-1])}
                                             for n in r["authors"].split("; ") if n.split()]}


def node(key: str, doi: str, last: str, corr: str, inst: str, known: bool, exposed: bool) -> dict:
    a = OA_AUTH.get(doi.lower()) if (doi and key.startswith("R")) else None
    if a is None:
        a = authors(doi) if doi else {}
    auth = [norm(f"{x.get('family', '')}|{x.get('given', '')}") for x in a.get("authors", [])]
    pis = [norm(p) for p in [last] + corr.split(";") if p and p.strip()]
    if not last and auth:
        pis.append(auth[-1])
    pis = [p for p in pis if p[0]]
    return {"key": key, "doi": doi, "auth": [x for x in auth if x[0]] + pis, "pis": pis, "inst": inst,
            "known": known, "exposed": exposed}


def main() -> None:
    load_oa_authors()
    known_rows = list(csv.DictReader(open(os.path.join(OUTDIR, "already_inventoried.csv"), encoding="utf-8")))
    ds = list(csv.DictReader(open(os.path.join(OUTDIR, "design_screen.csv"), encoding="utf-8")))
    cand = [r for r in ds if r["verdict"] in ("eligible", "unclear")]
    nodes = []
    for k in known_rows:
        if k["key"] == "YOK09S":
            continue
        nodes.append(node(k["key"], k["doi"], "", "", KNOWN_INSTITUTE.get(k["key"], ""), True,
                          not k["exposure"].startswith("cleared")))
    for r in cand:
        nodes.append(node(r["key"], r["doi"], r["last_author"], r["corresponding_authors"], r["institute_key"],
                          False, r["exposure"].startswith(("exposed", "prior contact"))))
    by = {n["key"]: n for n in nodes}
    links: list = []
    comps = {st: cluster(nodes, st, links) for st in (False, True)}
    labels: dict[bool, dict[tuple, str]] = {}
    for st in (False, True):
        new_comps = sorted({c for k, c in comps[st].items() if not by[k]["known"]}, key=lambda c: c[0])
        labels[st] = {c: f"{'S' if st else 'P'}{i:02d}" for i, c in enumerate(new_comps, 1)}
    out, table = [], []
    for r in cand:
        row = dict(r)
        for st, col in ((False, "primary"), (True, "strict")):
            c = comps[st][r["key"]]
            known = [k for k in c if by[k]["known"]]
            exp = [k for k in c if by[k]["exposed"]]
            row[f"cluster_{col}"] = labels[st][c]
            row[f"cluster_{col}_status"] = ("new lab" if not known else "linked to known project lab(s): "
                                            + " ".join(known))
            row[f"lab_exposure_{col}"] = ("excluded: exposed member(s) " + " ".join(exp)) if exp else "not exposed"
        out.append(row)
    for st, col in ((False, "primary"), (True, "strict")):
        for c, lab in sorted(labels[st].items(), key=lambda x: x[1]):
            mem_new = [k for k in c if not by[k]["known"]]
            mem_known = [k for k in c if by[k]["known"]]
            exp = [k for k in c if by[k]["exposed"]]
            rows_new = [r for r in cand if r["key"] in mem_new]
            table.append({"structure": col, "cluster": lab, "new_papers": " ".join(mem_new),
                          "known_papers": " ".join(mem_known),
                          "pis": "; ".join(sorted({r["last_author"] for r in rows_new})),
                          "institutes": "; ".join(sorted({r["institute_key"] for r in rows_new})),
                          "eligible_papers": " ".join(r["key"] for r in rows_new if r["verdict"] == "eligible"),
                          "unclear_papers": " ".join(r["key"] for r in rows_new if r["verdict"] == "unclear"),
                          "status": "new lab" if not mem_known else "linked to known project lab",
                          "lab_exposure": ("excluded: " + " ".join(exp)) if exp else "not exposed",
                          "usable_for_test_B": "yes" if (not exp and any(r["verdict"] == "eligible" for r in rows_new))
                          else ("pending (unclear only)" if not exp else "no")})
    fields = list(out[0].keys()) if out else []
    with open(os.path.join(OUTDIR, "candidates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    with open(os.path.join(OUTDIR, "clusters.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
        w.writeheader()
        w.writerows(table)
    with open(os.path.join(OUTDIR, "cluster_links.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["structure", "key_a", "key_b", "link_reason"])
        w.writerows(sorted(links))
    for col in ("primary", "strict"):
        t = [x for x in table if x["structure"] == col]
        print(col, "clusters with a new candidate:", len(t),
              "| new & unexposed with an eligible paper:", sum(x["usable_for_test_B"] == "yes" for x in t),
              "| new & unexposed, unclear only:", sum(x["usable_for_test_B"].startswith("pending") for x in t))
    print("candidates:", len(out), "eligible:", sum(r["verdict"] == "eligible" for r in out),
          "unclear:", sum(r["verdict"] == "unclear" for r in out), "| author lookups failed:", sorted(set(FAILED)))


if __name__ == "__main__":
    main()
