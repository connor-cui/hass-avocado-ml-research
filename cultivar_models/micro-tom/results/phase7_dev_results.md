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

## Verdict sets (section 12), package vs SITAR

Computed with `scripts/micro_tom/summarise_dev_mt.py` (m = 0.076 in every set so far).

| Set | P04 d (category) | P05 d | P09 d | Rule | Same claim-page row and categories as primary? |
|---|---|---|---|---|---|
| primary | +0.020 (tie) | +0.281 (loss) | +0.262 (loss) | fails | — |
| temperature grid uniform 18-26 C | +0.046 (tie; d(T) -0.008 to +0.242) | +0.281 (loss) | +0.262 (loss) | fails | yes |

The grid set changes only the folds with unstated temperatures (P04); every fold fit passes acceptance.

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

### Oracle-onset upper bound (exploratory; design logged before running)

`scripts/micro_tom/oracle_onset_mt.py`. Each cold forecast is shifted so its peak day equals the observed peak day,
as if harvest maturity were known exactly. The shift is fixed by the peak, not tuned to the score. This is an upper
bound that uses information from the scored series itself, so it is never a forecast result.

| Lab | model cold | model, oracle onset | SITAR cold | SITAR, oracle onset | flat curve |
|---|---|---|---|---|---|
| P04 (4 series) | 0.868 | 0.553 | 0.827 | 0.400 | 0.701 |
| P05 (2 series) | 1.337 | 0.730 | 1.056 | 0.904 | 0.942 |
| P09 (1 series) | 0.606 | 0.770 | 0.344 | 0.779 | 0.976 |
| **mean over labs** | **0.937** | **0.684** | **0.742** | **0.694** | **0.873** |

- With the peak day known, the model's mean error falls by 27 % (0.937 to 0.684), close to SITAR's oracle score
  (0.694) on the lab mean. SITAR's small mean gain (0.742 to 0.694) comes entirely from P09, a single series where
  the oracle makes both methods worse; SITAR gains 52 % in P04 and 14 % in P05. Pooled over the 7 series, SITAR's
  oracle score (0.598) beats the model's (0.634). So: similar on average, mixed by lab. By lab, the model is
  better in P05 (0.730 vs 0.904), level in P09 (0.770 vs 0.779), and worse in P04 (0.553 vs 0.400).
- **Which part of the model goes wrong (development reading, corrected after critique D):** most of the model's
  extra cold-start error is **peak timing**. Aligning the peak day removes timing error from every source at once
  (the pooled gap, the fitted rates, the Arrhenius conversion and the 22 C used for unstated temperatures), so
  this analysis alone does not show that the onset state rather than the kinetics is at fault. The oracle-f0
  analysis below separates the two.
- Cautions: there are 7 series. In P09 the oracle makes both methods worse, because the observed peak day (14 d)
  comes from weekly sampling and is a coarse estimate. Peak days are taken from the sampled points, so they carry
  sampling error everywhere. No observed peak sits at the first or last point.

### Oracle f0: onset state against kinetics (exploratory; design logged before running; asked for by critique D)

`scripts/micro_tom/oracle_f0_mt.py`. The shared kinetic parameters, lab scale and temperature stay fixed. Only the
cold-start gap (the initial climacteric fraction above f*) moves, set on a 121-point grid so that the model's
forecast peak day is nearest the observed peak day. It is not tuned to the score. Like the peak-shift oracle, it
uses the scored series' peak day, so it is an upper bound, never a forecast. Each method has its own onset parameter
set from the peak: the model's gap, and SITAR's time shift (from the peak-shift oracle).

| Lab | model cold | model, oracle f0 (kinetics fixed) | model, peak-shift oracle | SITAR, peak-shift oracle | flat |
|---|---|---|---|---|---|
| P04 (4 series) | 0.868 | 0.568 | 0.553 | **0.400** | 0.701 |
| P05 (2 series) | 1.337 | **0.487** | 0.730 | 0.904 | 0.942 |
| P09 (1 series) | 0.606 | **0.594** | 0.770 | 0.779 | 0.976 |
| **mean over labs** | 0.937 | **0.550** | 0.684 | 0.694 | 0.873 |
| pooled over 7 series | 0.964 | **0.549** | 0.634 | 0.598 | 0.809 |

- **Moving only the initial climacteric fraction, with every kinetic rate left as fitted, cuts the model's error
  41 % (0.937 to 0.550).** That is more than shifting the whole curve in time (0.684). With each method's onset
  parameter set from the observed peak, the model scores lower than SITAR on the lab mean (0.550 vs 0.694) and on
  the pooled series (0.549 vs 0.598). By lab, it is lower in 2 of 3 labs (P05, P09) and higher in P04.
- **Which part of the model goes wrong (development reading):** the timing error sits mainly in the cold-start
  onset state, that is, the stage-group pooled gap. The fitted kinetics, once given a suitable initial state,
  reproduce the held-out curves about as well as the data-driven template in this check. A lower initial fraction
  also sharpens the forecast peak (P05: oracle f0 0.487 against peak shift 0.730), so part of the "too flat peak"
  diagnosis is itself an onset-state effect.
- The oracle gaps vary widely within nominal mature green (logit gap 0.12 to 1.18, against pooled 0.09 to 0.49).
  This matches the published finding that harvest maturity varies within a colour stage (biological shift factor
  literature; see `research_notes/Model IT abstract deficits and paths/`).
- Cautions:
  - 7 series in 3 labs; P09 is one series.
  - Two series (C064b, C106a) cannot reach the observed peak day within 1 d with any gap (miss 1.3 and 1.2 d);
    their oracle is the nearest reachable gap.
  - Observed peak days come from sampled points (weekly in P09).
  - Series means are unweighted, at the middle grid temperature.
  - This is an upper bound. It says what a harvest-maturity measure could give, not what any current covariate gives.

### Onset precision needed (exploratory; design logged before running)

`scripts/micro_tom/onset_precision_mt.py`. This adds an onset error e ~ N(0, s^2) days to the peak-shift oracle (not
the oracle f0), with 200 draws per s and series. Expected shape score, mean over the 3 labs:

| onset error SD s (days) | 0 | 0.5 | 1 | 1.5 | 2 | 3 | 4 | 6 |
|---|---|---|---|---|---|---|---|---|
| model | 0.684 | 0.686 | 0.699 | 0.712 | 0.743 | 0.790 | 0.864 | 0.929 |
| SITAR | 0.694 | 0.669 | 0.681 | 0.695 | 0.734 | 0.769 | 0.756 | 0.901 |

Flat curve 0.873; cold starts: model 0.937, SITAR 0.742.

- With onset known to within about **3 days (SD)**, the model's forecast still beats the flat curve (0.790 vs
  0.873). Up to 2 d it stays within 0.02 of SITAR given the same onset information.
- At s = 4 d the model reaches the flat curve's score. Its cold start (0.937) behaves like an onset error larger
  than 6 d.
- A harvest-maturity measure good to about 2-3 days is therefore the practical target (development reading).
- Cautions: this uses the peak-shift construction, which is weaker for the model than the oracle f0. SITAR's
  non-monotone values (0.694 at s = 0 vs 0.669 at 0.5, and 0.756 at 4 d) come from the single P09 series, where
  exact alignment hurts. 7 series; unweighted.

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
