"""Post hoc (development): activation-energy gap of the history-matching points ranked by implausibility.
AI-written (Claude), 13 Dec 2026. Firmness milestone, zero model discrepancy. Reads history_match_points.npz.
  python history_match_topk.py > results/history_match_topk.txt
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import history_match as H  # noqa: E402

z = np.load(HERE / "results" / "history_match_points.npz")
P, res = z["P"], z["res"]
rows = H.load()
conds = sorted({(r["sT"], r["sd"], r["rT"]) for r in rows}, key=str)
ci = {c: i for i, c in enumerate(conds)}
blocks = defaultdict(list)
for r in rows:
    blocks[r["block"]].append(r)
pairs = []
for B in blocks.values():
    ref = next(r for r in B if r["is_ref"])
    for r in B:
        if r["is_ref"] or r["sT"] is None or H.band_of(r["sT"]) is None:
            continue
        pairs.append((r["source"], H.band_of(r["sT"]), ci[(r["sT"], r["sd"], r["rT"])], ci[(ref["sT"], ref["sd"], ref["rT"])]))
obs = json.loads((HERE / "results" / "history_match.json").read_text(encoding="utf-8"))["observed_bands"]
L = np.log(np.maximum(res[:, :, 0], 0.5))
mb = {}
for bn, _, _ in H.BANDS:
    bysrc = defaultdict(list)
    for s, b, c, rc in pairs:
        if b == bn:
            bysrc[s].append(L[:, c] - L[:, rc])
    mb[bn] = np.mean([np.mean(v, axis=0) for v in bysrc.values()], axis=0)
I = np.column_stack([np.abs(obs[bn]["mean"] - mb[bn]) / math.sqrt(obs[bn]["var_of_mean"]) for bn, _, _ in H.BANDS])[1:]
mx = I.max(axis=1)
gap = P[1:, 5] - P[1:, 4]
print("POST HOC, development; firm15; discrepancy 0. Eaclim - Eadiff (J/mol) by implausibility rank")
order = np.argsort(mx)
for k in (20, 50, 100, 205, len(mx)):
    sel = order[:k]
    print(f"best {k:5d}: max I <= {mx[sel].max():.2f}; median Ea gap {np.median(gap[sel]):8.0f}; "
          f"share gap<=0 {np.mean(gap[sel] <= 0):.2f}; share gap<20k {np.mean(gap[sel] < 20000):.2f}")
