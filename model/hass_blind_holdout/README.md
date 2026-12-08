# Blind holdout test of the headline temperature factor (8 Dec 2026)

Status: **preregistered, blind, scored once, double AI-audited.** POST HOC for the project as a whole, but the
target data sets had never been seen (see the exposure log).

**Question.** Does the temperature factor from the published Gwanpua, Qian & East (2018) firmness pathway, frozen
before testing, predict how Hass ripening time changes with temperature on data nobody in the project had seen? Does
it beat a temperature-blind forecast, and a textbook Q10 = 2 rule?

**Data.** Both data sets were found by a Methods-only blind screen (`research_notes/Hass blind holdout screen/`):
- **D1:** Erickson & Yamashita 1964 (California Avocado Society Yearbook 48:92-95). One harvest at 12 constant
  temperatures, 6-39 °C; firmness by plunger; eating-ripe at 10 g or less.
- **D2:** Hopkirk et al. 1994 (NZ J Crop Hort Sci 22:305). The 1991 experiment: 10 d at 6 °C, then ripening at 15,
  20, 25 and 30 °C; days to fully ripe.
- The PDFs are kept outside the repository (`D:/holdout_sources`, copyright).

**Procedure.** Each step was committed and pushed before the next:
1. Protocol, freezer and scorer hashed (`27df6f4`).
2. Blind Methods-only design extraction and Amendment 1 (`0c03f9d`). D1's temperatures were only in its results, so
   predictions were frozen on a 0.5 °C grid with every Monte Carlo draw saved.
3. Frozen predictions (`1540f91`).
4. Two independent AI digitisations (`f380ca6`, `973d160`) and the merge.
5. One scoring run (`61c5da6`).

## Results (primary milestone: days to firmness ≤ 15 N; ratios relative to 21 °C (D1) or 20 °C (D2))

| Set | Inside the frozen 90% interval | Factor beats temperature-blind | Mean log error (factor / blind / Q10 = 2) | Verdict |
|---|---|---|---|---|
| D1 primary (12, 15, 18, 24 °C) | 3 of 4 | 3 of 4 | 0.077 / 0.387 / 0.141 | HA **PASS (marginal)**, HB **PASS** |
| D1 extended (9-27 °C) | 4 of 6 | 4 of 6 | 0.116 / 0.451 / 0.217 | HA mixed, HB fail (needed 5 of 6) |
| D1 high temperature (30-33 °C) | 0 of 2 | 0 of 2 | — | declared limitation, confirmed |
| D2 (15, 25, 30 °C) | 1 of 3 | 1 of 3 | 0.272 / 0.224 / 0.410 | HA falsified, HB fail |

Per temperature (D1, observed vs predicted ratio): 12 °C 2.46 vs 2.28; 15 °C 1.60 vs 1.63; 18 °C 1.20 vs 1.25 (inside
by 1%); 24 °C 1.00 vs 0.84 (outside); 9 °C 3.18 vs 3.51 (inside). 6 °C did not ripen within 32 d, against a predicted
ratio of about 7.1 (consistent, not scored).

D2 (observed vs predicted ratio): 15 °C 1.72 vs 1.50 (inside); 25 °C 0.94 vs 0.77 (outside); 30 °C abnormal ripening.

## What this means (audited wording)
- **Cold side: the factor works on an independent harvest.** The frozen factor matched how much more slowly Hass
  ripens at 9-18 °C than at about 20 °C, in an independent 1964 harvest from another lab and decade, which a
  temperature-blind forecast cannot do.
- **Those temperatures are inside the model's 5-20 °C calibration range.** This is transfer across harvests and
  labs, not extrapolation in temperature.
- **Warm side: the model over-predicts the speed-up above about 20 °C.** The clearest evidence is D2 at 25 °C,
  assessed daily. D1's 21-27 °C values all ripened between the day-8 and day-10 samples, so its 24 °C miss is not
  robust.
- **The pass is marginal.** HA rests on 18 °C clearing its bound by 1%, and it becomes MIXED within digitisation
  resolution or with the half-firmness milestone. HB is robust.
- **The baselines are weak.** A temperature-blind forecast is the weakest sensible baseline. A textbook Q10 = 2 rule
  would also pass HB, though the factor's mean error is lower (0.077 vs 0.141). The hardest baseline (a temperature
  rule fitted only on the project's 5-20 °C training data) is still open.
- **Limitations.** n = 4 primary temperatures, one harvest, one low-resolution scan, AI digitisation not yet
  hand-checked by the student, and a shared reference denominator. Minor code deviations are in
  `deviations_blind_holdout.json`.

**Reworded headline** (audit B): A temperature factor taken unchanged from a published ripening mechanism predicted
how much more slowly Hass avocados ripen at 9-18 °C than at about 20 °C, in a blind test on an independent 1964
harvest. A temperature-blind forecast cannot do this. The factor over-predicted ripening speed above about 20 °C, and
a simple Q10 rule did nearly as well on the cold side.

## Hardest baseline: mechanism factor vs temperature rules fitted on the project's own training fruit (post hoc)

The comparison was preregistered before computing (`protocol_hardest_baseline.json`, `bea13b9`), but it is post hoc
because the holdout had already been scored. Arrhenius rules had their activation energy fitted on Xavier 2024
(10 vs 20 °C ripening medians: FIT-T3 ratio 2.5, FIT-T5 2.33, slope 2.07), and were scored on the same locked
extraction (`hardest_baseline.py` → `results/hardest_baseline.json`; audits `results/hardest_baseline_audit_*.md`).

| D1 primary (12-24 °C vs 21 °C) | Mean log error |
|---|---|
| Mechanism factor (frozen) | 0.077 |
| Arrhenius fitted on Xavier T3 | 0.125 |
| Best possible single-Ea Arrhenius, fitted on D1 itself (oracle) | 0.117 |
| Arrhenius with the factor's own 10/20 ratio | 0.141 |
| Q10 = 2 | 0.141 |
| Temperature-blind | 0.387 |

**Post hoc checks** (`posthoc_baseline_checks.py`):
- **The edge comes from shape.** The factor's response levels off at warmer temperatures, which no single-Ea rule can
  do, even one fitted on the test data.
- **The edge is fragile.**
  - At 12 °C the two are effectively tied, and on the extended set the fitted rule wins at 9 °C.
  - With the half-firmness milestone there is no clear difference.
  - The 21 °C reference is only known to lie between days 8 and 10. At 9 d the factor and the fitted rule tie (0.142
    vs 0.143), and at 8 d the factor loses.
  - On D2 the factor shows no clear difference from the fitted rules and loses to the temperature-blind forecast.
  - Calibration source (firmness vs a visual index) is confounded with "mechanism".

**Honest claim (audit B):** the mechanism matched or modestly beat temperature rules fitted to the project's own
training fruit, through its levelling-off shape. This edge is small and within the reference-day uncertainty. It is
not evidence that the mechanism outperforms a fitted rule.

**Headline for the whole temperature claim (audit B):** A temperature factor taken unchanged from a published
ripening mechanism predicted how much more slowly Hass avocados ripen at 9-18 °C than at about 20 °C, in a blind test
on an independent harvest. In a post hoc check it matched or slightly beat temperature rules fitted to our own
training fruit. But this edge is small and fragile, and above about 20 °C the mechanism, like every rule tested,
over-predicted how much faster the fruit ripens.

**Structure vs calibration (post hoc inference from the matched-slope check).**

| Rule | Calibration | Shape | Mean log error |
|---|---|---|---|
| MATCHED-SLOPE | the mechanism's own (Gwanpua) 10/20 ratio | straight line, no levelling off | 0.141 |
| FACTOR | the same | with levelling off | 0.077 |
| FIT-T3 | Xavier | straight line | 0.125 |

Holding calibration fixed and adding the shape lowers the error. Changing calibration to Xavier does not favour the
factor. So the edge on these four points comes from the mechanism's shape, not its calibration data. Whether that
shape is real for Hass rests on the same fragile points (reference-day uncertainty, n = 4).

## Figures
`figures/figure_1-3.png` (and `.pdf`), with captions in `figures/captions.md`. They are drawn by `make_figures.py` in plain black, in the student's CFP paper format, using the shared style in `model/plot_style.py`.

## Files
| File | What it is |
|---|---|
| `protocol_blind_holdout*.json`, `prerun_hashes_blind_holdout*.json` | Protocol, amendment and hashes |
| `freeze_holdout.py`, `freeze_grid.py` | Freezers |
| `frozen_grid_D1/D2.*` | Frozen predictions |
| `blind_design.json`, `blind_design_notes.md` | Blind design extraction |
| `extraction_A/`, `extraction_B/`, `extracted.json`, `merge_log.md` | Digitisations and merge |
| `score_holdout_v2.py`, `results/score.json` | Scorer and scores |
| `results/audit_*.md`, `deviations_blind_holdout.json` | Audits and deviations |
| `freeze_holdout.py` (regression part), `frozen_regression_xavier.*` | Regression check against the original freeze |
