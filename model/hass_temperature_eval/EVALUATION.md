# Comprehensive evaluation of the temperature factor (10 Dec 2026)

AI-written (Claude). This is descriptive and post hoc: every data set here has already been seen. The numbers come
from `eval_all.py`, with outputs in `results/metrics.json`, `results/points.csv` and `results/summary.txt`.

## What was measured

- **The data.** 19 ripening-time ratios from four data sets:
  - Xavier 2024 (training harvest, 2 ratios);
  - Erickson 1964 (8);
  - Hopkirk 1994 (3);
  - Nthai 2017 (6).

  Each ratio is days to ripe at T divided by days to ripe at the reference temperature (20 or 21 °C).
- **The flagged points.** 9 points are marked as known problems: abnormal ripening at 30 °C and above, the 1964 data's
  21-27 °C sampling artefact, the Nthai late batch (a duplicated row), and the two Xavier training points. The
  "clean" set is the other 10.
- **The forecasters compared:**

  | Forecaster | What it is |
  |---|---|
  | factor | the frozen mechanism (the headline) |
  | Q10 = 2 | textbook rule |
  | FIT-T3 | Arrhenius rule fitted on Xavier |
  | BLIND | ignores temperature |
  | ORACLE-Q10 | one Q10 fitted on all 19 points (in-sample) |
  | ORACLE-Q10-per-set | one Q10 per data set (in-sample) |

- **The metrics** (on the log ratio):
  - **Error size:** MAE, RMSE, median and maximum error.
  - **Bias:** signed bias, and the share of observations above the prediction.
  - **Hit rate:** share within 10% and within 25%.
  - **Explained variation:** R² against "no temperature effect".
  - **Agreement:** Pearson r, Spearman ρ, and the calibration slope and intercept.
  - **Uncertainty (factor only):** 90% interval coverage, width, interval score, CRPS and PIT.
  - **Head-to-head:** bootstrap CIs of the paired error differences, win counts, sign tests.
  - **Implied sensitivity:** the implied Q10 of each observation and of the model.
  - **Subgroups:** cold vs warm side, with vs without cold storage, and each data set separately.
  - **Ethylene-forecast side:** the Study 3m scorecard.

## Headline numbers

| Subset | n | Factor MAE (log) | Q10 = 2 | FIT-T3 | Blind | Factor 90% coverage | Calibration slope |
|---|---|---|---|---|---|---|---|
| All points | 19 | 0.221 | 0.308 | 0.311 | 0.355 | 0.53 | 0.72 ± 0.12 |
| Clean points | 10 | **0.099** | 0.160 | 0.117 | 0.472 | **0.90** | **0.94 ± 0.08** |
| Clean, cold side | 7 | 0.090 | 0.166 | **0.078** | 0.603 | 1.00 | 0.86 ± 0.12 |
| Clean, warm side | 3 | 0.121 | 0.147 | 0.209 | 0.167 | 0.67 | — (n = 3) |
| Clean, no cold storage | 4 | **0.059** | 0.170 | 0.074 | 0.675 | 1.00 | 0.96 ± 0.11 |
| Clean, after cold storage | 6 | 0.126 | 0.153 | 0.146 | 0.336 | 0.83 | 1.12 ± 0.17 |

An MAE of 0.10 on the log scale means a typical miss of about 10% in the ripening-time ratio.

## What the metrics mean

1. **On clean data the factor is accurate and well calibrated.**
   - All 10 clean points are within 25%, and half are within 10%.
   - R² is 0.96, the slope is 0.94 ± 0.08 (1 = perfect), the 90% intervals cover 9 of 10, and CRPS is 0.076.
   - It beats temperature-blind clearly (9/10 wins, sign-test p = 0.02).
   - It beats Q10 = 2 (difference −0.06, bootstrap CI −0.12 to −0.01).
   - It ties the Arrhenius rule fitted on Xavier (−0.02, CI −0.07 to +0.03). In-sample oracle Q10s fitted across all
     19 points do worse, because the flagged points distort them.
2. **On all points it is much worse,** and the damage comes from the flagged points (next section): MAE 0.22,
   coverage 0.53, PIT extremes 47%, slope 0.72.
3. **Its intervals are honest only when the model's structure is right.** Where the structure is wrong (heat, odd
   batches), the true value falls far outside: PIT is 0.95 on Hopkirk and extreme on half the Erickson points.

## What is going wrong, ranked by size of effect

1. **There is no heat suppression above about 28-30 °C. (Largest errors.)**
   - At 30-33 °C real fruit ripen slowly or abnormally (observed ratios 1.07-1.18). The model keeps speeding up
     (0.64-0.68).
   - Log errors are about 0.5-0.6, by far the biggest of any points.
   - This is a known, declared limitation. The P1b and Add-on T results showed the same for ethylene.
2. **After cold storage, the model under-reacts to temperature.**
   - Clean points after a cold hold: bias +0.09, model implied Q10 1.87 against observed 2.19.
   - Mechanism: during the 28-d hold at 5.5 °C, 13-23% of the model's parameter draws ripen fully. That squeezes the
     predicted differences between ripening temperatures (Nthai's interval ends sit exactly at 1.0).
   - Real fruit after cold storage still show strong temperature sensitivity. The model probably ripens too much
     during cold storage, or treats storage history too simply.
3. **On the cold side it is slightly too weak.**
   - Observed implied Q10 is 2.62; the model's is 2.26 (bias +0.044).
   - The steeper fitted rule (FIT-T3) is slightly better there: 0.078 vs 0.090, though not significantly.
4. **Temperature sensitivity really varies between data sets.**
   - Implied Q10 per data set (all points): Xavier 2.46, Nthai 1.90, Erickson 1.50, Hopkirk 1.17. Clean points still
     span about 1.8 to 3.1.
   - The model's interval covers only parameter uncertainty from one New Zealand calibration batch. It has no term for
     batch, orchard, maturity or protocol differences. That is why coverage collapses outside the clean set.
5. **The warm side is unresolved.** With n = 3 clean points, every forecaster's error is about 0.06-0.21 and they
   cannot be ranked. Hopkirk says the model is too fast and Nthai says it is about right or too slow.
6. **Fluctuating room temperature.** Xavier's room-temperature fruit (mean 18.7 °C) ripened exactly like its 20 °C fruit
   (ratio 1.00). The model predicted 1.10. Averaging the temperature may be the wrong treatment for fluctuating storage.
7. **Some damage comes from the data, not the model:** the 1964 sampling artefact, the Nthai duplicated rows, and
   AI-digitised values not yet hand-checked.

## The ethylene-forecast side (Study 3m, for context)

Mean 90% interval score; lower is better.

| Forecaster | Mean 90% interval score | 90% coverage | CRPS |
|---|---|---|---|
| Published parameters + recalibrated intervals | **4.24** | 0.92 | — |
| GP + recalibrated intervals | 4.36 | 0.95 | — |
| 50/50 blend (GP + mechanism) | 4.01 (barrel mean) | 0.92 | — |
| Shared refit + recalibrated intervals | 4.55 | 0.88 | — |
| Hierarchical (unconverged) | 4.96 | 0.90 | 0.98 |
| Laplace | 5.45 | 0.81 | 0.79 |

No ethylene forecaster is distinguishable from another with 10 barrels: the equivalence margins are about 20-50%.

## What this implies for the next steps

- **Storage history.** Make ripening progress during cold storage more realistic (problem 2).
- **Heat suppression.** Add a heat-suppression term for ripening and softening above about 28 °C (problem 1). It must
  be tested on data it was not fitted on.
- **Between-batch uncertainty.** Add a between-batch or between-data-set variance term to the temperature sensitivity, so
  the intervals reflect real variation. A hierarchical or meta-analytic temperature-sensitivity model can do this
  (problem 4).
- **Testing.** Evaluate any refinement leave-one-data-set-out across the four data sets, because no untouched data
  remain.

## Addendum (10 Dec, after pass-5 research): failure 2 re-diagnosed

`diag_hold.py` → `results/diag_hold.json` is a model-only diagnostic. It shows that with the central parameters the
model barely ripens during the cold hold:
- climacteric fraction 0.240 → 0.241;
- firmness 64.3 → 62.9 N after 10 d at 6 °C, and → 59.4 N after 28 d at 5.5 °C.

Only the tail of the parameter draws ripens in storage: 0% of draws for the 10-d hold and 12.5% for the 28-d hold.
These draws are independent marginals of Table 2, which ignores the parameter correlations that the original freeze
also ignored.

So failure 2 ("under-reacts after cold storage", implied Q10 1.87 vs 2.19) is **mostly a confound, not a storage
effect.** The after-storage points include the warm 25 °C ratios, where the model's implied Q10 is naturally lower
(about 1.6). The no-storage clean points are all on the cold side. The observed post-storage Q10 (2.19) is close to the
no-storage value (2.40), which matches the literature: storage does not change Q10.

What remains is failure 3: **cold-side sensitivity a little too weak**. Observed cold-side Q10 is about 2.2-3.1; the
model's is 2.0-2.3. The gap is larger after storage (Hopkirk 15 °C: 2.95 vs 2.26), and the draws that ripen in
storage widen the intervals.

The heat "failure" (failure 1) is also re-read (`research_notes/.../heat_suppression.md`). The model matches Eaks
1978's average ripening rate at 30 °C. The 1.07-1.18 ratios in Erickson and Hopkirk measure whether the WHOLE sample
ripened properly, which is a different endpoint (uneven ripening and flesh damage). The honest response is a declared
validity range (≤ about 27 °C), not a heat term fitted to that endpoint.

## Correction (11 Dec, after audit A — `audit_refine_A.md`) and refinement part A results

**The 10 Dec addendum's storage conclusion was wrong.** It compared the mixed after-storage Q10 with a cold-only
no-storage Q10, which repeats the same warm/cold confound it set out to remove. Split by side:

| Clean points | Observed Q10 (median) | Model Q10 | Mean log error |
|---|---|---|---|
| Cold side, no storage (Erickson) | 2.40 | 2.38 | −0.02 |
| Cold side, after storage (Hopkirk 15 °C; Nthai early/mid 16 °C) | 2.95 | 2.04 | +0.13 |

So the after-storage gap *widens* when side is controlled, and failures 2 and 3 are the same failure. Storage and data
set cannot be separated here: Erickson is the only no-storage set, and there are no warm no-storage clean points. The
honest summary is "undetermined, three cold after-storage points".

Other fixes:
- The clean-point Q10 ranges are 1.81-3.10 observed and 2.04-2.84 model on the cold side (1.14-3.10 overall).
- The warm-side drop is a property of the mechanism, not "natural".
- "Storage does not change Q10" has no opened source; read it as a hypothesis.
- `diag_hold` ran chamber 0.0 only: 12.5% of draws ripe at transfer in the 28-d hold. The earlier 13-23% figure is the
  union over both chambers.

**Refinement part A** (`protocol_refine.json`, frozen `e0ead98` before results `d993e49`; exploratory, all data seen):

| Model | Macro MAE | Erickson | Hopkirk | Nthai | Coverage 90% | IS90 |
|---|---|---|---|---|---|---|
| M0 frozen factor | **0.110** | **0.059** | **0.166** | 0.106 | 0.90 | 0.70 |
| M1 hierarchical sensitivity | 0.113 | 0.063 | 0.166 | 0.112 | 0.80 | 0.56 |
| M2 equal-weight rule average | 0.127 | 0.076 | 0.211 | **0.093** | – | – |
| M3 thermal time (Tb ≈ 4 °C) | 0.121 | 0.067 | 0.185 | 0.112 | – | – |

- **Point forecasts.** Every candidate is "NO WORSE" by the frozen rule, but M1 and M3 are worse than the frozen
  factor in all 3 folds, and M2 in 2 of 3. The frozen factor has the lowest fold error in 8 of 9 comparisons.
- **M1's interval-score gain is fragile.**
  - One point (Hopkirk 25 °C, missed by both models) accounts for −1.41 of the −1.38 total difference. Without it, IS90 is
    0.552 vs 0.556, and the point-by-point split is 5-5.
  - Coverage falls from 0.90 to 0.80 and CRPS ties (0.074 vs 0.076).
  - M1 replaces the mechanism's parameter uncertainty with a prior-driven between-set term: τ is not identified from
    3 groups (coverage 0.80 at prior scale 0.15, 1.00 at 0.5). Its interval also does not narrow near the reference
    temperature.
  - Not adopted on this evidence.
- **Post hoc design choices.** The clean flags, the candidate list and M1's priors were all chosen after seeing where the
  frozen factor failed. `run_lodo_sens.py` was written after the main results and is not hashed.

**Blind holdout 3** (`model/hass_blind_holdout3/`, scored once) then tested the same lab's unseen 1992 season. There, the
ripening temperature barely mattered (implied Q10 about 1.0-1.3), so a temperature-blind rule beat every temperature
model. See that folder's README.

## Correction 2 (11 Dec, after audit B — `audit_refine_B.md`)

Audit B re-derived M1 independently with a Metropolis sampler and with importance sampling. Its quantiles match the
code's within Monte Carlo error, and the scoring and M3 fit are also correct. The wording of the conclusions changes:
- **Point error.** The refinements are *indistinguishable* from the frozen factor: macro-MAE gaps are 0.003-0.016, below
  sampling noise of about ±0.03. "NO WORSE" is a frozen-rule label, not non-inferiority; that is not shown.
- **Intervals.** "Hierarchical intervals better" is **withdrawn**.
  - Dropping Hopkirk 25 °C alone turns the gain from −0.138 to +0.003.
  - A τ = 0 version, with no between-data-set term, scores better still (IS90 0.515 vs 0.558; CRPS 0.072 vs 0.074).
  - Any gain comes from the residual-noise term, not the hierarchy.
  - M1's τ prior was set from a Q10 range that included the held-out sets, which is optimistic and was undisclosed until
    now. Coverage fell from 0.9 to 0.8.
- **Storage.** "Failure 2 is mostly a confound" and "storage does not change Q10" are **withdrawn** (see correction 1).
  The joint-draw rerun of `diag_hold` has not been done.
- **Heat.** The endpoint-mismatch explanation and the ≤ 27 °C validity range are **post hoc**. The Eaks ratio is coarse
  and Hopkirk's wording was read at abstract level. Separately, the digitised Erickson values plateau at 21/24/27 °C, and
  30 and 33 °C are identical. This hints that the 21 °C reference is quantised to sampling days, which weakens every
  Erickson ratio. Holdout 3 independently found 25 °C ≥ 20 °C in both Hopkirk seasons, so the plateau may be real; see
  `model/hass_blind_holdout3/README.md`.
- **M0's own interval quirks.**
  - Non-finite draws are dropped (13% at 9 °C), which cuts the slow tail.
  - 18-19% of Nthai draws sit at exactly 1.0.
  - The central value comes from a different run than the pooled draws.
- **M1 code note.** Residual draws are shared across a fold's points. Per-point scores are unaffected; a per-point
  residual is needed before any joint score.
- **M2 and M3 are not the report's ranked methods.** The post-storage base-temperature rule (rank 2) remains untested.
- **Freeze record.** The folder is untracked in the working checkout (branch `ailsa-craig-tomato`), but on `main` the
  protocol and hashes were committed at `e0ead98`, before the results at `d993e49`. `run_lodo_sens.py` was written after
  the main results and is not hashed. Design items in the research report that the protocol dropped (separate Nthai
  groups, a coverage-nearer-90% rule) are recorded here as deviations.

**Most honest summary of part A:** on 10 already-seen clean points from 3 held-out data sets, no simple refinement
measurably changed the frozen factor's point accuracy (about 10% typical error). An extra residual-noise term lowered
the interval score only because of one point. The frozen factor stays.
