# What goes wrong with the current Hass model: full post hoc diagnosis (13 Dec 2026)

AI-written (Claude), overnight session; the student writes the conclusions. **Post hoc and descriptive.** Every row
used here was already scored once (database test `07004f1`). Nothing in this file is a test; it locates failures so a
fix can be designed and then tested on data not used here.

Scripts: `eval_full.py` (metrics, `results/eval_full.json`, `results/rows.csv`) and `diag_threshold.py` (mechanism,
`results/diag_threshold.json`). Unit: block-centred log days to ripe within one fruit lot (S blocks: same lot,
endpoint and ripening temperature, two or more storage histories). 136 rows, 38 blocks, 13 sources.

## 1. Headline metrics (storage blocks)

| Model | Row MAE | Source-weighted MAE | Within 25% | Contrast r | Pairwise order concordant |
|---|---|---|---|---|---|
| M0 frozen mechanism | 0.540 | 0.371 | 27% | 0.28 | 73% |
| BLIND (no storage effect) | 0.542 | 0.409 | 31% | – | – |
| FIT-LOSO (2-feature rule, other sources) | 0.367 | 0.246 | 43% | 0.50 | 80% |
| E-AGE (kappa 0.35, in-sample) | 0.367 | 0.240 | 46% | 0.48 | 80% |
| E-AGE (kappa refitted leave-one-source-out) | 0.381 | 0.253 | 43% | 0.45 | 80% |

- M0 gets the direction of storage right 86% of the time, but its contrasts correlate only r = 0.28 with observed ones.
- M0's 90% intervals cover 85% (50%: 41%, 80%: 74%); PIT is roughly uniform (KS p = 0.43), mean CRPS 0.31.
- Residual variance is 42% between sources for M0 and 39-54% for every model, including the fitted rule
  (between-source SD about 0.55 log units even for the best rule). Lot/source heterogeneity is a large, separate
  problem from the storage form.

## 2. Failure 1 (largest, structural): the storage response flips at 3.9 C

Observed vs M0 mean log contrast (stored minus least-stored condition in the same lot):

| Storage temperature | n | Observed | M0 |
|---|---|---|---|
| <= 2.5 C | 12 | -1.00 | **+0.15** (predicts slower ripening after storage) |
| 3-5 C | 37 | -0.53 | -0.11 |
| 5.5-7.5 C | 46 | -1.08 | -0.75 |
| 8-12 C | 13 | -0.95 | **-1.59** (fruit ripen in storage) |

Mechanism (`diag_threshold.py`). In the published ODE the internal-ethylene loop, linearised at the start state
(R0 = 0.24), has net growth rate lambda(T) = Vmax k_clim(T) R0(1-R0)/0.016 - k_diff(T). Because ethylene action
(Ea 59 kJ/mol) is more temperature sensitive than diffusion loss (Ea 19 kJ/mol), lambda changes sign at
**T\* = 3.9 C** for the central parameters:
- below T\*, stored model fruit lose internal ethylene (28 d at 1 C: 1% of the fresh level) and ripen about 16%
  more slowly after storage than unstored fruit;
- above T\*, autocatalysis grows exponentially (28 d at 7 C: 1,650x; at 10 C the fruit is ripe in storage).

Across the frozen Monte Carlo draws, T\* spans -9.9 to 13.1 C (90% range); 66% of draws put it between 0 and 12 C,
inside commercial storage. So M0's storage uncertainty is mostly uncertainty about which side of a knife-edge the
storage temperature falls on. Real fruit show no such threshold: 2-6 weeks at any temperature from 1 to 12 C
shortens later ripening by roughly 40-60% (consistent with the earlier literature note
`research_notes/Hass chilling storage and UDE fixes/avocado_chilling_ripening.md`, Q1, and with the sealed Dixon 2008
post hoc finding that all 40 stored treatments ripened sooner than controls).

This is a property of the published model's structure at temperatures it was never calibrated for (the 2018 fit used
constant temperatures, no storage transfers), not a coding error.

## 3. Failure 2: endpoint mismatch

- On the eating-ripe endpoint (10 sources, the endpoint closest to M0's firmness milestone), the average storage
  effect is about right (observed -0.47 vs M0 -0.57; M0 MAE 0.29, BLIND 0.30, FIT 0.23).
- Climacteric-peak (Chaplin 1984, Vuthapanich 1995) and shelf-life (Donadon 2009) rows show effects about 2.5x larger
  (-1.18, -1.33) and carry most of M0's error. Using M0's own climacteric milestone (efflux peak) for those rows cuts
  their MAE from 0.75 to 0.63 (Chaplin 0.72 -> 0.53), so part, not all, of the gap is the milestone choice.

## 4. Failure 3: absolute level and lot speed

- Unstored/least-stored reference rows: observed days are 1.14x (eating ripe) and 1.30x (climacteric) M0's.
- The model's single New Zealand calibration batch sets one ripening speed; lots that ripen more slowly overall also
  progress more slowly in storage, which a fixed-speed model cannot represent.

## 5. Smaller findings

- Storage duration: within every source the observed effect grows with storage dose (13/13 negative within-source
  slopes; median -0.10 log units per 20 C-equivalent day vs M0 -0.05), but between sources duration explains little.
- Maturity (dry matter, season) is coded for only 47 rows from 3-4 sources; no clear pattern; too sparse to use.
- Leave-one-source-out influence: no single source changes M0 - BLIND by more than 0.04 or M0 - FIT by more than 0.05.

## 6. What a fix must do (design targets, from development data)

1. Remove the ethylene drain below about 4 C (stored fruit must not ripen more slowly than unstored ones).
2. Make storage progress much less temperature sensitive between 1 and 12 C, and stop 10 C storage from finishing
   ripening within 4 weeks unless the lot is fast.
3. Carry lot speed (e.g. from the lot's unstored control or its dry matter) into storage progress.
4. Predict the endpoint actually measured (firmness vs climacteric).
5. Put between-source variance into the interval.

Any fix designed from this file must be tested on data not used here (see the overnight research pass,
`research_notes/Hass storage ethylene threshold fixes/`).

## 7. Intervals for a new source (added 03:20; `eval_intervals.py`, leave-one-source-out conformal on contrasts)

| Model | 90% coverage (rows / source-weighted) | Mean 90% width (log days) | Interval score 90 (source-weighted) |
|---|---|---|---|
| M0 + conformal | 0.74 / 0.85 | 2.57 | 4.63 |
| FIT-LOSO + conformal | 0.77 / 0.85 | 1.95 | 3.96 |
| E-AGE-LOSO + conformal | 0.76 / 0.84 | 1.74 | 3.88 |
| BLIND + conformal | 0.81 / 0.83 | 2.13 | **3.35** |

Even intervals built from other sources' residuals under-cover rows (heavy-tailed, source-clustered errors) and are
very wide (a 90% band of 2.6 log units is a 13-fold range in days). For a new source the between-source spread
dominates, and no current model gives a useful storage interval. Exploratory zero-parameter variants
(`explore_fixes.py`: System-1 basal ethylene; lot-speed scaling from the lot's own control) changed contrast MAE only
from 0.80 to 0.74-0.90.

## 8. Exploratory: ethylene-independent competence creep does not rescue the structure (`explore_competence.py`)

Adding, during storage only, dR/dt += a exp(Ea_c ...) max(Rc - R, 0) on top of the System-1 basal ethylene term
(grid a 0-0.5/day, Rc 0.26-0.5, Ea_c 0 or 19 kJ/mol; 85 combinations; chosen leave-one-source-out):
source-weighted contrast MAE 0.660 (firmness milestone) and 0.638 (endpoint-matched) vs M0 0.635 / 0.617 and
basal-only 0.646 / 0.629. The selected creep is always the smallest non-zero value. Raising R (or internal gas) in
storage moves the fruit toward the autocatalytic take-off, so any gain at cold temperatures is paid for by earlier
ripening in warmer storage. Within this loop structure, more storage progress and a flat temperature response
cannot both be had; the storage memory has to enter somewhere other than R or gas (research pass pending).

## 9. Notes added 13 Dec (overnight)

- Weighting: the source-weighted MAEs in section 1 (0.371 / 0.409 / 0.246) average rows within each source; the
  database test (0.373 / 0.407 / 0.248) averages block means within each source. Both are reproducible; the
  preregistered numbers are the database test's.
- Figure `figures/fig_threshold.png` (+ .svg and the plotted data `fig_threshold_data.csv`; `make_fig_threshold.py`):
  A, loop gain G(T) with the 5-95% band over parameter draws; B, the model's storage effect after 14/28 d vs the
  observed band means.
- `SCORECARD.md`: every scored evaluation of M0 with corrected numbers (compiled by a subagent from committed files;
  rows D-1/D-2 for tonight's work are post hoc and unaudited).
- Deep research (3 of 4 notes in): no physiological evidence that Hass loses internal ethylene in cold storage; the
  model's 19 kJ/mol diffusion activation energy has no measured basis; ripening competence advances without softening
  (Arpaia 2015); a powered new literature blind test (about 12+ sources) is not available.

## 10. Threshold rigour (13 Dec, `threshold_rigour.py` -> `results/threshold_rigour.json`; model-only, post hoc)

- **Exact local behaviour.** Gas-free states are equilibria of the published equations; the starting gas is about
  1e-4 of the 0.016 half-saturation constant, so the closed-form transverse eigenvalue lambda(T, r) is the real local
  behaviour. A finite-difference Jacobian of the full 8-state system gives the same gas-mode eigenvalue to within 0.2 %
  at 0, 2, 6, 10 and 20 C (at 4 C, where lambda is near 0, it mixes with near-zero enzyme modes: 0.0064 vs 0.0047).
- **Threshold depends on ripeness at harvest.** T* = 3.9 C at the model's fixed start r0 = 0.24, falling to -1.0 C at
  r = 0.5 (maximum loop gain). Below T*, r cannot advance during storage (gas decays), so the fruit stays on the cold side.
- **Probability over parameter uncertainty** (200,000 draws, frozen Table 2 rule) that the model's stored fruit lose
  ethylene: 74 % at 0 C, 69 % at 1 C, 63 % at 2 C, 50 % at 4 C, 29 % at 7 C, 13 % at 10 C. Production Ea <= loss Ea
  in only 0.07 % of draws, so a threshold somewhere is near-certain under the published uncertainty.
- **What controls it (Sobol, 2^16 base samples).** The level of the gain is mostly k_diff (S1 0.50 at 2 C, 0.58 at
  10 C), then Vmax and k_clim. How the gain changes across the storage range (10 C vs 2 C) is decided only by the two
  activation energies (Ea_diff total index 0.61, Ea_clim 0.40). Ea_diff is the least constrained input (19 +/- 10
  kJ/mol). The hybrid-ML network's MCMC misses are also all on k_diff (reference repair, 2b), so the same parameter
  limits both inference and storage behaviour.
- **What would remove it.** With other parameters central, Ea_diff of 35.3 kJ/mol puts T* at 0 C and 37.6 kJ/mol at
  -1 C (about 1.7-1.9 published SDs above the estimate). Measured skin-permeance activation energies are being checked
  in the deep research (note threshold_novelty.md).

**Wording correction (13 Dec, from the deep-research report).** The 59 kJ/mol is the activation energy of k_clim, the
climacteric-switch rate; Gwanpua et al. fixed the biosynthesis activation energy at 0. Read "production Ea" above as
"climacteric-switch (k_clim) Ea". T* = 3.9 C lies 1.1 C below the 5 C lower calibration temperature, so it is an
extrapolation of the published fit; it is a property of the model, not a measured physiological threshold.

## 11. Practical threshold (13 Dec, `threshold_practical.py` -> `results/threshold_practical.json`; model-only, post hoc)

For a store of D days the model's internal ethylene changes by exp(lambda D). With central parameters it falls more
than 10-fold below 1.3 C (14 d), 2.7 C (28 d) or 3.1 C (42 d), and rises more than 10-fold above 6.0 C (14 d), 5.0 C
(28 d) or 4.7 C (42 d). For a four-week store the model is near-neutral only between 2.7 and 5.0 C, a 2.3 C window
inside the 4-6 C commercial holding range Gwanpua et al. (2018) cite. Over parameter draws (independent marginals; no
covariance published): P(T* > 5 C, i.e. above the calibration range) = 0.43, P(0 <= T* <= 12 C) = 0.67, P(T* < 0 C) = 0.26.

## 12. Declared storage repairs, nested LOSO (13 Dec, `repair_harness.py` -> `results/repair_harness.json`)

DEVELOPMENT evidence (all 98 contrasts from 13 sources already scored; post hoc candidate set; declaration
`repair_candidates_DECLARED.json` committed in d397a1b before the run, sha256 9e9ea987...). Source-weighted contrast MAE,
firmness milestone (peak-matched in brackets):

| Model | LOSO MAE | vs M0 (wins/losses, sign-flip p) |
|---|---|---|
| M0 frozen | 0.635 (0.617) | - |
| A enzyme priming | 0.704 (0.689) | 9W/4L, p 0.25 (worse on average) |
| A+K + storage k_clim damping | 0.704 (0.689) | identical to A (m = 1 chosen everywhere) |
| A+C + signed chilling dose | 0.627 (0.632) | 9W/4L, p 0.96 |
| CTRL-EA Ea_diff refit | 0.700 (0.700) | 7W/4L, p 0.33 (worse on average) |
| **NESTED (whole procedure)** | **0.627 (0.678)** | **-0.007, 9W/4L, p 0.96** |
| BLIND / E-AGE-LOSO / FIT-LOSO | 0.729 / 0.414 / 0.411 | - |

- **Verdict by the declared rule: no gain.** The nested procedure (which picks A+C in 13 of 13 folds) is not better
  than the frozen mechanism (p 0.96), and every mechanistic variant trails the empirical rules by about 0.21-0.29
  (NESTED vs E-AGE-LOSO 2W/11L, p 0.005). Re-tuning the threshold alone (Ea_diff, chosen 35 kJ/mol in sample, the
  value that moves T* to 0 C) does not help out of sample either.
- **Boundary:** A+C picks c = 2.0, the top of the declared grid, in every fold. A wider grid was not declared and is not
  run here; any extension would be a new declared amendment and stays development evidence.
- **Reading.** Simple storage-memory terms placed outside the loop, and moving the threshold, do not repair the
  storage response on these data; the empirical storage-age rules remain far better. This supports reporting the
  threshold as a validity limit of this model class rather than claiming a fix.

**Correction to section 12 (fact-check, `audit_H_v6_factcheck.md`).** Only arm A (enzyme priming) acts outside the
ethylene loop. K damps k_clim during storage and C scales post-storage k_clim, so both act on the loop's own switch
rate. Read "storage-memory terms outside the loop" in section 12 as "one storage-memory term outside the loop (A) and
two on the climacteric-switch rate (K, C)". The section 2 band means rest on 3 sources (<=2.5 C, storage 0-1 C) and 4
sources (8-12 C band, storage 8-10 C), not on all 13.

## 13. History matching (13 Dec, `history_match.py` n = 2048 + `history_match_topk.py`; POST HOC, development)

Scrambled Sobol sample of 7 storage-relevant parameters over Table 2 mean +/- 3 SD; every database condition
simulated; targets are the four storage-band means (3, 8, 7 and 4 sources), implausibility cut-off 3.
- **No falsification.** The band means are too uncertain (few sources per band) to rule the structure out: with zero
  model discrepancy 18.5 % of points have every band implausibility below 3 (firmness milestone; 22.9 % peak-matched).
  The published central values sit just outside (I = 2.55, 3.06, 0.13, 1.63; the 3-5 C band fails), and survive with
  any discrepancy SD >= 0.05.
- **Direction.** The points that match the flat observed pattern best shrink the activation-energy gap: the best 20
  have a median k_clim - k_diff Ea gap of 6.8 kJ/mol (best 100: 18.6; all points 34.0; published 40), and 20 % of the
  best 20 have no gap at all. Most survivors still keep a gap (96 % at discrepancy 0.2), so this is a tendency, not a
  requirement, and with the declared LOSO repair (section 12) re-tuning Ea_diff alone did not help out of sample.
- Not used in the abstract (300-word limit; it adds no clean claim). Useful for the full paper as a consistency check.
