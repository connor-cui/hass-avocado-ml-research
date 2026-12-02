
### Sensitivity: comparisons using converged fits only

- hierarchical - single, k=2: mean -0.300 over 3 series {'Ailsa Craig': -0.9255, 'Micro-Tom': -0.5613, 'Rojito': 0.587}
- hierarchical - single, k=3: mean -0.411 over 2 series {'Micro-Tom': -1.2297, 'Rojito': 0.4086}
- hierarchical - pooled, k=2: mean -0.080 over 4 series {'Ailsa Craig': 0.6387, 'Cherry': -1.2122, 'Micro-Tom': 0.3021, 'Rojito': -0.0467}
- hierarchical - pooled, k=3: mean +0.384 over 3 series {'Ailsa Craig': 1.4419, 'Micro-Tom': 0.1134, 'Rojito': -0.4027}

### Non-converged leave-one-series-out fits (kept and flagged, protocol amendment 3)

| fold | model | tau_scale | rhat_max | ode_importance_efficiency |
|---|---|---|---|---|
| hold Micro-Tom k=1 | hierarchical | 1.000 | 1.099 | 0.823 |
| hold Ailsa Craig k=1 | pooled | 1.000 | 1.180 | 0.884 |
| hold Ailsa Craig k=3 | single | 1.000 | 1.017 | 0.041 |
| hold Cherry k=2 | single | 1.000 | 1.080 | 0.703 |
| hold Cherry k=3 | single | 1.000 | 1.120 | 0.543 |
| hold Cherry k=3 | hierarchical | 1.000 | 1.050 | 0.722 |

## Leave-one-series-out forecasting (primary, tau prior 1.0)

| k | model | series | points | log_mae | mae | coverage80 | interval_score |
|---|---|---|---|---|---|---|---|
| 1 | One series only (Bayes) | 4 | 23 | 2.469 | 4.889 | 1.000 | 6.336 |
| 1 | All WT, complete pooling | 4 | 23 | 1.240 | 4.824 | 0.557 | 7.715 |
| 1 | All WT, partial pooling | 4 | 23 | 1.280 | 4.415 | 0.875 | 4.591 |
| 1 | Gaussian process (pure ML) | 4 | 23 | 1.057 | 4.928 | 0.506 | 5.289 |
| 1 | Persistence (naive) | 4 | 23 | 1.974 | 4.764 | — | — |
| 2 | One series only (Bayes) | 4 | 19 | 1.450 | 4.867 | 0.875 | 5.617 |
| 2 | All WT, complete pooling | 4 | 19 | 1.087 | 5.577 | 0.592 | 5.486 |
| 2 | All WT, partial pooling | 4 | 19 | 1.008 | 4.304 | 0.725 | 3.475 |
| 2 | Gaussian process (pure ML) | 4 | 19 | 1.077 | 5.592 | 0.492 | 5.515 |
| 2 | Persistence (naive) | 4 | 19 | 1.660 | 5.966 | — | — |
| 2 | One series, existing least squares | 4 | 19 | 1.738 | 8.434 | — | — |
| 3 | One series only (Bayes) | 4 | 15 | 1.134 | 4.319 | 0.778 | 5.745 |
| 3 | All WT, complete pooling | 4 | 15 | 0.744 | 4.848 | 0.750 | 4.052 |
| 3 | All WT, partial pooling | 4 | 15 | 0.842 | 3.408 | 0.611 | 3.652 |
| 3 | Gaussian process (pure ML) | 4 | 15 | 0.919 | 4.529 | 0.667 | 5.108 |
| 3 | Persistence (naive) | 4 | 15 | 1.378 | 5.327 | — | — |
| 3 | One series, existing least squares | 4 | 15 | 1.179 | 3.942 | — | — |


### Per series log-MAE

| k | model | Ailsa Craig | Cherry | Micro-Tom | Rojito |
|---|---|---|---|---|---|
| 1 | Gaussian process (pure ML) | 0.837 | 1.598 | 0.902 | 0.892 |
| 1 | All WT, partial pooling | 0.614 | 2.641 | 1.151 | 0.714 |
| 1 | Persistence (naive) | 1.866 | 4.285 | 1.283 | 0.463 |
| 1 | All WT, complete pooling | 0.854 | 2.773 | 0.518 | 0.816 |
| 1 | One series only (Bayes) | 2.060 | 4.176 | 2.958 | 0.680 |
| 2 | Gaussian process (pure ML) | 0.822 | 1.291 | 1.056 | 1.139 |
| 2 | All WT, partial pooling | 1.424 | 0.739 | 0.895 | 0.974 |
| 2 | Persistence (naive) | 2.053 | 2.516 | 1.210 | 0.862 |
| 2 | All WT, complete pooling | 0.785 | 1.951 | 0.593 | 1.020 |
| 2 | One series only (Bayes) | 2.349 | 1.608 | 1.456 | 0.387 |
| 2 | One series, existing least squares | 2.088 | 0.974 | 3.050 | 0.838 |
| 3 | Gaussian process (pure ML) | 1.014 | 0.805 | 0.648 | 1.207 |
| 3 | All WT, partial pooling | 1.921 | 0.507 | 0.222 | 0.719 |
| 3 | Persistence (naive) | 2.281 | 0.622 | 1.974 | 0.635 |
| 3 | All WT, complete pooling | 0.479 | 1.265 | 0.108 | 1.121 |
| 3 | One series only (Bayes) | 2.149 | 0.624 | 1.451 | 0.310 |
| 3 | One series, existing least squares | 2.298 | 0.576 | 1.195 | 0.647 |


## Within-series leave-one-reading-out (interpolation)

| series | hierarchical | single |
|---|---|---|
| Ailsa Craig | 0.365 | 0.406 |
| Cherry | 0.733 | 0.906 |
| Micro-Tom | 0.424 | 0.635 |
| Rojito | 0.406 | 0.397 |


## Posterior SD ratio, partial pooling / single series (all readings)

| series | log_Vmax_C2H4_sd | log_kdiff_ref_sd | log_kclim_ref_sd | logit_fclim_0_sd |
|---|---|---|---|---|
| Rojito | 1.088 | 1.079 | 0.872 | 0.940 |
| Micro-Tom | 1.037 | 0.813 | 0.864 | 1.059 |
| Ailsa Craig | 1.592 | 1.061 | 0.949 | 1.078 |
| Cherry | 0.819 | 0.709 | 0.928 | 1.172 |


## Posterior correlations (identifiability)

| model | series | corr_logkclim_logitfclim0 | corr_logVmax_logkdiff | sigma_median |
|---|---|---|---|---|
| single | Rojito | -0.265 | 0.472 | 0.322 |
| single | Micro-Tom | -0.527 | 0.466 | 0.468 |
| single | Ailsa Craig | -0.965 | 0.653 | 0.470 |
| single | Cherry | -0.526 | 0.236 | 0.489 |
| hierarchical | Rojito | -0.715 | 0.707 | 0.450 |
| hierarchical | Micro-Tom | -0.794 | 0.609 | 0.450 |
| hierarchical | Ailsa Craig | -0.962 | 0.688 | 0.450 |
| hierarchical | Cherry | -0.906 | 0.407 | 0.450 |


## Secondary: Ustun cultivars (assumed 20 °C)

| k | model | series | points | log_mae | mae | coverage80 |
|---|---|---|---|---|---|---|
| 1 | Gaussian process (pure ML) | 5 | 50 | 0.443 | 1.213 | 0.840 |
| 2 | Gaussian process (pure ML) | 5 | 45 | 0.477 | 1.334 | 0.756 |
| 3 | Gaussian process (pure ML) | 5 | 40 | 0.528 | 1.492 | 0.725 |
| 1 | All WT, partial pooling | 5 | 50 | 0.586 | 1.734 | 1.000 |
| 2 | All WT, partial pooling | 5 | 45 | 0.597 | 1.819 | 0.911 |
| 3 | All WT, partial pooling | 5 | 40 | 0.551 | 1.626 | 0.875 |
| 1 | Partial pooling + 5 Ustun cultivars | 1 | 4 | 2.414 | 11.147 | 0.250 |
| 2 | Partial pooling + 5 Ustun cultivars | 1 | 3 | 1.167 | 11.471 | 0.000 |
| 3 | Partial pooling + 5 Ustun cultivars | 1 | 2 | 0.482 | 8.683 | 0.500 |
| 1 | Persistence (naive) | 5 | 50 | 0.630 | 1.013 | — |
| 2 | Persistence (naive) | 5 | 45 | 0.409 | 0.781 | — |
| 3 | Persistence (naive) | 5 | 40 | 0.277 | 0.547 | — |
| 1 | All WT, complete pooling | 5 | 50 | 0.693 | 2.121 | 0.860 |
| 2 | All WT, complete pooling | 5 | 45 | 0.764 | 2.393 | 0.778 |
| 3 | All WT, complete pooling | 5 | 40 | 0.745 | 2.282 | 0.800 |
| 1 | One series only (Bayes) | 5 | 50 | 1.000 | 1.122 | 1.000 |
| 2 | One series only (Bayes) | 5 | 45 | 0.465 | 1.483 | 1.000 |
| 3 | One series only (Bayes) | 5 | 40 | 0.464 | 1.421 | 1.000 |
