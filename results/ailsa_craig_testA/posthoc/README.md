# POST HOC: where Gwanpua's better test-A cold-start shape scores came from (2026-12-06; title reworded 2026-12-07)

AI-run and AI-written (Claude). **Post hoc**, logged in `docs/ailsa_craig_deviations_log.md` before running.
`model/ailsa_craig/posthoc_testA_decompose.py` read only the saved scored outputs; nothing was refitted, and the
registered verdict (`docs/ailsa_craig_testA_RESULT_20261206.md`) is unchanged. These numbers explain test A; they
cannot confirm anything.

Shape skill = 1 - (shape score / flat-line shape score). The naive cold forecast is flat, so 0 = no better than a
flat line, 1 = perfect shape, negative = worse than flat. Files: `cold_skill_by_series_{x4,scr}.csv`,
`cold_skill_summary.csv`.

## 4-lab primary set

| Level | Gwanpua v2 | Functional mean | Kernel mean | Hand-set template |
|---|---|---|---|---|
| Development LOLO | 0.13 | **0.20** | 0.10 | 0.04 |
| Test A, BTI network | **0.47** | -0.03 | 0.10 | 0.22 |
| Test A, Huazhong | **0.66** | -0.01 | 0.19 | 0.26 |
| Test A, breaker-start series (CHY24-30H, GAR24, WAN14) | **0.63** | -0.16 | 0.15 | 0.08 |
| Test A, mature-green start (BAR12 only) | 0.37 | 0.14 | 0.09 | **0.41** |

Reported peak metrics, breaker-start series (mean over 3): absolute peak-day error Gwanpua 2.5 d, template 1.5 d,
functional mean 3.4 d, kernel mean 3.9 d; mean log peak ratio Gwanpua -0.10, template -0.24, functional mean
-0.17, kernel mean -0.27.

## What this shows

1. **The win is in the breaker-start series.** All three series whose time origin is breaker favour Gwanpua
   strongly (skill 0.43-0.66 each); the one mature-green series (BAR12, the full rise) does not (template 0.41 vs
   Gwanpua 0.37). With 3 versus 1 series this cannot separate "stage" from "lab".
2. **It is not better peak timing.** On breaker-start series the hand-set template placed the peak closer
   (1.5 d vs 2.5 d) yet had much less shape skill. Gwanpua's advantage is the size of the rise and fall relative
   to the curve: its peak-height error is the smallest (log ratio -0.10). Only on BAR12 is Gwanpua's peak day
   the most accurate (0.2 d).
3. **The averaged baselines collapsed on test A.** The functional mean, the best development cold baseline,
   was worse than a flat line in both clusters (development: 0.20 skill). Its predicted peaks were 3-5 d off on
   the breaker-start series, consistent with averaging curves of mixed timing and its flat-ends rule.
4. 5-lab sensitivity: the same pattern, smaller (Gwanpua skill 0.32 BTI, 0.44 Huazhong; functional mean below
   flat in both).

Development follow-up (no test-A data): a time-aligned mean curve (`model/ailsa_craig/baseline_aligned.py`,
exploratory, one variant) scores 0.496 on the 4-lab development shape score, better than Gwanpua 0.581 and the
functional mean 0.534 (5-lab: 0.490 vs 0.573 and 0.465). So the mean-curve weakness is partly fixable without a
mechanism, and test B should include this aligned baseline, frozen before any test-B data are seen. Its idea was
prompted by looking at test-A results, so it must never be scored on test A.

## Figure (added 2026-12-07, post hoc display only)

`testA_observed_vs_predicted_x4.png` (4-lab primary) and `_scr.png` (5-lab sensitivity), made by
`model/ailsa_craig/posthoc_testA_figure.py` from the frozen data file and the saved frozen predictions; no score is
computed. Black dots are measured (digitised) points; lines join each model's predictions at the measured days.
Top row cold start, bottom row warm start. What it shows, in plain terms: on the three breaker-start series and
WAN14 the Gwanpua curve follows the late fall in ethylene that the averaged baselines miss; on BAR12 (the only full
rise from mature green) every cold prediction, Gwanpua included, is far below the measured peak, and Gwanpua's warm
start rises too late.

## Sensitivity to the assumed temperature and to digitisation (added 2026-12-07; POST HOC, after double critique)

`model/ailsa_craig/posthoc_testA_sensitivity.py` rebuilt the frozen models (reproducing the saved frozen predictions
to 4e-16 / 2e-16) and re-evaluated the registered comparisons. **It can only weaken the registered result, never
strengthen it: there are still 2 clusters, and the verdict in `docs/ailsa_craig_testA_RESULT_20261206.md` is
unchanged.** Every output CSV carries a Status column saying so. Quote the class and share, not the per-temperature
numbers, as results.

"Registered direction" = the sign of each cluster difference observed in the scored run. "Robust" = kept in both
clusters in every case; "conditional" = kept in some cases only. For a comparison whose registered verdict was
"mixed", "conditional" means the mixed pattern itself depends on temperature (it is not a statement that Gwanpua's
advantage is conditional).

Per-series independent temperatures (each of the 4 headline series at its own grid temperature, 19-25 C; 28,561
combinations; `sensitivity_temperature_combos_{x4,scr}.csv`):

| Comparison | 4-lab: share keeping direction (by > 10 %) | 5-lab: share keeping direction (by > 10 %) |
|---|---|---|
| Cold vs functional mean | 1.00 (1.00) robust | 1.00 (1.00) robust |
| Cold vs naive | 1.00 (1.00) robust | 1.00 (0.92) robust |
| Cold vs kernel mean h = 2 d | 0.92 (0.85) conditional: Huazhong flips only when WAN14 is assumed at 25 C | 1.00 (1.00) robust |
| Warm vs naive | 1.00 (1.00) robust | 1.00 (1.00) robust |
| Warm vs template, CV prior (registered: mixed 4-lab / consistent 5-lab) | 0.73 (0.62) conditional | 0.75 (0.35) conditional |
| Warm vs template, hand-set prior | 0.57 (0.44) conditional | 0.36 (0.08) conditional |

Digitisation (`sensitivity_digitisation_{x4,scr}.csv`): perturbing the digitised points by k x their per-point
digitisation SD keeps every cold direction in at least 98.5 % of draws at k = 2, but the warm comparisons with the
templates keep the BTI direction in only 42-86 %. These shares describe the variation expected from re-digitising
(data that already contain digitisation error, perturbed again); they are not probabilities that the true direction
matches the registered one. Time-axis error and correlated axis-calibration error are not modelled; 50 warm draws give
a standard error of about 0.07 on a share.

Plain reading: the cold-start shape advantage over the functional mean curve and the flat forecast does not depend on
the assumed temperatures or on digitisation noise; the advantage over the kernel mean curve holds except when the
Huazhong series is assumed to be at 25 C (4-lab fit); the warm-start comparisons with the templates change with the
assumed temperatures and with digitisation noise.
