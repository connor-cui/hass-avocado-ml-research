# Mean-curve baseline and repaired decision rule (2026-12-03)

AI-generated working record (Claude). These are numbers from the development folds only. Locked
tests A and B are not scored. The interpretation is left to the student.

These are critique fixes 13 (mean-curve baseline) and 14 (repaired decision rule). Definitions
are in `docs/ailsa_craig_fit_plan.md`, under "Amendments". Full tables:
`stage4_warm_per_lab.csv`, `stage4_cold_per_lab.csv` and `stage4_decisions.csv`.

## Mean per-lab log-RMSE (8 labs, leave-one-lab-out)

| Model | Warm | Cold |
|---|---|---|
| Gwanpua (`qss_k15`) | 0.770 | 0.914 |
| + extension ripe | 0.635 | 0.752 |
| + extension tail | 0.688 | 0.929 |
| + stacking with template | 0.536 | 0.906 |
| + residual KRR | 0.606 | 0.832 |
| Naive | 1.323 | 0.883 |
| Template | **0.562** (best warm baseline) | 0.953 |
| **Mean curve, h = 2 d (primary)** | 1.029 | **0.782** (best cold baseline) |
| Mean curve, h = 1 d (sensitivity) | 0.744 | 0.746 |
| Mean curve, h = 4 d (sensitivity) | 1.215 | 0.842 |

The cold mean-curve values reproduce the critique's independent 0.746 / 0.781 / 0.841.

## Verdicts

| Comparison | Old rule | Repaired rule | Sign-flip p (Holm p) |
|---|---|---|---|
| Warm: tail vs Gwanpua | works | does not | 0.078 (0.234) |
| Warm: stacking vs Gwanpua | works | does not | 0.047 (0.188) |
| Warm: ripe / KRR vs Gwanpua | does not | does not | 0.250 / 0.133 |
| Cold: all four additions vs Gwanpua | does not | does not | >= 0.094 |
| **Warm PRIMARY: stacking vs template** | does not | does not | 0.664 |
| **Cold PRIMARY: ripe vs mean curve (h = 2 d)** | does not | does not | 0.656 |
| Warm: Gwanpua vs naive | works | **works** | 0.008 |
| Warm: Gwanpua vs mean curve (h = 2 d) | works | **works** | 0.008 |
| Cold: Gwanpua vs mean curve (h = 2 d) | does not (mean curve better in 6/8 labs) | does not | 0.164 |

Under the repaired rule, no addition and no Gwanpua variant beats the best baseline in either
task on the development folds. With 8 labs, the smallest possible sign-flip p is 0.0078.
