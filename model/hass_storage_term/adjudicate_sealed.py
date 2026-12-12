"""Merge readers A and B (protocol_database.json agreement rule: within 10% or 0.3 d -> mean; censored flags must match;
otherwise the row goes to a third blind reader and the median decides). AI-written (Claude).
  python adjudicate_sealed.py [--third extraction_C/reader_C.csv] -> extracted_sealed.csv, adjudication.json"""
import argparse, csv, json, statistics
from pathlib import Path
HERE = Path(__file__).resolve().parent
COLS = "source_id,lot_id,endpoint_family,storage_T_C,storage_days,ripening_T_C,value_days,censored,air_yes_no,rh_pct,drop_m,note".split(",")
def k(r):
    f = lambda x: "" if x.strip() == "" else f"{float(x):g}"
    return (r["source_id"], r["lot_id"].strip(), f(r["storage_T_C"]), f(r["storage_days"]), f(r["ripening_T_C"]),
            r["air_yes_no"].strip().lower(), f(r["rh_pct"]), f(r["drop_m"]))
def load(p): return {k(r): r for r in csv.DictReader(open(p, encoding="utf-8"))}
ap = argparse.ArgumentParser(); ap.add_argument("--third", default=None); a = ap.parse_args()
A, B = load(HERE / "extraction_A/reader_A.csv"), load(HERE / "extraction_B/reader_B.csv")
C = load(a.third) if a.third else {}
out, rep = [], dict(only_A=[list(x) for x in A.keys() - B.keys()], only_B=[list(x) for x in B.keys() - A.keys()], agree=0, disagree=[], third=0)
for key in sorted(A.keys() & B.keys()):
    ra, rb = A[key], B[key]
    va, vb = ra["value_days"].strip(), rb["value_days"].strip()
    ca, cb = ra["censored"].strip().lower(), rb["censored"].strip().lower()
    row = {c: ra[c] for c in COLS}
    try:
        fa, fb = float(va), float(vb)
        ok = ca == cb and abs(fa - fb) <= max(0.3, 0.10 * max(abs(fa), abs(fb)))
    except ValueError:
        fa = fb = None; ok = (va == vb and ca == cb)
    if ok:
        rep["agree"] += 1
        if fa is not None: row["value_days"] = f"{(fa + fb) / 2:.4g}"
        row["note"] = "AB agree"
    elif key in C:
        rc = C[key]; vals = [x for x in (fa, fb, float(rc["value_days"])) if x is not None]
        row["value_days"] = f"{statistics.median(vals):.4g}"
        row["censored"] = statistics.mode([ca, cb, rc["censored"].strip().lower()])
        row["note"] = "median3 (flagged)"; rep["third"] += 1
    else:
        rep["disagree"].append(dict(key=list(key), A=va, B=vb, cA=ca, cB=cb)); continue
    out.append(row)
with open(HERE / "extracted_sealed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
rep["n_out"] = len(out)
(HERE / "adjudication.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps({x: (rep[x] if not isinstance(rep[x], list) else len(rep[x])) for x in rep}, indent=1))
for d in rep["disagree"]: print(d)
