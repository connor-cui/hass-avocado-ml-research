# Regular-timing (semi-Markov) Arrhenius model of Hass ripening vs strong baselines (exploratory)

> **Errata (2 Dec 2026, after independent review).** The code is correct: the hazards, transitions, forward algorithm, Arrhenius sign and forecast indexing were checked, and a Monte Carlo simulation matches the forward algorithm. No leakage was found, and every number recomputes. The claims below are narrowed.
>
> 1. **Only the 20 °C → 10 °C split passes the preregistered criterion, and the reason is not per-fruit forecasting.**
>    - Each stage is rounded up to at least one day, so T5 carries about 2 days of lag that do not scale with temperature. The model's effective 10/20 °C ratio is therefore 2.26, close to the observed 2.33.
>    - A median baseline using the prior-implied ratio 2.63 still loses (MAE 3.40).
>    - The model's population forecast alone, which ignores days 0–3, scores 2.10. Per-fruit filtering adds only −0.16 [−0.34, 0.01] days.
>    - Corrected claim: **a temperature-transfer curve with a fixed lag beats the scaled-median baseline from 20 °C to 10 °C.**
> 2. **10 °C → 20 °C does not meet the criterion.**
>    - Even excluding failures, the interval [−0.45, −0.19] does not lie wholly beyond −0.25.
>    - Scoring the failures as 10-day or 20-day errors makes the difference −0.17 [−0.39, 0.09] or −0.02 [−0.38, 0.49].
>    - Ea is not "at the prior" in this split: it is 56.9 kJ/mol, set where the priors on b and Ea balance (one temperature identifies only b + Ea·c). The result therefore depends on the priors and on Tref.
>    - A median baseline using the model's own implied ratio (2.28) would score 0.26, better than the model.
> 3. **Failures were undercounted.**
>    - 15 of 478 fruit (3%) jump from stage 2 to stage 4 in one day, which this model cannot represent: 8 at 20 °C and 7 at room temperature.
>    - `comparison.json` silently excluded the 2 failing V2b test fruit and the 2 failing V3 test fruit.
>    - Days-left silently dropped 49 forecasts. On rows both methods scored it is 1.48 vs 1.17, so the conclusion holds.
>    - The log scores include the failures at the 1e-12 floor. V2b is −0.61 without them, not −1.15, and V3 is −0.66, not −0.77.
> 4. **The frailty reading is an artefact, and "where the value lies" is wrong.**
>    - Stage durations are strongly negatively correlated. At 20 °C the sum of stage variances is 3.04 against a T5 variance of 0.29; at 10 °C 13.4 vs 7.2; at room temperature 2.87 vs 0.57. Fruit that are slow in one stage catch up later.
>    - Independent gamma stages cannot represent this: the model's T5 SD from day 0 at 20 °C is 1.87, against 0.56 observed. That is why its intervals cover 97–98%.
>    - Frailty can only add positive correlation, so it collapses to about 0. That says nothing about how different fruit are.
>    - Per-fruit filtering *does* matter in V1 and V2b. Forecasting from day 0 only gives 1.81 and 1.17, against 0.86 and 0.59 using days 0–3.
>    - In V1, room-temperature fruit (18.7 °C, median T5 = 8) ripened *faster* than 20 °C fruit (median 9). Arrhenius predicts slower (population forecast 9.9), so V1's score comes from filtering, not from the temperature law.
> 5. **Minor issues.**
>    - The pre-fit clarifications were added about 1 minute after the hash (before any result), so they are not covered by it. `hsmm.py` and `run.py` were not hashed.
>    - `comparison.json` was produced by an inline script with an unrecorded seed.
>    - No optimiser convergence record was kept.
>    - The run used system Python with the `.venv` packages.
>
> **Hypotheses this raises (not tested):**
> - **(a)** Ripening time to end of shelf life behaves like a temperature-independent lag plus an Arrhenius-scaled part. This would explain why pure Arrhenius ratios overshoot.
> - **(b)** Stage durations compensate one another (negative correlation), so total ripening time is far more regular than its parts. A correlated-stage or cumulative-progress model is the indicated structure. Both need a preregistered test on new data.

**Extends**
- *Xavier et al. 2024*: same data. This study adds probabilistic per-fruit shelf-life forecasts.
- *`model/hass_multistate`*: its independent review showed the memoryless Markov model is far too random. Stage durations have a coefficient of variation (CV) of 0.26–0.50 and end-of-shelf-life day a CV of 0.06–0.13, against 1 for a memoryless process. That model was also beaten by trivial baselines.

**Status: exploratory.** The labels were already analysed. The protocol ([protocol.json](protocol.json)) was hashed before fitting, and the exact hashed text is archived in `protocol_as_hashed.json`. It fixes the success criterion in advance: *the model is useful only if it beats the strongest baseline in a split.*

## Model

- Stages 1–4 last D_k days, with D_k following a gamma distribution rounded up to whole days.
- The mean duration is m_k = u_i·exp(b_k + Ea/R·(1/T − 1/293.15)), where:
  - Ea is a single activation energy shared by all stages;
  - u_i is a lognormal per-fruit time-scale frailty.
- Stage 5 is absorbing.
- The likelihood is computed exactly by the forward algorithm on (stage, days in stage).
- Parameters are fitted by MAP, and forecasts come from each fruit's labels on days 0–3.

## Results: end-of-shelf-life (T5) error in days

Paired comparison with the strongest baseline in each split; 95% fruit-bootstrap intervals; preregistered margin 0.25 day.

| Split | Fruit | Semi-Markov | Strongest baseline | Model − baseline | 80% coverage (median width) |
|---|---:|---:|---|---|---|
| Train 20 °C → test 10 °C | 155 | **1.94** | 4.34 (median × frozen 2.79) | **−2.39 [−2.76, −2.02]** | 0.97 (11 d) |
| Train 10 °C → test 20 °C | 125 | **0.59** | 0.91 (median ÷ 2.79) | −0.32 [−0.45, −0.19] | 0.98 (4 d) |
| Train 10 + 20 °C → room | 128 | 0.86 | **0.80** (20 °C median) | +0.05 [−0.11, 0.21] | 0.98 (4 d) |
| Fruit-grouped CV within temperature | 408 | 1.25 | **1.01** (per-temperature median) | +0.24 [0.16, 0.32] | 0.98 (4 d) |

Other results:

| Result | Value |
|---|---|
| Days left (cross-validation): semi-Markov | 1.49 overall (10 °C 1.91, 20 °C 0.81, room 0.89) |
| Days left (cross-validation): stage-and-day lookup | **1.16** (1.71 / 0.23 / 0.49) |
| Log score per later observation (higher is better) | −0.60 (room), −0.75 (20 °C → 10 °C), −1.15 (10 °C → 20 °C), −0.77 (CV) |
| Ea, two training temperatures | 69–72 kJ/mol |
| Ea, one training temperature | stays at the prior, 66.7 kJ/mol |
| Frailty SD | about 0.02 |
| Model failures | 2 fruit (4 forecasts) whose labels jump from stage 2 straight to stage 4; the model requires at least one day per stage and cannot represent this |

## Reading

**By the preregistered criterion, this is the first per-fruit model in the project that beats the strongest baseline.**
- It wins in both cross-temperature splits: clearly from 20 °C to 10 °C, and from 10 °C to 20 °C beyond the margin at the point estimate.
- At a *known* temperature, a simple median is still as good or better, and the stage-and-day lookup beats it for days left.

**Where the value lies.** In this batch, the gain comes from modelling timing stage by stage with a temperature law when forecasting at a new temperature, not from per-fruit personalisation (frailty is about 0).

**Calibration.** It is much better than the Markov model (median interval width 4 days rather than 10–30), but intervals are still conservative.

## Limits

- One harvest; visual labels.
- Two training temperatures, or one with a prior, so the Arrhenius form itself is untested.
- MAP only: no posterior uncertainty on the parameters.
- The cross-temperature gain over the median baseline partly reflects the baseline's ratio choice (2.79 versus the model's implied value of about 2.6).
- Not yet independently reviewed.

## Files

| File | Contents |
|---|---|
| `hsmm.py` | the model |
| `run.py` | the study runner |
| `results/` | `scores.csv`, `baselines.csv`, `days_left.csv`, `fits.json`, `comparison.json` |
