# Phase 6 primary fit: first result and diagnosis (development data only)

AI-written (Claude), 2026-12-13, after the primary fit finished (`results/phase6/primary_fit.json`). Post hoc
diagnosis of a protocol fit; nothing here changes the frozen model or the E1/E2 rule.

## Primary fit (frozen protocol section 7)

| Quantity | Value |
|---|---|
| Ea_clim (posterior mode, prior N(59, 20^2), bounds 20-150) | **20.3 kJ/mol, at the lower bound** |
| Starts reaching the best objective | 4 of 8 (best objective 13.031; others 90-195) |
| theta25 / kclim25 | 0.053 / 0.69 d-1 |
| f0 (A3 lot) / f*(15, 20, 25 C) | 0.100 / 0.086, 0.085, 0.084 (all take off) |
| sigma (log scale) | **0.64** (synthetic studies assumed 0.15) |
| Laplace SD of Ea | not available (Hessian not positive definite at the bound) |
| Ea-prior-free 95 % profile interval | 20.0 (cut at the bound) to 23.7 kJ/mol; prior-free minimiser 20.03 |

**E1/E2:** criterion 3 (estimate more than 1 kJ/mol from a bound) fails, so the outcome is **E2** whatever the
profile interval and recovery show (section 7: E1 needs all four). Under E2 the primary model is refitted with
Ea_clim = 59 kJ/mol and D1-D3 apply to that fit. Section 7 still requires the fitted value and all four checks to
be reported, so the profile interval and criterion-4 recovery are still run and reported.

## Why the estimate goes to the bound: the A3 curves peak on the same day

A3 (Suga et al. 2014, one mature-green harvest lot split across 15, 20 and 25 C, untreated air):

| | 15 C | 20 C | 25 C |
|---|---|---|---|
| observed onset (first clearly non-zero point) | day 2 | day 2 | day 2 |
| observed peak day | 7 | 7 | 6 |
| model peak day (primary fit) | 10 | 9 | 7 |

Within this lot, onset timing hardly changes over 15-25 C, so the data favour the weakest temperature dependence
the bounds allow. For comparison, handbook values give mature-green tomato about 18 d to full red at 12.5 C against
about 7 d at 25 C (UC Davis; snippet-level in the research notes). Possible reasons, none tested: the fruit were
further along than mature green; ethylene accumulated in the desiccator (sealing time unstated, the quality-B
weakness already recorded for A3) and drove ripening at all temperatures; or the fruit were committed to ripening
before storage. These are hypotheses for the report, not findings.

## Which part of the model fails: residuals by curve phase

Weighted squared residuals on the log(y + 0.1) scale (all 8 series, 154 points):

| Curve phase | Points | Share of weighted SSE | Mean residual (obs - pred) |
|---|---|---|---|
| Before the burst (observed < 0.15 before the peak) | 28 | 38.9 % | -0.65 (model too high) |
| Rise | 42 | 15.5 % | +0.28 |
| Peak +- 1 point | 24 | 4.7 % | +0.17 |
| Decline and tail | 60 | 41.0 % | +0.09 (A1 tails: model near 0 by day 20-27, observed 0.2-1.0) |

Two components carry 80 % of the misfit:
1. **Pre-climacteric baseline and onset sharpness.** Observed rates sit at about 0 (often on the axis) and then jump
   within a day; the model's autocatalytic rise is gradual and cannot be near zero before take-off. Part of this
   may be an observation-model issue (points at the detection floor treated as exact values on the log scale).
2. **Post-climacteric decline.** The Gwanpua decline (f -> 1, production stops) sends ethylene to about zero, while
   tomato keeps producing at a lower rate for weeks (A1, days 16-27).
The peak itself is fitted well (5 % of SSE).

## Next steps (exploratory, labelled; never change E1/E2)

- Profile intervals (running), E2 refit and fallback (added to the runner), criterion-4 recovery (reported).
- Deep research on the two failing components and on temperature-insensitive onset in mature-green tomato.
- Candidate labelled extensions already in the shared simulator: `p_ripe` (sustained ripe-tissue production) and
  `b_tail` (slower approach to f = 1), tested in the Ailsa Craig arm as variants; a left-censored observation model
  for points at the detection floor would be new code.

## Exploratory variants (post hoc, labelled; `results/phase6/explore_variants.json`)

| Variant | Ea_clim | Residual SD | Pre-burst share | Tail share | Ea-prior-free profile |
|---|---|---|---|---|---|
| frozen primary | 20.3 (bound) | 0.64 | 38.9 % | 41.0 % | 20 (cut) - 23.7 |
| phi0: Gwanpua 2018's own small initial efflux | 20.0 (bound) | 0.42 | 14.2 % | 53.2 % | 20 (cut) - 21.4 |
| drop01: influence check, six A3 day-0/1 zeros left out | 23.9 | 0.48 | 19.3 % | 60.4 % | 20 (cut) - 29.1 |
| log offset c = 1.0 (`results/phase6/offset_sensitivity.json`) | 21.4 (off the bound) | 0.25 (on the c = 1 scale; not comparable) | 24.2 % | 47.5 % | not computed |

Reading: the pre-burst misfit is mostly the quasi-steady-state initial condition (the paper's own start removes about
two thirds of it and cuts the residual SD by a third). The low Ea survives all three changes (start, influence, offset), so it is a property of
these data (A3 peaks on days 7, 7, 6), not of the six zero points or the start. The post-climacteric tail is now the
largest remaining misfit (53-60 %); the gated tail term is the next test. drop01 is a leverage diagnostic only.

## Within-lab checks under E2 (the protocol's block; `results/phase6/within_lab_checks.json`, `e2_loto`)

Ea_clim held at 59 kJ/mol, one A3 temperature left out at a time; shape score (lower is better), margin 10 %.

| Held out | Model | SITAR-type curve | Class |
|---|---|---|---|
| 15 °C | 1.082 | 1.328 | model better (18 %) |
| 20 °C | 0.844 | 1.224 | model better (31 %) |
| 25 °C | 2.061 | 0.678 | model worse (about 3x) |

Reported only, no verdict (protocol section 9); not external validation. With the activation energy forced up to
59, the model extrapolates to the cold curves more plausibly than the free shape curve, but over-accelerates the
25 °C curve, consistent with this lot's weak temperature effect (peaks on days 7, 7, 6).

### Experiment folds under E2 (`e2_experiment_folds`)

| Fold | n series | Mean model | Mean SITAR-type | Class |
|---|---|---|---|---|
| A3 (split lot, 15/20/25 °C) to A1 (25 °C) | 5 | 2.314 | 1.346 | model worse (72 %) |
| A1 to A3 at 25 °C | 1 | 1.261 | 1.323 | no clear difference (5 %, inside the 10 % margin) |

The E1 reading was similar (A3 to A1: 1.69 vs 1.26). Transfer from the split lot to the second experiment is the
weakest within-lab result, consistent with lot-to-lot differences in timing that the model's shared f0 cannot absorb.

## What the recovery simulations show so far (15 Dec 02:25, 9 of 150 replicates; `results/phase6/recovery_takeoff.json`)

| True Ea_clim | Replicates | Estimate | Interval contains truth | A3 temperatures that take off |
|---|---|---|---|---|
| 35 | 2 | 24.7, 25.6 | 0 of 2 | 20, 25 °C |
| 59 | 4 | 58.9-59.1 | 4 of 4 (22.7-26.5 up to the 150 bound) | 25 °C |
| 90 | 3 | 58.9-59.1 | 3 of 3 (24.6-31.0 up to the 150 bound) | 25 °C |

At the fitted maturity (f0 0.100) 15 °C fruit stop taking off above 30 kJ/mol and 20 °C fruit above 41. Past that the
estimate is the prior centre. The same threshold bears on the real interval (20-24): all three real curves peaked,
which this model allows at these parameters only below about 30. The 62 kJ/mol limit in abstract D is for the assumed
maturity (f0 0.24). Nine replicates are too few for a bias or coverage figure.

### Hessian check on three saved replicates (15 Dec 02:43; `results/phase6/recovery_hessian_diagnostic.json`)

| Replicate | Smallest scaled eigenvalue, step k = 0.05 / 0.02 / 0.01 / 0.005 | Curvature in Ea (prior alone: 0.0025) |
|---|---|---|
| truth 59, rep 2 | -5e-5 / 5e-5 / -5e-5 / -3e-4 | 0.0025 |
| truth 90, rep 1 | -8e-5 / -7e-6 / 3e-6 / 6e-6 | 0.0025 |
| truth 35, rep 0 | -5e-5 / 6e-6 / 1e-5 / 1e-4 | 20.7 |

All three fail at the frozen step. Truth 35 and truth 90 turn positive at smaller steps, by margins near zero at truth
90; truth 59 has no stable sign. At truths 59 and 90 the curvature in Ea is the prior's; at truth 35 the data do
inform Ea, yet the estimate (24.7) is low and its interval misses 35.

### Recovery stopped at 12 replicates (15 Dec 02:50)

Truth 35, all four: 24.7 (21.4-31.3); 25.6 (21.7-30.0); 24.6 (20.7-29.6); 22.4 (20.7-26.0). Every interval is low and misses 35. Truths 59 (5) and 90 (3) all contain the truth
but run to the 150 bound. Criterion 4 fails. In these simulations a true 35 gives estimates and intervals close to the
real ones (20.3; 20-23.7), so the real interval should not be read as excluding values somewhat above 24.

