"""Third-read adjudication (protocol: 'third read decides by median'). AI-written (Claude).
For each source with a reader-C file: every C row with a value is paired with the closest compatible UNMATCHED A row
and B row (same conditions per merge_readers.compatible; preference by label similarity, then value). Final value =
median of the values present. Status:
  agree3   all three within tolerance;   agree2   C agrees with A or B;   median3  three values, no pair agrees;
  CA/CB    only one earlier reader had a comparable row (median of two = mean; flagged);   C_only   single read (flagged,
  kept but excluded from the 'primary' set).
A/B-agreed rows from merge_readers.py are kept as status 'AB'.
  python adjudicate.py -> merged/ripening_times_final.csv, merged/firmness_curves_final.csv, merged/adjudication_report.md
"""
import csv
import json
import statistics
from pathlib import Path

import merge_readers as M

HERE = Path(__file__).resolve().parent
EX, OUT = HERE / "extraction", HERE / "merged"
TOL = {"ripening_times": (0.10, 0.3, "days"), "firmness_curves": (0.05, 2.0, "firmness_value")}


def val(r, tab):
    return M.num(r.get(TOL[tab][2]))


def day_ok(tab, x, y):
    if tab != "firmness_curves":
        return True
    dx, dy = M.num(x.get("day")), M.num(y.get("day"))
    return dx is not None and dy is not None and abs(dx - dy) <= 0.3


def best(c, pool, tab, used):
    kc, lc, vc = M._cond(c), M.labeltok(c), val(c, tab)
    cands = []
    for i, r in enumerate(pool):
        if i in used or val(r, tab) is None or not M.compatible(kc, M._cond(r)) or not day_ok(tab, c, r):
            continue
        lr = M.labeltok(r)
        jac = len(lc & lr) / max(len(lc | lr), 1)
        v = val(r, tab)
        cands.append(((1 - jac) + abs(v - vc) / max(abs(v), abs(vc), 1e-9), i))
    if not cands:
        return None
    i = min(cands)[1]
    used.add(i)
    return i


def unmatched(rows_a, rows_b, tab):
    rel, absd, _ = TOL[tab]
    extra = (lambda x, y: day_ok(tab, x, y)) if tab == "firmness_curves" else None
    m, t, _ = M.pair(rows_a, rows_b, None, lambda r: val(r, tab), rel, absd, extra=extra)
    ua = [x for _, x, y, _, _ in t if x is not None]
    ub = [y for _, x, y, _, _ in t if y is not None]
    return ua, ub, [(x, v) for _, x, y, v in m]


def main():
    rep = ["# Adjudication report (auto-generated)", "", "| source | table | C rows | confirms A+B | agree3 | agree2 (2 of 3, or C+one) | median3 | disagree2 | C_only |", "|---|---|---|---|---|---|---|---|---|"]
    out = {"ripening_times": [], "firmness_curves": []}
    for tab, fname in (("ripening_times", "ripening_times.csv"), ("firmness_curves", "firmness_curves.csv")):
        for r in csv.DictReader(open(OUT / fname, encoding="utf-8")):
            v = r.get("merged_days") or r.get("merged")
            out[tab].append(dict(source_id=r["source_id"], group_label=r["group_label"], storage_T_C=r["storage_T_C"], storage_days=r["storage_days"],
                                 ripening_T_C=r["ripening_T_C"], treatment=r.get("treatment", r.get("treatment_class")), day=r.get("day", ""),
                                 value=v, A=r["reader_A"], B=r["reader_B"], C="", status="AB", primary=True,
                                 endpoint_type=r.get("endpoint_type", ""), unit=r.get("unit", ""), data_form=r.get("data_form", "")))
    for pc in sorted((EX / "reader_C").glob("*.json")):
        sid = pc.stem
        C = M.load("C", sid)
        try:
            A, B = M.load("A", sid), M.load("B", sid)
        except FileNotFoundError:
            continue
        for tab in ("ripening_times", "firmness_curves"):
            rel, absd, _ = TOL[tab]
            ua, ub, ab = unmatched(A.get(tab) or [], B.get(tab) or [], tab)
            usedAB = set()
            usedA, usedB = set(), set()
            cnt = dict(agree3=0, agree2=0, median3=0, CA_CB=0, C_only=0, confirms_AB=0)
            crow = [c for c in (C.get(tab) or []) if val(c, tab) is not None]
            for c in crow:
                vc = val(c, tab)
                iab = best(c, [x for x, _ in ab], tab, usedAB)
                if iab is not None and M.agree(vc, ab[iab][1], rel, absd):
                    cnt["confirms_AB"] += 1
                    continue
                if iab is not None:
                    usedAB.discard(iab)
                ia, ib = best(c, ua, tab, usedA), best(c, ub, tab, usedB)
                va = val(ua[ia], tab) if ia is not None else None
                vb = val(ub[ib], tab) if ib is not None else None
                vals = [v for v in (va, vb, vc) if v is not None]
                if va is not None and vb is not None:
                    ag = [M.agree(vc, va, rel, absd), M.agree(vc, vb, rel, absd)]
                    status = "agree3" if all(ag) and M.agree(va, vb, rel, absd) else ("agree2" if any(ag) else "median3")
                elif va is not None or vb is not None:
                    status = "agree2" if M.agree(vc, va if va is not None else vb, rel, absd) else "disagree2"
                    cnt["CA_CB"] += 1
                else:
                    status = "C_only"
                cnt[status] = cnt.get(status, 0) + 1
                out[tab].append(dict(source_id=sid, group_label=c.get("group_label") or c.get("group") or "", storage_T_C=M._cond(c)[0],
                                     storage_days=M._cond(c)[1], ripening_T_C=M._cond(c)[2], treatment=c.get("treatment") or "",
                                     day=M.num(c.get("day")) if tab == "firmness_curves" else "", value=round(statistics.median(vals), 3),
                                     A=va, B=vb, C=vc, status=status, primary=status in ("agree3", "agree2", "median3"),
                                     endpoint_type=c.get("endpoint_type", ""), unit=c.get("firmness_unit", ""), data_form=c.get("data_form", "")))
            if crow:
                rep.append(f"| {sid} | {tab} | {len(crow)} | {cnt['confirms_AB']} | {cnt['agree3']} | {cnt['agree2']} | {cnt['median3']} | {cnt.get('disagree2', 0)} | {cnt['C_only']} |")
    for tab in out:
        rows = out[tab]
        with open(OUT / f"{tab}_final.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(rows)
        prim = [r for r in rows if r["primary"]]
        rep.append(f"\n**{tab}:** {len(rows)} rows total; {len(prim)} primary (two or three independent reads agree or median of three), "
                   f"from {len({r['source_id'] for r in prim})} sources.")
    (OUT / "adjudication_report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[-2:]))


if __name__ == "__main__":
    main()
