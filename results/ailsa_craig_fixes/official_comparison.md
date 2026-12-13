| variant | lab_mean | pooled | labs_won_vs_base | crps | cov90 | cov50 | crps_hier | cov90_hier | conformal_cov_point | conformal_cov_traj_lab_mean | conformal_series_covered | conformal_labs_all_covered | conformal_half_width | rise_rmse | low_bias | median_dw | train_sigma | passes_a_b_c_d | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 0.885 | 1.017 |  | 0.578 | 0.717 | 0.515 | 0.578 | 0.717 | 0.979 | 0.889 | 11/13 | 5/6 | 2.9 | 1.272 | -1.145 | 0.3 | 0.491 |  | primary |
| lag | 0.874 | 1.003 | 4 | 0.568 | 0.737 | 0.515 | 0.568 | 0.737 | 0.979 | 0.889 | 11/13 | 5/6 | 2.87 | 1.249 | -1.145 | 0.34 | 0.496 | abcd | superseded by the base-seeded rerun (unseeded fit missed the base basin) |
| cap | 0.913 | 0.943 | 3 | 0.54 | 0.727 | 0.465 | 0.54 | 0.727 | 0.983 | 0.833 | 12/13 | 5/6 | 2.43 | 1.182 | -0.741 | 0.32 | 0.365 | cd | superseded by the base-seeded rerun (unseeded fit missed the base basin) |
| ea_prior | 0.888 | 1.02 | 4 | 0.58 | 0.717 | 0.505 | 0.58 | 0.717 | 0.979 | 0.889 | 11/13 | 5/6 | 2.88 | 1.258 | -1.136 | 0.3 | 0.493 | bcd | primary |
| hill | 0.843 | 1.0 | 4 | 0.568 | 0.717 | 0.515 | 0.568 | 0.717 | 0.979 | 0.889 | 11/13 | 5/6 | 2.98 | 1.255 | -1.308 | 0.3 | 0.508 | abcd | superseded by the base-seeded rerun (unseeded fit missed the base basin) |
| hill_lag | 0.871 | 1.038 | 4 | 0.596 | 0.697 | 0.444 | 0.596 | 0.697 | 0.979 | 0.889 | 11/13 | 5/6 | 2.9 | 1.238 | -1.291 | 0.45 | 0.526 | bd | superseded by the base-seeded rerun (unseeded fit missed the base basin) |
| lag_seeded | 0.875 | 1.001 | 5 | 0.566 | 0.737 | 0.515 | 0.566 | 0.737 | 0.979 | 0.889 | 11/13 | 5/6 | 2.87 | 1.251 | -1.142 | 0.34 | 0.498 | abcd | primary |
| cap_seeded | 0.913 | 0.943 | 3 | 0.54 | 0.727 | 0.465 | 0.54 | 0.727 | 0.983 | 0.833 | 12/13 | 5/6 | 2.43 | 1.182 | -0.741 | 0.32 | 0.365 | cd | primary |
| hill_seeded | 0.901 | 1.026 | 3 | 0.586 | 0.717 | 0.515 | 0.586 | 0.717 | 0.979 | 0.889 | 11/13 | 5/6 | 2.9 | 1.289 | -1.215 | 0.3 | 0.491 | c | primary |
| hill_lag_seeded | 0.885 | 1.015 | 3 | 0.574 | 0.717 | 0.505 | 0.574 | 0.717 | 0.979 | 0.889 | 11/13 | 5/6 | 2.88 | 1.264 | -1.171 | 0.35 | 0.494 | cd | primary |

Per-lab cold log-RMSE:

| lab | base | lag | cap | ea_prior | hill | hill_lag | lag_seeded | cap_seeded | hill_seeded | hill_lag_seeded |
|---|---|---|---|---|---|---|---|---|---|---|
| BTI | 0.603 | 0.591 | 0.588 | 0.61 | 0.569 | 0.575 | 0.591 | 0.588 | 0.617 | 0.607 |
| CAN09 | 0.87 | 0.86 | 1.168 | 0.864 | 0.87 | 0.661 | 0.859 | 1.168 | 0.87 | 0.846 |
| GAM20 | 0.864 | 0.871 | 0.821 | 0.913 | 0.865 | 1.129 | 0.861 | 0.821 | 0.867 | 0.898 |
| HZAU | 0.574 | 0.579 | 0.591 | 0.571 | 0.618 | 0.769 | 0.579 | 0.591 | 0.652 | 0.592 |
| MA16 | 0.98 | 0.954 | 0.762 | 0.963 | 0.98 | 0.95 | 0.948 | 0.762 | 0.98 | 0.971 |
| SAL07 | 1.42 | 1.392 | 1.549 | 1.405 | 1.158 | 1.14 | 1.412 | 1.55 | 1.419 | 1.399 |
