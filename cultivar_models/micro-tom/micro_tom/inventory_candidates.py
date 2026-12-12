"""Phase 1: assign design-screen keys and write batch inputs (AI-written, Claude, 2026-12-11).

Added after the third independent check, which found that no committed script wrote `candidates.csv`, the batch
inputs or `cultivar_check_input.csv`. The rules are the ones used for batches 9-12 and the cultivar recheck:

- **Keys are never reassigned.** A record routed to the design screen by `data/micro-tom_screening.csv`
  (design_screen or design_screen_record) gets the next free key C### only if no existing candidate matches it by
  DOI, PMID or normalised title (first 80 alphanumeric characters).
- **New keys go into batches of up to 33 rows:** `batch_<n>_input.csv`, numbered after the highest existing batch.
- **`--cultivar-check <batch numbers>`** writes `cultivar_check_input.csv` from those batches' outputs. It selects
  every row with include = unclear, plus every exclusion whose reason is "not Micro-Tom" based on a "likely"
  (lab-habit) inference.

Run from cultivar_models/micro-tom:
    python -I micro_tom/inventory_candidates.py [--dry-run]
    python -I micro_tom/inventory_candidates.py --cultivar-check 9 10 11 12
"""
from __future__ import annotations

import csv
import glob
import os
import re
import sys

DS = os.path.join("results", "inventory", "design_screen")
CANDS = os.path.join(DS, "candidates.csv")
BATCH = 33


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:80]


def new_candidates(dry: bool) -> None:
    with open(os.path.join("data", "micro-tom_screening.csv"), encoding="utf-8") as f:
        screened = list(csv.DictReader(f))
    with open(CANDS, encoding="utf-8") as f:
        cands = list(csv.DictReader(f))
    fields = list(cands[0].keys())
    dois = {c["doi"].lower() for c in cands if c["doi"]}
    pmids = {c["pmid"] for c in cands if c["pmid"]}
    titles = {norm(c["title"]) for c in cands}
    new = [s for s in screened if s["final_route"] in ("design_screen", "design_screen_record", "design_screen_R4")
           and not ((s["doi"] and s["doi"].lower() in dois) or (s["pmid"] and s["pmid"] in pmids)
                    or norm(s["title"]) in titles)]
    last = max(int(c["key"][1:]) for c in cands)
    rows = []
    for i, s in enumerate(new):
        r = {f: s.get(f, "") for f in fields}
        r["key"] = f"C{last + 1 + i:03d}"
        rows.append(r)
    print(f"new candidates: {len(rows)}" + (f" ({rows[0]['key']}-{rows[-1]['key']})" if rows else ""))
    if dry or not rows:
        for r in rows:
            print(r["key"], r["doi"], r["title"][:90])
        return
    with open(CANDS, "a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=fields).writerows(rows)
    nums = [int(m.group(1)) for p in glob.glob(os.path.join(DS, "batch_*_input.csv"))
            if (m := re.search(r"batch_(\d+)_input", p))]
    b = max(nums, default=0) + 1
    for k in range(0, len(rows), BATCH):
        path = os.path.join(DS, f"batch_{b}_input.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows[k:k + BATCH])
        print(f"wrote {path}: {len(rows[k:k + BATCH])} rows")
        b += 1


def cultivar_check(batches: list[str], name: str = "cultivar_check") -> None:
    inp, out = {}, []
    for b in batches:
        with open(os.path.join(DS, f"batch_{b}_input.csv"), encoding="utf-8") as f:
            inp |= {r["key"]: r for r in csv.DictReader(f)}
        with open(os.path.join(DS, f"batch_{b}_output.csv"), encoding="utf-8-sig") as f:
            out += list(csv.DictReader(f))
    sel = [r for r in out if r["include"] == "unclear"
           or ("likely" in (r["exclude_reason"] + r["notes"]).lower() and "not micro" in r["exclude_reason"].lower())]
    fields = ["key", "doi", "title", "authors", "journal", "year", "screen_include", "screen_reason"]
    with open(os.path.join(DS, f"{name}_input.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in sel:
            i = inp[r["key"]]
            w.writerow({"key": r["key"], "doi": i["doi"], "title": i["title"], "authors": i["authors"],
                        "journal": i["journal"], "year": i["year"], "screen_include": r["include"],
                        "screen_reason": r["exclude_reason"]})
    print(f"{name}_input.csv: {len(sel)} rows")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a and a[0] == "--cultivar-check":
        # --name=<stem> writes <stem>_input.csv (2026-12-12: the batch 13-14 recheck is cultivar_check_2)
        nm = next((x.split("=", 1)[1] for x in a if x.startswith("--name=")), "cultivar_check")
        cultivar_check([x for x in a[1:] if not x.startswith("--name=")], nm)
    else:
        new_candidates("--dry-run" in a)
