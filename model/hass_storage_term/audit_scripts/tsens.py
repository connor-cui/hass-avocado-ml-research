import csv, re, json, sys
import numpy as np
sys.path.insert(0, "D:/hass_audit_tmp/A/model/hass_storage_term")
import score_sealed as SS
fz = json.load(open("frozen_sealed.json")); fa = np.array(json.load(open("fitall.json"))["coef"])
A = list(csv.DictReader(open("extraction_A/reader_A.csv", encoding="utf-8")))
base = list(csv.DictReader(open("extracted_sealed.csv", encoding="utf-8")))
def variant(pat):
    out=[]
    for r in base:
        r=dict(r)
        if r["source_id"].startswith("Rodr"):
            a=[x for x in A if x["source_id"]==r["source_id"] and float(x["ripening_T_C"])==float(r["ripening_T_C"]) and x["rh_pct"]==r["rh_pct"] and float(x["drop_m"])==float(r["drop_m"])][0]
            m=re.search(pat, a["note"]); r["value_days"]=m.group(1)
        out.append(r)
    with open("tmp.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=list(base[0].keys())); w.writeheader(); w.writerows(out)
    rows,_=SS.load("tmp.csv",fz,fa); rec,_=SS.score(SS.blocks(rows,"T"),["M0 FACTOR","BLIND","Q10-2","FIT-ALL"])
    for b in ["BLIND","Q10-2","FIT-ALL"]:
        c=SS.compare(rec,"M0 FACTOR",b); print(f"  M0 vs {b}: {c['mean_a']:.3f} vs {c['mean_b']:.3f} {c['diff']:+.3f} [{c['ci95'][0]:+.3f},{c['ci95'][1]:+.3f}] {c['verdict']}")
    print("  10C/22C values:", [(r["rh_pct"],r["drop_m"],r["ripening_T_C"],r["value_days"]) for r in out if r["source_id"].startswith("Rodr") and r["ripening_T_C"]!="4"])
print("stays>=3:"); variant(r"stays >=3 thereafter = (\d+)")
print("last observed day:"); variant(r"last observed day (\d+)")
