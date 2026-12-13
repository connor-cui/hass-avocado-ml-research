"""Build data/experimental/micro_tom/Micro_Tom_Integrated.csv from the agreed development digitisations.

AI-written (Claude), 2026-12-13. Reads digitised/<ID>_final.csv (made by compare_passes.py) and agreement JSON for
every development series in series_meta.csv; adds the `sparse` label for 2-3 points and `dig-disagree` where the
comparator says so, and writes the labels back into series_meta.csv. Never touches sealed series (the loader guard).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import data_mt as D  # noqa: E402

meta = pd.read_csv(D.META, dtype=str).fillna("")
D.guard(meta["series_id"])
rows, report = [], []
for i, r in meta.iterrows():
    sid = r["series_id"]
    f = D.DATA_DIR / "digitised" / f"{sid}_final.csv"
    j = D.DATA_DIR / "digitised" / f"{sid}_agreement.json"
    if not f.exists():
        report.append(f"{sid}: no final file yet")
        continue
    g = pd.read_csv(f)
    ag = json.loads(j.read_text()) if j.exists() else {}
    labels = [x for x in r["labels"].split(";") if x and x not in ("sparse", "dig-disagree")]
    if 2 <= len(g) <= 3:
        labels.append("sparse")
    if ag.get("label") == "dig-disagree":
        labels.append("dig-disagree")
    meta.loc[i, "labels"] = ";".join(labels)
    for _, p in g.iterrows():
        rows.append({"series_id": sid, "cluster": r["cluster"], "time_days": p["time_days"], "value": p["value"],
                     "tol": p["tol"], "basis": r["basis"], "status": p["status"]})
    report.append(f"{sid}: {len(g)} rows, label {ag.get('label')}, labels now '{';'.join(labels)}'")
pd.DataFrame(rows).to_csv(D.INTEGRATED, index=False)
meta.to_csv(D.META, index=False)
print("\n".join(report))
