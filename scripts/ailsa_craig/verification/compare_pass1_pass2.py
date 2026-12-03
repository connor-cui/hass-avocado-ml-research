"""Stage 1 audit: compare original digitisation (pass 1) with blind re-digitisation (pass 2).

For every development / test-A series, match points by time (nearest within 0.6 d), pick the
pass-2 series in the same paper that agrees best, and flag disagreements larger than
max(2 x stated tolerance, 5% of the series peak, 0.15 uL/kg/h).
Writes data/experimental/ailsa_craig/verification/pass1_vs_pass2.csv and prints a summary.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
D = ROOT / "data" / "experimental" / "ailsa_craig"
P2 = D / "verification" / "pass2"
PAPERS = ["YOK09", "SAL07", "GAM20", "MA16", "ITO21", "LI20", "WU26", "CAN09", "BAR12", "CHY24", "GAR24", "WAN14"]


def eth_col(df):
    return [c for c in df.columns if c.strip().lower().startswith("ethylene")][0]


rows = []
for pid in PAPERS:
    p1 = pd.read_csv(D / "digitised" / f"{pid}.csv", encoding="utf-8")
    p1.columns = [c.strip() for c in p1.columns]
    f2 = P2 / f"{pid}.csv"
    if not f2.exists():
        rows.append({"Paper": pid, "Dataset ID": "(all)", "Status": "NO PASS 2 FILE"})
        continue
    p2 = pd.read_csv(f2, encoding="utf-8")
    p2.columns = [c.strip() for c in p2.columns]
    e1, e2 = eth_col(p1), eth_col(p2)
    p1[e1] = pd.to_numeric(p1[e1], errors="coerce")
    p2[e2] = pd.to_numeric(p2[e2], errors="coerce")
    p1["Time (days)"] = pd.to_numeric(p1["Time (days)"], errors="coerce")
    p2["Time (days)"] = pd.to_numeric(p2["Time (days)"], errors="coerce")
    for ds, g1 in p1.dropna(subset=[e1, "Time (days)"]).groupby("Dataset ID"):
        tol1 = pd.to_numeric(g1.get("Extraction tolerance"), errors="coerce").max()
        tol1 = 0.0 if pd.isna(tol1) else float(tol1)
        peak = g1[e1].max()
        best = None
        for s2, g2 in p2.dropna(subset=[e2, "Time (days)"]).groupby("Series"):
            pairs = []
            for _, r in g1.iterrows():
                dt = (g2["Time (days)"] - r["Time (days)"]).abs()
                if dt.min() <= 0.6:
                    pairs.append((r["Time (days)"], r[e1], g2.loc[dt.idxmin(), e2]))
            if len(pairs) < 2:
                continue
            diffs = np.array([abs(a - b) for _, a, b in pairs])
            cand = (np.median(diffs), s2, pairs, diffs)
            if best is None or cand[0] < best[0]:
                best = cand
        if best is None:
            rows.append({"Paper": pid, "Dataset ID": ds, "Status": "NO MATCHING PASS 2 SERIES"})
            continue
        _, s2, pairs, diffs = best
        thresh = max(2 * tol1, 0.05 * peak, 0.15)
        worst = int(np.argmax(diffs))
        rows.append({"Paper": pid, "Dataset ID": ds, "Pass 2 series": s2, "Points pass 1": len(g1),
                     "Matched": len(pairs), "Median abs diff": round(float(np.median(diffs)), 3),
                     "Max abs diff": round(float(diffs.max()), 3),
                     "Max diff at day": pairs[worst][0], "Peak": round(float(peak), 2),
                     "Threshold": round(thresh, 3),
                     "Points over threshold": int((diffs > thresh).sum()),
                     "Status": "OK" if (diffs <= thresh).all() else "CHECK"})

out = pd.DataFrame(rows)
out.to_csv(D / "verification" / "pass1_vs_pass2.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 38)
print(out.drop(columns=[c for c in ["Paper"] if c in out]).to_string(index=False))
