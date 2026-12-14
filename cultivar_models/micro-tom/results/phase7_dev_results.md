# Micro-Tom Phase 7: development leave-one-lab-out results (development data only)

AI-written (Claude), 2026-12-13, overnight run under the student's instruction. No test-cluster data were read.
The test is locked (`results/micro_tom_test/scoring.lock` absent) until the student approves Phase 8.

## Primary package vs the SITAR comparator (protocol v1.0 section 10)

The margin is m = m_dev = 10 % of the mean comparator lab score = 0.076. d = S_model - S_comp, so positive means the
model is worse. Fold categories follow sections 11.2 and 11.3, with the grid rule for unstated temperatures.

| Fold | held-out series | S_model | S_comp | naive | d | category |
|---|---|---|---|---|---|---|
| P04 | C020, C111, C018a, C117 | 0.897 | 0.877 | 0.732 | +0.020 (d_T +0.011 to +0.112 over the grid) | tie |
| P05 | C064a, C064b | 1.337 | 1.056 | 0.942 | +0.281 | loss |
| P09 | C106a | 0.606 | 0.344 | 0.976 | +0.262 | loss |

- **Decision rule.** Mean gain -0.188 against a required +0.076; 0 of 3 folds improved against 3 of 3 required. Two
  folds are worse than 3 m_dev = 0.228. Exact sign-flip p for "model better" = 1.0 (reported, never decides).
- **Verdict on the primary set:** the package FAILS the development rule. It counts as a verdict only once every
  verdict set (section 12) agrees; those runs are queued (`scripts/micro_tom/run_dev_queue.sh sens_*`).
- **Correction.** The commit message of 028059a says "loses in all 3 folds". Under the protocol's categories P04 is
  a tie. The correct summary is 1 tie, 2 losses, 0 improved. History is not rewritten; this file is the record.
- Mean scores over folds: model 0.947, naive flat curve 0.883, peak-aligned mean curve 0.772, SITAR 0.759.
- Warm start: the model does not beat the comparator (d = -0.048, +0.067, +1.041).
- Fold fits pass the section 8 acceptance checks. In P09, 6 of 100 starts land within 0.1 NLL (minimum 5), a
  marginal pass.

## Variant V2 (stage group plus a linear temperature covariate on the cold-start gap)

The fit is reused from the primary folds (`--reuse-fit`), and only the cold-start rule changes. A base-equivalent
run (`baseeq_mt`) reproduces the official numbers exactly.

| Fold | d (V2 vs SITAR) | primary d |
|---|---|---|
| P04 | +0.109 | +0.020 |
| P05 | +0.320 | +0.281 |
| P09 | +0.468 | +0.262 |

V2 is worse than the package in every fold. It fails the section 10 rule as a variant.

## Variant V4 (lab-scale prior SD 0.3 instead of 0.6; declared before any fit)

Fitted with the base fold optimum as one extra start (`--seed-from lolo_primary_mt`). Every fold fit passes
acceptance (P09: 5 starts within 0.1 NLL, the minimum).

| Fold | S_V4 | S_package | d vs package (m_dev 0.095) | d vs SITAR (m 0.076) |
|---|---|---|---|---|
| P04 | 0.889 | 0.897 | -0.008 tie | +0.012 tie |
| P05 | 0.853 | 1.337 | **-0.483 win** | **-0.203 win** |
| P09 | 0.633 | 0.606 | +0.027 tie | +0.289 loss |

- V4 vs the package: mean gain +0.155 (≥ m_dev), no fold worse than 3 m_dev, but only 1 of 3 folds improved
  (all 3 needed). **V4 does not pass the section 10 rule.** Sign-flip p = 0.375 (x4 for selection = 1.0).
- V4 is the only declared change that turns a development fold into a win over SITAR (P05). With a tighter
  lab-scale prior the fit cannot absorb level differences between labs through the scale. It is a candidate for
  the student's attention, not a result: it failed its rule, and it would enter the test only as a labelled
  secondary if it had passed.

## Variant V1 (kdiff free; declared before any fit)

`run_dev_queue.sh var_V1`, seeded from the primary folds, summarised by `summarise_dev_mt.py`
(`results/micro_tom_fit/summary_V1_mt.json`). The P09 fold took 144 min. A crash orphaned the first copy, which
finished; a duplicate was stopped.

| Fold | V1 vs SITAR d | category | V1 vs package d | category |
|---|---|---|---|---|
| P04 | +0.023 (d(T) +0.007 to +0.154) | tie | +0.003 | tie |
| P05 | +0.310 | loss | +0.029 | tie |
| P09 | +0.280 | loss | +0.018 | tie |

- **V1 fails its rule:** mean gain -0.017 against a required +0.095; 0 of 3 folds improved. Freeing the diffusion
  rate changes the scores by less than 0.03 in every fold. Against SITAR it repeats the package: 1 tie, 2 losses.
- This fits the oracle results: the deficit is onset timing, which kdiff does not address.
- **Fit acceptance:** in P04 and P05, kdiff runs to its upper bound (100.0 and 99.7), so those folds fail the section 8
  bounds check. P09 passes all checks (kdiff 53.5). Convergence and threshold checks pass in all folds. The V1 verdict
  (fails) does not depend on this: even the at-bound fits change scores by less than 0.03.

## Verdict sets (section 12), package vs SITAR

Computed with `scripts/micro_tom/summarise_dev_mt.py` (m = 0.076 in every set so far).

| Set | P04 d (category) | P05 d | P09 d | Rule | Same claim-page row and categories as primary? |
|---|---|---|---|---|---|
| primary | +0.020 (tie) | +0.281 (loss) | +0.262 (loss) | fails | — |
| temperature grid uniform 18-26 C | +0.046 (tie; d(T) -0.008 to +0.242) | +0.281 (loss) | +0.262 (loss) | fails | yes |
| sens_sd0 (protocol section 12 set) | +0.019 (tie; d(T) +0.008 to +0.104) | +0.271 (loss) | +0.246 (loss) | fails | yes |
| sens_kd10 (kdiff(25 C) fixed at 10) | +0.017 (tie; d(T) +0.005 to +0.100) | +0.269 (loss) | +0.289 (loss; P09 fit fails the convergence check) | fails | yes |

The grid set changes only the folds with unstated temperatures (P04); every fold fit passes acceptance. sens_sd0
(`summary_sens_sd0_mt.json`) also agrees: mean gain -0.179, 0 of 3 folds improved. sens_kd10 (`summary_sens_kd10_mt.json`) agrees: mean gain
-0.192; its P09 fold fit fails the section 8 convergence check, which is disclosed here and does not change the category
(all other checks pass). The kd10 and the first two kd25 folds ran after the 19:44 stop, because the queue loop moved
on when sens_sd2 was killed; each fold file is written only when its fit completes. Still to run: sens_sd2 (P05, P09),
sens_kd25 (P09), sens_avo, sens_t4, fallback (restarted 21:47).

## Post-hoc sensitivities (critique A; reported only, never change the verdict)

Fits reused from the primary folds. Critique C found that the first versions treated the two forecasts
differently: `--gap-stat` changed only the model's pooling (SITAR kept its lab-weighted mean shift), and
`--unres-scale` refitted SITAR on rescaled training series while the model fit was reused. Both are rerun in
matched form; the first versions are kept below, labelled.

**Matched (the versions to quote):** the same pooling statistic for the model's gap and SITAR's shift
(`--match-sitar-gap`); only the held-out scored series rescaled, both forecasts trained on the primary values
(`--scale-test-only`).

| Set | P04 d | P05 d | P09 d | Rule |
|---|---|---|---|---|
| primary (lab-weighted mean) | +0.020 tie | +0.281 loss | +0.262 loss | fails |
| plain median, both forecasts | -0.103 tie | +0.086 loss | +0.720 loss | fails |
| lab-weighted median, both forecasts | +0.006 tie | -0.304 win | +0.663 loss | fails |
| held-out unresolved values x 0.1 | +0.023 tie | +0.413 loss | +0.262 loss | fails |
| held-out unresolved values x 10 | -0.000 tie | +0.124 loss | +0.262 loss | fails |

First (unmatched) versions, for the record: model-only median -0.009 / -0.037 / +0.788; model-only weighted median
-0.016 / -0.460 / +0.604; scale x 0.1 with SITAR refit +0.023 / +0.422 / +0.241; x 10 +0.004 / +0.188 / +0.256.

- **The cold-start pooling rule moves the scores more than any model change tried.** A median rule helps the
  model in P05 (weighted median: a win of 0.30) and hurts it badly in P09 (+0.66 to +0.72). The pooled starting
  state comes from 3-8 training series whose gaps swing between folds (critique B), so the onset forecast for a new
  lab is unstable under every rule. No rule passes.
- The unresolved-unit scale moves P05 d between +0.12 and +0.41; the category is a loss throughout. P04 and P09 do
  not change category.
- m is recomputed in each set from that set's comparator scores (0.068-0.077); no category depends on this.

## Exploratory repairs (development only; never the verdict)

### E1: production capacity Vmax (1 - f)^cap dF/dt (from the repair research)

| Fold | fitted cap | S_E1 | S_package | d vs package | d vs SITAR |
|---|---|---|---|---|---|
| P04 | 0.001 (lower bound) | 0.897 | 0.897 | 0.000 | +0.020 (tie) |
| P05 | 0.001 (lower bound) | 1.337 | 1.337 | 0.000 | +0.281 (loss) |
| P09 | 0.49 (Vmax at its upper bound) | 0.728 | 0.606 | +0.122 (loss) | +0.385 (loss) |

E1 does not help and would not meet the section 10 rule as a variant. In two folds the training data put cap at
its lower bound (the base model; the bound also rules out a slower-than-base decline). In P09, cap = 0.49 is chosen
with Vmax at its upper bound, so that fold fit **fails the section 8 bounds check**; its held-out forecast is worse.
The timing-free residuals (diagnostics addendum) show a peak too flat on both sides, not a decline-only error,
which is consistent with a decline-only term not helping.

### E3: one scale factor per series (prior SD 1.0)

| Fold | sigma E3 (package) | S_E3 | S_package | d vs package | d vs SITAR |
|---|---|---|---|---|---|
| P04 | 0.405 (0.477) | 0.900 | 0.897 | +0.003 (tie) | +0.023 (tie) |
| P05 | 0.430 (0.517) | 1.310 | 1.337 | -0.027 (tie) | +0.254 (loss) |
| P09 | 0.703 (0.715) | 0.587 | 0.606 | -0.019 (tie) | +0.243 (loss) |

Per-series scales improve the training fit (sigma falls by 0.01-0.09) and move the held-out scores slightly in
the model's favour in two folds, but the shared shape parameters barely change (kclim25 0.72 vs 0.74, 0.716 vs
0.713, 0.574 vs 0.570). E3 also widens the scale prior (SD 1.0 vs 0.6), and it can act on the cold forecast only
through the shared parameters and the gaps, because the cold forecast fixes the scale. The held-out scores are
essentially unchanged: E3 would not meet the section 10 rule as a variant (3 ties). Every E3 fold fit passes
acceptance (P09: 27 starts within 0.1 NLL).

**What E1 and E3 together show (development only):** making the post-peak decline faster (E1) or letting each
series have its own level (E3) does not change the held-out result. The remaining differences from SITAR are
onset timing (P04, P05) and a peak too flat on both sides (P09; diagnostics addenda).

> **Order of design and run (critique D):** for the four 2026-12-13 analyses below, the claim that each design was
> written before its run rests on this log and the deviations log, not on git. Output files predate the design
> commits by seconds, and the oracle design, script and outputs share one commit.

### Onset-spread predictive intervals and centred CRPS (exploratory; design logged before running)

`scripts/micro_tom/onset_intervals_mt.py`; 400 draws per series; seed 20261211; fits reused. Each method's
predictive samples include onset spread from its training stage group (model: gap; SITAR: shift), the grid rule for
unstated temperatures, and log-scale noise. Draws and data are centred, so this scores shape only. "Centred CRPS" is
our construction. Lab means, then mean over the 3 held-out labs:

| Method | 50 % coverage | 90 % coverage | centred CRPS (lower is better) | mean 90 % width |
|---|---|---|---|---|
| model, gap fixed (no onset spread) | 0.23 | 0.61 | 0.633 | 1.82 |
| model with onset spread | 0.36 | 0.83 | 0.564 | 2.56 |
| SITAR with onset spread | 0.50 | 0.75 | 0.457 | 2.12 |
| flat curve | 0.39 | 0.95 | 0.511 | 2.73 |

- Adding onset spread to the model's forecast raises its 90 % coverage from 0.61 to 0.83 (P05: 0.29 to 0.95) and
  lowers its CRPS by 11 % (0.633 to 0.564). Onset uncertainty explains much of the under-coverage.
- On CRPS the model still trails SITAR (0.457) and the flat curve (0.511). By lab, the model beats the flat curve
  only in P09 (0.484 vs 0.568), and it is level with SITAR in P04 (0.566 vs 0.563).
- 50 % coverage stays low for the model (0.36). A likely reason (hypothesis; the script does not test where
  observations fall in the band) is the peak-form limit, which onset spread cannot fix.
- Caution (critique D): the model's onset spread rests on few series. In P04 the training gap SD is 0.017, so it
  adds almost nothing. In P05 and P09 the spread comes from one outlier training series each (C111, C018a), and
  about 28 % of P05 draws are clipped at the 0.05 gap floor. SITAR's spread comes from shrunk shift estimates
  (1.1 d in P04, against its estimated s_b of 2.6 d). Series means are unweighted.

### Skill against the number of early measurements, k = 0-3 (exploratory; design logged before running)

`scripts/micro_tom/early_points_mt.py`. All k are scored on the same points (index >= 3), so only series with at
least 5 points enter. P09 is one series scored on 2 points, so its numbers are fragile. Mean over the 3 labs (shape
score; lower is better):

| k (early points used) | model | SITAR | flat curve |
|---|---|---|---|
| 0 (cold start) | 0.653 | 0.617 | 0.613 |
| 1 | 1.139 | 0.817 | 0.613 |
| 2 | 0.963 | 0.895 | 0.613 |
| 3 | 0.926 | 0.706 | 0.613 |

- **Early measurements do not rescue the forecasts.** For both methods, refitting to the first 1-3 points makes the
  later shape worse than the cold start. The first points are mostly pre-climacteric, so they say little about when
  the rise begins, and fitting them pulls the curve.
- Caution (critique D): this compares two things at once. At k = 0 the forecasts use the informative stage-group
  pooled gap and shift; at k >= 1 they use the vague declared warm priors (f0 SD 2.5; SITAR shift SD 5 around the
  all-series median). By lab the model does improve with k = 2-3 in P05, and P09's k = 0 score (0.018) rests on 2
  points and drives the lab mean. So the result says the declared warm procedure does not beat the cold start here;
  it does not show that early points carry no information. Keep it out of any abstract.
- Onset information would have to come from a covariate measured at harvest (colour, days after anthesis), not from
  a few early ethylene readings. The source papers do not report one consistently.

### Oracle onset, oracle f0 and onset precision (exploratory; designs logged before running; corrected twice)

> **Corrections (critiques D, E1, E2; logged in the deviations log before each rerun):** the first versions held
> forecasts flat before t = 0 when shifted later, which handicapped both methods unevenly. They also dropped
> failed draws silently, and they used a coarse gap grid that produced false "unreachable" flags. They overstated
> the model ("matches SITAR", "onset not kinetics", "beats SITAR in 2 of 3 labs", "2-3 d practical target").
> All are withdrawn. The numbers below come from the corrected scripts (rerun 15:40-15:50).

**Rule (all three analyses).** Each method keeps its own curve before onset, and its own onset parameter is set so
its forecast peak day equals the observed peak day:
- SITAR: its time shift, with the template evaluated on its own axis, as in the cold forecast;
- the model: its cold-start gap, that is, the initial climacteric fraction above f*, with every fitted kinetic
  rate, the lab scale and the temperature left unchanged. This is "oracle f0", found by a 400-point log grid plus
  bisection.

Both use the scored series' own peak day, so these are **oracle checks, never forecasts**. They are not strict upper
bounds: in P09 both oracles score worse than the cold forecast. Series means at the middle grid temperature,
unweighted; 7 series in 3 labs.

| Lab | model cold | model, oracle f0 | SITAR cold | SITAR, oracle shift | flat |
|---|---|---|---|---|---|
| P04 (4 series) | 0.868 | 0.553 | 0.827 | 0.400 | 0.701 |
| P05 (2 series) | 1.337 | 0.379 | 1.056 | 0.490 | 0.942 |
| P09 (1 series) | 0.606 | 0.624 | 0.344 | 0.856 | 0.976 |
| **mean over labs** | 0.937 | **0.518** | 0.742 | **0.582** | 0.873 |
| pooled over 7 series | 0.964 | 0.513 | 0.823 | 0.491 | 0.809 |
| labs P04 and P05 only | 1.103 | 0.466 | 0.942 | 0.445 | 0.822 |

- **Given the observed peak day, both methods beat the flat curve in every lab and in both summaries.** The model's
  error falls by 45 % (0.937 to 0.518), SITAR's by 22 % (0.742 to 0.582).
- **Model against SITAR, matched: a draw.** The model's lower lab mean (0.518 vs 0.582) comes entirely from P09, one
  weekly-sampled series where aligning to the observed peak makes both methods worse than their cold forecasts.
  Without P09 the two are level (0.466 vs 0.445), and SITAR is lower on the pooled series (0.491 vs 0.513). By lab,
  SITAR is lower in P04 (0.400 vs 0.553) and the model in P05 (0.379 vs 0.490).
- The model's cold peak-day errors are no larger than SITAR's (RMS 5.6 vs 6.2 d; P05 5.9 vs 8.5 d; critique E2).
  The model loses at cold start because the same timing error costs its curve more. Setting each method's onset
  from the peak removes most of the difference.
- **Within-model check, oracle temperature:** kinetics and the pooled gap stay fixed, and the temperature (10-35 C)
  is set by the same peak-day rule.
  - The error is unchanged on the lab mean (0.933 vs 0.937), better in P05 (0.918 vs 1.337), and worse in P04
    (1.089 vs 0.868) and P09 (0.793 vs 0.606).
  - It needs implausible temperatures (11-35 C, two at the 10/35 C edges) and still misses the peak day by 2.0-3.8 d
    in four series.
  - This tests only the Arrhenius path, not a uniform rate change. kdiff and kclim have different activation
    energies (19 vs 59 kJ/mol), Vmax has none, and f* moves with temperature. A truly uniform rate change is a pure
    time stretch, which could move the peak to any day.
- **Which part of the model goes wrong (development reading, after critiques D, E1, E2 and F):**
  - The model's cold-start error is mostly onset timing.
  - It is compatible with a wrong initial climacteric state (the stage-group pooled gap): setting that one state
    from the peak day gives a curve that scores level with the SITAR template given the same information.
  - It is not explained by the temperature axis over 10-35 C.
  - Rate oracles and a uniform time stretch were tested afterwards (next sections); kdiff and rate combinations
    were not.
- The oracle gaps vary widely within nominal mature green (logit gap 0.08 to 1.18, against pooled 0.09 to 0.49). A
  hypothesis consistent with the biological shift factor literature is that harvest maturity varies within a
  colour stage. Here it is a hypothesis, not a finding.
- Diagnostic only: the model's peak-shift column (0.650 lab mean) uses a t = 0 fill for later shifts and is
  superseded by oracle f0. With kinetics fixed, the gap acts almost as a pure time shift: peak height and width
  barely change (critique E1).

Figure (exploratory, for talk or paper, never a forecast): `results/micro_tom_fit/fig_oracle_lolo_primary_mt.png`
(`scripts/micro_tom/plot_oracle_mt.py`). It shows:
- In P05 the model's curve with its onset set from the peak follows both series' rise, plateau and fall (0.33,
  0.43). SITAR's template, given the same information, overshoots and keeps its second hump (0.46, 0.53).
- In P04, SITAR is closer for C018a and C020. The model's curve falls too steeply after the peak for C018a.
- In P09 (C106a, 5 points), neither curve fits well.

**Onset precision.** Each method's onset is set so its peak day equals the observed one plus an error
e ~ N(0, s^2), 200 draws per s and series. For the model the target peak day is mapped to a gap; targets outside the
reachable range are clipped (share shown). Mean over labs; no failed draws; 7 series in every cell:

| onset error SD s (days) | 0 | 0.5 | 1 | 1.5 | 2 | 3 | 4 | 6 |
|---|---|---|---|---|---|---|---|---|
| model | 0.519 | 0.523 | 0.541 | 0.556 | 0.594 | 0.650 | 0.702 | 0.801 |
| SITAR | 0.582 | 0.591 | 0.603 | 0.628 | 0.664 | 0.743 | 0.818 | 0.929 |
| model targets clipped | 0 | 0 | 0.7 % | 2.9 % | 4.9 % | 12 % | 19 % | 29 % |

Flat 0.873; cold starts: model 0.937, SITAR 0.742. (0.519 vs 0.518 above: the grid interpolation vs bisection.)

- On the lab mean the model stays below SITAR at every s, but that edge is P09 again. Pooled over the 7 series,
  SITAR is lower up to s = 2 d and the model from 3 d (model 0.514 / 0.602 / 0.662 / 0.825 at s = 0 / 2 / 3 / 6 d;
  SITAR 0.491 / 0.595 / 0.672 / 0.850; flat 0.809). Without P09 the two are within 0.02 at every s.
- With onset errors up to SD 2 d, the model's error rises from 0.52 to 0.59 (lab mean), still well below the flat
  curve (0.87) and its own cold start (0.94). In P04 (4 of 7 series) the model reaches the flat curve's score
  between s = 2 and 3 d. Pooled, it is worse than the flat curve at 6 d (0.825 vs 0.809).
- SITAR beats its own cold start (0.742) only up to about s = 2-3 d, and the flat curve up to 4 d (lab mean).
- **Clipping favours the model at large s.** A target peak day outside the reachable range is pulled back toward the
  observed day, while SITAR takes the full error (up to 84 of 200 draws for C020 at 6 d). Values at s >= 3 d
  therefore lean in the model's favour.
- The zero-error row already contains the sampling error of the observed peak day, and the step from a real
  maturity measurement to a peak day is not modelled. These values say how much onset information is worth, not
  that any existing measure delivers it.

### Rate oracles: can a rate do what the initial state does? (exploratory; design logged before running)

`scripts/micro_tom/oracle_rates_mt.py`. The pooled cold-start gap stays fixed. One quantity moves so the model's
peak day is nearest the observed one (factor x0.05 to x20, log grid plus bisection): kclim_ref, Vmax or Km_clim,
or a uniform time stretch (the cold curve at c t, equal to multiplying every rate by c). Series means, middle grid
temperature, unweighted.

| Lab | cold | **oracle f0** | oracle kclim | oracle Vmax | oracle Km_clim | uniform stretch | flat |
|---|---|---|---|---|---|---|---|
| P04 | 0.868 | **0.553** | 1.681 | 0.700* | 0.699* | 1.168 | 0.701 |
| P05 | 1.337 | **0.379** | 0.972 | 0.793† | 0.633† | 0.723 | 0.942 |
| P09 | 0.606 | 0.624 | 0.749 | 0.688 | 0.673 | 0.757 | 0.976 |
| mean over labs | 0.937 | **0.518** | 1.134 | 0.727 | 0.669 | 0.883 | 0.873 |

\* In P04 the Vmax and Km_clim oracles "reach" the peak day by flattening the curve: their scores equal the flat
curve's to 3 decimals. The 1 % flat-curve test does not catch this.
† In P05 the factor sits at the search bound (Vmax x20, Km_clim x0.05), and the peak day is still missed by 1.0-2.1 d.

> **Corrected after critique G** (`results/phase7_critique_G.md`): the first wording ("only the initial state
> absorbs the timing error"; "supports 'the error sits in the onset state'") over-claimed and is withdrawn.

- **The same peak day, very different curves.** In P04, kclim matches the observed peak day as exactly as the
  initial state does (miss <= 0.013 d) but scores 1.68 against oracle f0's 0.55. A uniform time stretch (the cold
  curve at c t; Vmax and Km are not rates, so this is a time rescaling rather than "every rate times c") scores 1.17.
  - Peak width explains it. P04's half-height width is 8.9 d cold and 6.5-8.9 d with oracle f0, but 0.9-5.7 d with
    kclim and 1.6-6.5 d with the stretch.
  - Changing the initial state shifts the curve in time and keeps its width. Changing a rate or stretching time
    rescales it.
- kclim is not moved alone: the gap rule ties f0 to f*, which depends on kclim (logit f0 moves by -2.3 to +0.6). The
  same tie stops kclim reaching the peak day in P05 and P09 (misses 4.1, 5.1 and 2.8 d).
- In P04 the Vmax and Km_clim oracles are degenerate: their curves are almost flat (log range 0.01-0.03), and C111
  misses by 2.0 d. In P05 they sit at the search bounds. Their scores are not evidence for any rate, so the
  "Km_clim 0.669" ranking is not meaningful.
- **Reading (development, exploratory; corrected):**
  - The tests separate a time shift from a time rescaling. The held-out curves need a shift: their widths match
    the fitted kinetics, and their onset differs.
  - In this model the initial climacteric state is the only shift-like quantity. It was free per series in
    training, so the shared rates were fitted to the training curves' widths.
  - So the result is **compatible with** an onset-state error (harvest maturity). It equally fits any other source
    of a pure time shift, for example a different day-0 definition between labs or a lag before the rise.
  - What it does show: the transferred kinetics give curves of the right width for the held-out labs, and the
    deficit is when the rise starts.

### Early points with informative onset priors (exploratory; design logged before running; fixes critique D finding 3)

`scripts/micro_tom/early_points_informed_mt.py`. For k >= 1, each method refits its onset around its own cold-start
value: the model's logit f0, with the training-gap spread as prior SD (floor 0.25), and SITAR's shift, with the
training-shift spread (floor 0.5 d). Same scored points as before (index >= 3).

| k | model (lab mean) | SITAR (lab mean) | flat | model (pooled) | SITAR (pooled) |
|---|---|---|---|---|---|
| 0 (cold) | 0.653 | 0.617 | 0.613 | 0.780 | 0.688 |
| 1 | 1.126 | 0.726 | 0.613 | 1.196 | 0.818 |
| 2 | 0.962 | 0.635 | 0.613 | 1.067 | 0.709 |
| 3 | 0.927 | 0.564 | 0.613 | 1.024 | 0.624 |

> **Corrected after critique G:** the first version said the model got worse "in P04 and P05 alike" and blamed
> noise. Both statements were wrong and are withdrawn.

- **The model gets worse with early readings in P04 and P09, not in P05.** In P05 it improves at k = 2-3 (1.255 to
  1.196 / 1.175), and C064b improves at every k. SITAR's recovery by k = 3 rests on the 2 P04 series; it gets
  slightly worse in P05 (0.886 to 0.902). Without P09: model 0.971 to 1.170, SITAR 0.793 to 0.714, flat 0.705.
- **Mechanism (diagnosed by critique G from the fitted values): a level-onset confound in the initial condition.**
  - The cold curve overpredicts the first readings by 0.9-2.5 log units.
  - Under the quasi-steady-state start, initial ethylene falls steeply as f0 approaches f*. Lowering f0 is the
    cheapest way for the fit to reduce the early level; the lab scale barely moves (-0.01 to -0.14).
  - So f0 runs to its lower bound (logit f* + 0.02) in P04 and P09. That delays the predicted peak from 11 d to
    13-14 d, while the observed peaks are at 5 and 8 d.
  - In the transferred model, one state sets both the starting ethylene level and the onset time. A few early
    readings therefore inform the level and mislead the timing.
- This is a structural finding about the transferred initial condition, not proof that early readings are useless.
  A model whose starting level and onset are separate quantities could use them.
- The priors are not matched in peak-day terms. The model's +-1 SD covers 6.7-13.3 d (P04), 2.4-14 d (P05) and
  1.5-26 d (P09), against SITAR's 2.2-2.7 d. The model's P04 SD is the 0.25 floor (raw spread 0.053). The lower
  bound truncates its prior, and the level-prior SD is 0.6 vs 1.0. The comparison with SITAR is therefore indicative only.
- Cautions: 5 series with at least 5 points (P04: C018a, C117; P05: C064a, C064b; P09: C106a), so P04 rests on
  2 series; P09 is one series scored on 2 points.

### Level-free early points: test of the level-onset confound (exploratory; design logged before running)

Same informed onset priors, but the level prior SD is 3.0 for both methods (model lab scale 0.6 to 3.0; SITAR size
1.0 to 3.0), so the starting level and the onset can be fitted separately (`--level-sd 3.0`; lab-scale bounds
widened from ±3 to ±8 in the same edit, which was not binding before). Lab means (P04 / P05 / P09 in brackets):

| k | model, level prior 0.6 | model, level prior 3.0 | SITAR, level prior 3.0 | flat |
|---|---|---|---|---|
| 0 (cold) | 0.653 (0.687 / 1.255 / 0.018) | same | 0.617 | 0.613 |
| 1 | 1.126 | 1.031 (1.178 / 1.263 / 0.653) | 0.616 | 0.613 |
| 2 | 0.962 | 0.806 (0.985 / 1.235 / 0.197) | 0.614 | 0.613 |
| 3 | 0.927 | 0.782 (0.838 / 1.256 / 0.252) | 0.558 | 0.613 |

- **The confound is part of the story, not all of it.** Freeing the level cuts the model's early-points error at
  every k (k = 3: 0.927 to 0.782; P04 1.167 to 0.838), so the level-onset coupling did cause part of the damage.
- The model still does not beat its own cold start (0.653), and in P04 it stays worse (0.838 vs 0.687). In P05,
  freeing the level removes the earlier small gain. SITAR is almost unchanged.
- **Reading:** with the transferred initial condition, early ethylene readings cannot place the onset as well as
  the stage-group pool does. Decoupling the starting level helps only partly. The onset information has to come
  from elsewhere. 5 series; P09 rests on 2 scored points.

### Robustness of the oracle results to the fitted package (exploratory; design logged before running)

The same corrected oracle scripts, unchanged, on the declared variants' fold fits (`--tag lolo_V4_mt`,
`--tag lolo_V1_mt`). SITAR is the same in every package. Lab means (pooled in brackets):

| Package | model cold | model, oracle f0 | SITAR, oracle shift | oracle temperature | best rate oracle | uniform stretch |
|---|---|---|---|---|---|---|
| primary | 0.937 | 0.518 (0.513) | 0.582 (0.491) | 0.933 | Km_clim 0.669 | 0.883 |
| V4 (lab SD 0.3) | 0.782 | 0.541 (0.529) | 0.582 (0.491) | 0.922 | Km_clim 0.578 | 0.833 |
| V1 (kdiff free) | 0.955 | 0.527 (0.517) | 0.582 (0.491) | 1.010 | Km_clim 0.711 | 0.889 |

> **Corrected after critique H** (`results/phase7_critique_H.md`): "the pattern holds in all three fits" was judged
> after seeing the results (the design set no criterion) and over-claimed. It is withdrawn.

By lab (model cold at the middle grid temperature, which differs from the grid-weighted S values in the variant
tables; oracle f0; best non-degenerate rate oracle, Km_clim):

| Package | P04 cold / f0 / Km | P05 cold / f0 / Km | P09 cold / f0 / Km | SITAR oracle P04 / P05 / P09 |
|---|---|---|---|---|
| primary | 0.868 / 0.553 / 0.699 | 1.337 / 0.379 / 0.633 | 0.606 / 0.624 / 0.673 | 0.400 / 0.490 / 0.856 |
| V4 | 0.860 / 0.557 / 0.701 | 0.853 / 0.407 / **0.364** | 0.633 / 0.660 / 0.669 | same |
| V1 | 0.877 / 0.555 / 0.700 | 1.365 / 0.372 / 0.748 | 0.624 / 0.654 / 0.686 | same |

- **What repeats in all three fits:** setting only the initial climacteric state from the peak day brings the model
  to 0.52-0.54 (lab mean). On P04 + P05, SITAR given the same information is slightly lower in every package
  (model 0.466 / 0.482 / 0.464 vs SITAR 0.445). The model's lab-mean edge (0.52-0.54 vs 0.58) comes entirely from
  P09, one series. Pooled, SITAR is lower (0.491 vs 0.513-0.529). So it is a draw with a sign that depends on the
  summary.
- **What does not repeat:** "a time shift, not a rate change". This holds in primary and V1, but not in V4 P05.
  There, the Km_clim oracle is not at its bound (factors 0.10 and 0.056), hits the peak day within 0.013 d and
  scores better than oracle f0 (0.364 vs 0.407). Under the rule in the design row, the timing error in V4 P05
  cannot be attributed to the onset state alone.
- V4's better cold score (0.782 vs 0.937) comes from P05 (0.853 vs 1.337).
- Fit acceptance: V1's P04 and P05 folds fail the bounds check (kdiff at its upper bound; see the V1 section). All V4
  folds pass every check. Both variants failed their section 10 rule as forecasts.
- The other rate-oracle caveats from critique G still apply: degenerate flat curves in P04, and bound hits in the
  primary and V1 P05 folds.

## Independent critique B (cold read; 2026-12-13)

- Every stored shape score, lab score and d reproduces exactly (max |diff| 0; lab scores to 1e-15). Nothing
  blocking.
- **Pooled-gap outliers** (diagnostic, not a scoring error; the protocol fixes the rule):
  - In P05, C111's gap of 2.49 supplies 63 % of the pooled gap; in P09, C018a's gap of 2.10 supplies 79 %.
  - The same series' gaps swing between folds (C111: 2.49 in P05, 0.02 in P09), so f0 is weakly identified for
    these short or temperature-unstated series.
  - SITAR pools shifts linearly, so one outlier moves it less.
  - Exploratory follow-up only: median gap, or pooling on the peak-time scale.
- **The offset c does not act on the two forecasts in the same way** (units-unresolved series):
  - The SITAR forecast's z never sees the held-out c. The model's forecast passes through log(y + c), and c comes
    from the printed-unit maximum, which flattens its tail.
  - Scoring the model with c = 1 % of its own forecast maximum changes P05 d from 0.281 to 0.407.
  - The asymmetry favours the model, so the verdict is unchanged. Disclosed as a limitation: the cold shape score is
    only approximately scale-free when c is fixed in observed units.
- **Small evidence base.**
  - P09 is 1 series and P05 is 2 series from one study.
  - The P04 sign depends on two 4-point series: without C020 and C111, d = -0.036, still a tie.
  - No inferential claim is supportable.
- **The naive flat curve's wins are mostly genuine.** c shrinks observed variation by only 2-10 %.
  - In P04 they come from two short, low-range series whose amplitude both forecasts overshoot.
  - In P05 they reflect real timing errors.
- **Comparator quality.**
  - The P05 SITAR template is bimodal (2 of 4 starts agree: a borderline pass).
  - SITAR ignores label weights and the digitisation floor, which the model uses.
  - In P09, SITAR extrapolates its last two points beyond the training boundary. These points do not drive its
    advantage.
  - No leakage found.

## Independent critique A (2026-12-13): items and how they are handled

- **Gap pooling.** The primary cold-start rule pools the stage group's gaps with the lab-weighted mean (declared
  before any fit). The parent's primary cold forecast used the plain median. Critique A estimated that the median
  would make P05 a tie and P09 a larger loss. Handled as post-hoc, reported-only sensitivities (`--gap-stat median`,
  `--gap-stat wmedian`; fits reused). They never change the verdict. Results: see "Post-hoc sensitivities" below.
- **Scale of units-unresolved series.** The cold shape score is only approximately scale-free when c is fixed in
  observed units: over scales 0.1-10 of the printed values, P05 d ran from +0.02 to +0.41 in critique A's check.
  Handled as a reported-only sensitivity (`--unres-scale 0.1` and `10`) and disclosed as a limitation.
- **SITAR warm start uses a single optimiser start.** Warm scores are secondary and descriptive (H1 failed), so
  this is disclosed, not rerun.
- **Label weights multiply** (C138 has two labels, weight 0.25). This follows the frozen weight rule (section 6);
  disclosed.
- **m and the categories by hand.** Now computed in code (`scripts/micro_tom/summarise_dev_mt.py`, output
  `results/micro_tom_fit/summary_dev_rule_mt.json`). It reproduces the record: m = 0.076; P04 tie (d(T) +0.011 to
  +0.112), P05 loss, P09 loss; mean gain -0.188; worst d +0.281 > 3m; the package fails. V2 vs the package
  (m_dev = 0.095): P04 tie, P05 tie, P09 loss; fails.

## Diagnostics (section 13), in brief

See `phase7_diagnostics_summary_dev.md`.
- The forecasts are too broad and flat: the residual against time from peak forms a hump.
- Timing is 45 % of the shape error, with lab-dependent peak-day errors of ±4-5 d.
- Lag-1 ACF is 0.6-0.9.
- 90 % coverage is 0.76.
- The V3 trigger is not met.

## Independent critique C (2026-12-13, cold read of the verdict sets, post-hoc and exploratory sections)

Full text: `phase7_critique_C.md`. All table numbers reproduced; the decision-rule script follows sections 10
and 11.2/11.3; the primary verdict stands. Fixed in response:
- BLOCKING: the time-aligned residual addendum used uncentred residuals. Recomputed centred; the post-peak
  "lab-dependent sign" claim is withdrawn (diagnostics summary, corrected addendum).
- The gap-pooling and unit-scale sensitivities treated the two forecasts differently. Matched reruns added and
  quoted.
- E1's P09 fold fit fails the bounds check (Vmax at its upper bound); disclosed.
- Deviations-log rows: label column added; the E1 row's timing corrected.
- Over-claims softened ("3 held-out labs"; tuned shifts make form scores optimistic; "would not meet" for
  exploratory items; the E1/E3 synthesis now matches the diagnostics addenda).
- Code: garbled path line removed from the summary script; its docstring example fixed; `--v2` with `--gap-stat`
  now refused.
