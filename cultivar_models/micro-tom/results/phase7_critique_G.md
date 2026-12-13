# Critique G: rate oracles and informed early points (2026-12-13)

DR = `results/phase7_dev_results.md`, FS = `docs/micro-tom_model_it_facts_sheet.md`. Both scripts rerun from scratchpad copies (`scratchpad/g/`); every number reproduces. Correct: `shared[name]` reaches `predict`, stretch direction, prior mean, design commit before outputs.

1. **BLOCKING (over-claim). DR:297-300, FS:38.** "Only the initial state absorbs the timing error" and "supports 'the error sits in the onset state'" break the avoid-list at FS:68. The oracle actually separates a time *shift* from a time *rescaling*. P04 half-height widths: cold 8.9 d, oracle f0 6.5-8.9 d, kclim 0.9-5.7 d, stretch 1.6-6.5 d. f0 is the model's only shift-like knob, and it was free per series in training, so the shared rates were fitted to training widths. Untested shift sources (day-0 definition, a lag) would score the same. *Fix:* "the cold-start error behaves like a time shift; in this model only the initial state produces one, while a rate change or stretch hits the peak day but distorts the width. Compatible with an onset-state error."

2. **SHOULD-FIX. DR:291-292; oracle_rates_mt.py:57-62, evaluate_mt.py:120-124.** It is not "kclim alone". f* depends on kclim, and the gap rule ties f0 to f*: at the optimum, logit f0 moves -0.4 to -2.3 (P04) and +0.6 (P05). The same tie caps the reachable peak at 6.9 d in P05/P09, giving unflagged misses of 4.1, 5.1 and 2.8 d. *Fix:* flag the misses and write "kclim, with f0 following f*".

3. **SHOULD-FIX. DR:282, 287, 295-296.** The P04 Vmax/Km oracles are degenerate:
   - f* is near its maximum (logit -0.1), and C111 has no f*;
   - predicted log range 0.01-0.03;
   - C111 misses by 2.0 d, unflagged;
   - "equal to 3 decimals" fails at the lab mean (0.700/0.699 vs 0.701).

   "Best: Km_clim 0.669" therefore ranks flat curves and bound hits. *Fix:* fail any oracle with a log range < 0.1, exclude failures from the means and drop the ranking.

4. **MINOR. DR:277, 238-239.** "Equals multiplying every rate by c" is inexact: Vmax and Km are concentrations here. True scaling also multiplies efflux by c and moves the phi0 floor of c0. Write "the cold curve at c·t". Lines 238-239 still say the rates and the stretch were untested; update them.

5. **BLOCKING (false). DR:317-318, FS:39.** "Worse than its cold start ... in P04 and P05 alike" is wrong. In P05 the model improves at k = 2-3 (1.255 to 1.196/1.175), and C064b improves at every k. SITAR gets worse in P05 (0.886 to 0.902 at k = 3), so its recovery is P04 only (2 series). *Fix:* give the per-lab pattern and write "SITAR improved in P04 (2 series)".

6. **BLOCKING (mechanism contradicted). DR:319-324, FS:39.** The fit is neither "insensitive to f0" nor noise-driven. The fitted logit f0 runs to its lower bound lfs+0.02:
   - P04: bound mu-0.073, fits -0.05 to -0.07;
   - P09: bound mu-0.312, fit -0.309.

   This delays the predicted peak from 11 to 13-14 d (observed 5 and 8 d), and from 21 to 28 d in P09. The driver is level. The cold curve overpredicts the first readings by 0.9-1.5 log units (P04) and 1.4-2.5 (P09). Under qss, C0 = Vmax·kclim·f0(1-f0)/kdiff - Km collapses as f0 approaches f*, so lowering f0 is cheaper than moving the lab scale (which moves only -0.01 to -0.14, SD 0.6). This level-onset confound breaks "onset must come from harvest information". *Fix:* replace the hypothesis and drop the consequence and FS:39's "so ..." clause. Declare any rerun (centred early points) first.

7. **SHOULD-FIX (fairness). early_points_informed_mt.py:46, 53, 69, 89.** The priors are unmatched:
   - ±1 SD in peak days is 6.7-13.3 (P04), 2.4-14.0 (P05) and 1.5-26 (P09) for the model, against SITAR's 2.2-2.7 d;
   - the P04 gap SD is the 0.25 floor (raw 0.053);
   - lb = lfs+0.02 truncates one side and sits below the 0.05 cold floor;
   - the level SD is 0.6 for the model vs 1.0 for SITAR.

   *Fix:* disclose, or match in peak days.

8. **MINOR. DR:325-326.** P09 is uninformative for both methods. The model's cold 0.018 is a 2-point fluke, and SITAR scores 0.2648-0.2649 at every k even though its shift moves 2.2 d. Without P09 the model goes from 0.971 to 1.170 and SITAR from 0.793 to 0.714 (flat 0.705). *Fix:* report these alongside.
