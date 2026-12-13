# Ailsa Craig diagnostic battery (6-lab development set, T22)

AI-written (Claude), 2026-12-13. Development data only; descriptive; 6 labs. The 4 test-A headline series
are part of this set (post hoc with respect to test A). Source: `model/ailsa_craig/diagnostics_dev6.py`.

Files: `overall_cold.csv`, `overall_warm.csv`, `overall_warm3.csv`, `by_lab_cold.csv`, `by_lab_warm.csv`, `by_temp_cold.csv`, `by_stage_cold.csv`, `by_phase_cold.csv`, `by_low_signal_cold.csv`, `by_series_cold.csv`, `by_time_quarter_cold.csv`, `per_series_shape_cold.csv`, `skill_by_lab_cold.csv`, `paired_lab_tests.csv`, `residual_structure_cold.csv`, `warm_benefit.csv`, `fold_parameter_stability.csv`, `directions_all_comparators.csv`, `directions_rank.csv`.

## Overall (cold start, LOLO)

| Model | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic | 99 | 0.965 | -0.049 | 0.766 | 0.674 | 2.623 | 0.485 | 0.263 | 0.169 | 0.542 | 0.552 | 0.476 | 0.1 | 0.116 | 0.424 | 0.717 | 0.838 | 0.061 | 0.101 |
| Mechanistic v2 | 99 | 1.017 | 0.056 | 0.766 | 0.507 | 2.945 | 0.414 | 0.242 | 0.078 | 0.506 | 0.578 | 0.515 | 0.102 | 0.13 | 0.515 | 0.667 | 0.717 | 0.111 | 0.172 |
| Naive | 99 | 1.068 | -0.016 | 0.802 | 0.634 | 3.577 | 0.465 | 0.273 | -0.018 | -0.193 | 0.591 | 0.528 | 0.076 | 0.106 | 0.556 | 0.818 | 0.879 | 0.091 | 0.03 |
| Template (shift+scale) | 99 | 1.01 | 0.283 | 0.734 | 0.497 | 3.276 | 0.364 | 0.242 | 0.091 | 0.521 | 0.545 | 0.577 | 0.081 | 0.17 | 0.556 | 0.768 | 0.828 | 0.04 | 0.131 |

## Gwanpua v2 by lab (cold)

| Model | Held-out lab | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | BTI | 18 | 0.828 | 0.245 | 0.675 | 0.859 | 1.586 | 0.556 | 0.111 | 0.604 | 0.765 | 0.475 | 0.626 | 0.084 | 0.316 | 0.444 | 0.667 | 0.778 | 0.056 | 0.167 |
| Mechanistic v2 | CAN09 | 6 | 0.984 | 0.824 | 0.824 | 0.812 | 1.656 | 0.5 | 0.333 | 0.118 | 0.771 | 0.623 | 0.809 | 0.027 | 0.564 | 0.5 | 0.5 | 0.667 | 0.0 | 0.333 |
| Mechanistic v2 | GAM20 | 27 | 0.902 | 0.422 | 0.7 | 0.502 | 1.899 | 0.333 | 0.222 | -2.513 | 0.657 | 0.508 | 0.619 | 0.077 | 0.205 | 0.556 | 0.704 | 0.778 | 0.0 | 0.222 |
| Mechanistic v2 | HZAU | 6 | 0.574 | -0.496 | 0.496 | 0.547 | 0.841 | 0.333 | 0.0 | 0.548 | 0.943 | 0.346 | 0.301 | 0.012 | 0.55 | 0.5 | 1.0 | 1.0 | 0.0 | 0.0 |
| Mechanistic v2 | MA16 | 32 | 1.119 | -0.766 | 0.769 | 0.381 | 2.945 | 0.312 | 0.25 | 0.169 | 0.695 | 0.615 | 0.236 | 0.027 | 0.51 | 0.594 | 0.688 | 0.688 | 0.312 | 0.0 |
| Mechanistic v2 | SAL07 | 10 | 1.42 | 1.23 | 1.23 | 1.46 | 2.051 | 0.7 | 0.6 | -1.276 | 0.584 | 0.942 | 0.884 | 0.024 | 0.6 | 0.3 | 0.4 | 0.4 | 0.0 | 0.6 |

## Gwanpua v2 by phase / temperature / stage / time quarter (cold)

### by_phase_cold.csv

| Model | phase | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | fall | 47 | 0.801 | 0.269 | 0.614 | 0.427 | 1.899 | 0.319 | 0.17 | -0.323 | 0.684 | 0.459 | 0.568 | 0.08 | 0.177 | 0.574 | 0.745 | 0.83 | 0.0 | 0.17 |
| Mechanistic v2 | peak | 13 | 0.835 | 0.485 | 0.63 | 0.379 | 1.699 | 0.308 | 0.154 | -2.232 | -0.038 | 0.471 | 0.665 | 0.06 | 0.306 | 0.615 | 0.769 | 0.769 | 0.0 | 0.231 |
| Mechanistic v2 | rise | 39 | 1.272 | -0.343 | 0.995 | 1.006 | 2.945 | 0.564 | 0.359 | 0.061 | 0.436 | 0.757 | 0.402 | 0.119 | 0.238 | 0.41 | 0.538 | 0.564 | 0.282 | 0.154 |

### by_temp_cold.csv

| Model | Temp | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | 20.0 | 43 | 1.056 | 0.666 | 0.841 | 0.609 | 2.051 | 0.442 | 0.326 | -1.027 | 0.502 | 0.625 | 0.707 | 0.072 | 0.324 | 0.488 | 0.605 | 0.674 | 0.0 | 0.326 |
| Mechanistic v2 | 22.0 | 24 | 0.773 | 0.06 | 0.63 | 0.642 | 1.586 | 0.5 | 0.083 | 0.625 | 0.712 | 0.443 | 0.544 | 0.086 | 0.157 | 0.458 | 0.75 | 0.833 | 0.042 | 0.125 |
| Mechanistic v2 | 25.0 | 32 | 1.119 | -0.766 | 0.769 | 0.381 | 2.945 | 0.312 | 0.25 | 0.169 | 0.695 | 0.615 | 0.236 | 0.027 | 0.51 | 0.594 | 0.688 | 0.688 | 0.312 | 0.0 |

### by_stage_cold.csv

| Model | stage | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | BR+ | 35 | 0.9 | 0.468 | 0.691 | 0.427 | 1.899 | 0.4 | 0.229 | -0.456 | 0.637 | 0.508 | 0.651 | 0.069 | 0.237 | 0.543 | 0.714 | 0.771 | 0.0 | 0.229 |
| Mechanistic v2 | MG | 44 | 1.215 | -0.058 | 0.985 | 0.95 | 2.945 | 0.568 | 0.318 | 0.134 | 0.433 | 0.734 | 0.496 | 0.136 | 0.175 | 0.341 | 0.523 | 0.591 | 0.205 | 0.205 |
| Mechanistic v2 | lateMG | 20 | 0.671 | -0.412 | 0.417 | 0.299 | 2.195 | 0.1 | 0.1 | 0.3 | 0.854 | 0.357 | 0.321 | 0.016 | 0.51 | 0.85 | 0.9 | 0.9 | 0.1 | 0.0 |

### by_time_quarter_cold.csv

| Model | time_bin | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | q1 | 27 | 1.256 | -0.518 | 0.91 | 0.507 | 2.945 | 0.444 | 0.333 | 0.15 | 0.63 | 0.698 | 0.371 | 0.087 | 0.235 | 0.519 | 0.704 | 0.704 | 0.222 | 0.074 |
| Mechanistic v2 | q2 | 25 | 0.873 | 0.099 | 0.644 | 0.368 | 2.051 | 0.32 | 0.24 | -0.723 | 0.164 | 0.489 | 0.516 | 0.086 | 0.121 | 0.6 | 0.72 | 0.76 | 0.12 | 0.12 |
| Mechanistic v2 | q3 | 17 | 0.932 | 0.141 | 0.79 | 0.69 | 1.911 | 0.471 | 0.118 | -1.797 | 0.056 | 0.557 | 0.499 | 0.124 | 0.244 | 0.353 | 0.588 | 0.706 | 0.118 | 0.176 |
| Mechanistic v2 | q4 | 30 | 0.929 | 0.489 | 0.726 | 0.525 | 1.899 | 0.433 | 0.233 | -0.178 | 0.747 | 0.555 | 0.653 | 0.079 | 0.304 | 0.533 | 0.633 | 0.7 | 0.0 | 0.3 |

### by_low_signal_cold.csv

| Model | low_signal | n | log_rmse | bias_obs_minus_pred | mae_log | medae_log | max_abs_log | frac_over_x2 | frac_over_x3 | r2_log | spearman | crps_mean | pit_mean | pit_var | pit_ks | cov50 | cov80 | cov90 | frac_pit_below_05 | frac_pit_above_95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | False | 84 | 0.872 | 0.271 | 0.67 | 0.456 | 2.051 | 0.369 | 0.19 | -0.975 | 0.362 | 0.505 | 0.563 | 0.091 | 0.165 | 0.548 | 0.69 | 0.75 | 0.048 | 0.202 |
| Mechanistic v2 | True | 15 | 1.601 | -1.145 | 1.308 | 1.114 | 2.945 | 0.667 | 0.533 | -3.799 | -0.34 | 0.987 | 0.245 | 0.077 | 0.464 | 0.333 | 0.533 | 0.533 | 0.467 | 0.0 |

## Per-series shape (Gwanpua v2, cold)

| Model | Series | lab | temp | stage | n | log_rmse | bias | peak_day_obs | peak_day_pred | peak_day_err | peak_obs_interior | log_peak_ratio_pred_over_obs | log_auc_ratio | first_point_log_res | last_point_log_res | durbin_watson | lag1_autocorr | sign_runs | frac_pos_res | rise_slope_obs | rise_slope_pred | fall_slope_obs | fall_slope_pred |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mechanistic v2 | BAR12-F4B-AC | BTI | 22.0 | MG | 10 | 1.047 | 0.21 | 9.0 | 9.0 | 0.0 | True | -1.085 | -0.877 | -1.114 | 1.029 | 0.202 | 0.909 | 2 | 0.6 | 0.605 | 0.236 | -0.065 | -0.008 |
| Mechanistic v2 | CAN09-T1-MGH | CAN09 | 20.0 | MG | 3 | 0.412 | 0.345 | 3.0 | 3.0 | 0.0 | False | -0.609 | -0.428 | 0.062 | 0.609 | 0.298 |  | 1 | 1.0 | 0.477 | 0.203 |  |  |
| Mechanistic v2 | CAN09-T1-RRH | CAN09 | 20.0 | BR+ | 3 | 1.329 | 1.302 | 1.0 | 3.0 | 2.0 | False | -1.267 | -1.304 | 1.656 | 1.015 | 0.043 |  | 1 | 1.0 |  |  | -0.126 | 0.194 |
| Mechanistic v2 | CHY24-F1F-30H | BTI | 22.0 | BR+ | 4 | 0.545 | 0.402 | 0.0 | 5.0 | 5.0 | False | -0.26 | -0.322 | 0.988 | 0.427 | 0.714 | -0.276 | 1 | 1.0 |  |  | -0.161 | -0.124 |
| Mechanistic v2 | GAM20-F2A-MG | GAM20 | 20.0 | MG | 9 | 0.5 | -0.194 | 10.0 | 11.0 | 1.0 | True | -0.286 | 0.202 | -0.507 | 0.282 | 1.146 | 0.277 | 4 | 0.444 | 0.306 | 0.166 | -0.07 | -0.161 |
| Mechanistic v2 | GAM20-F2B-BR | GAM20 | 20.0 | BR+ | 9 | 1.066 | 0.715 | 8.0 | 4.0 | -4.0 | True | -0.032 | -0.349 | -0.365 | 1.886 | 0.26 | 0.759 | 4 | 0.667 | 0.099 | -0.084 | -0.112 | -0.282 |
| Mechanistic v2 | GAM20-F2C-EO | GAM20 | 20.0 | BR+ | 9 | 1.027 | 0.746 | 6.0 | 4.0 | -2.0 | True | -0.116 | -0.39 | -0.272 | 1.899 | 0.105 | 0.936 | 2 | 0.889 | 0.194 | -0.026 | -0.112 | -0.265 |
| Mechanistic v2 | GAR24-F4B-C | BTI | 22.0 | BR+ | 4 | 0.216 | 0.176 | 2.0 | 4.0 | 2.0 | True | -0.103 | -0.216 | 0.089 | 0.056 | 0.746 | -0.432 | 1 | 1.0 | 0.516 | 0.226 | -0.023 | 0.138 |
| Mechanistic v2 | MA16-AF1-MG2 | MA16 | 25.0 | lateMG | 10 | 0.747 | -0.462 | 4.0 | 5.0 | 1.0 | True | 0.241 | 0.315 | -2.195 | -0.032 | 0.694 | -0.013 | 1 | 0.0 | 0.698 | 0.302 | -0.141 | -0.177 |
| Mechanistic v2 | MA16-AF1-MG3 | MA16 | 25.0 | lateMG | 10 | 0.585 | -0.363 | 3.0 | 5.0 | 2.0 | True | 0.252 | 0.269 | -1.635 | -0.074 | 0.775 | -0.032 | 3 | 0.2 | 0.834 | 0.331 | -0.127 | -0.117 |
| Mechanistic v2 | MA16-F1-MG1 | MA16 | 25.0 | MG | 12 | 1.608 | -1.355 | 8.0 | 7.0 | -1.0 | True | 0.768 | 0.955 | -2.687 | -0.271 | 0.043 | 0.947 | 1 | 0.0 | 0.566 | 0.283 | -0.183 | -0.321 |
| Mechanistic v2 | SAL07-F2A-WT | SAL07 | 20.0 | MG | 10 | 1.42 | 1.23 | 6.0 | 9.0 | 3.0 | True | -1.079 | -1.473 | 0.415 | 0.106 | 0.136 | 0.657 | 1 | 1.0 | 0.493 | 0.225 | -0.323 | 0.207 |
| Mechanistic v2 | WAN14-F5B-AC | HZAU | 22.0 | BR+ | 6 | 0.574 | -0.496 | 3.0 | 6.0 | 3.0 | True | 0.17 | 0.425 | -0.841 | -0.157 | 0.648 | -0.636 | 1 | 0.0 | 0.439 | 0.186 | -0.216 | -0.202 |

## Residual structure

| Model | spearman_absres_vs_logy | spearman_res_vs_logy | spearman_res_vs_t |
|---|---|---|---|
| Mechanistic | -0.134 | 0.439 | 0.145 |
| Mechanistic v2 | -0.123 | 0.45 | 0.269 |
| Naive | 0.045 | 0.998 | -0.009 |
| Template (shift+scale) | -0.147 | 0.486 | -0.052 |

## Fold parameter stability

| index | mean | sd | cv | min | max | range_over_mean |
|---|---|---|---|---|---|---|
| Vmax | 0.1117 | 0.0119 | 0.1067 | 0.1009 | 0.1269 | 0.2321 |
| kclim_ref | 0.2124 | 0.0052 | 0.0244 | 0.206 | 0.2217 | 0.0738 |
| Km_clim | 0.0006 | 0.0001 | 0.1292 | 0.0005 | 0.0007 | 0.3215 |
| kdiff_ref | 9.9515 | 0.0 | 0.0 | 9.9515 | 9.9515 | 0.0 |
| Ea_clim | 59000.0 | 0.0 | 0.0 | 59000.0 | 59000.0 | 0.0 |
| Fold cost | 3.7691 | 0.4953 | 0.1314 | 3.1178 | 4.4764 | 0.3604 |
| Fold sigma | 0.491 | 0.0257 | 0.0524 | 0.4611 | 0.5289 | 0.1381 |
| gap_all | 0.3007 | 0.0396 | 0.1318 | 0.2724 | 0.3752 | 0.3418 |
| gap_MG | 0.1237 | 0.0022 | 0.0181 | 0.1217 | 0.1276 | 0.0474 |
| gap_lateMG | 0.3274 | 0.0127 | 0.0388 | 0.3128 | 0.3418 | 0.0886 |
| gap_BR+ | 0.4745 | 0.0857 | 0.1805 | 0.3837 | 0.6194 | 0.4967 |
| pred_sd_mech | 0.8137 | 0.0642 | 0.0789 | 0.7247 | 0.8974 | 0.2121 |
| pred_sd_template | 0.884 | 0.1447 | 0.1637 | 0.7355 | 1.1352 | 0.4522 |
| pred_sd_naive | 1.0553 | 0.0849 | 0.0804 | 0.9616 | 1.2051 | 0.2308 |
| pred_sd_mixture | 0.5691 | 0.0156 | 0.0275 | 0.549 | 0.5893 | 0.0707 |

## Directions (step-3 LOLO test scores, all comparators)

| Task | Model | mean | median | min | max | count |
|---|---|---|---|---|---|---|
| cold | Aligned mean curve (h=2 d, v1) | 0.554 | 0.518 | 0.132 | 1.269 | 13 |
| cold | Gwanpua v2 | 0.528 | 0.461 | 0.124 | 1.038 | 13 |
| cold | Gwanpua v2 (no stage) | 0.648 | 0.54 | 0.177 | 1.479 | 13 |
| cold | Mean curve (h=2 d) | 0.682 | 0.656 | 0.144 | 1.555 | 13 |
| cold | Mean curve, functional (flat ends) | 0.637 | 0.59 | 0.056 | 1.479 | 13 |
| cold | Naive | 0.735 | 0.719 | 0.111 | 1.633 | 13 |
| cold | SITAR-type (no stage) | 0.684 | 0.521 | 0.081 | 1.465 | 13 |
| cold | Template (hand-set prior) | 0.535 | 0.514 | 0.103 | 1.03 | 13 |
| warm | Gwanpua v2 | 0.956 | 0.901 | 0.153 | 1.902 | 11 |
| warm | Mean curve h=2 d (CV prior strength) | 0.739 | 0.619 | 0.287 | 1.466 | 11 |
| warm | Naive | 1.518 | 1.205 | 0.188 | 3.382 | 11 |
| warm | Template (CV prior strength) | 0.602 | 0.492 | 0.059 | 1.91 | 11 |
| warm | Template (hand-set prior) | 0.714 | 0.494 | 0.13 | 1.64 | 11 |

## Paired lab tests involving Gwanpua v2

| a | b | task | labs | mean_d_mse | a_wins | b_wins | sign_flip_p_two_sided | per_lab |
|---|---|---|---|---|---|---|---|---|
| Mechanistic | Mechanistic v2 | Cold | 6 | -0.066 | 5 | 1 | 0.531 | BTI:-0.113; CAN09:-0.008; GAM20:-0.112; HZAU:+0.329; MA16:-0.095; SAL07:-0.394 |
| Mechanistic v2 | Naive | Cold | 6 | -0.145 | 4 | 2 | 0.656 | BTI:-1.114; CAN09:-0.183; GAM20:+0.573; HZAU:-0.752; MA16:-0.294; SAL07:+0.897 |
| Mechanistic v2 | Template (shift+scale) | Cold | 6 | -0.472 | 4 | 2 | 0.375 | BTI:-0.246; CAN09:-1.291; GAM20:+0.381; HZAU:-0.273; MA16:+0.859; SAL07:-2.260 |
| Mechanistic | Mechanistic v2 | Warm | 6 | 0.437 | 3 | 3 | 0.625 | BTI:+0.046; CAN09:-0.009; GAM20:-0.655; HZAU:+0.371; MA16:+2.875; SAL07:-0.006 |
| Mechanistic v2 | Mechanistic v2 [prior SD x0.5] | Warm | 6 | 0.034 | 3 | 3 | 0.5 | BTI:+0.046; CAN09:-0.117; GAM20:-0.052; HZAU:+0.195; MA16:+0.149; SAL07:-0.017 |
| Mechanistic v2 | Mechanistic v2 [prior SD x2] | Warm | 6 | -0.047 | 3 | 3 | 0.625 | BTI:-0.056; CAN09:+0.017; GAM20:+0.286; HZAU:-0.281; MA16:-0.253; SAL07:+0.006 |
| Mechanistic v2 | Naive | Warm | 6 | -1.68 | 5 | 1 | 0.094 | BTI:-3.762; CAN09:-0.050; GAM20:+0.486; HZAU:-0.643; MA16:-3.370; SAL07:-2.744 |
| Mechanistic v2 | Template (shift+scale) | Warm | 6 | 0.192 | 1 | 5 | 0.219 | BTI:+0.492; CAN09:+0.032; GAM20:+0.471; HZAU:+0.071; MA16:+0.586; SAL07:-0.499 |
| Mechanistic v2 | Template [prior SD x0.5] | Warm | 6 | 0.363 | 1 | 5 | 0.156 | BTI:+1.134; CAN09:+0.013; GAM20:-0.565; HZAU:+0.029; MA16:+0.794; SAL07:+0.770 |
| Mechanistic v2 | Template [prior SD x2] | Warm | 6 | -1.47 | 2 | 4 | 0.5 | BTI:-6.124; CAN09:+0.048; GAM20:+0.393; HZAU:+0.085; MA16:+0.140; SAL07:-3.362 |
