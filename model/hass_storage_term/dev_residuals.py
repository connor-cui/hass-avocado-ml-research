"""Item 4 development step 1 (AI-written, Claude, 12 Dec 2026). DEVELOPMENT DATA ONLY: the database S blocks that were
already scored (seen/exposed/unseen-by-coordinator sources; the 3 sealed groups are not in the analysis table).
Tabulates the frozen M0's centred residual (observed - predicted, block-centred log days) for every stored row,
by storage temperature and duration. No sealed value is read.
  python dev_residuals.py -> dev_residuals.json
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_database_test"))
import score_database as S

def dev_rows():
    z = np.load(S.HERE / "frozen_database.npz", allow_pickle=False)
    rows, _ = S.load_rows(str(S.ROOT / "data/hass_ripening_db/merged/ripening_times_analysis.csv"), str(S.HERE / "lot_assignment.csv"))
    rows = S.collapse(rows)
    idx = {k: i for i, k in enumerate(z["keys"].tolist())}
    out = []
    for b in S.blocks(rows, "S"):
        m = np.array([z["central_c0.0"][idx[S.ckey(r["sT"], r["sd"], r["rT"])]] for r in b])
        p = np.log(np.maximum(m, S.FLOOR)); y = np.array([r["y"] for r in b])
        if not np.isfinite(p).all():
            continue
        for r, yy, pp in zip(b, y - y.mean(), p - p.mean()):
            out.append(dict(source=r["source"], lot=r["lot"], fam=r["fam"], sT=r["sT"], sd=r["sd"], rT=r["rT"],
                            yc=float(yy), pc=float(pp), y=float(r["y"]), p=float(np.log(max(m[b.index(r)], S.FLOOR))),
                            block=f"{r['lot']}|{r['fam']}|{r['rT']:g}"))
    return out

if __name__ == "__main__":
    R = dev_rows()
    # residual relative to the block's unstored/first row is what matters; report block-centred residual for stored rows
    band = defaultdict(list)
    for r in R:
        if r["sT"] is None: continue
        b = "0-2" if r["sT"] <= 2.5 else ("3-7" if r["sT"] < 7.5 else "8+")
        band[b].append((r["yc"] - r["pc"], r["source"], r["sd"]))
    summ = {}
    for b, v in sorted(band.items()):
        res = np.array([x[0] for x in v]); srcs = sorted(set(x[1] for x in v))
        per_src = {s: float(np.mean([x[0] for x in v if x[1] == s])) for s in srcs}
        summ[b] = dict(n_rows=len(v), n_sources=len(srcs), mean_resid=float(res.mean()), source_mean=float(np.mean(list(per_src.values()))),
                       per_source=per_src, median_days=float(np.median([x[2] for x in v])))
        print(b, len(v), len(srcs), round(res.mean(), 3), round(np.mean(list(per_src.values())), 3))
    (HERE / "dev_residuals.json").write_text(json.dumps(dict(bands=summ, rows=R), indent=1), encoding="utf-8")
