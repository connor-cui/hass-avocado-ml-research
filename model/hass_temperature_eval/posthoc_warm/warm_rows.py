"""POST HOC (not preregistered; 12 Dec 2026, AI-written, Claude). Item 6 from the Model-IT abstract session:
is "Q10 = 2 beat the frozen factor at 25 C on Nthai (0.141 vs 0.170)" one series or a pattern?
Collects every already-scored warm row (24-27 C; the >= 30 C region was declared out of scope in advance) from
the committed score files. Nothing is re-scored or refitted; this only re-tabulates committed per-row errors.
  python warm_rows.py -> warm_rows.json
"""
import json
from pathlib import Path

M = Path(__file__).resolve().parents[2]
rows = []
s1 = json.loads((M / "hass_blind_holdout/results/score.json").read_text(encoding="utf-8"))
for ds, sub, name in (("D1", "extended", "Erickson & Yamashita 1964 (constant T, unstored)"),
                      ("D2", "D2", "Hopkirk 1991 (10 d at 6 C, then T)")):
    for r in s1[ds][sub]["mean"]["firmness_below_15N_day"]["rows"]:
        if 24 <= r["T_C"] <= 27 and r.get("observed") is not None:
            rows.append(dict(data=name, unit=f"{r['T_C']:g} C", M0=r["err_phys"], Q10=r["err_q10"], BLIND=r["err_blind"]))
for r in json.loads((M / "hass_blind_holdout2/results/score2.json").read_text(encoding="utf-8"))["mean"]["rows"]:
    t = r.get("T25")
    if r.get("usable") and t and t.get("observed") is not None:
        rows.append(dict(data="Nthai 2017 (28 d at 5.5 C, then T)", unit=f"25 C, {r['batch']} batch",
                         M0=t["ORIGINAL"]["err"], Q10=t["Q10=2"]["err"], BLIND=t["BLIND"]["err"], FIT_T3=t["FIT-T3"]["err"]))
for r in json.loads((M / "hass_blind_holdout3/results/score3.json").read_text(encoding="utf-8"))["P1"]:
    if r["target"].startswith("SL(25"):
        e = r["abs_err"]
        rows.append(dict(data="Hopkirk 1992 (10 d at 6 C, then T)", unit="25 C", M0=e["M0 FACTOR"], Q10=e["Q10=2"],
                         BLIND=e["BLIND"], FIT_T3=e["FIT-T3"]))
summary = dict(n_rows=len(rows), Q10_better_than_M0=sum(r["Q10"] < r["M0"] for r in rows),
               M0_better_than_Q10=sum(r["M0"] < r["Q10"] for r in rows),
               BLIND_better_than_M0=sum(r["BLIND"] < r["M0"] for r in rows),
               note="Post hoc re-tabulation of committed per-row errors (|ln ratio error|); no new scoring.")
out = dict(rows=rows, summary=summary)
(Path(__file__).resolve().parent / "warm_rows.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for r in rows:
    print(f"{r['data'][:38]:38s} {r['unit']:18s} M0 {r['M0']:.3f}  Q10 {r['Q10']:.3f}  BLIND {r['BLIND']:.3f}")
print(summary)
