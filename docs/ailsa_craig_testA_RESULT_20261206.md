# Test A result (scored once, 2026-12-06)

AI-run and AI-written (Claude), with the user's explicit approval in chat ("you got it, can you run it. i give
you permission"). New dated file, as protocol step 3 requires; earlier files are not edited.

## What was run

- Protocol: `docs/ailsa_craig_testA_protocol_FROZEN_20261206.md` (freeze commit 04cc251, SHA-256 b1d10027...14d2f9).
- Script: `model/ailsa_craig/score_testA.py` (commit 5e806a8, SHA-256 c82747fb...38ede5), run once with
  `--score-test-a` at HEAD 1fd0935. All guards passed: every recorded hash matched, data and LOLO point files were
  unchanged since the freeze, everything was committed and pushed, test-A metadata matched the protocol table.
  The lock was taken and committed at 14:31:06 (4e9362d); scoring finished at 14:31:22.
- Outputs, saved unchanged (commit a2c8d00): `results/ailsa_craig_testA/scored/` and the full log
  `results/ailsa_craig_testA/logs/scoring_run_20261206.log`. The log's 12 "Mean of empty slice" warnings are the
  missing temperatures of the 6 test series x 2 sets in `fit_ac.load_series`; the protocol's 19-25 C grid replaces
  them, so they do not affect any score.
- Nothing was refitted, re-tuned or re-selected after test-A values were opened. Template CV multiplier 0.25 and
  mean-curve CV multiplier 0.125 (4-lab) / 0.0625 (5-lab), chosen on development labs only.

## Headline (4-lab primary set)

Primary scores per cluster (lower is better). Cold = shape score (centred log RMSE, scale-free). Warm = log(y + 0.1)
RMSE on points 3 onward. BTI network = mean of BAR12, CHY24-30H, GAR24; Huazhong = WAN14.

| Task | Model | BTI network | Huazhong |
|---|---|---|---|
| Cold | **Gwanpua v2** | **0.494** | **0.287** |
| Cold | Functional mean curve (best development baseline) | 0.960 | 0.864 |
| Cold | Naive | 0.932 | 0.854 |
| Cold | Kernel mean curve h = 2 d (pre-specified bar) | 0.835 | 0.692 |
| Cold | Template, hand-set (partly exposed, see limits) | 0.731 | 0.633 |
| Warm | Gwanpua v2 | 0.949 | 0.749 |
| Warm | Template, CV prior strength (best development baseline) | **0.528** | 0.919 |
| Warm | Template, hand-set (pre-specified bar) | 0.805 | 0.951 |
| Warm | Kernel mean curve, CV prior strength | 0.911 | 1.124 |
| Warm | Naive | 1.788 | 1.274 |

Verdicts under the frozen rule (protocol section 5):

| Comparison | Development direction | BTI diff | Huazhong diff | Result |
|---|---|---|---|---|
| Cold: Gwanpua vs functional mean (best baseline) | Gwanpua worse | -0.466 | -0.577 | **Not consistent** (Gwanpua better in both clusters) |
| Cold: Gwanpua vs naive | Gwanpua worse | -0.438 | -0.567 | **Not consistent** (Gwanpua better in both) |
| Cold: Gwanpua vs kernel mean (pre-specified bar) | Gwanpua worse | -0.341 | -0.406 | Not consistent (Gwanpua better in both) |
| Warm: Gwanpua vs template, CV prior (best baseline) | Gwanpua worse | +0.421 | -0.170 | **Mixed** |
| Warm: Gwanpua vs naive | Gwanpua better | -0.839 | -0.525 | **Consistent with development** |
| Warm: Gwanpua vs template, hand-set (pre-specified bar) | Gwanpua worse | +0.144 | -0.202 | Mixed |

(diff = Gwanpua minus comparator; negative = Gwanpua better.)

**In plain words.** In cold start (no data from the new lab), the Gwanpua mechanistic forecast had the best curve
shape in both independent clusters, against every baseline, by 0.24-0.58 log units (0.34-0.58 against the
three baselines that are not exposed to test A). On development it had been worse
than these baselines on absolute error, so under the frozen rule the cold result is "not consistent with development":
the model did better on test A than development predicted. In warm start (first 2 points known), the template with
CV prior strength stayed better in the BTI network, Gwanpua was better at Huazhong ("mixed"), and Gwanpua beat naive
in both clusters, as on development.

Context saved beside the frozen rule (development shape scores, 4-lab LOLO): Gwanpua 0.581, functional mean 0.534,
kernel mean 0.604, naive 0.669. On the shape score itself, development had Gwanpua already better than naive and the
kernel mean curve and slightly worse than the functional mean (+0.047). Against those shape-score directions, test A
is consistent for naive and the kernel mean and not consistent for the functional mean.

## Per series (4-lab, cold shape score / warm)

| Series | Gwanpua cold | Best other cold | Gwanpua warm | Template CV warm |
|---|---|---|---|---|
| BAR12-F4B-AC (only full rise; reported alone) | 1.031 | 0.967 (hand-set template) | 1.964 | 0.980 |
| CHY24-F1F-30H | 0.330 | 0.874 (kernel mean) | 0.697 | 0.550 |
| GAR24-F4B-C | 0.122 | 0.144 (hand-set template) | 0.186 | 0.055 |
| WAN14-F5B-AC | 0.287 | 0.633 (hand-set template) | 0.749 | 0.919 |
| Secondary: CHY24-F1F-20H | 0.319 | 0.410 (kernel mean) | 0.647 | 0.453 |
| Secondary: CHY24-F1F-15H | 0.775 | 0.071 (kernel mean) | 1.444 | 0.393 |

BAR12, the only full rise, does not follow the cluster pattern: there the hand-set template's cold shape is slightly
better than Gwanpua's (0.967 vs 1.031) and Gwanpua's warm start is poor (1.964). The two very early harvests split
(Gwanpua best at 20 DPA, worst at 15 DPA); they are secondary and do not enter the verdicts.

## 5-lab sensitivity row (same frozen models fitted with ITO21; never decides the result)

Cold shape, BTI / Huazhong: Gwanpua 0.634 / 0.481; functional mean 0.965 / 0.914; naive 0.932 / 0.854; kernel mean
0.843 / 0.742. Cold verdicts: all three "not consistent" (Gwanpua better in both clusters), as in the primary row.
Warm: Gwanpua 0.834 / 0.893 vs template CV 0.527 / 0.855, so "consistent with development" (Gwanpua worse in both);
vs naive consistent; vs hand-set template mixed. The cold conclusion is the same in both sets; the warm verdict
against the template moves from mixed to consistent.

## Reported only (not used for decisions)

Absolute cold log-RMSE, CRPS and peak metrics are in `series_scores_{x4,scr}.csv`. Absolute cold log-RMSE points the
same way as the shape score for the four headline series (Gwanpua lowest in each).

## Limits (protocol section 1, stated with every result)

- Effectively **2 independent clusters**, not 4 labs: no significance test is possible and none is made. These are
  directions and sizes, per series and per cluster. A chance pattern gives "same direction in both clusters" about a
  quarter of the time.
- No temperature is stated for any test series; all are assumed to be at 22 +/- 3 C and averaged over 19-25 C.
- The template's form and Q10 = 2 were chosen in exploratory fits that included test-A curves, so template results
  (and its warm-start advantage in the BTI network) are partly exposed and are not independent confirmation.
- The cold verdict rests on 4 series, 3 of them breaker-start fruit with 4-6 points; BAR12, the only full rise,
  goes the other way in cold start.
- One-off result. Any further analysis of test A (explanations, new comparisons, refits) is post hoc and must be
  labelled as such in the deviations log.

## Reading for the project

The pre-registered headline is: **in cold start, the transferred Gwanpua mechanism forecast the shape of new labs'
ethylene curves better than every baseline in both independent clusters, which development did not predict; in warm
start it did not beat the template (mixed), and it beat naive as predicted.** With 2 clusters this is a direction,
not a demonstrated effect, and it is not evidence that the mechanism is correct.
