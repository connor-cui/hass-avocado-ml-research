# Micro-Tom Phase 7 diagnostics summary (development data only)

AI-written (Claude), 2026-12-13, under the student's overnight instruction. This file holds development data only:
no test-cluster names, values or outcomes (protocol v1.0 section 13.2). It is the only input the repair research gets.

## Set-up in one paragraph

The model is a five-state mechanistic model of postharvest fruit ethylene, after Gwanpua, Qian & East (2018):
- states: climacteric capacity -> endogenous ethylene -> enzyme activation, with autocatalysis;
- shared parameters: Vmax, kclim_ref and Km_clim; kdiff is fixed at 15 d^-1 at 25 C, and an Arrhenius term is
  borrowed for temperature;
- per series: an initial climacteric fraction f0;
- per lab x unit basis: a log scale factor.

It is fitted on log(y + c) with a Gaussian error and priors centred on a parent cultivar (Ailsa Craig).

Task: cold-start forecasting of a new lab's whole ethylene time course from start stage and storage temperature
only. f0 comes from the training labs' pooled gap logit f0 - logit f*(T), and the lab scale is 1. The score is the
shape score: the RMSE of centred log(y + c), averaged per series, then per lab. The comparator is a SITAR-type
shape-invariant spline (df 5) on an Arrhenius 25 C-equivalent time axis, with its shift taken from the training
labs' start-stage group.

Data: 9 development series from 4 labs (clusters), all from digitised published figures.
- 7 scored series, all harvested mature green, at 20-26 C or unstated temperature; 2-20 points each, 4-20 days.
- 2 fit-only series: one immature-green and one breaker.
- Three LOLO folds score held-out series: P04 (4 series), P05 (2 series), P09 (1 series).

## Headline (protocol section 10 rule)

| Fold | model shape | SITAR shape | naive flat curve | d = model - SITAR |
|---|---|---|---|---|
| P04 | 0.897 | 0.877 | 0.732 | +0.020 |
| P05 | 1.337 | 1.056 | 0.942 | +0.281 |
| P09 | 0.606 | 0.344 | 0.976 | +0.262 |

- The model package loses to the comparator in every fold.
- In two of three folds, a flat line beats both forecasts.
- Warm start (first 2 points known) does not help the model: shape 1.08 vs 0.97 cold.
- Every fold fit passes the acceptance rules: convergence, no parameter at a bound, f0 above the threshold, and
  6-98 of 100 starts within 0.1 NLL.

## Failure pattern (mechanistic cold forecasts, 7 held-out series x the temperature grid)

1. **Forecast curves are too broad and too flat.** The mean residual (observed minus forecast log rate) against time
   from the observed peak forms a clear hump:

   | time from observed peak (d) | ≤ -6 | -6 to -3 | -3 to -1 | -1 to 1 | 1 to 3 | 3 to 6 | > 6 |
   |---|---|---|---|---|---|---|---|
   | mean residual | -0.43 | +0.15 | +0.69 | +0.87 | +0.71 | -0.43 | -1.81 |

   - Observed climacteric peaks are sharper, with higher contrast, than the model can make.
   - The model over-predicts both tails, especially the late post-peak tail.
   - In the full-development fit, the fitted curves visibly underpeak the sharpest series even when fitted directly.
     The log-scale residual SD is sigma = 0.74, against about 0.3 expected from digitisation.
2. **Timing is about 45 % of the error.** Allowing the best time shift (±6 d) cuts the mean shape score from 0.96 to
   0.53, so the timing part is 0.43 and the form part 0.53.
   - Signed peak-day errors (25 C-equivalent days) are lab-dependent and large: +2 to +5 d (forecast late) for the
     P04 series, and -3.9 to -4.7 d (forecast early) for the P05 and P09 series.
   - The comparator has the same timing errors, so timing alone does not explain why the model loses. The form
     part does.
3. **Cold-start f0 heterogeneity.** The training gaps (logit f0 - logit f*(T)) within the mature-green group range
   from 0.02 to 2.49 (mean 0.45, SD 0.80, n = 14 fold-fits), so one series dominates the pooled mean. "Mature
   green" therefore covers very different physiological starting points.
4. **Residuals are strongly autocorrelated**: lag-1 ACF 0.6-0.9 for the long series. The misfit is structural, not
   noise.
5. **Calibration.** The parameter-bootstrap predictive intervals under-cover: 50 % interval 0.59, 90 % interval 0.76.
   - The PIT histogram piles up at the top bin (20 of 78 points above the 90th percentile). Observed peaks lie
     above the predictive distribution.
6. **Post-peak decline.** Observed post-peak decline is faster than forecast for most series (log-scale post-peak
   slope error positive for 6 of 7 series: +0.01 to +0.58 per day, median +0.13).
   - The trigger, declared before any fit, for adding a post-peak capacity-loss term (V3: same sign in every fold and pooled
     mean > 2 SE) is NOT met, because absolute residuals carry lab-level offsets of opposite signs.
7. **No take-off failures**: every forecast rises.
8. **Units.** 3 of 9 series have unresolved units (printed axis numbers used; offset c = 1 % of the maximum).
   These include the two series in fold P05, the worst fold.

## Questions for the repair research

Which known causes, and which published fixes, match this pattern?
- Mechanistic climacteric/ethylene ODE models whose fitted peaks come out too broad compared with data: for example,
  missing system-2 autocatalytic gain, saturating vs Hill-type feedback, diffusion/internal-concentration time
  constants, or loss of ACC oxidase/synthase activity after the peak.
- Cold-start prediction of ripening onset across labs and harvest maturities: how studies handle the variable
  physiological age within one nominal stage, for example with chlorophyll-fluorescence or colour covariates, or
  with mixed-effects onset times.
- Whether shape-invariant spline models (SITAR) are known to beat mechanistic models on sparse, digitised growth
  curves, and how fair comparisons are usually set up.

Limits on any fix:
- Fixes must keep the five-state architecture unless a demonstrated need is shown (project rules).
- Variants declared before any fit (hash-locked protocol) are V1 (free kdiff), V2 (stage group plus a temperature covariate on f0), V3 (post-peak
  capacity loss, only if triggered) and V4 (lab-scale prior SD 0.3). Anything else is exploratory and is never
  tested as the verdict.

## Addendum (2026-12-13, after the repair research): time-aligned residuals

The research report warned that part of the residual hump against time from the observed peak could come from
the ±4-6 d timing errors alone. Each cold forecast was shifted in time to its best shape score (shift range ±6 d,
step 0.1 d; `diagnostics_lolo_primary_mt_timing.csv`, `_aligned.csv`), and the residuals were recomputed.

- Before the peak, the hump disappears after alignment (mean residual -0.08, -0.02, +0.05 in the bins up to 1 d
  before the peak, against -0.43, +0.15, +0.69 unaligned). So the "too broad before the peak" pattern was timing.
- After the peak, it remains: mean residual -0.62 at 3-6 d and -1.29 beyond 6 d after the observed peak (+0.23 at
  the peak). Within series, C018a, C117, C106a and C111 fall about 1 log unit faster than the aligned forecast
  after the peak, while C064b (P05) declines more slowly than it.
- So the post-peak shortfall is real but **lab-dependent in sign**: one shared peak form cannot follow both the
  slow P05 decline and the fast declines elsewhere. This is consistent with E1 (capacity loss) being rejected by
  the training data in two folds and hurting the third.
- Best shifts: C020 -2.6 d, C111 +4.1, C018a -3.4, C117 -0.3, C064a +5.0, C064b +6.0 (at the search edge),
  C106a -0.1. Timing is 0.43 of the 0.96 mean shape score; form is 0.53.
- Coverage is unchanged: 0.59 (50 %) and 0.76 (90 %).

## Addendum 2: timing-removed form scores, model vs SITAR (`scripts/micro_tom/form_compare_mt.py`)

Each cold forecast (model and SITAR) is shifted to its best shape score, and the remainder (form) is compared. The
refitted SITAR reproduces the stored cold scores exactly (max difference 0). Lab means:

| Lab | model total | SITAR total | model form (±6 d / ±10 d) | SITAR form (±6 d / ±10 d) |
|---|---|---|---|---|
| P04 | 0.868 | 0.827 | 0.425 / 0.333 | 0.390 / 0.325 |
| P05 | 1.337 | 1.056 | 0.706 / 0.690 | 0.800 / 0.715 |
| P09 | 0.606 | 0.344 | 0.606 / 0.606 | 0.344 / 0.344 |

- **P04 and P05: the model's peak form ties or beats SITAR's once timing is removed.** The loss in P05 is onset
  timing. Both forecasts peak too early for C064a/b (best shifts +5 to +9 d), and the model pays more for the same
  timing error because its forecast is more peaked: a sharper but mistimed curve is penalised twice (the "double
  penalty" in the repair report).
- **P09: the loss is form, not timing** (best shift 0 for both). It rests on one 5-point series (C106a, 20 C,
  28 d), whose peak is narrower than the model's cold forecast.
- With ±6 d, C064b's shifts sit at the edge; with ±10 d, C111's do (a 4-point series whose shape is uninformative).
- Mean over labs (±10 d): form 0.543 vs 0.461; total 0.937 vs 0.742. Of the 0.195 gap, about 0.08 is form (all of
  it P09) and about 0.11 is timing (P04 and P05).
- **Reading (development only, 7 series, 4 labs):** the transferred mechanism's shape is roughly competitive with
  a data-driven template; what fails is the cold-start onset for a new lab. The onset depends on harvest maturity
  within "mature green", which the source papers do not report (repair report, section on onset timing).

Figure: `results/micro_tom_fit/fig_cold_lolo_primary_mt.png` (held-out cold forecasts, centred log scale). It shows:
- in P05 the SITAR template has two humps, a biologically implausible spline wiggle (critique B noted that only 2 of
  its 4 starts agree). Its second hump happens to fall near C064a/b's late peak, so SITAR scores better there than
  its form would suggest;
- in P05 both forecasts peak about 5-6 d before the data;
- for C106a (P09) the SITAR template follows the measured narrow peak, while the model's peak is broader and lower.
