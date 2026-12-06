#!/usr/bin/env bash
# After the second double critique (2026-12-06): ripe LOLO (pooling reference fallback) and every report that
# depends on it, both dev sets. AI-written (Claude). Commits after each set.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
run_set() {
  export AC_DEV_SET=$1; local S=$2 LOG=$R/rerun_critique2_20261206$2.log
  echo "start $(date)" >> $LOG
  $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_ripe_lw$S --workers 4 --starts 12 > $R/_lolo_qss_k15_ripe_lw$S.out 2>&1
  echo "lolo ripe rc=$? $(date)" >> $LOG
  for s in bounds_report stage4_ml stage5_compare effect_report; do
    $PY -I model/ailsa_craig/$s.py > $R/_${s}$S.out 2>&1; echo "$s rc=$? $(date)" >> $LOG
  done
  echo "set done $(date)" >> $LOG
}
run_set screened_x4_20261205 _x4 &
run_set screened_20261205 _scr &
wait
$PY -I model/ailsa_craig/combine_sets.py > $R/_combine_sets.out 2>&1; echo "combine_sets rc=$? $(date)" >> $R/rerun_critique2_20261206_x4.log
F=$(ls $R/lolo_qss_k15_ripe_lw_{x4,scr}* $R/_lolo_qss_k15_ripe_lw_{x4,scr}.out $R/stage4_{x4,scr}* $R/stage5_{x4,scr}* $R/effect_report_* $R/bounds_report_* $R/dev_sets_combined_* $R/_stage4_ml_* $R/_stage5_compare_* $R/_effect_report_* $R/_bounds_report_* $R/_combine_sets.out $R/rerun_critique2_* 2>/dev/null)
git add -- $F scripts/ailsa_craig/rerun_critique2_20261206.sh
git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q -m "Ailsa Craig: rerun after second critique (ripe LOLO, stage 4/5, effect, bounds, combined), both sets (automatic checkpoint)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- $F scripts/ailsa_craig/rerun_critique2_20261206.sh && GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato
echo "all done $(date)" >> $R/rerun_critique2_20261206_x4.log
