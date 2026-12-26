#!/usr/bin/env bash
# Runs the remaining development verdict-set folds one fold at a time, starting a fold only on mains power
# (a fold that is running when mains drops is allowed to finish and save). Fold files are skipped when present.
# Usage: bash scripts/micro_tom/run_power_gated.sh
set -uo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
PY="C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe"
EV="$PY -I model/micro_tom/evaluate_mt.py lolo --starts 100 --workers 2"
R=results/micro_tom_fit

on_mains() {
  powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; if ([System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Online') { exit 0 } else { exit 1 }"
}

run_fold() {  # tag fold args...
  local tag=$1 fold=$2; shift 2
  [ -f "$R/lolo_${tag}_${fold}.json" ] && { echo "$tag $fold: exists"; return; }
  until on_mains; do sleep 120; done
  echo "$tag $fold: start $(date '+%Y-%m-%d %H:%M')"
  $EV "$@" --folds "$fold" --tag "$tag" 2>&1 | grep -E "P0[0-9]:|Traceback|Error"
  echo "$tag $fold: end $(date '+%Y-%m-%d %H:%M')"
}

for f in P09; do run_fold lolo_sens_sd2_mt $f --sd-mult 2; done
for f in P09; do run_fold lolo_sens_kd25_mt $f --kdiff25 25; done
for f in P04 P05 P09; do run_fold lolo_sens_avo_mt $f --parent avocado; done
for f in P04 P05 P09; do run_fold lolo_sens_t4_mt $f --likelihood t4; done
for f in P04 P05 P09; do run_fold lolo_fallback_mt $f --fixed-parent; done
echo "power-gated queue done $(date '+%Y-%m-%d %H:%M')"
