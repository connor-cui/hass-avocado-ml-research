#!/usr/bin/env bash
# Micro-Tom development queue (protocol v1.0 sections 8-13), development data only.
# Every step writes its own result file and is skipped when that file already exists, so the queue can be stopped
# and restarted at any point (fold files are per fold). Run one step at a time with: run_dev_queue.sh <step>
# Steps: primary, identify, diag, sens_<name>, var_<V1..V4>, fallback.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
PY="C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe"
EV="$PY -I model/micro_tom/evaluate_mt.py lolo --starts 100 --workers 2"
R=results/micro_tom_fit

case "${1:?step}" in
  primary)      $EV --tag lolo_primary_mt ;;
  identify)
    [ -f $R/profile_dev_full_mt.json ]  || $PY -I model/micro_tom/identify_mt.py profile --tag dev_full_mt
    [ -f $R/recovery_dev_full_mt.json ] || $PY -I model/micro_tom/identify_mt.py recovery --tag dev_full_mt --reps 20
    [ -f $R/symmetry_dev_full_mt.json ] || $PY -I model/micro_tom/identify_mt.py symmetry --tag dev_full_mt ;;
  diag)         $PY -I model/micro_tom/diagnostics_mt.py --tag lolo_primary_mt --full dev_full_mt ;;
  # verdict sets (section 12)
  sens_grid)    $EV --grid sens --tag lolo_sens_grid_mt ;;
  sens_sd0)     $EV --sd-mult 0 --tag lolo_sens_sd0_mt ;;
  sens_sd2)     $EV --sd-mult 2 --tag lolo_sens_sd2_mt ;;
  sens_kd10)    $EV --kdiff25 10 --tag lolo_sens_kd10_mt ;;
  sens_kd25)    $EV --kdiff25 25 --tag lolo_sens_kd25_mt ;;
  sens_avo)     $EV --parent avocado --tag lolo_sens_avo_mt ;;
  sens_t4)      $EV --likelihood t4 --tag lolo_sens_t4_mt ;;
  # reported-only sets
  sens_off1)    $EV --offset-rule one_percent --tag lolo_sens_off1_mt ;;
  sens_q10)     $EV --q10 --tag lolo_sens_q10_mt ;;
  sens_df4)     $EV --sitar-df 4 --tag lolo_sens_df4_mt ;;
  sens_df6)     $EV --sitar-df 6 --tag lolo_sens_df6_mt ;;
  sens_nomock)  $EV --set without_mock --tag lolo_sens_nomock_mt ;;
  sens_nosparse) $EV --set without_sparse --tag lolo_sens_nosparse_mt ;;
  sens_noTu)    $EV --set without_T-unstated --tag lolo_sens_noTu_mt ;;
  # named variants (section 10)
  var_V1)       $EV --free-kdiff --seed-from lolo_primary_mt --tag lolo_V1_mt ;;
  var_V2)       $EV --v2 --tag lolo_V2_mt ;;
  var_V4)       $EV --lab-sd 0.3 --seed-from lolo_primary_mt --tag lolo_V4_mt ;;
  fallback)     $EV --fixed-parent --tag lolo_fallback_mt ;;
  # post-hoc reported-only sensitivities (critique A; fits reused from the primary package)
  gap_median)   $EV --seed-from lolo_primary_mt --reuse-fit --gap-stat median --tag lolo_gapmed_mt ;;
  gap_wmedian)  $EV --seed-from lolo_primary_mt --reuse-fit --gap-stat wmedian --tag lolo_gapwmed_mt ;;
  scale_0p1)    $EV --seed-from lolo_primary_mt --reuse-fit --unres-scale 0.1 --tag lolo_scale0p1_mt ;;
  scale_10)     $EV --seed-from lolo_primary_mt --reuse-fit --unres-scale 10 --tag lolo_scale10_mt ;;
  # matched versions (critique C): same pooling statistic for SITAR; rescale only the held-out series
  gap_median_m)  $EV --seed-from lolo_primary_mt --reuse-fit --gap-stat median --match-sitar-gap --tag lolo_gapmedM_mt ;;
  gap_wmedian_m) $EV --seed-from lolo_primary_mt --reuse-fit --gap-stat wmedian --match-sitar-gap --tag lolo_gapwmedM_mt ;;
  scale_0p1_t)  $EV --seed-from lolo_primary_mt --reuse-fit --unres-scale 0.1 --scale-test-only --tag lolo_scaleT0p1_mt ;;
  scale_10_t)   $EV --seed-from lolo_primary_mt --reuse-fit --unres-scale 10 --scale-test-only --tag lolo_scaleT10_mt ;;
  # exploratory repairs (labelled E; never the verdict)
  e1_cap)       $EV --seed-from lolo_primary_mt --e1-cap --tag lolo_E1cap_mt ;;
  e3_scale)     $EV --seed-from lolo_primary_mt --e3-series-scale --tag lolo_E3scale_mt ;;
  e1_full)      [ -f $R/fit_dev_full_E1cap_mt.json ] || $PY -I model/micro_tom/fit_mt.py fit --e1-cap --starts 100 --workers 2 --tag dev_full_E1cap_mt ;;
  *) echo "unknown step $1"; exit 2 ;;
esac
