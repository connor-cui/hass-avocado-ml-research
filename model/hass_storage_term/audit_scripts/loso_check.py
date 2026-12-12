import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path("D:/hass_audit_tmp/A/model/hass_storage_term")
sys.path.insert(0, str(HERE.parent / "hass_database_test"))
import score_database as S
z = np.load(S.HERE / "frozen_database.npz"); idx = {k: i for i, k in enumerate(z["keys"].tolist())}
R = json.loads((HERE / "dev_residuals.json").read_text(encoding="utf-8"))["rows"]
B = defaultdict(list)
for r in R: B[r["block"]].append(r)
D20 = float(z["central_c0.0"][idx["none_0_20"]])
def pred(r, k, q=2):
    base = float(z["central_c0.0"][idx[S.ckey(None, 0, r["rT"])]])
    if r["sT"] is None: return np.log(max(base, S.FLOOR))
    return np.log(max(base * max(1 - k * r["sd"] * q ** ((r["sT"] - 20) / 10) / D20, 0.0), S.FLOOR))
def blockerr(b, f):
    p = np.array([f(r) for r in b]); yc = np.array([r["yc"] for r in b]); return np.mean(np.abs(yc - (p - p.mean())))
srcs = sorted({r["source"] for r in R})
def loss(k, excl=None, only=None, q=2):
    e = defaultdict(list)
    for b in B.values():
        s=b[0]["source"]
        if excl and s==excl: continue
        if only and s!=only: continue
        e[s].append(blockerr(b, lambda r: pred(r,k,q)))
    return float(np.mean([np.mean(v) for v in e.values()]))
grid = np.round(np.arange(0, 3.001, 0.01), 2)
for q in (1.5,2,2.5):
    ks=[];te=[]
    for s in srcs:
        L=[loss(k,excl=s,q=q) for k in grid]; k=grid[int(np.argmin(L))]; ks.append(k); te.append(loss(k,only=s,q=q))
    print("Q10",q,"LOSO E-AGE", round(np.mean(te),3), "kappa range", min(ks), max(ks))
m0=defaultdict(list); bl=defaultdict(list)
for b in B.values():
    s=b[0]["source"]
    m0[s].append(blockerr(b, lambda r: r["p"])); bl[s].append(blockerr(b, lambda r: 0.0))
print("M0", round(np.mean([np.mean(v) for v in m0.values()]),3), "BLIND", round(np.mean([np.mean(v) for v in bl.values()]),3))
print("n blocks", len(B), "rows", len(R))
