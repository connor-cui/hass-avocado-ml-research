# Hidden multi-state Arrhenius model of Hass ripening (exploratory)

> **Errata (2 Dec 2026, after independent review; verified).** The main conclusions below do not hold.
>
> 1. **Trivial baselines beat this model.** All were computed from training data only, with the same scoring.
>    - V1: the *unscaled* 20 °C training median gives T5 MAE **0.80** days on room-temperature fruit, against the model's 1.23.
>    - V3: a per-temperature training median gives **1.00**, against 1.37.
>    - A cross-validated lookup (median remaining days among training fruit at the same temperature, day and stage) gives days-left MAE **1.16** (10 °C 1.71, 20 °C 0.23, room 0.49), against the model's 1.82. That lookup is better than Xavier's image CNN at 20 °C and room temperature, and equal at 10 °C.
>    - Claims 2 and 6 below are withdrawn, and so is the recommendation to add deep learning on the photos: no need for images is demonstrated.
> 2. **The memoryless Markov structure is misspecified.**
>    - Ripening timing within a batch is very regular: T5 varies by a coefficient of variation of only 0.06–0.13 between fruit, and stage durations by 0.26–0.50, against 1 for a memoryless process.
>    - This is why the frailty and label-error terms go to zero (they can only add spread), so claim 4 says nothing about fruit homogeneity.
>    - The semi-Markov reading in claim 5 is supported by these CVs.
> 3. **Claim 3 (per-transition Ea) cannot be tested with V1.** Room temperature (18.7 °C) is too close to 20 °C, and two training temperatures cannot test the Arrhenius form.
> 4. **Claim 1 is a straw man.** The temperature-free model pools 10 °C and 20 °C fruit, while a 20 °C-only median beats every model on room temperature.
> 5. **Reporting and comparison errors.**
>    - The "30 d" interval width for 20 °C → 10 °C covers only 3 of 155 fruit; 152 forecasts reach past the 40-day horizon, so that coverage is vacuous.
>    - The full model was scored with posterior draws but the ablations at MAP, so the V2 comparisons mix inference methods. V2 10 °C → 20 °C ablations were omitted.
>    - Rounding the baseline to whole days changes 1.36 to 0.91.
>    - The primary log score should be per observation (V3: −1.02, not −0.95).
>    - Gwanpua's activation energies are not listed beside the posteriors.
>
> **What survives (exploratory):** within one batch, Hass ripening timing is highly regular, so per-temperature medians and stage-day lookups are strong baselines that any per-fruit model must beat. A semi-Markov or deterministic-timing model is the indicated next structure, and it should be tested against these baselines.

**Extends**
- *Xavier et al. 2024 (Foods 13:1150)*: same data. Their linear days-left rule and image CNNs are replaced here by a probabilistic per-fruit state model with temperature transfer.
- *Gwanpua et al. 2018*: activation energies are estimated per ripening transition on an independent harvest.

**Status: exploratory.** These labels were already analysed in `model/hass_thermal_time`. The protocol ([protocol.json](protocol.json)) was hashed before fitting, and the exact hashed text is archived in `protocol_as_hashed.json`. Clarifications made before fitting are recorded inside the protocol.

## Model

- Each fruit's true stage moves 1→2→3→4→5. The intensity of step k is q_k = u_i·exp(a_k − Ea_k/R·(1/T − 1/293.15)).
- u_i is a lognormal per-fruit frailty.
- A hidden-Markov layer allows labels to be one stage off.
- The likelihood is exact for daily panel data (matrix exponential plus the forward algorithm), and censoring is automatic.
- Fitting is by MAP, then a 24-walker ensemble MCMC for the full model.
- Forecasts come from each fruit's filtered state after days 0–3.

## Results

### Forecasting end of shelf life (T5) and later labels

Each fruit is forecast from its first 4 days. Log score: higher is better; RPS: lower is better.

| Split | Model | Log score | RPS | T5 MAE (days) | 80% interval coverage (width) |
|---|---|---:|---:|---:|---|
| V1: train 10 + 20 °C, test room | full | −0.83 | 0.067 | **1.23** | 1.00 (10.0 d) |
| | shared Ea | **−0.82** | **0.064** | 1.23 | 1.00 (9.5 d) |
| | temperature-free | −1.07 | 0.108 | 3.94 | 0.95 (15.1 d) |
| | scaled-median baseline | — | — | 1.70 | — |
| V2: train 10 °C, test 20 °C | full | −0.93 | 0.067 | **0.83** | 1.00 (9.6 d) |
| | scaled-median baseline | — | — | 1.36 | — |
| V2: train 20 °C, test 10 °C | full | −1.03 | 0.080 | 4.22 | 0.99 (30 d) |
| | no frailty (MAP) | −0.99 | 0.075 | 3.28 | 0.99 (28 d) |
| | scaled-median baseline | — | — | 4.48 | — |
| V3: 5-fold CV grouped by fruit | full | −0.95 | 0.073 | 1.37 | 1.00 (15.5 d) |

### What the comparisons show

1. **Temperature dependence is essential.** Removing it triples the T5 error on the new condition (3.94 vs 1.23 days) and worsens the log score by 0.24.
2. **On the new condition the model beats the best earlier physics baseline** (1.23 vs 1.70 days for the scaled median). From 10 °C to 20 °C it also wins (0.83 vs 1.36). From 20 °C to 10 °C it does not do clearly better (3.3–4.2 vs 4.5).
3. **Per-transition activation energies are not supported out of sample.** The V1 posterior medians differ by transition (107, 26, 73 and 47 kJ/mol, 90% intervals about ±13), but a single shared Ea forecasts as well or slightly better.
4. **Frailty and label error are not needed.** Both estimate to about zero (frailty SD ≈ 0.035; mislabel rate ≈ 0.06%), so the ablations are identical. Every fruit's labels never go backwards.
5. **The uncertainty is badly calibrated, but too wide rather than too narrow.** 80% intervals cover 99–100% of fruit and span 10–30 days. Fruit move through stages much more regularly than the memoryless Markov assumption, so the indicated next model is semi-Markov (for example gamma- or Erlang-distributed time in each stage).
6. **Compared with Xavier et al. 2024 (not like for like).** In within-temperature fruit-grouped cross-validation, the days-left error from labels alone is 1.82 days overall (0.87 at 20 °C, 1.16 at room temperature, 2.37 at 10 °C). Their image CNN reports roughly 0.9 days overall (0.73 / 0.53 / 1.70 in their Table 6). **Labels alone lose to images**, which points to the deep-learning extension that needs the photos.

**Caveats**
- The MCMC split R-hat is about 1.2 for the full-model posteriors, short of the project's 1.05 standard, so the posterior intervals are provisional.
- One harvest.
- An early scoring bug left the T5 interval's upper limit missing (instead of unbounded) when it lay beyond the 40-day horizon, and those fruit were counted as uncovered. Coverage above is recomputed correctly; MAE was unaffected.

## Files

| File | Contents |
|---|---|
| `ms.py` | the model |
| `run.py` | runs all splits and ablations |
| `results/` | `scores.csv`, `fits.json`, `baseline_scaled_median.csv`, `days_left_cv.csv` |
