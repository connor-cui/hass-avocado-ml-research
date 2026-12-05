#!/usr/bin/env bash
# Re-run only the parts affected by the 2026-12-05 double critique. AI-written (Claude).
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
LOG=$R/critique_fixes_20261205.log
note() { echo "$1 $(date)" >> "$LOG"; }
note "start"
$PY -I model/ailsa_craig/synthetic_ac.py > $R/_synthetic_gen_scr.out 2>&1; note "synthetic regenerate rc=$?"
$PY -I model/ailsa_craig/stage5_synth.py > $R/_stage5_synth_scr.out 2>&1; note "stage5_synth rc=$?"
$PY -I model/ailsa_craig/stage4_ml.py > $R/_stage4_scr.out 2>&1; note "stage4 rc=$?"
$PY -I model/ailsa_craig/stage5_compare.py > $R/_stage5_scr.out 2>&1; note "stage5 rc=$?"
note "all done"
