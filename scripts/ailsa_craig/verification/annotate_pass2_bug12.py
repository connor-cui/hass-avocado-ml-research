"""Bug fix 12 (2026-12-02): annotate pass-2 rows that are CHECK only because blind re-digitisation was
impossible (MA16 MG2/MG3: vector-only supplement), and record that test set B had no pass 2 or pass 3."""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path
import pandas as pd

V = Path(r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification")
f = V / "pass1_vs_pass2.csv"
d = pd.read_csv(f, encoding="utf-8-sig")
d["Pass 2 status"] = d["Status"].map({"OK": "verified by blind re-digitisation"}).fillna(d["Status"])
m = d["Dataset ID"].astype(str).str.startswith("MA16-AF1-")
d.loc[m, "Pass 2 status"] = ("not re-digitisable blind (vector-only supplement, no renderer); "
                             "pass-1 values are exact vector coordinates and match the text staging ranges")
d.loc[m, "Status"] = "NOT RE-DIGITISABLE (vector-exact)"
d.to_csv(f, index=False, encoding="utf-8-sig")
(V / "verification_scope_note.md").write_text(
    "# Verification scope (2026-12-02)\n\n"
    "- Pass 2 (blind re-digitisation) and pass 3 (text cross-check) covered the 12 development and test-A papers only.\n"
    "- MA16 MG2/MG3 could not be re-digitised blind (vector-only supplement); see `pass1_vs_pass2.csv` 'Pass 2 status'.\n"
    "- Test set B (on-vine series) had NO pass 2 or pass 3 verification; treat its values as single-pass.\n",
    encoding="utf-8")
print(d[["Dataset ID", "Status", "Pass 2 status"]].to_string(index=False))
