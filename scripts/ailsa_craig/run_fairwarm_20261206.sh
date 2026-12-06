#!/usr/bin/env bash
# Fair warm-prior study (stage5_fairwarm.py, audit item 7) for both development sets. AI-written (Claude), 2026-12-06.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
( AC_DEV_SET=screened_x4_20261205 $PY -I model/ailsa_craig/stage5_fairwarm.py > $R/_stage5_fairwarm_x4.out 2>&1; echo "x4 rc=$?" ) &
( AC_DEV_SET=screened_20261205 $PY -I model/ailsa_craig/stage5_fairwarm.py > $R/_stage5_fairwarm_scr.out 2>&1; echo "scr rc=$?" ) &
wait
