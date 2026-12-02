# Do mechanistic ripening models transfer where machine learning does not? Per-fruit Hass firmness forecasts across harvests and temperatures

> **Errata (1 Dec 2026).** An independent adversarial review found errors in the v1 analysis reported below. I have verified each of them. The v1 text is kept as preregistered and run. A corrected, **exploratory** re-analysis (v2) is in [results_v2/](results_v2/) and in the section "Corrected re-analysis (v2)". Chile had already been viewed when v2 was run, so **no external result here is confirmatory any more**.
>
> 1. **Unit of analysis.** Spain has **300 fruit (100 per treatment), each struck at 3 spots**, not 900 fruit. Within a label triple the readings correlate 0.89–0.98, against 0.10–0.21 across triples. The Acta Hort methods describe three impact spots per fruit. My identity check compared labels 100 apart and missed the triples. As a result, v1 Spain cross-validation could put spots of one fruit in both training and test, and v1 Spain fruit counts and bootstraps are inflated about 3×. Chile (one reading per fruit) is unaffected. Tracking the same fruit across days is supported by between-day correlation of fruit means (0.59–0.77), but it is an inference: the 2012 paper describes 40 fruit per treatment, and the 2020 paper is not available here.
> 2. **The "noise floor ≈ 96 Hz" claim is withdrawn.** The 120 Hz figure was a model residual, which mixes in model misfit. The spread of the three spots on the same fruit and day gives a single-spot noise SD of 20, 87, 73, 99 and 141 Hz on days 0, 2, 3, 4 and 6.
> 3. **The mechanistic model collapsed.** In every v1 fit, the population spreads of maturity and initial enzyme sat at their lower bound, and mean initial enzyme sat at the edge of the sub-grid (34.8%). With published rates, the frequency slope and the box ethylene level also sat at their bounds. In practice the model is **one deterministic softening curve per condition plus a per-fruit offset**, not a per-fruit maturity model. The fitted initial enzyme level (about 35%) is about 70 times Gwanpua's 0.50 ± 0.77%. That is a **modelling choice** that departs strongly from the published initial state, not "published kinetics".
> 4. **The GP's leave-one-treatment-out score of 235 Hz was a code artifact and is withdrawn.** A zero-variance indicator column was standardised by 1e-9. With that column dropped, the GP scores about 100 Hz.
> 5. **The Chile k = 2 comparison is confounded.** The ML models were trained with readings on days 0 and 2 but given Chile readings on days 0 and 1, so their inputs mean something different. **k = 1 (day 0 only) is the clean comparison.**
> 6. **"The mechanism forecast the slower 12 °C softening correctly" is overclaimed.** At k = 1 its bias by target day is +159, +95, +31, −67, −146 and −215 Hz. Its small overall bias (−24) comes from errors that cancel: it starts too high, because the per-fruit offset is shrunk toward the Spain mean, and it then softens too far. Running the same model at 18 °C instead of 12 °C gives an MAE of 220 against 147, so the temperature rule does help, but through a mis-shaped curve. The GP's Chile bias (−22 and −33 Hz) is no worse than the mechanism's, so "every ML model assumed the 18 °C speed" holds for the neural net, ridge and the hybrid, **not for the GP**.
> 7. **The k = 2 effect is concentrated in one size class.** The mechanism's k = 2 advantage is −56 Hz for size-18 fruit and −0.6 Hz for size-22 fruit.
> 8. **Measurement and metadata caveats.**
>    - Chile has one frequency column (`freq_1`, laser not identified), while Spain uses the mean of two lasers. The lasers differ by about 74 Hz.
>    - Chile's 12 °C and Spain's 18 °C come from the 2020 paper's abstract; the zip contains no metadata.
>    - Treating Chile as an open-tray condition is an assumption.
> 9. **Smaller corrections.**
>    - The population-mean baseline is shifted to the *last* known reading, not the first.
>    - The preregistered Brier score was not computed.
>    - The mechanism's 80% intervals under-cover: 0.75–0.79 in Spain and about 0.7 in Chile, the same as the MLP and GP.
>    - The best-ML selection rule was written after the Spain results were seen, at a point where the MLP and GP tied at k = 1.
>    - Amendment 1 chose the model form using all Spain fruit, a mild optimism for the mechanism in Spain cross-validation.
>    - The crashed first Chile run computed mechanistic forecasts but wrote nothing, so "run once" means once with results written.

**Corrected result (v2, exploratory; see the errata above):**
- **On the training harvest** (Spain, 300 fruit, cross-validation grouped by fruit), every ML model, and even a population-mean baseline, forecast per-fruit firmness better than the Gwanpua-based mechanism. MAE: GP 78.8, MLP 79.9, population mean 86.3, mechanism with rate refit 93.9, mechanism with published rates 105.6 Hz (k = 1).
- **The mechanism does not fit this harvest.** These fruit soften from day 0. The mechanism can only reproduce that by putting the initial softening enzyme at the top of its range (50%, against Gwanpua's 0.5%). Its per-fruit spreads collapse, so it is effectively one curve per condition.
- **On the external harvest** (Chile, 12 °C, already viewed, so not confirmatory), the result is mixed:
  - the mechanism is better than the GP by 22 Hz [7, 37];
  - it is worse than the MLP by 15 Hz [4, 26];
  - linear ML and the ridge-residual hybrid collapse beyond their 6-day training horizon.
- **The v1 claim that the mechanism transfers better than ML is not supported after correction.**

*Original v1 headline (preregistered run, kept for the record; see errata 1, 3 and 5–7):* On the harvest they were trained on (Spain, 18 °C), the ML models matched or beat the Gwanpua-based mechanism, but every forecast was within a few percent of the measurement-noise floor. On an untouched external harvest at a new temperature (Chile, 12 °C), the mechanism forecast the slower softening correctly, while the ML models assumed the 18 °C speed (the neural network's bias was −110 Hz against the mechanism's −24 Hz), and linear ML collapsed when asked to forecast beyond the 6 days it was trained on. With two readings known, the mechanism beat the best ML model by **29 Hz (95% CI 11–46 Hz)** on 39 of 59 fruit.

## Data

Landahl & Terry, Cranfield University, *Images of 'Hass' avocados from Spain and Chile*, doi [10.17862/cranfield.rd.11764188](https://doi.org/10.17862/cranfield.rd.11764188), CC BY 4.0. Papers: *Biosystems Engineering* 194 (2020) 251–260; *Acta Horticulturae* 945 (2012) 239–245. The zip is in `data/external/hass_cranfield_ldv/` (SHA-256 `C8A692C6…91AE`) and was not modified.

| Set | Fruit | Days | Conditions | Role |
|---|---|---|---|---|
| Spain repeated laser-Doppler vibrometry (LDV) | **300 (100 per treatment), 3 impact spots each** (v1 wrongly treated the 900 labels as fruit) | 0, 2, 3, 4, 6 | 18 °C; 100 µL/L ethylene for 24 h / closed box / open tray | development (cross-validation grouped by fruit in v2) |
| Spain destructive | 103 usable | 0–6 | same | frequency-to-firmness calibration only |
| Chile repeated LDV | 60 (59 scored) | 0, 1, 3, 5, 7, 9, 11 | 12 °C, other origin, sizes 18 and 22 | **external test, run once after freezing** |

The firmness proxy is the fruit's resonant frequency (Hz), averaged over the two lasers. On the 103 destructive fruit, frequency predicts log₁₀ max load with r = 0.92 ([fig3](figures/fig3_calibration.png)). The ready-to-eat bound of 7 lbf corresponds to about 1,280 Hz.

v1 checked only that labels 100 apart are unrelated, and missed that consecutive labels in triples {3m+1, 3m+2, 3m+3} are the three spots of one fruit (erratum 1). Fruit means are tracked across days with between-day correlation 0.59–0.77. That tracking is an inference, because the 2020 paper is not available here.

## Design

Everything was preregistered in [protocol.json](protocol.json) before any model was fitted. Amendment 1 was made before any forecast was scored. Before Chile was loaded, the code, protocol and Spain results were hashed into [results/freeze.json](results/freeze.json).

The task is to forecast each fruit's later frequencies from its first k readings (k = 1 or 2). The score is mean absolute error per fruit, then averaged over fruit.

Models:
- **Naive baselines:** persistence, and the population-mean trajectory shifted to the fruit's own first reading.
- **Pure ML:** ridge, Gaussian process, and a neural-network ensemble (5 × MLP).
- **Mechanism:** the Gwanpua (2018) eight-state model with the published equations, kinetics and activation energies. Per fruit, the initial maturity and initial active softening enzyme vary (exact grid posterior). The per-fruit frequency offset is integrated out analytically. The population and measurement parameters are fitted by exact marginal likelihood on the training fruit.
- **Mechanism with rate refit:** one global multiplier on all ripening rates, chosen inside each training fold.
- **Hybrid:** ridge on cross-fitted mechanistic residuals.

## v1 results (preregistered run; superseded by v2 — see errata)

### v1 Spain cross-validation (900 labels = 300 fruit × 3 spots; folds grouped by label, see erratum 1)

MAE in Hz.

| Model | k = 1 | k = 2 |
|---|---:|---:|
| Neural-net ensemble | **98.9** | **104.5** |
| Gaussian process | **98.9** | 106.6 |
| Hybrid | 100.1 | 109.2 |
| Ridge | 100.8 | 109.5 |
| Population mean | 105.0 | 121.0 |
| Mechanism (rate refit, about 4×) | 113.2 | 118.1 |
| Mechanism (published rates) | 126.8 | 131.1 |
| Persistence | 754.7 | 459.2 |

- **Reading noise dominates.** Single LDV readings have about 120 Hz of noise, which sets a floor of about 96 Hz MAE. The best models are within 3% of it.
- **The published kinetics are too slow for this harvest.** Inside the training folds the rate refit chose a 4× faster ripening rate.
- **Leave-one-treatment-out (secondary).** This shifts the ethylene exposure between training and testing. At k = 1:
  - the Gaussian process degrades to 235 Hz and the published-rate mechanism to 206 Hz;
  - ridge and the neural net stay at about 101 Hz.
- **Ready-to-eat accuracy is uninformative here.** It is about 1.0 for every reasonable model, because almost every reading from day 2 onward is already below the threshold.

### v1 Chile external test at 12 °C (59 fruit, run once)

MAE in Hz, with bias in brackets.

| Model | k = 1 | k = 2 |
|---|---:|---:|
| Mechanism (published rates) | 147 (bias −24) | **155** (−97) |
| Neural-net ensemble (best ML on Spain) | **142** (−110) | 184 (−43) |
| Gaussian process | 186 (−22) | 179 (−33) |
| Mechanism (rate refit, 2×) | 160 (−44) | 175 (−136) |
| Population mean | 311 (−293) | 270 (−267) |
| Ridge | 480 (+288) | 1009 (+765) |
| Hybrid (ridge on residuals) | 446 (+328) | 942 (+786) |

**Confirmatory comparison C1**, mechanism minus neural net. Intervals are 95% bootstrap intervals over fruit.

| k | Difference | 95% interval | Fruit where the mechanism was better | Verdict |
|---|---:|---|---|---|
| 1 | +4.9 Hz | −9.7 to 20.4 | — | practically equivalent, within the preregistered 25 Hz margin |
| 2 | **−28.8 Hz** | −46.2 to −10.6 | 39 of 59 | mechanism better |

**Confirmatory comparison C2** (Spain):
- the hybrid beats the published-rate mechanism by 27 Hz at k = 1 and 22 Hz at k = 2;
- the hybrid is within 2–5 Hz of the best ML model, inside the margin.

**Why the errors differ** ([fig1](figures/fig1_chile_forecasts.png)):
- Every ML model reproduces the fast 18 °C collapse it learned, reaching about 500 Hz by day 5. The Chilean fruit at 12 °C softened more slowly.
- The mechanism follows the slow decline through day 7, but keeps softening below the late plateau of about 550 Hz.
- The neural net's competitive k = 1 score comes from its built-in 18 °C plateau matching days 9–11, not from getting the dynamics right.
- Ridge and the ridge-based hybrid extrapolate linearly in day (training covered days 0–6, the test runs to day 11), so they fail.

[fig2](figures/fig2_spain_vs_chile.png) compares all models on Spain and Chile.


## Corrected re-analysis (v2, exploratory)

[v2.py](v2.py) leaves every v1 file unchanged, so the v1 freeze hashes still verify. It makes four corrections:
- one value per fruit and day: the mean of the 3 spots, giving 300 fruit;
- cross-validation and bootstraps grouped by fruit;
- constant input columns dropped from the GP;
- the enzyme grid extended to its top value (50%).

The single-spot measurement noise, from the spread of the three spots on the same fruit and day, is 20, 87, 73, 99 and 141 Hz on days 0, 2, 3, 4 and 6 ([results_v2/spot_noise.json](results_v2/spot_noise.json)).

### Spain, cross-validation grouped by fruit (300 fruit)

MAE in Hz.

| Model | k = 1 | k = 2 | Leave one treatment out, k = 1 |
|---|---:|---:|---:|
| GP | **78.8** | **82.7** | 79.7 |
| MLP | 79.9 | 83.6 | 82.3 |
| Hybrid | 80.4 | 83.4 | — |
| Ridge | 80.4 | 83.6 | 80.5 |
| Population mean | 86.3 | 91.6 | 86.6 |
| Mechanism, rate refit | 93.9 | 94.0 | 120.2 |
| Mechanism, published rates | 105.6 | 104.7 | 131.2 |

### Chile, 12 °C (59 fruit; already viewed, exploratory)

MAE in Hz, with bias in brackets.

| Model | k = 1 | k = 2 (schedule-confounded for ML) |
|---|---:|---:|
| MLP | **146.5** (−111) | 180.4 (−11) |
| Mechanism, published rates | 161.7 (−110) | 189.2 (−179) |
| GP | 183.6 (−24) | 179.2 (−18) |
| Mechanism, rate refit | 195.0 | 233.5 |
| Population mean | 311.4 | 269.9 |
| Ridge / hybrid | 490 / 467 | 1021 / 995 |

Paired differences, mechanism minus each comparator (95% bootstrap over fruit):

| k | vs MLP | vs GP |
|---|---|---|
| 1 | +15.3 [4.2, 26.0] | −21.9 [−36.5, −6.7] |
| 2 | +8.7 [−9.0, 27.5] | +10.0 [−7.7, 30.1] |

**Mechanism fit diagnostics.** In every fold the population spreads of maturity and initial enzyme stay at their lower bound. Mean initial enzyme sits at the top of the grid (50%). With published rates, the frequency slope sits at its bound. The rate refit chose 2–8×.

**Interpretation.** The softening of this commercial, cold-chained fruit is not well described by the Gwanpua firmness branch with any per-fruit initial state the grid allows. The out-of-distribution comparison is mixed and is not a confirmatory test.

**What a confirmatory follow-up needs:**
1. A firmness structure that allows softening from day 0. Gwanpua's own model would need a non-zero enzyme turnover, or a separate initial-state study.
2. A fresh external dataset, frozen before it is seen.
3. Fruit-level units throughout.
4. k = 1 (or matched reading schedules) as the primary comparison.

The exploratory day-window decomposition ([results/exploratory_chile_decomposition.csv](results/exploratory_chile_decomposition.csv)) used the v1 model. It is superseded and should not be cited.

## What this does and does not show (written for v1; read with the errata and v2)

**What it shows:**
- On data like the training data, flexible ML reaches the noise floor. The mechanism adds little there and its published rates are biased.
- Under a shift in harvest, temperature and forecast horizon, the mechanism's published Arrhenius rule carried the temperature effect that ML could not learn from single-temperature training data.
- The naive ridge-residual hybrid is not robust: it inherits ridge's extrapolation. A constrained hybrid (bounded correction, or a correction only on the plateau or measurement floor) is the obvious next design. It was **not** tried here, because choosing it after seeing Chile would not be a test.

**Limits:**
- **Confounding.** Chile differs from Spain in origin, harvest, fruit size mix and temperature at once, so the transfer cannot be attributed to temperature alone.
- **One external set.** Chile is one batch of 59 fruit.
- **Noisy measurements.** Frequency is a noisy firmness proxy, about 120 Hz per reading.
- **Assumed storage conditions.** The closed-box ethylene level is fitted, and the ethylene treatment is assumed to end after 24 h.
- **Rate refit.** It used faster rates than published at 18 °C, yet transferred worse to 12 °C than the published rates did. This suggests the fitted speed-up absorbs harvest-specific effects (cold-chain history) rather than a true rate.

**Deviations from the protocol:**
- Amendment 1 changed the mechanistic random effects and the runtime settings before any score existed (see protocol.json).
- Deviation 1 ([results/deviations.json](results/deviations.json)) applies a common scoring set: 1 Chile fruit with a failed day-0 reading is excluded for every model. It was made after a crash in which no Chile score was written.

## Files and reproduction

From this folder, using the project packages:

```powershell
python run.py spain
python run.py freeze
python run.py chile
python figures.py
```

| File | What it does |
|---|---|
| `data.py` | loaders and calibration |
| `mech.py` | mechanistic model; exact ODE tables are cached in `artifacts/tables` |
| `ml.py` | ML models |
| `run.py` | runs the study |
| `results/` | per-fruit scores, fitted parameters, freeze record, deviations |
