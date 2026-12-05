#!/usr/bin/env bash
# Resume (2026-12-05): the first run was cut off during the fruit-spread LOLO. AI-written (Claude).
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
LOG=$R/rerun_screened_20261205.log
note() { echo "$1 $(date)" >> "$LOG"; }
note "resume after interruption"
$PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_disp_lw_scr --workers 6 --starts 12 > $R/_lolo_qss_k15_disp_lw_scr.out 2>&1; note "lolo disp rc=$?"
$PY -I model/ailsa_craig/stage4_ml.py > $R/_stage4_scr.out 2>&1; note "stage4 rc=$?"
$PY -I model/ailsa_craig/stage5_compare.py > $R/_stage5_scr.out 2>&1; note "stage5 rc=$?"
note "all done"
