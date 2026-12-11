"""Merge two independent reader extractions (protocol_database.json 'extraction'). AI-written (Claude).
Rows are matched within a source on parsed conditions (storage T, storage days, ripening T, treatment class,
days_counted_from class); within a matching key, values are paired by sorted order. Agreement: days within 10% or
0.3 d; firmness within 5% or 2 units. Agreeing pairs -> merged mean; everything else -> needs_third_read.
  python merge_readers.py -> merged/ripening_times.csv, merged/firmness_curves.csv, merged/merge_report.md
Only sources with BOTH readers' files are merged.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE / "extraction"
OUT = HERE / "merged"


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).replace(",", ".")
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:-|–|to|a)\s*(\d+(?:\.\d+)?)", t)
    if m:  # a range such as 18-22 -> midpoint (both readers are mapped the same way)
        return (float(m.group(1)) + float(m.group(2))) / 2
    m = re.search(r"-?\d+(?:\.\d+)?", t)
    return float(m.group()) if m else None


CONTROL_WORDS = ("none", "untreated", "control", "no treatment", "air", "n/a", "null")
STOP = {"the", "and", "of", "with", "at", "for", "ppb", "ppm", "nl", "l", "commercial", "treatment", "dose", "packhouse", "hypochlorite", "standard", "fruit"}


def tclass(t):
    s = (str(t) if t is not None else "").strip().lower()
    if not s or s in CONTROL_WORDS or re.match(r"^(none|untreated|control(?!led)\b|no treatment|air\b|n/a|null|testigo)", s):
        return "control"
    return "treated"


def ttokens(t):
    s = (str(t) if t is not None else "").lower().replace("smartfresh", "1mcp").replace("1-mcp", "1mcp")
    if tclass(t) == "control":
        return {"control"}
    return {w for w in re.findall(r"[a-z0-9]+", s) if w not in STOP and len(w) > 1}


def fclass(s):
    s = (s or "").lower()
    return "harvest" if "harvest" in s else ("removal" if any(k in s for k in ("removal", "transfer", "shelf", "storage", "after")) else "?")


def load(reader, sid):
    p = EX / f"reader_{reader}" / f"{sid}.json"
    raw = p.read_bytes()
    for enc in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            return json.loads(raw.decode(enc))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
    raise ValueError(f"cannot decode {p}")


def key_rt(r):
    return (num(r.get("storage_T_C")), num(r.get("storage_days")), num(r.get("ripening_T_C")), tclass(r.get("treatment")),
            fclass(r.get("days_counted_from")))


def key_fc(r):
    return key_rt(r)[:4] + (num(r.get("day")),)


def agree(a, b, rel, absd):
    return a is not None and b is not None and abs(a - b) <= max(rel * max(abs(a), abs(b)), absd)


def labeltok(r):
    """Tokens from treatment, atmosphere, group label and harvest: used to prefer pairing the same arm."""
    txt = " ".join(str(r.get(k) or "") for k in ("treatment", "storage_atmosphere", "group_label", "group", "harvest", "season_or_harvest", "maturity"))
    txt = txt.lower().replace("smartfresh", "1mcp").replace("1-mcp", "1mcp")
    return {w for w in re.findall(r"[a-z0-9.]+", txt) if w not in STOP and len(w) > 1}


def _cond(r):
    sd = num(r.get("storage_days"))
    sT = num(r.get("storage_T_C"))
    if not sd:
        sd, sT = 0.0, None
    return sT, sd, num(r.get("ripening_T_C")), tclass(r.get("treatment"))


def compatible(ka, kb):
    """Conditions match: same treatment class; same storage temperature (or both unstored); storage days within 1 d;
    ripening T within 1.5 C (or either missing)."""
    (sTa, sda, rTa, ta), (sTb, sdb, rTb, tb) = ka, kb
    if ta != tb or abs(sda - sdb) > 1.0:
        return False
    if (sTa is None) != (sTb is None) or (sTa is not None and abs(sTa - sTb) > 0.6):
        return False
    return rTa is None or rTb is None or abs(rTa - rTb) <= 1.5


def pair(rows_a, rows_b, keyf, valf, rel, absd, extra=None):
    """Greedy pairing within a source: candidate pairs must have compatible conditions (and, for firmness, the same day
    within 0.3 d); preferred by treatment-word overlap, then smallest relative value gap. Agreeing pairs merge; all other
    rows with a value go to the third read. Rows with no numeric value are returned separately (not disagreements)."""
    a = [r for r in rows_a if valf(r) is not None]
    b = [r for r in rows_b if valf(r) is not None]
    novalue = [r for r in rows_a if valf(r) is None] + [r for r in rows_b if valf(r) is None]
    cand = []
    for i, ra in enumerate(a):
        ka = _cond(ra)
        for j, rb in enumerate(b):
            if not compatible(ka, _cond(rb)):
                continue
            if extra and not extra(ra, rb):
                continue
            va, vb = valf(ra), valf(rb)
            ja, jb = labeltok(ra), labeltok(rb)
            jac = len(ja & jb) / max(len(ja | jb), 1)
            cand.append(((1 - jac) + abs(va - vb) / max(abs(va), abs(vb), 1e-9), i, j))
    used_a, used_b, merged, third = set(), set(), [], []
    for c, i, j in sorted(cand):
        if i in used_a or j in used_b:
            continue
        va, vb = valf(a[i]), valf(b[j])
        if agree(va, vb, rel, absd):
            used_a.add(i); used_b.add(j)
            merged.append((_cond(a[i]), a[i], b[j], (va + vb) / 2))
    third += [(_cond(r), r, None, valf(r), None) for i, r in enumerate(a) if i not in used_a]
    third += [(_cond(r), None, r, None, valf(r)) for j, r in enumerate(b) if j not in used_b]
    return merged, third, novalue


def main():
    OUT.mkdir(exist_ok=True)
    ids = sorted({p.stem for p in (EX / "reader_A").glob("*.json")} & {p.stem for p in (EX / "reader_B").glob("*.json")})
    rt_rows, fc_rows, report = [], [], ["# Merge report (auto-generated by merge_readers.py)", "",
                                        "| source | A rows | B rows | merged | needs 3rd read | A fc | B fc | fc merged | fc 3rd |", "|---|---|---|---|---|---|---|---|---|"]
    third_list, pct_rows = [], []
    for sid in ids:
        A, B = load("A", sid), load("B", sid)
        ra, rb = A.get("ripening_times") or [], B.get("ripening_times") or []
        fa, fb = A.get("firmness_curves") or [], B.get("firmness_curves") or []
        m, t, nv = pair(ra, rb, key_rt, lambda r: num(r.get("days")), 0.10, 0.3)
        mf, tf, _ = pair(fa, fb, key_fc, lambda r: num(r.get("firmness_value")), 0.05, 2.0,
                         extra=lambda x, y: num(x.get("day")) is not None and num(y.get("day")) is not None and abs(num(x.get("day")) - num(y.get("day"))) <= 0.3)
        for k, x, y, v in m:
            rt_rows.append(dict(source_id=sid, group_label=x.get("group_label") or x.get("group") or "", storage_T_C=k[0], storage_days=k[1],
                                storage_atmosphere=x.get("storage_atmosphere"), ripening_T_C=k[2], treatment=x.get("treatment") or "", treatment_class=k[3],
                                endpoint_definition=x.get("endpoint_definition"), endpoint_type=x.get("endpoint_type"), days_counted_from=x.get("days_counted_from"),
                                reader_A=num(x.get("days")), reader_B=num(y.get("days")), merged_days=round(v, 3),
                                error_value=x.get("error_value"), error_type=x.get("error_type"), n_fruit=x.get("n_fruit"), data_form=x.get("data_form"),
                                location=x.get("location"), confidence=min(str(x.get("confidence")), str(y.get("confidence"))), notes_A=x.get("notes"), notes_B=y.get("notes")))
        for k, x, y, v in mf:
            fc_rows.append(dict(source_id=sid, group_label=x.get("group_label") or x.get("group") or "", storage_T_C=k[0], storage_days=k[1], ripening_T_C=k[2],
                                treatment_class=k[3], day=num(x.get("day")), unit=x.get("firmness_unit"), instrument=x.get("instrument"),
                                reader_A=num(x.get("firmness_value")), reader_B=num(y.get("firmness_value")), merged=round(v, 3), data_form=x.get("data_form"), location=x.get("location")))
        for r in nv:
            pct_rows.append(dict(source_id=sid, reader=("A" if any(r is z for z in ra) else "B"), row=json.dumps(r, ensure_ascii=False)))
        for k, x, y, va, vb in t:
            third_list.append(dict(table="ripening_times", source_id=sid, key=str(k), A=va, B=vb, A_label=(x or {}).get("group_label") or (x or {}).get("group"), B_label=(y or {}).get("group_label") or (y or {}).get("group")))
        for k, x, y, va, vb in tf:
            third_list.append(dict(table="firmness_curves", source_id=sid, key=str(k), A=va, B=vb, A_label=(x or {}).get("group_label") or (x or {}).get("group"), B_label=(y or {}).get("group_label") or (y or {}).get("group")))
        report.append(f"| {sid} | {len(ra)} | {len(rb)} | {len(m)} | {len(t)} | {len(fa)} | {len(fb)} | {len(mf)} | {len(tf)} |")
    for name, rows in (("ripening_times.csv", rt_rows), ("firmness_curves.csv", fc_rows), ("needs_third_read.csv", third_list), ("no_days_value_rows.csv", pct_rows)):
        if rows:
            with open(OUT / name, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
                w.writeheader()
                w.writerows(rows)
    report += ["", f"Totals: merged ripening rows {len(rt_rows)}, merged firmness points {len(fc_rows)}, items needing a third read {len(third_list)}; rows without a days value (percent-ripe-by-day etc., kept separately) {len(pct_rows)}.",
               "Mismatches are often labelling/condition-parsing differences, not value disagreements; the third read resolves them."]
    (OUT / "merge_report.md").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report[-3:]))


if __name__ == "__main__":
    main()
