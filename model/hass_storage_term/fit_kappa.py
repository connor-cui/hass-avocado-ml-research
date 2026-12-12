"""Fit the single E-AGE parameter KAPPA on all 13 development sources (database S blocks, already scored), source-weighted
mean block error, grid 0-3 step 0.01. Q10 fixed at 2 (literature default, also the FIT-LOSO feature). AI-written (Claude).
Development-only LOSO check (dev_residuals rows): E-AGE 0.250 vs M0 0.373, FIT-LOSO 0.248, BLIND 0.407.
  python fit_kappa.py -> kappa.json
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_database_test"))
import score_database as S
z = np.load(S.HERE / "frozen_database.npz"); idx = {k: i for i, k in enumerate(z["keys"].tolist())}
R = json.loads((HERE / "dev_residuals.json").read_text(encoding="utf-8"))["rows"]
B = defaultdict(list)
for r in R: B[r["block"]].append(r)
D20 = float(z["central_c0.0"][idx["none_0_20"]])
def pred(r, k):
    base = float(z["central_c0.0"][idx[S.ckey(None, 0, r["rT"])]])
    if r["sT"] is None: return np.log(max(base, S.FLOOR))
    return np.log(max(base * max(1 - k * r["sd"] * 2 ** ((r["sT"] - 20) / 10) / D20, 0.0), S.FLOOR))
def loss(k):
    e = defaultdict(list)
    for b in B.values():
        p = np.array([pred(r, k) for r in b]); yc = np.array([r["yc"] for r in b])
        e[b[0]["source"]].append(np.mean(np.abs(yc - (p - p.mean()))))
    return float(np.mean([np.mean(v) for v in e.values()]))
grid = np.round(np.arange(0, 3.001, 0.01), 2); L = [loss(k) for k in grid]
k = float(grid[int(np.argmin(L))])
json.dump(dict(kappa=k, train_loss=min(L), n_sources=len({r["source"] for r in R}), D20=D20), open(HERE / "kappa.json", "w"), indent=1)
print(k, min(L))
