#!/usr/bin/env bash
# Synthetic recovery v3 (noise = sqrt(sigma^2 + sd_dig^2), the fit's own error model) for both sets.
# AI-written (Claude), 2026-12-06. Commits each set's outputs when it finishes.
cd "D:/Connor's_Drive/Codex_Editing" || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
R=results/ailsa_craig_fit
ckpt() {
  for i in 1 2 3 4 5; do
    git add -- "$R"/synthetic_recovery"$1"_v3_* "$R"/_synthetic_recovery_v3"$1".out 2>/dev/null
    if git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q \
         -m "Ailsa Craig recovery v3 ($1): $2 (automatic checkpoint)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" \
         -- "$R" 2>/dev/null; then GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato 2>/dev/null; return 0; fi
    git diff --cached --quiet -- "$R" && return 0
    sleep $((5 + RANDOM % 10))
  done
}
( AC_DEV_SET=screened_x4_20261205 $PY -I model/ailsa_craig/synthetic_recovery.py --v3 > $R/_synthetic_recovery_v3_x4.out 2>&1
  echo "recovery v3 x4 rc=$? $(date)"; ckpt _x4 "done" ) &
( AC_DEV_SET=screened_20261205 $PY -I model/ailsa_craig/synthetic_recovery.py --v3 > $R/_synthetic_recovery_v3_scr.out 2>&1
  echo "recovery v3 scr rc=$? $(date)"; ckpt _scr "done" ) &
wait
