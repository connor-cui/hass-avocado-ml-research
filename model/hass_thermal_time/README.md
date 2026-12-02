# Cross-temperature generalisation of Hass ripening forecasts: what ML can and cannot do

**Data.** Xavier, Rodrigues & Silva (2024), *Foods* 13:1150, doi 10.17632/3xd9n945v8.1, CC BY 4.0. The per-fruit labels come from the Hugging Face mirror `c2p-cmd/hass_avocado`, file `data/external/hass_xavier_2024/Avocado_Ripening_Dataset.xlsx` (SHA-256 `F8ABEABA…51A7`).

| Group | Fruit | Storage |
|---|---:|---|
| T10 | 192 | 10 °C |
| T20 | 143 | 20 °C |
| Tamb | 143 | room temperature, mean 18.7 °C |

All fruit come from one Portuguese harvest. Each fruit has **one effective visual ripeness stage (1–5) per day**. The file lists two "sides", but they are identical on all 7,361 fruit-days.

**Integrity check.** The preregistered check passed: the group counts match and the paper's slopes reproduce exactly (−4.390, −2.116, −1.929).

## Design

The protocol ([protocol.json](protocol.json)) was hash-stamped before the download (`prerun_hashes.json`). The exact hashed text was not archived, so "only deviations were appended afterwards" cannot be verified independently.

**Events and inputs.**
- T3 is the first day a fruit reaches stage 3 or higher (ripe).
- T5 is the first day it reaches stage 5 (end of shelf life).
- Inputs are each fruit's stages on its first 4 days.

**Splits.**

| Split | Train on | Test on |
|---|---|---|
| S1 | 20 °C | 10 °C |
| S2 | 10 °C | 20 °C |
| S3 | 10 + 20 °C | room temperature |

Learners (ridge, GP, MLP ensemble) are chosen only by fruit-grouped cross-validation inside the training temperature. Thermal-time variants rescale event times with a frozen Gwanpua-derived ratio, or learn the rescaling from two temperatures (S3).

## Results

### 1. Preregistered comparisons (C1, C2): mostly inconclusive by design

These are limitations of the design, revealed by review.

- **In S1 and S2, "thermal-time ML" equals blind ML times a constant.** With one training temperature the warp shifts every target equally, so the ratio of predictions is exactly 2.63 or 1/2.63.
- **The ML is close to a population mean.** At 10 °C about 98% of fruit are at stage 1 on days 0–3. S1 predictions vary by only 0.03–0.30 days, and S2's per-fruit spread rests on 2–3 fruit.
- **The calendar-day eligibility window is unequal across temperatures.** Excluding fruit already ripe by day 3 removes the fastest 20 °C fruit but almost no 10 °C fruit, which biases the cross-temperature T3 cells.

With those caveats, C1 (thermal minus blind, MAE in days, 95% bootstrap interval) gives:

| Split | Event | Thermal minus blind | Beyond the 0.5-day margin? |
|---|---|---|---|
| S1 | T5 | **−8.9 [−9.7, −8.1]** | yes |
| S1 | T3 | +0.57 [0.17, 0.97] | no, interval crosses 0.5 |
| S2 | T3 | −0.59 [−0.82, −0.34] | no, interval crosses 0.5 |
| S2 | T5 | +0.98 [0.24, 1.67] | no, interval crosses 0.5 |

Only S1 T5 is decisive.

**C2 (S3, end of shelf life).**
- The learned warp was worse than giving ML the temperature as an input: +0.49 days [0.45, 0.52].
- The learned activation energies (35 kJ/mol for T3, 55 kJ/mol for T5) are fitted jointly with features that already encode temperature, so they are not clean temperature sensitivities.

**Full MAE table** (days):

| Model | S1 T3 | S1 T5 | S2 T3 | S2 T5 | S3 T3 | S3 T5 |
|---|---:|---:|---:|---:|---:|---:|
| Population median, no adjustment | 5.95 | 11.68 | 5.65 | 12.17 | 4.08 | 8.80 |
| ML, temperature-blind | 4.32 | 11.79 | 2.38 | 3.38 | 0.78 | 1.35 |
| ML × 2.63 (published firmness ratio) | 4.89 | **2.89** | 1.79 | 4.36 | 0.77 | 1.49 |
| ML × 3.35 (hue ratio) | 8.93 | 9.09 | 2.34 | 5.32 | 0.85 | 1.90 |
| Median × 2.79 (frozen central ratio) | **1.69** | 4.48 | **0.77** | **1.36** | 0.81 | 1.70 |
| ML with temperature as an input | — | — | — | — | **0.58** | **1.12** |
| ML, learned warp | — | — | — | — | **0.58** | 1.61 |

The two physics rows use different frozen ratios: 2.63 is the Monte Carlo median, 2.79 the central estimate. Part of the gap between them is the ratio, not the learner.

### 2. Frozen Gwanpua hypotheses (C3)

- **H2 (secondary): not falsified.** The observed 10/20 °C ratio of median T3 is 2.5 (2.25 in 0.6% of bootstrap draws), inside the frozen interval 2.13–4.60. The pre-known summary ratio was 2.07, *outside* that interval, so the outcome was not foregone. The interval is wide (a factor of 2.2), the labels are daily, and H1 (hue, the primary test) needs the images.
- **H3: failed.** Room-temperature fruit were not slower than 20 °C fruit (ratio 1.0). The paper's summary had already indicated this before the predictions were frozen.

### 3. Exploratory, after review: the temperature scale factor is what matters

[exploratory_scale.py](exploratory_scale.py) → [results/exploratory_scale_factor.csv](results/exploratory_scale_factor.csv).

This analysis scores every fruit with an observed event, with no eligibility window, using only the training median times a scale factor. MAE in days:

| Factor, 10 °C ÷ 20 °C | S1 T3 | S1 T5 | S2 T3 | S2 T5 |
|---|---:|---:|---:|---:|
| 1 (temperature-blind) | 5.90 | 11.68 | 6.03 | 12.17 |
| **2.63–2.79** (Gwanpua firmness pathway, frozen) | **1.33–1.77** | **3.14–4.48** | **0.62–0.72** | **0.93–1.36** |
| 3.35 (Gwanpua hue pathway) | 3.60 | 9.49 | 0.99 | 2.57 |
| 2.07 (paper's summary slopes) | 1.78 | 2.85 | 1.11 | 1.29 |

- **The firmness-pathway temperature factor alone removes 70–90% of the cross-temperature error.**
- **The hue pathway overshoots.** Its activation energy (275 kJ/mol) is too high, consistent with the weakness flagged in the paper review.
- **Per-fruit ML ranks fruit little better than chance.** Concordance among observed events is about 0.5–0.69 in S1/S2. In S3 the thermal variants fall below 0.5 ([results/c_index.csv](results/c_index.csv)). The preregistered C-index was computed only after review (deviation 2).

### 4. Uncertainty

80% split-conformal intervals for T5:

| Split / model | Coverage |
|---|---|
| S1 and S2 | 0–44% |
| S3, blind ML | 80% |
| S3, other models | 37–55% |

Under-coverage is caused by point-forecast bias exceeding narrow intervals. It appears even under small shifts.

## Conclusion

For forecasting Hass shelf life at a storage temperature not seen in training:
- **the temperature law, not the learner, carries the generalisation;**
- Gwanpua's firmness-pathway temperature sensitivity (a factor of about 2.6–2.8 between 10 and 20 °C) transferred to an independent harvest, while the hue pathway's did not;
- early visual stages carry almost no per-fruit information at 10 °C, so ML adds little beyond the scaled population median.

These conclusions come from one harvest and visual labels, and they are exploratory where marked.

## Deviations

1. A crash fix: learners fall back to the mean when no feature varies. Also, `Tam` was relabelled `Tamb` (a parsing fix).
2. The C-index was computed after review, on fruit with observed events only.

Other known issues:
- `design()` imputes test features with test medians. No scored fruit was affected.
- The Ea values are printed as 66.8/83.6 kJ/mol in the protocol, but the code uses 66.73/83.43.

## Files

| File | Contents |
|---|---|
| `data.py` | loader and integrity check |
| `xlsx.py` | reader written because openpyxl is not installed |
| `run.py` | the preregistered analysis |
| `exploratory_scale.py` | exploratory scale-factor analysis |
| `test_thermal.py` | 8 tests |
| `results/` | output files |
