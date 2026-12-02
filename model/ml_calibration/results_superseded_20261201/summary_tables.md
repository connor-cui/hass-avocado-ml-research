## Leave-one-series-out forecasting (primary, tau prior 1.0)

| k | model | series | points | log_mae | mae | coverage80 | interval_score |
|---|---|---|---|---|---|---|---|
| 1 | One series only (Bayes) | 4 | 23 | 2.469 | 4.889 | 1.000 | 6.336 |
| 1 | All WT, complete pooling | 4 | 23 | 1.240 | 4.824 | 0.557 | 7.715 |
| 1 | All WT, partial pooling | 4 | 23 | 1.280 | 4.415 | 0.875 | 4.591 |
| 1 | Gaussian process (pure ML) | 4 | 23 | 1.057 | 4.928 | 0.506 | 5.289 |
| 1 | Persistence (naive) | 4 | 23 | 1.974 | 4.764 | — | — |
| 2 | One series only (Bayes) | 4 | 19 | 1.738 | 5.318 | 0.792 | 5.901 |
| 2 | All WT, complete pooling | 4 | 19 | 1.087 | 5.577 | 0.592 | 5.486 |
| 2 | All WT, partial pooling | 4 | 19 | 1.009 | 4.259 | 0.725 | 3.276 |
| 2 | Gaussian process (pure ML) | 4 | 19 | 1.077 | 5.592 | 0.492 | 5.515 |
| 2 | Persistence (naive) | 4 | 19 | 1.660 | 5.966 | — | — |
| 2 | One series, existing least squares | 4 | 19 | 1.738 | 8.434 | — | — |
| 3 | One series only (Bayes) | 4 | 15 | 1.165 | 4.503 | 0.806 | 5.828 |
| 3 | All WT, complete pooling | 4 | 15 | 0.744 | 4.848 | 0.750 | 4.052 |
| 3 | All WT, partial pooling | 4 | 15 | 0.888 | 3.463 | 0.611 | 3.894 |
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
| 2 | All WT, partial pooling | 1.424 | 0.739 | 0.952 | 0.922 |
| 2 | Persistence (naive) | 2.053 | 2.516 | 1.210 | 0.862 |
| 2 | All WT, complete pooling | 0.785 | 1.951 | 0.593 | 1.020 |
| 2 | One series only (Bayes) | 2.349 | 2.382 | 1.805 | 0.418 |
| 2 | One series, existing least squares | 2.088 | 0.974 | 3.050 | 0.838 |
| 3 | Gaussian process (pure ML) | 1.014 | 0.805 | 0.648 | 1.207 |
| 3 | All WT, partial pooling | 2.001 | 0.507 | 0.309 | 0.735 |
| 3 | Persistence (naive) | 2.281 | 0.622 | 1.974 | 0.635 |
| 3 | All WT, complete pooling | 0.479 | 1.265 | 0.108 | 1.121 |
| 3 | One series only (Bayes) | 2.183 | 0.642 | 1.515 | 0.319 |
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
| Rojito | 1.034 | 1.154 | 0.869 | 0.890 |
| Micro-Tom | 0.903 | 0.901 | 0.804 | 0.935 |
| Ailsa Craig | 1.389 | 1.181 | 0.904 | 0.959 |
| Cherry | 0.748 | 0.804 | 0.933 | 1.148 |


## Posterior correlations (identifiability)

| model | series | corr_logkclim_logitfclim0 | corr_logVmax_logkdiff | sigma_median |
|---|---|---|---|---|
| single | Rojito | -0.265 | 0.472 | 0.322 |
| single | Micro-Tom | -0.386 | 0.252 | 0.474 |
| single | Ailsa Craig | -0.965 | 0.653 | 0.470 |
| single | Cherry | -0.526 | 0.236 | 0.489 |
| hierarchical | Rojito | -0.648 | 0.668 | 0.448 |
| hierarchical | Micro-Tom | -0.838 | 0.596 | 0.448 |
| hierarchical | Ailsa Craig | -0.965 | 0.775 | 0.448 |
| hierarchical | Cherry | -0.898 | 0.511 | 0.448 |


## Secondary: Ustun cultivars (assumed 20 °C)

| k | model | series | points | log_mae | mae | coverage80 |
|---|---|---|---|---|---|---|
| 1 | Gaussian process (pure ML) | 5 | 50 | 0.443 | 1.213 | 0.840 |
| 2 | Gaussian process (pure ML) | 5 | 45 | 0.477 | 1.334 | 0.756 |
| 3 | Gaussian process (pure ML) | 5 | 40 | 0.528 | 1.492 | 0.725 |
| 1 | All WT, partial pooling | 5 | 50 | 0.584 | 1.716 | 1.000 |
| 2 | All WT, partial pooling | 5 | 45 | 0.582 | 1.769 | 0.889 |
| 3 | All WT, partial pooling | 5 | 40 | 0.592 | 1.769 | 0.900 |
| 1 | Partial pooling + 5 Ustun cultivars | 1 | 4 | 2.450 | 11.098 | 0.250 |
| 2 | Partial pooling + 5 Ustun cultivars | 1 | 3 | 1.376 | 12.279 | 0.000 |
| 3 | Partial pooling + 5 Ustun cultivars | 1 | 2 | 0.503 | 8.863 | 0.500 |
| 1 | Persistence (naive) | 5 | 50 | 0.630 | 1.013 | — |
| 2 | Persistence (naive) | 5 | 45 | 0.409 | 0.781 | — |
| 3 | Persistence (naive) | 5 | 40 | 0.277 | 0.547 | — |
| 1 | All WT, complete pooling | 5 | 50 | 0.693 | 2.121 | 0.860 |
| 2 | All WT, complete pooling | 5 | 45 | 0.764 | 2.393 | 0.778 |
| 3 | All WT, complete pooling | 5 | 40 | 0.745 | 2.282 | 0.800 |
| 1 | One series only (Bayes) | 5 | 50 | 1.000 | 1.122 | 1.000 |
| 2 | One series only (Bayes) | 5 | 45 | 0.465 | 1.483 | 1.000 |
| 3 | One series only (Bayes) | 5 | 40 | 0.464 | 1.422 | 1.000 |
