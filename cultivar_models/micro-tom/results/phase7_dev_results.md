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

## Verdict sets (section 12), package vs SITAR

Computed with `scripts/micro_tom/summarise_dev_mt.py` (m = 0.076 in every set so far).

| Set | P04 d (category) | P05 d | P09 d | Rule | Same claim-page row and categories as primary? |
|---|---|---|---|---|---|
| primary | +0.020 (tie) | +0.281 (loss) | +0.262 (loss) | fails | — |
| temperature grid uniform 18-26 C | +0.046 (tie; d(T) -0.008 to +0.242) | +0.281 (loss) | +0.262 (loss) | fails | yes |

The grid set changes only the folds with unstated temperatures (P04); every fold fit passes acceptance.

## Post-hoc sensitivities (critique A; reported only, never change the verdict)

Fits reused from the primary folds; only the cold-start pooling rule or the scored values change.

| Set | P04 d | P05 d | P09 d | Rule |
|---|---|---|---|---|
| primary (lab-weighted mean gap) | +0.020 tie | +0.281 loss | +0.262 loss | fails |
| plain median gap (the parent's rule) | -0.009 tie | -0.037 tie | +0.788 loss | fails |
| lab-weighted median gap | -0.016 tie | **-0.460 win** | +0.604 loss | fails |
| units-unresolved values x 0.1 | +0.023 tie | +0.422 loss | +0.241 loss | fails |
| units-unresolved values x 10 | +0.004 tie | +0.188 loss | +0.256 loss | fails |

- **The cold-start gap rule moves the scores more than any model change tried.** A robust pooled gap removes the
  P05 loss (median: tie; weighted median: a win of 0.46) but makes P09 much worse (+0.60 to +0.79). The pooled
  starting state is decided by 3-8 training series whose individual gaps swing between folds (critique B), so the
  onset forecast for a new lab is the weakest link, whichever rule is used. No rule passes.
- The unresolved-unit scale changes P05 d from +0.19 to +0.42 (critique A's range); the category is a loss
  throughout, and P04 and P09 are unaffected in category.

## Exploratory repairs (development only; never the verdict)

### E1: production capacity Vmax (1 - f)^cap dF/dt (from the repair research)

| Fold | fitted cap | S_E1 | S_package | d vs package | d vs SITAR |
|---|---|---|---|---|---|
| P04 | 0.001 (lower bound) | 0.897 | 0.897 | 0.000 | +0.020 (tie) |
| P05 | 0.001 (lower bound) | 1.337 | 1.337 | 0.000 | +0.281 (loss) |
| P09 | 0.49 | 0.728 | 0.606 | +0.122 (loss) | +0.385 (loss) |

E1 does not help. In two folds the training data put cap at its lower bound (the base model). In P09, whose
training set holds the four P04 series, cap = 0.49 is chosen and the held-out forecast gets worse. The asymmetric
decline that the research predicted is not what limits the fit; see E3.

### E3: one scale factor per series (prior SD 1.0)

| Fold | sigma E3 (package) | S_E3 | S_package | d vs package | d vs SITAR |
|---|---|---|---|---|---|
| P04 | 0.405 (0.477) | 0.900 | 0.897 | +0.003 (tie) | +0.023 (tie) |
| P05 | 0.430 (0.517) | 1.310 | 1.337 | -0.027 (tie) | +0.254 (loss) |
| P09 | 0.703 (0.715) | 0.587 | 0.606 | -0.019 (tie) | +0.243 (loss) |

Per-series scales improve the training fit (sigma falls by 0.01-0.09) and move the held-out scores slightly in
the model's favour in two folds, but the shared shape parameters barely change (kclim25 0.72 vs 0.74, 0.716 vs
0.713, 0.574 vs 0.570). The forecast shape, and so the loss to SITAR, is essentially unchanged: E3 fails the
section 10 rule as a variant (3 ties). Every E3 fold fit passes acceptance (P09: 27 starts within 0.1 NLL).

**What E1 and E3 together show (development only):** neither the decline asymmetry nor the shared peak height is
what separates the model from SITAR. The shared mechanistic shape (one kclim and one theta for every series) gives
the same held-out form whatever the per-series level; SITAR's spline template takes its form from the training
curves directly.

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
