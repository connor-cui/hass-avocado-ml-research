# Critique H: oracle robustness to the fitted package

Checked against the 9 oracle CSV/JSON files and the 6 V4/V1 fold files. Every table number in `phase7_dev_results.md:411-415` reproduces from the CSVs (lab means and pooled, rounded to 3 dp). SITAR columns (`sitar_cold`, `sitar_oracle(_shift)`, shift, peak day) and `flat` are bit-identical across the three packages (max |diff| 0). "V4's better cold score comes from P05" is correct: P05 accounts for 0.161 of the 0.155 gap, while P04 and P09 roughly cancel.

1. **BLOCKING.** `phase7_dev_results.md:423`. The statement that "bound hits in P05" apply here is false for V4. In V4 P05 the Km_clim factor is 0.100 / 0.056 (not at the 0.05 bound), the peak miss is 0.004 / 0.013 d, and it scores 0.361 / 0.368 against oracle f0 0.363 / 0.451 (lab 0.364 vs 0.407). By the declared rule (`deviations_log.md:52`, "if a rate ... scores as well as oracle f0"), in V4 the P05 timing error cannot be put down to the onset state alone. **Fix:** report this, and limit the bound-hit caveat to primary and V1.

2. **SHOULD-FIX.** `phase7_dev_results.md:417`, `facts_sheet.md:38`. "Holds in all three fits" claims too much. Finding 1 applies, and so does finding 3. The declared row (`deviations_log.md:55`) also set no criterion for "holds", so the judgment was made after seeing the results. **Fix:** "The oracle-f0 result repeats in all three fits. The shift-not-rate result repeats in primary and V1, but not in V4 P05."

3. **SHOULD-FIX.** `phase7_dev_results.md:406-423`. V1 P04 and P05 fail `bounds_pass` (kdiff at its upper bound). The section never says this. It is disclosed only at line 74. All V4 folds pass every check, and convergence and threshold pass everywhere. **Fix:** add one line saying the V1 P04/P05 fits fail acceptance, and that V4 failed its section 10 rule (line 53).

4. **SHOULD-FIX.** `phase7_dev_results.md:419-420`, `facts_sheet.md:38`. The by-lab sentence leaves out P09, where the model wins by the widest margin (0.62-0.66 vs 0.86). That one-series lab produces the lab-mean edge "0.52-0.54 vs 0.58". Row 36 of the facts sheet already uses P04 + P05 for this reason. Over P04 + P05, SITAR is slightly lower in every package: 0.466 / 0.482 / 0.464 vs 0.445. **Fix:** give those numbers in both places, and say P09 carries the lab-mean edge.

5. **SHOULD-FIX.** `deviations_log.md:55` vs `phase7_dev_results.md:411-415`. The declared output was model cold, oracle f0 and SITAR oracle shift per lab, but the section gives a table of lab means only. **Fix:** add a per-lab table (P04 / P05 / P09 for each package).

6. **MINOR.** `phase7_dev_results.md:420`. "0.56" for the model in P04: the primary's value is 0.553, so the range is 0.55-0.56. **Fix:** "0.55-0.56".

7. **MINOR.** `phase7_dev_results.md:411`. "model cold" is the middle-grid-temperature score (P04 0.868 / 0.860). It is not S from the variant tables (0.897 / 0.889, lines 48-49). **Fix:** label the column "middle grid T".

8. **MINOR.** `phase7_dev_results.md:418`. "Level with SITAR" hides the fact that the sign flips: the model is lower on lab mean and SITAR is lower pooled (0.513-0.529 vs 0.491). **Fix:** state both directions.
