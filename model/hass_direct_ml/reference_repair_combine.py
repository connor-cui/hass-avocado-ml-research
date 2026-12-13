"""Pooled summaries for the batched reference repair (protocol_reference_repair_AMENDMENT2.json).
AI-written (Claude), 12 Dec 2026. Run ONLY once every batch file exists; it refuses otherwise.
Counting rules are those of reference_repair_2b.py / reference_repair_2c.py (unchanged):
  2b: over the 10 barrels, n median-adequate, n strict-adequate (R-hat < 1.1); among median-adequate barrels,
      n within 0.25 and n meeting the 2b rule (max gap <= 0.3 and all four 90% intervals overlap).
  2c: the 2 already adequate references kept from results_study2c/test.json + the 3 repaired series (raw draws decide
      adequacy, as in reference_repair_2c.py); n adequate of 5 and n of those that agree.
  python reference_repair_combine.py -> results_reference_repair/repair_2b_all.json, repair_2c_all.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "results_reference_repair"
B_FILES = ["repair_2b_subset.json", "repair_B2.json", "repair_B3.json", "repair_B4.json", "repair_B5.json"]
C_FILES = ["repair_C1.json", "repair_C2.json", "repair_C3.json"]


def load(files):
    missing = [f for f in files if not (OUT / f).exists()]
    if missing:
        sys.exit(f"refusing: batches missing {missing}")
    merged = {}
    for f in files:
        for k, v in json.loads((OUT / f).read_text(encoding="utf-8")).items():
            if not k.startswith("_"):
                assert k not in merged, f"duplicate {k}"
                merged[k] = dict(v, batch_file=f)
    return merged


def combine_2b():
    recs = load(B_FILES)
    assert len(recs) == 10, sorted(recs)
    ade = [r for r in recs.values() if r["median_adequate"]]
    summ = dict(n_barrels=len(recs), n_median_adequate=len(ade),
                n_strict_adequate=sum(r["strict_adequate"] for r in recs.values()),
                adequate_within_025=sum(r["within_025"] for r in ade),
                adequate_meeting_2b_rule=sum(r["rule_2b_ok"] for r in ade),
                note="Reference repair (batched, Amendments 1-2); frozen 2b posteriors compared unchanged; 2b verdict not changed.")
    (OUT / "repair_2b_all.json").write_text(json.dumps(dict(recs, _summary=summ), indent=1), encoding="utf-8")
    return summ


def combine_2c():
    recs = load(C_FILES)
    test = json.loads((HERE / "results_study2c" / "test.json").read_text(encoding="utf-8"))
    out, adequate, agree = {}, [], []
    for sid, v in test["eaks"].items():
        if v["reference_adequate"]:
            out[sid] = dict(label=v["label"], source="kept from test.json", median_adequate=True,
                            median_abs_diff=v["median_abs_diff"], intervals_overlap=v["intervals_overlap"], agrees=v["agrees"])
            adequate.append(sid); agree.append(v["agrees"]); continue
        r = recs[sid]
        out[sid] = r
        if r["raw"]["median_adequate"]:
            adequate.append(sid); agree.append(r["raw"]["agrees"])
    summ = dict(n_series=len(test["eaks"]), n_adequate_primary_raw=len(adequate),
                n_adequate_that_agree=int(sum(agree)), all_adequate_agree=bool(all(agree)) if agree else None,
                note="Reference repair (batched, Amendment 2); frozen 2c posteriors compared unchanged; 2c verdict (NOT MET) not changed.")
    (OUT / "repair_2c_all.json").write_text(json.dumps(dict(out, _summary=summ), indent=1), encoding="utf-8")
    return summ


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("2b", "both"):
        print("2b", json.dumps(combine_2b(), indent=1))
    if which in ("2c", "both"):
        print("2c", json.dumps(combine_2c(), indent=1))
