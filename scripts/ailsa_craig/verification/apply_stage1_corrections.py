"""Apply the Stage 1 (triple verification) metadata corrections to digitised CSVs, with backup and log.

Sources: verification/pass3_report.md (text cross-check) and verification/pass1_vs_pass2.csv
(blind re-digitisation). Ethylene values are NOT changed: every development/test-A value agreed
with the blind pass within tolerance. Only notes/applicability text is corrected.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
D = ROOT / "data" / "experimental" / "ailsa_craig"
DIG = D / "digitised"
BACKUP = D / "verification" / "pre_correction_backup"
LOG = D / "verification" / "stage1_corrections_log.csv"
TAG = " [verification 2026-12-02]"

# (file, dataset-id prefix, column, old substring or None for append, new text)
FIXES = [
    ("WU26", "WU26-", "Notes", "fruit in 200 mL sealed container 2 h, 10 mL headspace, GC-FID (Varian 3300, alumina)",
     "fruit in a 300 mL container 2 h at 25 C, 1 mL headspace, GC (Agilent 7890B)" + TAG),
    ("LI20", "LI20-F2B-AIR", "Notes", "container air replenished every 24 h",
     "container air replenished every 12 h (Fig 2 legend)" + TAG),
    ("ITO21", "ITO21-", "Notes", None,
     " Storage temperature for Fig 3C is not stated in the paper; 25 C is inferred from the growth-room/Methods"
     " context. Harvest stage: legend says just before breaker, text says mature green." + TAG),
    ("ITO21", "ITO21-", "Applicability", None, " (storage 25 C inferred, not stated)"),
    ("CHY24", "CHY24-F1F-30H", "Applicability", "30 DPA immature-green harvest", "30 DPA MG harvest (authors: 30H/MG)"),
    ("BAR12", "BAR12-", "Notes", None,
     " Std Dev left blank: d1-d2 error bars may belong to the l1/l2 lines; AC d5-d6 bars (~0.3-0.4) visible but"
     " not entered." + TAG),
    ("MA16", "MA16-AF1-", "Notes", None,
     " Blind pixel re-digitisation not possible (vector-only supplement, no renderer); values come from exact"
     " vector coordinates and agree with the text staging ranges." + TAG),
]
VERIFIED = ["YOK09", "SAL07", "GAM20", "MA16", "ITO21", "LI20", "WU26", "CAN09", "BAR12", "CHY24", "GAR24", "WAN14"]

BACKUP.mkdir(parents=True, exist_ok=True)
log = []
frames = {}
for f in {x[0] for x in FIXES} | set(VERIFIED):
    src = DIG / f"{f}.csv"
    if not (BACKUP / src.name).exists():
        shutil.copy2(src, BACKUP / src.name)
    frames[f] = pd.read_csv(src, encoding="utf-8", dtype=str, keep_default_na=False)

for f, prefix, col, old, new in FIXES:
    df = frames[f]
    mask = df["Dataset ID"].str.startswith(prefix)
    for i in df.index[mask]:
        before = df.at[i, col]
        if old is None:
            if new.strip() in before:
                continue
            after = before.rstrip() + new
        else:
            if old not in before:
                continue
            after = before.replace(old, new)
        df.at[i, col] = after
        log.append({"File": f, "Dataset ID": df.at[i, "Dataset ID"], "Time (days)": df.at[i, "Time (days)"],
                    "Column": col, "Old": before[:200], "New": after[:200]})

cmp_ = pd.read_csv(D / "verification" / "pass1_vs_pass2.csv", encoding="utf-8-sig")
for f in VERIFIED:
    df = frames[f]
    for ds in df["Dataset ID"].unique():
        r = cmp_[cmp_["Dataset ID"] == ds]
        if r.empty or r["Status"].iloc[0] not in ("OK", "CHECK"):
            continue
        note = (" Triple-verified 2026-12-02: blind re-digitisation median diff "
                f"{r['Median abs diff'].iloc[0]} uL/kg/h; text/units/metadata cross-checked (verification/).")
        if ds.startswith("MA16-AF1-"):
            note = " Verified 2026-12-02: vector-exact values; text cross-checked (verification/)."
        m = df["Dataset ID"] == ds
        for i in df.index[m]:
            if "erified 2026-12-02" in df.at[i, "Notes"] and "Triple" in df.at[i, "Notes"]:
                continue
            df.at[i, "Notes"] = df.at[i, "Notes"].rstrip() + note
        log.append({"File": f, "Dataset ID": ds, "Column": "Notes", "Old": "", "New": note.strip()})

for f, df in frames.items():
    df.to_csv(DIG / f"{f}.csv", index=False, encoding="utf-8")
pd.DataFrame(log).to_csv(LOG, index=False, encoding="utf-8-sig")
print(f"Changes logged: {len(log)} -> {LOG}")
