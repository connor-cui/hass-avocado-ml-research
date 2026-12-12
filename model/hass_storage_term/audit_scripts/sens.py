import json, sys, csv, io, itertools
import numpy as np
sys.path.insert(0, "D:/hass_audit_tmp/A/model/hass_storage_term")
import score_sealed as SS
fz = json.load(open("frozen_sealed.json")); fa = np.array(json.load(open("fitall.json"))["coef"])
txt = open("extracted_sealed.csv", encoding="utf-8").read()
def run(text, label, filt=None):
    open("tmp.csv","w",encoding="utf-8").write(text)
    rows, ex = SS.load("tmp.csv", fz, fa)
    if filt: rows=[r for r in rows if filt(r)]
    comps=["E-AGE","M0 FACTOR","BLIND","FIT-ALL"]
    rec,_ = SS.score(SS.blocks(rows,"S"), comps)
    out=[label]
    for a,b in [("E-AGE","M0 FACTOR"),("E-AGE","BLIND")]:
        c=SS.compare(rec,a,b); out.append(f"{a[:5]} vs {b[:5]}: {c['diff']:+.3f} [{c['ci95'][0]:+.3f},{c['ci95'][1]:+.3f}] {c['verdict']} n={c['n_blocks']}")
    vz=[r for r in rec if r['source'].startswith('Vaz')]
    if vz: out.append("Vaz errs "+str({k:round(v,3) for k,v in vz[0]['err'].items()})+f" n={vz[0]['n']}")
    print(" | ".join(out))
run(txt, "as scored")
run(txt.replace("8,32,21,0,yes,yes","8,32,21,0,no,yes"), "REF32 included as 0 d (floored 0.5)")
run(txt, "Dixon only", filt=lambda r: r["source"]=="Dixon2008")
# Vazquez unstored at 1.0 d / 2.0 d alternatives (any time 0-2 fits)
for v in ("1","2","0.5"):
    run(txt.replace("VazquezLopez2022,all,eating_ripe,,0,21,1.79","VazquezLopez2022,all,eating_ripe,,0,21,"+v), f"Vaz unstored={v}")
run(txt.replace("8,24,21,0.09","8,24,21,0").replace("8,24,21,0,no,yes","8,24,21,0,yes,yes"), "REF24 treated as ripe at removal (censored, dropped)")
# exact bootstrap distribution with 5 blocks
open("tmp.csv","w",encoding="utf-8").write(txt)
rows,_=SS.load("tmp.csv",fz,fa); rec,_=SS.score(SS.blocks(rows,"S"),["E-AGE","M0 FACTOR","BLIND","FIT-ALL"])
d=np.array([r["err"]["E-AGE"]-r["err"]["BLIND"] for r in rec]); print("P2 per-block diffs", np.round(d,3))
d1=np.array([r["err"]["E-AGE"]-r["err"]["M0 FACTOR"] for r in rec]); print("P1 per-block diffs", np.round(d1,3))
from scipy import stats
print("P2 t-test 5 blocks", stats.ttest_1samp(d,0), "sign test 4/5 p=", stats.binomtest(4,5).pvalue)
print("P2 t-CI", d.mean()+np.array([-1,1])*stats.t.ppf(.975,4)*d.std(ddof=1)/np.sqrt(5))
