#!/usr/bin/env bash
# 5-lab sensitivity set re-run after the F_TOL solver-tolerance fix (2026-12-05). AI-written (Claude).
# Tags end in _scr (overwrites the pre-fix _scr outputs; those stay in git history).
# Commits and pushes results after each step (user request: commit as often as possible without slowing runs).
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1 AC_DEV_SET=screened_20261205
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
LOG=$R/rerun_scr_tolfix_20261205.log
note() { echo "$1 $(date)" >> "$LOG"; }
ckpt() {   # commit only this run's outputs; never fail or block the run
  for i in 1 2 3; do
    git add -- "$R"/*_scr* "$R"/_*_scr.out "$LOG" 2>/dev/null
    if git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q \
         -m "Ailsa Craig 5-lab sensitivity rerun: $1 (automatic checkpoint)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" \
         -- "$R" 2>/dev/null; then GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null; return 0; fi
    git diff --cached --quiet -- "$R" && return 0
    sleep 5
  done
  return 0
}
note "start (dev set: $($PY -I -c "import sys; sys.path.insert(0, '.'); sys.path.insert(0, r'.venv/Lib/site-packages'); from model.ailsa_craig import fit_ac as F; print(F.DEV_SET_ID, len(F.DEV_SERIES), 'series')"))"
(
  $PY -I model/ailsa_craig/fit_ac.py fit --starts 100 --workers 5 --kdiff25 15 --c0 qss --weighting lab \
      --tag qss_k15_lw_scr > $R/_fit_lw_scr.out 2>&1; note "full fit rc=$?"; ckpt "full fit"
  $PY -I model/ailsa_craig/evaluate_ac.py ident --tag qss_k15_lw_scr > $R/_ident_lw_scr.out 2>&1; note "ident rc=$?"
  $PY -I model/ailsa_craig/evaluate_ac.py profile --tag qss_k15_lw_scr --workers 5 > $R/_profile_lw_scr.out 2>&1; note "profile rc=$?"; ckpt "ident and profile"
) &
(
  $PY -I model/ailsa_craig/baseline_meancurve.py > $R/_meancurve_scr.out 2>&1; note "mean curve rc=$?"
  $PY -I model/ailsa_craig/stage5_stretch.py > $R/_stretch_scr.out 2>&1; note "stretch rc=$?"
) &
(
  $PY -I - <<'PYEOF'
import json
m = json.load(open("results/ailsa_craig_fit/fit_qss_k15_ripe_lw_scr.json"))
o = dict(m["options"]); o["ext"] = None
json.dump({"options_only": True, "sigma": 0.3, "options": o,
           "note": "2026-12-05: parent options for the 4-lab LOLO; replaced by the full fit when it finishes"},
          open("results/ailsa_craig_fit/fit_qss_k15_lw_scr.json", "x"), indent=1)
PYEOF
  $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_lw_scr --workers 5 --starts 12 > $R/_lolo_qss_k15_lw_scr.out 2>&1
  note "lolo parent rc=$?"; ckpt "parent LOLO"
  for s in stage5_cv stage5_eb stage5_stage stage5_level; do
    $PY -I model/ailsa_craig/$s.py > $R/_${s}_scr.out 2>&1; note "$s rc=$?"
  done; ckpt "stage-5 methods"
  for t in ripe tail ea basal lag tobit disp; do
    $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_${t}_lw_scr --workers 5 --starts 12 \
        > $R/_lolo_qss_k15_${t}_lw_scr.out 2>&1
    note "lolo $t rc=$?"; ckpt "LOLO $t"
  done
) &
wait
$PY -I model/ailsa_craig/synthetic_ac.py > $R/_synthetic_gen_scr.out 2>&1; note "synthetic regenerate rc=$?"
$PY -I model/ailsa_craig/stage5_synth.py > $R/_stage5_synth_scr.out 2>&1; note "stage5_synth rc=$?"
$PY -I model/ailsa_craig/stage4_ml.py > $R/_stage4_scr.out 2>&1; note "stage4 rc=$?"
$PY -I model/ailsa_craig/stage5_compare.py > $R/_stage5_scr.out 2>&1; note "stage5 rc=$?"
note "main results done"; ckpt "stage 4 and stage 5 comparisons"
$PY -I model/ailsa_craig/synthetic_recovery.py > $R/_synthetic_recovery_scr.out 2>&1; note "recovery rc=$?"
note "all done"; ckpt "synthetic recovery"
