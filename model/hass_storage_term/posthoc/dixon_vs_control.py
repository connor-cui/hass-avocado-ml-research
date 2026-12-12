"""POST HOC (written after the preregistered score was known; not a test). AI-written (Claude), 12 Dec 2026.
The preregistered block-centred error puts 10 stored rows and 1 control in each Dixon block, so it mostly measures
the pattern AMONG storage conditions. This descriptive check looks at the storage effect itself: each stored row's
log ratio to its own lot's unstored control, observed vs predicted.  python posthoc/dixon_vs_control.py"""
import csv, json, math
from pathlib import Path
H = Path(__file__).resolve().parents[1]
fz = json.loads((H / "frozen_sealed.json").read_text(encoding="utf-8"))
rows = [r for r in csv.DictReader(open(H / "extracted_sealed.csv", encoding="utf-8")) if r["source_id"] == "Dixon2008"]
ctrl = {r["lot_id"]: float(r["value_days"]) for r in rows if r["storage_days"] in ("0", "0.0")}
pc = {"M0": fz["M0_central"]["none_0_19.5|c0.0"], "E-AGE": fz["EAGE_central"]["none_0_19.5"]}
err = {"M0": [], "E-AGE": [], "BLIND": []}; shorter = 0; n = 0; m0_longer = 0
for r in rows:
    if r["storage_days"] in ("0", "0.0"): continue
    k = f"{float(r['storage_T_C']):g}_{float(r['storage_days']):g}_19.5"
    obs = math.log(float(r["value_days"]) / ctrl[r["lot_id"]]); n += 1; shorter += obs < 0
    pm = math.log(fz["M0_central"][k + "|c0.0"] / pc["M0"]); pe = math.log(fz["EAGE_central"][k] / pc["E-AGE"])
    m0_longer += pm > 0
    err["M0"].append(abs(obs - pm)); err["E-AGE"].append(abs(obs - pe)); err["BLIND"].append(abs(obs))
out = dict(n_stored_rows=n, observed_shorter_than_own_control=shorter, M0_predicts_longer=m0_longer,
           mean_abs_log_ratio_error={k: sum(v) / len(v) for k, v in err.items()},
           note="Post hoc and descriptive; one source (4 lots); not a verdict. The preregistered result stands: fix_supported = false.")
(H / "posthoc" / "dixon_vs_control.json").write_text(json.dumps(out, indent=1), encoding="utf-8"); print(json.dumps(out, indent=1))
