# Critique F: oracle section (DR) and Addendum 2 (DS), 2026-12-13

DR = `cultivar_models/micro-tom/results/phase7_dev_results.md`, DS = `.../phase7_diagnostics_summary_dev.md`. Read-only; `sealed/` not opened; no runs.

**Verified:** every number in the DR oracle and precision tables and every number in the DS Addendum 2 table matches the CSV/JSON files. The ±10 d values come from `form_compare_lolo_primary_mt_shift10.csv`. The SITAR refit equals the stored score (diff 0). There are no failed draws and n = 7 in every cell. The 45 %/22 %, 11-32 C, 2.3-3.8 d, 0.013 d and gap-range figures are correct. The scripts implement deviations-log row 50 (SITAR evaluated without fill, f0 found by grid plus bisection, grid floor 0.05, tie rule), with two exceptions (items 2 and 4).

## Findings

1. **BLOCKING. DR:222-224, 227: "a temperature change scales every rate together ... not with a uniform rate error".** This is false. Ea_diff is 19 kJ/mol and Ea_clim is 59 kJ/mol (`simulate_ac.py:23-24`), Vmax has no temperature term, and f*(T) moves f0 (`evaluate_mt.py:120-124`). A truly uniform rate scaling is a pure time stretch, which can move any peak day. *Fix:* write "not with an error along the model's Arrhenius temperature path (10-35 C)" and delete "uniform rate".

2. **SHOULD-FIX. DR:220-222: the oracle temperature reads as degenerate in P04.** For C020 and C111 the oracle T is 11.16 C. There the curve is nearly flat: its score equals the flat curve's to 5e-6. "Reaches" the peak day is a bisection artefact at a jump in the peak day. Calling the change "almost unchanged (0.847)" also hides P05 (1.337 to 0.919) and P09 (0.606 to 0.793). Cause: the flat-curve test is ptp ≤ 1e-9·max (`oracle_f0_mt.py:34`). That is far looser than E1-7's 1 %, so row 50's "flat curves have no peak day" has no effect. *Fix:* add a 1 % take-off threshold, or disclose; give per-lab values.

3. **SHOULD-FIX. DR:216-219, 228-229, 241-245: P09 "should not count", yet it is the model's whole lab-mean edge.** Without P09, oracle f0 scores 0.466 against SITAR's 0.445. In the precision table the two are within 0.02 at every s (2 d: 0.562 vs 0.561). Pooled, SITAR is lower up to 2 d. *Fix:* add the two-lab means and do not read the precision table in the model's favour.

4. **SHOULD-FIX. `onset_precision_mt.py:153-154`; DR:245, 251: clipping biases the comparison toward the model.** `np.interp` clamps the target, which cuts the model's onset error back toward the observed peak, while SITAR takes the full error. Affected draws: C020 84/200 at 6 d, C064b 78/200 at 4 d. *Fix:* state the direction of the bias, or use E1-3's exact +15 d construction.

5. **SHOULD-FIX. DR:218: "only because" is an untested cause.** The model's oracle score is also worse than its cold score in P09 (0.606 to 0.624). *Fix:* write "possibly because", and note that both methods get worse.

6. **SHOULD-FIX. DR:226: E2-5 was not adopted.** The model's cold peak-day errors are not larger than SITAR's (RMS 5.6 vs 6.2 d; P05 5.9 vs 8.5 d). *Fix:* add "the same timing error costs the model's curve more".

7. **MINOR. DR:203: "upper bounds" is the wrong term.** Both oracles score worse than the cold forecast in P09. *Fix:* call them a "peak-day-informed reference that uses the scored series".

8. **MINOR. DR:225: "wording agreed with critiques D, E1 and E2".** No critique reviewed this wording. *Fix:* "follows".

9. **MINOR. DR:211 vs 243: 0.518 vs 0.519 (P04 0.553 vs 0.554).** The difference is bisection against interpolation. *Fix:* say so in one clause.

10. **MINOR. DR:250: the 6 d reading.** Pooled at 6 d, the model scores 0.825 against the flat curve's 0.809. *Fix:* add this.

11. **MINOR. DS:146: edge shifts are incomplete.** At ±6 d, C111 (+6.0/-6.0) and C064a SITAR (+6.0) also sit at the search edge. *Fix:* list them.

12. **MINOR. DS:156 contradicts DS:141.** SITAR's main peak is 8-9 d early (2.97 vs 11/12 d), not 5-6 d. *Fix:* "model 5-6 d, SITAR 8-9 d".

13. **MINOR. DS:139-140, 147: "most of the model's loss in P04" holds only at ±10 d.** Timing is 62 % of the loss at ±10 d but 50 % at ±6 d, and the ±10 d tie depends on C111, whose shift sits at the edge. *Fix:* write "about half to most".

14. **MINOR. DS:115 (Addendum 1): best shifts disagree.** It gives C111 +4.1 and C064a +5.0; `form_compare` gives +6.0 and +5.5. This is probably the fill from before the correction. *Fix:* recompute, or footnote it.
