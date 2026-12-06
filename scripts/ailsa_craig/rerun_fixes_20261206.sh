#!/usr/bin/env bash
# Re-run what the 2026-12-06 review fixes change, for BOTH development sets. AI-written (Claude).
#   * LOLO ripe and basal: bug-1 gap reference in the no-threshold branch (pooling fix)
#   * LOLO tail: (1 - f) ** b_tail round-off fix
#   * stage5_eb / stage5_stage (new shared f0 helpers; threshold branch unchanged) and stage5_level
#     (single-temperature folds now unpredicted)
#   * new: functional-mean baseline, effect report, bounds report, both-set combiner; peak-timing check
#     (outputs now carry the dev-set suffix); stage-4 and stage-5 comparisons with verdicts
#   * then synthetic recovery v2 (no clipping, 24 x 24, truth-start check) for both sets
# The 4-lab (_x4) set is PRIMARY; the 5-lab (_scr) set is the sensitivity analysis. Commits after each step.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit

ckpt() {   # $1 = suffix, $2 = message; commit only this set's outputs; never fail or block the run
  for i in 1 2 3 4 5; do
    git add -- "$R"/*"$1"* "$R"/_*"$1".out 2>/dev/null
    if git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q \
         -m "Ailsa Craig fixes rerun ($1): $2 (automatic checkpoint)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" \
         -- "$R" 2>/dev/null; then GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null; return 0; fi
    git diff --cached --quiet -- "$R" && return 0
    sleep $((5 + RANDOM % 10))
  done
  return 0
}

run_set() {   # $1 = AC_DEV_SET, $2 = suffix
  export AC_DEV_SET=$1; local S=$2 LOG=$R/rerun_fixes_20261206$2.log
  note() { echo "$1 $(date)" >> "$LOG"; }
  note "start (dev set: $1)"
  for t in ripe basal tail; do
    $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_${t}_lw$S --workers 4 --starts 12 \
        > $R/_lolo_qss_k15_${t}_lw$S.out 2>&1
    note "lolo $t rc=$?"; ckpt $S "LOLO $t"
  done
  for s in stage5_eb stage5_stage stage5_level baseline_funcmean peak_timing_check; do
    $PY -I model/ailsa_craig/$s.py > $R/_${s}$S.out 2>&1; note "$s rc=$?"
  done; ckpt $S "stage-5 methods, functional mean, peak timing"
  for s in stage4_ml stage5_compare effect_report bounds_report; do
    $PY -I model/ailsa_craig/$s.py > $R/_${s}$S.out 2>&1; note "$s rc=$?"
  done; note "main results done"; ckpt $S "stage 4/5 comparisons, effect and bounds reports"
}

run_set screened_x4_20261205 _x4 &
run_set screened_20261205 _scr &
wait
LOG=$R/rerun_fixes_20261206_both.log
$PY -I model/ailsa_craig/combine_sets.py > $R/_combine_sets.out 2>&1; echo "combine_sets rc=$? $(date)" >> "$LOG"
git add -- "$R"/dev_sets_combined_* "$R"/_combine_sets.out "$LOG" 2>/dev/null; ckpt _both "both-set combination"
( export AC_DEV_SET=screened_x4_20261205
  $PY -I model/ailsa_craig/synthetic_recovery.py --v2 > $R/_synthetic_recovery_v2_x4.out 2>&1
  echo "recovery v2 x4 rc=$? $(date)" >> "$R/rerun_fixes_20261206_x4.log"; ckpt _x4 "synthetic recovery v2" ) &
( export AC_DEV_SET=screened_20261205
  $PY -I model/ailsa_craig/synthetic_recovery.py --v2 > $R/_synthetic_recovery_v2_scr.out 2>&1
  echo "recovery v2 scr rc=$? $(date)" >> "$R/rerun_fixes_20261206_scr.log"; ckpt _scr "synthetic recovery v2" ) &
wait
echo "all done $(date)" >> "$LOG"; ckpt _both "all done"
