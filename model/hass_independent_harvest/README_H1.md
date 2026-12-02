# Confirmatory test H1: Hass skin-colour change at 10 °C vs 20 °C on an independent harvest

> **Errata (2 Dec 2026, after independent review): the verdict is fragile.** The colour pipeline, timeline (protocol hashed 13 s before the first image arrived), intervals, Turnbull estimator and bootstrap were all verified.
>
> 1. **The verdict depends on the time origin, which was never preregistered and cannot be settled from the source.** `h1_test.py` takes the first photo day as storage day 0, the convention also used in `model/hass_thermal_time`. Xavier et al. (Section 2) say the fruit arrived "within the third day of post-harvest" and were "photographed daily", but do not say when storage began relative to the first photos.
>
>    | Time origin | Ratio, 90% CI | Verdict |
>    |---|---|---|
>    | First photo = storage day 0 (used) | 2.94 [2.73, 3.10] | consistent |
>    | First photo = storage day 1 | 2.55 [2.40, 2.67] | **FALSIFIED** |
>    | Origin two days earlier | 3.59 [3.30, 3.85] | consistent |
>    | Origin from photo timestamps per group | 3.09 [2.89, 3.30] | consistent |
>
>    **Corrected conclusion: H1 is not falsified under this project's convention, but the result turns on a one-day origin that the source does not determine. It is not a clean confirmation.**
> 2. **Undeclared deviation.** The frozen H1 wording asked for a hierarchical model with a credible interval. The protocol used a nonparametric (Kaplan–Meier, then Turnbull) median with a fruit-bootstrap interval. This was decided before any data existed, but it should have been declared.
> 3. **Robustness beyond the time origin.** Every other variant gives "not falsified":
>    - threshold ±10°: ratio 2.91–2.96, CI lower bound ≥ 2.75;
>    - side a only: 3.02; side b only: 2.89;
>    - left-censored fruit excluded: 2.86;
>    - naive median of exact crossings: 2.73.
>
>    Several of these lower bounds fall below 2.715, so "inside the frozen interval" holds only for the main analysis.
> 4. **The threshold is set almost entirely by 10 °C fruit.** The day-0 hue comes from 192 fruit at 10 °C and 28 at 20 °C. The stage-5 hue comes from 152 at 10 °C and 2 at 20 °C, because the mirror lacks most 20 °C late days.
> 5. **Corrections and caveats.**
>    - The frozen Monte Carlo median ratio 3.35 implies about **83 kJ/mol**, not about 86 (86 comes from the deterministic ratio 3.49). The observed 2.94 implies 74.5 kJ/mol.
>    - Shadow leaks into the mask at the fruit edge in some overlays.
>    - `binary_fill_holes` was not in the protocol text.
>    - Only 3 of the 20 QC overlays were inspected in detail.
>    - Gaps in the 20 °C mirror are assumed to be unrelated to fruit colour.
>    - `colour.py` and `h1_test.py` were not hashed.
>    - The frozen-file hash matches only after converting line endings (CRLF → LF).
>
> **Lesson for future preregistrations:** fix the time origin explicitly, from the source's own definition, before the data are opened.

**Extends.** Gwanpua et al. 2018: their hue branch and activation energies were fitted to one 2017 New Zealand harvest. Xavier et al. 2024 supply the independent 2022 Portuguese harvest; their photos had not been used for colour before.

## Pre-registration trail

| Date | Step |
|---|---|
| 29 Nov | Prediction frozen in [frozen_predictions.json](frozen_predictions.json) |
| 2 Dec | Test protocol hashed and archived **before the photos were downloaded**: [h1_protocol.json](h1_protocol.json), `h1_protocol_as_hashed.json`, `h1_prerun_hashes.json` |
| 2 Dec | Amendment 1, decided from file names only before any colour was computed: half-times treated as interval-censored, because the 20 °C photo mirror is incomplete |
| 2 Dec | Segmentation QC on 20 random photos closed with no threshold change ([qc/](qc/)) |

The frozen prediction is the 10 °C ÷ 20 °C ratio of colour-change half-times, with 90% interval [2.71, 6.65] and median 3.35.

## Data and method

- **Photos:** 9,899 photos from the Hugging Face mirror (8,724 at 10 °C, all 192 fruit, days 0–25; 1,175 at 20 °C, 139 fruit, sparse). All photos segmented, none excluded; the fruit covers 9–28% of each image.
- **Colour per photo:** median CIELAB a\* and b\* over the fruit pixels, converted to hue angle.
- **Threshold:** midpoint between the median day-0 hue (118.8°) and the median hue on each fruit's first stage-5 day (8.0°), giving h_mid = 63.4°, the same for both temperatures.
- **Per-fruit half-time:** the first crossing of h_mid. Interpolated when the bracketing days are consecutive, otherwise kept as an interval.
- **Group median:** Turnbull nonparametric estimator.
- **Uncertainty:** fruit bootstrap, 2,000 resamples.

## Result

| | 10 °C | 20 °C |
|---|---:|---:|
| Median colour half-time (days) | 11.72 | 3.99 |
| Fruit | 192 (165 exact, 1 interval, 26 never crossed) | 139 (100 exact, 18 interval, 13 crossed before first photo, 8 never crossed) |

**Ratio 10 °C ÷ 20 °C: 2.94, 90% interval [2.73, 3.10].** That is **inside the frozen interval [2.71, 6.65] under both chamber assumptions, under the time origin used** (see errata 1: a one-day shift falsifies it).

## How to read it

**The test could have failed.**
- The visual-stage ratio (2.5) and the paper's days-per-stage ratio (2.07) both lie *below* the frozen interval.
- The observed colour ratio's 90% interval sits just above the frozen lower bound.

**The colour pathway's temperature sensitivity looks lower than the model predicts.**
- The observed ratio is at the low end of the prediction.
- It implies an apparent colour-timing activation energy of about 74 kJ/mol, below the roughly 86 kJ/mol implied by the frozen median ratio.

**Limits.**
- Camera hue is not Gwanpua's spectrophotometer hue at the stem end (only the ratio is compared).
- Daily resolution.
- The 20 °C mirror is incomplete (31 of 139 fruit interval- or left-censored).
- One harvest.
- The frozen interval is wide (a factor of 2.5).
- Not yet independently reviewed.

## Files

| File | Contents |
|---|---|
| `colour.py` | QC and extraction |
| `h1_test.py` | scoring |
| `results/photo_hue.csv` | hue per photo |
| `results/h1_half_time_intervals.csv` | half-time interval per fruit |
| `results/h1_result.json` | the result |
