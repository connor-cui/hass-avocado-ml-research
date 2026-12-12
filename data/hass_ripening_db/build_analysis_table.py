"""Build the duplicate-resolved analysis tables from the adjudicated database.

AI-written (Claude), 11 Dec 2026. PROVISIONAL until the student's hand check (human_check.csv) is done;
rerun after any re-read. Reads only merged/*_final.csv and sources.csv; writes merged/*_analysis.csv
and merged/analysis_table_report.md. Never touches the sealed groups (they are not in the merged files).

Rules (decided before looking at any outcome; no values are used to choose):
- Only primary rows (AB / agree2 / median3).
- Duplicate groups come from sources.csv `duplicate_group`, plus pairs the readers flagged that the
  screening did not group (EXTRA_GROUPS below).
- Within a group, per table, the canonical source is the member with the most primary rows
  (tie: alphabetical). Only canonical rows get independent=True. Other members keep their rows
  with independent=False, so nothing is lost and the choice can be audited.
- `seen_status` (seen / exposed / unseen) is copied from sources.csv: rows from sources already used to
  build or test the model must not be counted as fresh evidence.
"""
import csv, collections, pathlib

HERE = pathlib.Path(__file__).resolve().parent
EXTRA_GROUPS = {  # flagged by readers during extraction, not grouped at screening
    "DGx_Dixon_fruitage": ["Dixon2003_fruitage", "Dixon2004_fruitage"],
}

src = {r["source_id"]: r for r in csv.DictReader(open(HERE / "sources.csv", encoding="utf-8"))}
group = {}
for sid, r in src.items():
    group[sid] = r["duplicate_group"] or sid
for g, members in EXTRA_GROUPS.items():
    for m in members:
        group[m] = g

report = ["# Analysis tables (duplicate-resolved), PROVISIONAL", "",
          "AI-written (Claude). Built by `build_analysis_table.py`. Provisional until the student hand check is done.", ""]
for name in ("ripening_times", "firmness_curves"):
    rows = [r for r in csv.DictReader(open(HERE / f"merged/{name}_final.csv", encoding="utf-8"))
            if r["primary"] == "True"]
    count = collections.Counter(r["source_id"] for r in rows)
    members = collections.defaultdict(set)
    for sid in count:
        members[group.get(sid, sid)].add(sid)
    canon = {g: sorted(m, key=lambda s: (-count[s], s))[0] for g, m in members.items()}
    out = []
    for r in rows:
        g = group.get(r["source_id"], r["source_id"])
        r = dict(r)
        r["experiment_group"] = g
        r["independent"] = str(canon[g] == r["source_id"])
        r["seen_status"] = src.get(r["source_id"], {}).get("seen_status", "unknown") or "unknown"
        out.append(r)
    with open(HERE / f"merged/{name}_analysis.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(out)
    ind = [r for r in out if r["independent"] == "True"]
    multi = {g: sorted(m) for g, m in members.items() if len(m) > 1}
    report += [f"## {name}", "",
               f"- primary rows: {len(out)}; independent rows: {len(ind)}; independent experiment groups: {len({r['experiment_group'] for r in ind})}",
               f"- independent rows by seen_status: {dict(collections.Counter(r['seen_status'] for r in ind))}",
               "- groups with more than one member present (canonical first):"]
    for g, m in sorted(multi.items()):
        c = canon[g]
        report.append(f"  - {g}: **{c}** ({count[c]}) + " + ", ".join(f"{s} ({count[s]})" for s in m if s != c))
    report.append("")
report += ["Known within-source duplicate not resolved here: UL2022_sucrose_calcium chapter 4 control "
           "may repeat the chapter 3 control (reader A flag). Check by hand before counting it twice.", "",
           "Conservative groupings to revisit by hand: the two ObandoParedes2015 papers may use different fruit "
           "lots (Mar Verde Apr 2015 vs Frusol Jun 2014, reader B), so the screening group may be authors only. "
           "Irradiacao_UNESP2011 (canonical for firmness) has Tabela 14 digit-identical to Tabela 5 (reader A), "
           "so its experiment II firmness is unreliable.", ""]
(HERE / "merged/analysis_table_report.md").write_text("\n".join(report), encoding="utf-8")
print("\n".join(report))
