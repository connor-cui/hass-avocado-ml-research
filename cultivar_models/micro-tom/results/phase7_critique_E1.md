# Critique E1: code and numbers, oracle f0 and onset precision (2026-12-13)

DR = `cultivar_models/micro-tom/results/phase7_dev_results.md`. I reviewed the scripts at 2620c24 and 37691ae; `sealed/` was not opened and no fits were run. Both scripts were rerun from scratchpad copies and **reproduce the committed outputs exactly** (diff 0; same NaN cells). Items E2 / 37691ae already settled are not repeated: NaN cells, the linear grid, false "unreachable" flags, and "lower than SITAR".

## Findings

1. **BLOCKING: oracle f0's gain over the peak shift comes from the shift oracle's fill before t=0, not from onset or kinetics.** In the take-off range the gap acts as a pure time shift. Across gaps 0.01-0.6 the peak height and half-max width stay constant (C020 37.6 / 5.79 d; C064a 8.76 / 9.47 d). In P04 the shifts are negative, so nothing is filled: oracle-f0 and peak-shift curves agree to 0.01 log10 and score the same (0.553 / 0.553). P05 (+5.4/+6.4 d) and P09 (+3.5 d) need positive shifts, and there `shifted` (`form_compare_mt.py:37`; still so after the t=0 fix) holds the first 6-7 points at the cold curve's t=0 value. For C064a that is log10 0.63, where the model's own pre-climacteric runs 0.11-0.55. That fill is the entire "non-timing gain" (C064a 0.66 vs 0.33). DR:232 ("more than shifting the whole curve"), DR:238 ("sharpens the forecast peak") and E2 item 3 ("reshapes the peak") are wrong. *Fix:* delete them, and say that with kinetics fixed, f0 equals a time shift that has the model's own pre-onset segment.

2. **BLOCKING: the same fill handicaps SITAR in the matched peak-shift pair.** SITAR's natural spline is defined before t=0 (linear beyond the boundary knot), but `shifted` replaces it with a constant. SITAR's shift oracle at s=0 with the same shifts:
   - fill-free, spline evaluated directly: P04 0.400, P05 **0.490**, P09 0.856; lab mean 0.582;
   - lower-knot hold: P05 0.624; lab mean 0.627;
   - with the fill: P05 0.904 (old) / ~0.714 (t=0 fill).

   The model's fill-free counterpart is oracle f0 by exact root (gaps 0.526, 1.178, 0.559, 0.227, 0.108, 0.082, 0.215): P04 0.553, P05 0.379, P09 0.624; lab mean 0.519, pooled 0.513.

   *Fix:* use one rule, each method's own pre-onset extension. Rerun `oracle_onset`/`onset_precision` and replace "0.684 vs 0.694". On this check it is about 0.52 vs 0.58-0.63, mixed by lab (SITAR better in P04).

3. **SHOULD-FIX: rebuild onset precision without the fill.** Larger positive draws get more fill, so the s-curve partly measures the fill. *Fix:*
   - SITAR: evaluate h at `t25 - bbar - (sh+e)*rate`;
   - model: take the gap whose peak is at obs_peak + 15 d, simulate from 0 and read at `t + 15 - e`. This is exact by item 1.

4. **SHOULD-FIX: the design's "beats its cold start" is unreported for SITAR.** In the old output SITAR beats its cold start (0.742) only up to s = 2 d (0.734; 0.769 at 3 d). Compute it in code for both methods (`onset_precision_mt.py`, summary block).

5. **MINOR: the new grid crosses the cold-start floor.** `GAPS = geomspace(0.01, 8, 400)` (`oracle_f0_mt.py:24`) puts about 96 points below the 0.05 floor in `cold_f0` (`evaluate_mt.py:120-124`). They all give the same f0, so `oracle_gap` could read 0.01 while 0.05 is used. No current series is affected (smallest root 0.082). *Fix:* start the grid at 0.05.

6. **MINOR: tie rule.** In `nearest()` (`oracle_f0_mt.py:39-42`) the grid stage takes the first minimum, not the one closest to the pooled gap. *Fix:* apply `prefer` there too.

7. **MINOR: degenerate curves count as peaks.** At gaps of about 5 or more the curve is flat (max ~0.002) and its argmax is t=0. *Fix:* exclude curves below about 1 % of the take-off maximum.

8. **MINOR: the target peak is noise-sensitive.** C064a's top points are 48.90 (d 11) and 48.73 (d 12). Moving the target 1 d shifts the oracle score from about 0.33 to 0.27. The method is still score-blind. *Fix:* disclose, or use a parabola vertex through the top three points.

## Checks passed

Dense-grid `mech_cold` matches the scored prediction (same T, scale 0, t=0 start; diff 5e-8). Middle row is 22.0 C or the stated temperature. Pooled gaps are above the floor. Selection never sees the score. Draws are shared across methods. Apart from item 2's fill (used at DR:233), I found no bug favouring the model.
