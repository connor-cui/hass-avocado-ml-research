# A mechanistic–ML hybrid for 'Hass' avocado ethylene after cold storage: development, falsification checks and independent external test

*Research write-up, 23 November 2026. Code and data:*
`model/Hass_Avocado_ML_End_to_End_2026_11_15/` *(commands at the end).*

## Abstract

The published ethylene model for 'Hass' avocado (Gwanpua, Qian & East 2018) was calibrated at constant temperatures.
Applied to fruit moved from cold storage to 20 °C, it predicts a normal, delayed climacteric even after long storage.
Measured fruit instead show a suppressed ethylene peak.

We trained a gradient-boosted correction that takes the mechanism's simulated states as inputs (the "hybrid"). Its
only training data were seven storage series from Eaks (1983). We compared it with two opponents: the published
mechanism, and a storage-aware mechanism with a two-parameter chilling capacity-loss term. Every comparison used
leave-one-series-out validation, a pre-declared selection rule, a battery of falsification checks, and an external
test on five independent studies (Israel, South Africa, Spain), declared before any external prediction was computed.

**Development (leave-one-series-out, 7 series):** the hybrid's MAE was 26.2 µL/kg/h, against 29.1 for the
storage-aware mechanism and 41.4 for the published one. The gain survived all checks: an exact permutation test
over all 5040 shufflings of the storage conditions (p = 0.009), 100 seeds, 60 hyperparameter settings, and 5100
digitisation-noise draws.

**Primary external test (Meir et al. 1997):** 6 storage arms at 5–7 °C for 3–6 weeks, compared on peak height
relative to each study's own unstored fruit. Accuracy factors were 1.57 for the hybrid, 1.97 for the storage-aware
mechanism and 4.34 for the published mechanism. The hybrid won 4 of 6 arms, meeting the declared criterion. Its
bias factor (0.87) lies inside the 0.75–1.25 acceptance range; the mechanisms' (1.82 and 4.34) do not.

**All 16 external units:** neither model dominated. The hybrid won 7 of 16 (sign test p = 0.80). The storage-aware
mechanism predicted time to peak better (mean error 0.95 vs 1.44 days) and won every single-day comparison from
Ruiz-Aracil et al. (2024). We trace that loss to a difference in fruit maturity between studies, not to storage.

**Conclusion.** ML adds real, externally confirmed skill for one quantity: how much ethylene-producing capacity
fruit retain after 4 or more weeks of cold storage. It does not improve timing, and it does not transfer well to
studies whose fruit ripen on a different clock.

## 1. Question

Can a small machine-learning correction make a published mechanistic ethylene model more accurate for fruit that
have been cold-stored? If so, is the gain real (not luck), physically sensible, and better than a simple mechanistic
fix?

## 2. Data

* **Training: Eaks (1983), HortScience 18:235**, Figs. 4 and 6. Seven series: 2, 4 or 6 weeks at 0 °C or 10 °C,
  then 20 °C, plus fruit placed directly at 20 °C. 69 group means in µL/kg/h, days 1–12 at 20 °C.
  The values come from the project's Google Sheets compilation and were checked by overlaying them on the
  published figures (2026-11-23).
* **Development set: Eaks (1983), Fig. 5** (5 °C for 2, 4 or 6 weeks). Used once as an untouched test, then in the
  falsification checks, so after that it was a development set. It never decided a model choice in the final phase.
* **External test:** five independent studies, listed in `data/reviewed/external_hass_storage_digitized.README.md`.
  Only untreated (air-stored) fruit are used. Units: Meir 6 arms, Blakey 3 contrasts, Zauberman 1, Maré 1,
  Ruiz-Aracil 5.

The Gwanpua constant-temperature barrels were used in the earlier benchmark, where no ML configuration beat the
fold-refitted mechanism (`reports/Exhaustive ML benchmark Hass.md`). They are not part of this storage question.

## 3. Models

**M-pub.** The published Gwanpua ODE (Table 2 parameters) simulated through the actual schedule: storage
temperature for the storage period, then the ripening temperature. One scale factor converts to the training study's
level.

**M-storage.** M-pub with the identifiable rates refitted (kclim, kdiff, scale) plus:
* a climacteric activation energy, implemented as a wrapper so the protected model file is unchanged; and
* chilling capacity loss: ethylene capacity Vmax × exp(−a·D) after transfer, with D = weeks × max(0, Tc − T),
  Tc = 7 °C.

This is the "B1" baseline the literature review recommends (`research_notes/Research-ready Hass cold storage/`).
Fitted values: a = 0.047 per degree-week, Ea_clim ≈ 59 kJ/mol (unchanged), kclim = 0.234, kdiff = 0.315.

**Hybrid H-v0.** XGBoost (depth 3, 300 trees, learning rate 0.05, subsample 0.8; frozen since the 17 Nov benchmark)
predicting log(y + 1). Inputs:
* day at 20 °C
* storage temperature and weeks
* Arrhenius thermal time
* the mechanism's simulated log efflux, internal ethylene and climacteric fraction

It was trained on real data only, each series weighted equally, with predictions bounded at 1.5 × the training
maximum. It was chosen by a rule declared in advance (lowest leave-one-out MAE among physically admissible
versions, preferring the simpler version within 5 %), ahead of bagged, smoothed and storage-mechanism-feature
variants.

## 4. Validation design (in time order; every declaration was written before its results)

1. Exhaustive nested benchmark: 24 model families × 6 placements × feature sets × synthetic arms (`ROUND2_DECLARATION.md`).
2. Untouched 5 °C test (`UNTOUCHED_5C_TEST_DECLARATION.md`).
3. Falsification checks (`LUCK_CHECK_DECLARATION.md`).
4. Development comparison with the storage-aware opponent (`RESEARCH_READY_DECLARATION.md`).
5. External test (`EXTERNAL_TEST_DECLARATION.md`). The primary metric is peak height relative to each study's own
   unstored fruit, which removes orchard and lab differences in absolute level. It is scored with Ross (1996) bias and
   accuracy factors.

## 5. Results

### 5.1 Development (Eaks, leave one series out)

| Model | MAE (µL/kg/h) | Physical-sanity violations |
|---|---|---|
| M-pub | 41.4 | 4 |
| M-refit | 37.0 | 3 |
| **M-storage** | **29.1** | 1 |
| **H-v0 (chosen)** | **26.2** | 3 |
| H-v2 (bagged + smoothed) | 27.2 | 2 |
| H-v3 (ML on M-storage) | 27.4 | 1 |

Adding a two-parameter chilling term recovers most of what ML gained over the published model. The ML adds a
further ~10 %.

### 5.2 Is the gain luck? (falsification checks on the hybrid)

| Check | Result |
|---|---|
| Exact permutation of storage labels (5040) | p = 0.009 |
| 50 + 50 seeds | 100 % beat the mechanism |
| 60 hyperparameter settings | 100 % beat the mechanism |
| ±15 µL/kg/h digitisation noise (5100 draws) | 100 % beat the mechanism |
| Ablation | Storage conditions and mechanism states carry the gain; a chilling-dose feature adds nothing |
| Mechanism of the gain | The model learned that 4 or more weeks of storage at 0–10 °C ends the normal climacteric. It places intermediate temperatures with Arrhenius thermal time, not an arbitrary split |

### 5.3 External test

| Source (units) | Hybrid AF / BF | M-storage AF / BF | M-pub AF / BF | Hybrid wins vs M-storage |
|---|---|---|---|---|
| **Meir 1997, primary (6)** | **1.57 / 0.87** | 1.97 / 1.82 | 4.34 / 4.34 | **4/6, criterion met** |
| Blakey 2011 (3) | 2.12 / 0.86 | 1.75 / 1.25 | 20.9 / 9.1 | 1/3 |
| Zauberman 1973 (1) | 1.29 | 1.76 | 2.00 | 1/1 |
| Maré 2002 (1) | 4.11 | 5.37 | 6.77 | 1/1 |
| Ruiz-Aracil 2024 (5) | 6.53 / 6.53 | 2.52 / 2.39 | 3.45 / 2.95 | 0/5 |
| **All (16)** | 2.72 / 1.84 | 2.20 / 1.97 | 5.31 / 4.33 | 7/16 (p = 0.80) |

AF is the accuracy factor (1 = perfect); BF is the bias factor (1 = unbiased, > 1 = overprediction).

Time to peak (Meir, Zauberman, Maré): mean absolute error 1.44 d for the hybrid, 0.95 d for M-storage and 2.55 d
for M-pub.

Figures: `results/ml_benchmark/research_ready_external/fig_meir_relative_peaks.png` and `fig_external_units.png`.

**Where the hybrid wins.** After 4.5 weeks at 5 or 7 °C, Meir's fruit kept only 12–14 % of the unstored peak.
The hybrid predicted 15–21 %; M-storage predicted 44–50 %. At 7 °C the chilling term cannot act (Tc = 7 °C), yet
the measured collapse still happened. The hybrid learned the collapse from data rather than from a threshold.

**Where it loses.**
* At 6 weeks it over-suppresses (7–8 % predicted vs 18–19 % observed).
* On Ruiz-Aracil's single-day contrasts it fails badly. Their unstored fruit were already producing 24 µL/kg/h on
  day 5, while every Eaks-trained model places unstored day 5 before the climacteric rise. The ratios therefore have
  near-zero model denominators. This is a harvest-maturity (ripening clock) mismatch between studies.
* Unstored time to peak was 4.5 d (Meir) vs about 8 d (Eaks).

## 6. Discussion

* **What ML contributes.** A data-driven description of how much ethylene capacity survives long cold storage, which
  the published mechanism lacks entirely. A one-threshold chilling term only partly captures it, because the collapse
  also occurs at 7 °C. The ML gain is not luck and is physically interpretable. It passed the one external test
  designed for it.
* **What it does not contribute.** Timing. Ripening speed differs between orchards and seasons (biological age),
  and nothing in the training data identifies it. A per-batch maturity calibration from each study's own unstored
  fruit (the "B0" biological-age term in Hernández et al. 2021 and Tijskens) is the natural next step. It was not
  tested here, because doing it now would tune on the external data.
* **Novelty (stated cautiously).** To our knowledge, no published model combines a mechanistic ethylene ODE with a
  data-driven correction for cold-storage history. Hybrid postharvest models exist for firmness and shelf life
  (van der Sman et al. 2026; Guo et al. 2026; Xiao & Li 2022), but not for ethylene or chilling. Literature notes:
  `research_notes/Research-ready Hass cold storage/storage_models_and_novelty.md`.
* **Practical use.** Use the hybrid for the size of the post-storage ethylene peak after 4 or more weeks of storage.
  Use the storage-aware mechanism for timing. Their average (exploratory, not pre-selected) had the best overall bias
  factor (1.77) at an accuracy factor equal to M-storage's (2.22 vs 2.20).

## 7. Limitations

* **Small training set.** The training set is 7 group-mean curves from one 1983 study. The external data are group
  means from tables and digitised figures (±3 µL/kg/h), not raw fruit data.
* **Few external units, mixed formats.** Only 16 external units in four formats. The primary test (6 arms) passed
  its declared criterion but is too small for a significance claim.
* **Maturity not represented.** No model includes harvest maturity, and most external sources do not report it.
* **Over-suppression at 6 weeks.** The hybrid over-suppresses after 6 weeks and has 3 minor physical-sanity
  violations (non-smooth response between 7 and 9 °C).
* **Prediction intervals.** The 90 % intervals covered 92 % of the 5 °C development points, but the 80 % intervals
  covered only 64 %, so they are too narrow.

## 8. What would make this publishable

1. A prospective experiment: Hass fruit of known dry matter, stored at 2, 5 and 7 °C for 2–6 weeks, then 20 °C,
   with daily ethylene, an unstored control from the same batch, and firmness. The frozen hybrid and M-storage would
   be scored before the data are opened, using the existing external interface.
2. A maturity calibration (B0) declared in advance and tested on that experiment.
3. A request to Kok, Bower and Bertling (UKZN), who measured ethylene daily after storage but never published the
   values.

## 9. Reproducibility

Run from `model/Hass_Avocado_ML_End_to_End_2026_11_15/` with `..\..\.venv\Scripts\python.exe -B run_pipeline.py`:

| Command | What it does |
|---|---|
| `ml-benchmark --run-id ID` | Exhaustive nested benchmark (~1 h) |
| `eaks-5c-test` | Untouched 5 °C test |
| `ml-followup` | Falsification checks |
| `research-dev` | Development comparison, selection rule, intervals |
| `research-external` | Declared external test |
| `test` | 69 automated tests, including leakage tests showing that held-out, 5 °C and external targets cannot influence any fit |

Every command refuses to overwrite an existing result folder.
