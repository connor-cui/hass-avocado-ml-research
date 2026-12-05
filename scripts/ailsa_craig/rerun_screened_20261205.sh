#!/usr/bin/env bash
# Re-run every Ailsa Craig study on the protocol-screened development set (2026-12-05).
# AI-written (Claude). Tags end in _scr; earlier 13-series results stay as provenance.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
LOG=$R/rerun_screened_20261205.log
note() { echo "$1 $(date)" >> "$LOG"; }
note "start (dev set: $($PY -I -c "import sys; sys.path.insert(0, '.'); sys.path.insert(0, r'.venv/Lib/site-packages'); from model.ailsa_craig import fit_ac as F; print(len(F.DEV_SERIES), 'series')"))"

# Full-data parent fit, then identifiability and profiles (6 workers)
(
  $PY -I model/ailsa_craig/fit_ac.py fit --starts 100 --workers 6 --kdiff25 15 --c0 qss --weighting lab \
      --tag qss_k15_lw_scr > $R/_fit_lw_scr.out 2>&1; note "full fit rc=$?"
  $PY -I model/ailsa_craig/evaluate_ac.py ident --tag qss_k15_lw_scr > $R/_ident_lw_scr.out 2>&1; note "ident rc=$?"
  $PY -I model/ailsa_craig/evaluate_ac.py profile --tag qss_k15_lw_scr --workers 6 > $R/_profile_lw_scr.out 2>&1; note "profile rc=$?"
) &

# Baselines that do not need the mechanistic fit
(
  $PY -I model/ailsa_craig/baseline_meancurve.py > $R/_meancurve_scr.out 2>&1; note "mean curve rc=$?"
  $PY -I model/ailsa_craig/stage5_stretch.py > $R/_stretch_scr.out 2>&1; note "stretch rc=$?"
) &

# Leave-one-lab-out studies (6 workers), parent first, then the stage-5 methods that reuse its folds
(
  $PY -I - <<'EOF'
import json
m = json.load(open("results/ailsa_craig_fit/fit_qss_k15_ripe_lw_scr.json"))
o = dict(m["options"]); o["ext"] = None
json.dump({"options_only": True, "sigma": 0.3, "options": o,
           "note": "2026-12-05: parent options for LOLO; replaced by the full fit when it finishes"},
          open("results/ailsa_craig_fit/fit_qss_k15_lw_scr.json", "x"), indent=1)
EOF
  $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_lw_scr --workers 6 --starts 12 > $R/_lolo_qss_k15_lw_scr.out 2>&1
  note "lolo parent rc=$?"
  for s in stage5_cv stage5_eb stage5_stage stage5_level; do
    $PY -I model/ailsa_craig/$s.py > $R/_${s}_scr.out 2>&1; note "$s rc=$?"
  done
  for t in ripe tail ea basal lag tobit disp; do
    $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_${t}_lw_scr --workers 6 --starts 12 \
        > $R/_lolo_qss_k15_${t}_lw_scr.out 2>&1
    note "lolo $t rc=$?"
  done
) &
wait
$PY -I model/ailsa_craig/stage4_ml.py > $R/_stage4_scr.out 2>&1; note "stage4 rc=$?"
$PY -I model/ailsa_craig/stage5_compare.py > $R/_stage5_scr.out 2>&1; note "stage5 rc=$?"
note "all done"
