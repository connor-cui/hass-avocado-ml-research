#!/usr/bin/env bash
# 20 C-only sensitivity set (_20c: SAL07, GAM20, CAN09; MA16 and ITO21 out), 2026-12-06. AI-written (Claude).
# Post hoc: removes the one 25 C lab, which is a temperature transfer for every method in the 4-lab LOLO.
# Core pipeline only; stage 4/5 run with AC_ALLOW_MISSING=1 because extensions not re-run here are skipped knowingly.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1 AC_DEV_SET=screened_x4_20C_20261206
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
LOG=$R/run_20c_20261206.log
note() { echo "$1 $(date)" >> "$LOG"; }
ckpt() {
  for i in 1 2 3 4 5; do
    git add -- "$R"/*_20c* "$R"/_*_20c.out "$LOG" 2>/dev/null
    if git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q \
         -m "Ailsa Craig 20 C-only run: $1 (automatic checkpoint)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" \
         -- "$R" 2>/dev/null; then GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null; return 0; fi
    git diff --cached --quiet -- "$R" && return 0
    sleep $((5 + RANDOM % 10))
  done
  return 0
}
note "start (dev set: $AC_DEV_SET)"
$PY -I - <<'PYEOF'
import json
for t in ("ripe", "tail"):
    m = json.load(open(f"results/ailsa_craig_fit/fit_qss_k15_{t}_lw_x4.json"))
    o = dict(m["options"]); o["dev_set"] = "screened_x4_20C_20261206"
    json.dump({"options_only": True, "sigma": 0.3, "options": o,
               "note": "2026-12-06: extension options for the 20 C-only LOLO (copied from the 4-lab run)"},
              open(f"results/ailsa_craig_fit/fit_qss_k15_{t}_lw_20c.json", "x"), indent=1)
PYEOF
(
  $PY -I model/ailsa_craig/baseline_meancurve.py > $R/_meancurve_20c.out 2>&1; note "mean curve rc=$?"
  $PY -I model/ailsa_craig/baseline_funcmean.py > $R/_baseline_funcmean_20c.out 2>&1; note "funcmean rc=$?"
) &
$PY -I model/ailsa_craig/fit_ac.py fit --starts 100 --workers 4 --kdiff25 15 --c0 qss --weighting lab \
    --tag qss_k15_lw_20c > $R/_fit_lw_20c.out 2>&1; note "full fit rc=$?"
wait; ckpt "full fit and baselines"
$PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_lw_20c --workers 3 --starts 12 > $R/_lolo_qss_k15_lw_20c.out 2>&1
note "lolo parent rc=$?"; ckpt "parent LOLO"
for s in stage5_cv stage5_eb stage5_fairwarm stage5_stage; do
  $PY -I model/ailsa_craig/$s.py > $R/_${s}_20c.out 2>&1; note "$s rc=$?"
done; ckpt "stage-5 warm methods"
for t in ripe tail; do
  $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_${t}_lw_20c --workers 3 --starts 12 \
      > $R/_lolo_qss_k15_${t}_lw_20c.out 2>&1
  note "lolo $t rc=$?"; ckpt "LOLO $t"
done
export AC_ALLOW_MISSING=1
for s in stage4_ml stage5_compare effect_report bounds_report; do
  $PY -I model/ailsa_craig/$s.py > $R/_${s}_20c.out 2>&1; note "$s rc=$?"
done
note "all done"; ckpt "stage 4/5 comparisons, effect and bounds reports"
