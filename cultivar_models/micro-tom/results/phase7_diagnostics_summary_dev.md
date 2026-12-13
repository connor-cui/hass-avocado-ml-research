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

## Addendum (2026-12-13, after the repair research): time-aligned residuals (corrected after critique C)

The research report warned that part of the residual hump against time from the observed peak could come from
the ±4-6 d timing errors alone. Each cold forecast was shifted in time to its best shape score (±6 d, step 0.1 d;
`diagnostics_lolo_primary_mt_timing.csv`, `_aligned.csv`), and the residuals were recomputed, **centred per
series** as the shape score is. (A first version of this addendum used uncentred residuals; its post-peak
"shortfall" came from level offsets and which series fill each bin. Critique C caught it, and it is withdrawn.)

| Time from observed peak | ≤ -6 d | -6..-3 | -3..-1 | -1..1 | 1..3 | 3..6 | > 6 d |
|---|---|---|---|---|---|---|---|
| unaligned, centred (all grid rows) | -1.29 | -0.05 | +0.77 | +1.08 | +0.77 | -0.10 | -0.42 |
| aligned, centred (middle grid row) | -0.74 | -0.02 | +0.30 | +0.59 | +0.24 | -0.11 | +0.15 |

- Removing timing halves the hump but does not remove it: even at its best shift, the forecast is too flat
  (observed peak above it, far pre-peak values below it).
- Measured from each series' own aligned peak residual, the observed decline after the peak is faster than the
  forecast's in 6 of 7 series (critique C's count); C020 is the exception. Per-series bin means are small and noisy.
- So the timing-free form error is "peak too flat on both sides", more before than after the peak. This is the
  symmetric-width limit of the Gwanpua form described in the repair report, not a decline-only asymmetry, which
  fits E1 (decline-only capacity loss) not helping.
- Best shifts: C020 -2.6 d, C111 +4.1, C018a -3.4, C117 -0.3, C064a +5.0, C064b +6.0 (at the search edge),
  C106a -0.1. Timing is 0.43 of the 0.96 mean series shape score; form is 0.53 (both depend on the shift range).
- Coverage is unchanged: 0.59 (50 %) and 0.76 (90 %).

## Addendum 2: timing-removed form scores, model vs SITAR (`scripts/micro_tom/form_compare_mt.py`)

Each cold forecast (model and SITAR) is shifted to its best shape score, and the remainder (form) is compared. The
refitted SITAR reproduces the stored cold scores exactly (max difference 0). Lab means of series scores at the
middle grid temperature (not the official grid-weighted lab scores; those are in `phase7_dev_results.md`). The
shifts are tuned on the scored points themselves, so the form scores are optimistic for both forecasts:

> **Corrected 2026-12-13 (critique E1):** the first version held SITAR's forecast flat before t = 0 when it was
> shifted later, although its template is defined there. SITAR is now evaluated on its own axis. The model keeps
> the t = 0 fill (its ODE starts at t = 0), which handicaps it for later shifts; see the oracle-f0 analysis in
> `phase7_dev_results.md` for the fill-free model comparison. The first-version numbers (P05 SITAR form 0.800 /
> 0.715) are superseded.

| Lab | model total | SITAR total | model form (±6 d / ±10 d) | SITAR form (±6 d / ±10 d) |
|---|---|---|---|---|
| P04 | 0.868 | 0.827 | 0.437 / 0.333 | 0.424 / 0.325 |
| P05 | 1.337 | 1.056 | 0.704 / 0.685 | 0.618 / 0.488 |
| P09 | 0.606 | 0.344 | 0.606 / 0.606 | 0.262 / 0.262 |
| mean over labs | 0.937 | 0.742 | 0.582 / 0.541 | 0.435 / 0.358 |

- **P04:** once each forecast is shifted to its best time, the model's form score equals SITAR's (0.33 vs 0.33 with
  ±10 d). Timing is 62 % of the model's P04 score with ±10 d and 50 % with ±6 d.
- **P05:** both forecasts peak 5-9 d too early for C064a/b. With timing removed, SITAR's form is better (0.49 vs
  0.69), though the model's number carries the t = 0 fill handicap. With the fill-free oracle f0 the model scores
  0.38 against SITAR's 0.49 (`phase7_dev_results.md`), so P05 cannot be read either way from this table.
- **P09:** the model's loss is form (best shift about 0): its cold peak is broader than C106a's narrow peak (one
  5-point series, 20 C, 28 d).
- With ±6 d, the shifts for C064b, C111 (model) and C064a (SITAR) sit at the edge; with ±10 d, C111's do (a 4-point
  series whose shape is uninformative). Addendum 1's best shifts (C111 +4.1, C064a +5.0) predate the fill fix; this
  table's file gives +6.0 and +5.5.
- **Reading (development only, 7 scored series from 3 held-out labs):** onset timing is most of the model's loss
  in P04, P09's loss is form, and P05 is unresolved. This does not show that the transferred shape is as good as a
  data-driven template. The onset depends on harvest maturity within "mature green", which the source papers do
  not report.

Figure: `results/micro_tom_fit/fig_cold_lolo_primary_mt.png` (held-out cold forecasts, centred log scale). It shows:
- in P05 the SITAR template has two humps, a biologically implausible spline wiggle (critique B noted that only 2 of
  its 4 starts agree). Its second hump happens to fall near C064a/b's late peak, so SITAR scores better there than
  its form would suggest;
- in P05 both forecasts peak before the data: the model about 5-6 d and SITAR 8-9 d early (oracle file);
- for C106a (P09) the SITAR template follows the measured narrow peak, while the model's peak is broader and lower.
