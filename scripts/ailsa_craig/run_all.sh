#!/usr/bin/env bash
# One entry point for re-running the Ailsa Craig development pipeline, in the order the results were produced.
# AI-written (Claude), 2026-12-07 (research-grade report task (a)5). Default: print the plan only.
#   bash scripts/ailsa_craig/run_all.sh          # list the steps
#   bash scripts/ailsa_craig/run_all.sh --run    # run them (many hours; each wrapper writes a dated log and commits)
# Never re-scores test A: score_testA.py is not called (its lock refuses a second run anyway).
# Caveats: the dated wrappers were written for their own day and commit their own outputs; rerun_x4 creates an
# options stub with mode "x" and stops that branch if the stub already exists, so a full fresh rerun should start
# from a clean results folder or a fresh clone. Untested end to end as a single script (each wrapper ran on its day).
set -u
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
STEPS=(
  "bash scripts/ailsa_craig/rerun_x4_20261205.sh"            # 4-lab primary: fit, ident, profile, LOLO, stage 4/5, synthetic
  "bash scripts/ailsa_craig/rerun_scr_tolfix_20261205.sh"    # 5-lab sensitivity: same steps
  "bash scripts/ailsa_craig/rerun_fixes_20261206.sh"         # 12-06 fixes: ripe/basal/tail LOLO, reports, combiner
  "bash scripts/ailsa_craig/rerun_critique2_20261206.sh"     # second critique: ripe LOLO and dependent reports
  "bash scripts/ailsa_craig/run_fairwarm_v2_20261206.sh"     # fair warm prior
  "bash scripts/ailsa_craig/run_recovery_v3_20261206.sh"     # synthetic recovery v3
  "env AC_DEV_SET=screened_x4_20261205 $PY -I model/ailsa_craig/baseline_aligned.py"
  "env AC_DEV_SET=screened_20261205 $PY -I model/ailsa_craig/baseline_aligned.py"
  "env AC_DEV_SET=screened_x4_20261205 $PY -I model/ailsa_craig/gsa_sobol.py"
  "$PY -I model/ailsa_craig/posthoc_testA_decompose.py"     # post hoc, reads saved test-A outputs only
  "$PY -I model/ailsa_craig/posthoc_testA_figure.py"
  "$PY -I model/ailsa_craig/posthoc_testA_dotplot.py"
  "env AC_DEV_SET=screened_x4_20261205 $PY -I model/ailsa_craig/posthoc_testA_sensitivity.py"
  "env AC_DEV_SET=screened_20261205 $PY -I model/ailsa_craig/posthoc_testA_sensitivity.py"
  ".venv/Scripts/python.exe -m unittest tests.test_ailsa_craig_eval tests.test_ailsa_craig_simulator tests.test_ailsa_craig_reference_checks"
)
for s in "${STEPS[@]}"; do
  if [ "${1:-}" = "--run" ]; then echo ">>> $s"; eval "$s" || echo "step failed (rc=$?): $s"; else echo "$s"; fi
done
