#!/usr/bin/env bash
# Test-B step 3 (6-lab refits), BATCHED copy of run_testB_step3_20261212.sh, 2026-12-13. AI-written (Claude).
# Only change: worker counts come from AC_WORKERS_FIT / AC_WORKERS_LOLO / AC_WORKERS_BANK (defaults 6/6/6) so the
# CPU can be shared with the Hass, Momotaro and Micro-Tom runs. Every start, fold and bootstrap refit has its own fixed
# seed, so worker counts change run time only, not results. The original wrapper is left unchanged. Plan: docs/ailsa_craig_testB_step3_refit_PLAN.md;
# resolutions: deviations log row "Test-B step 3 (6-lab refit) resolutions" (8e3c19c).
# Usage: bash scripts/ailsa_craig/run_testB_step3_batched_20261213.sh <T22|T19|T25> <step> [<step> ...]
#   steps: fit lolo sitar baselines directions margin bootbank testc freeze
# Each step logs "<step> rc=<n> <ISO time>" to results/ailsa_craig_testB_step3/run_step3_20261212.log and commits
# only this run's outputs by explicit path, then pushes (never forced).
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
T="$1"; shift
case "$T" in
  T22) SET=testB_train6_T22_20261212; SFX=_b6 ;;
  T19) SET=testB_train6_T19_20261212; SFX=_b6t19 ;;
  T25) SET=testB_train6_T25_20261212; SFX=_b6t25 ;;
  *) echo "first argument must be T22, T19 or T25"; exit 2 ;;
esac
export PYTHONDONTWRITEBYTECODE=1 AC_DEV_SET=$SET
PY=./.venv/Scripts/python.exe
R=results/ailsa_craig_fit
B=results/ailsa_craig_testB_step3
mkdir -p "$B"
LOG=$B/run_step3_20261212.log
note() { echo "[$T] $1 $(date -Iseconds)" >> "$LOG"; }
ckpt() {   # commit only step-3 outputs, by explicit path; never fail or block the run
  for i in 1 2 3; do
    git add -- "$B" $R/*${SFX}* 2>/dev/null
    if git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q \
         -m "Test B step 3 [$T]: $1 (automatic checkpoint) (AI-written, Claude)" \
         -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- "$B" $R/*${SFX}* 2>/dev/null; then
      GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null || \
        { git pull --rebase -q 2>/dev/null && GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null; }
      return 0
    fi
    git diff --cached --quiet -- "$B" $R/*${SFX}* && return 0
    sleep 5
  done
  return 0
}
for step in "$@"; do
  note "$step start"
  case "$step" in
    fit) $PY -I model/ailsa_craig/fit_ac.py fit --starts 100 --workers ${AC_WORKERS_FIT:-6} --kdiff25 15 --c0 qss --weighting lab \
           --tag qss_k15_lw$SFX > $R/_fit_lw$SFX.out 2>&1 ;;
    lolo) $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_lw$SFX --workers ${AC_WORKERS_LOLO:-6} --starts 12 \
           > $R/_lolo_qss_k15_lw$SFX.out 2>&1 ;;
    testc) $PY -I model/ailsa_craig/testB_step3.py testc --schedule $B/testc_schedule_provisional.json --jars 3 \
           --label provisional > $B/_${T}_testc.out 2>&1 ;;
    *) $PY -I model/ailsa_craig/testB_step3.py "$step" --workers ${AC_WORKERS_BANK:-6} > $B/_${T}_$step.out 2>&1 ;;
  esac
  rc=$?
  note "$step rc=$rc"
  ckpt "$step rc=$rc"
  [ $rc -eq 0 ] || { note "stopping after failed step $step"; exit $rc; }
done
note "all requested steps done"
