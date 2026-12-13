# Critique C: Micro-Tom Phase 7 additions of 2026-12-13 (development only)

I recomputed every table number from the saved fold JSONs. Primary, grid, gapmed, gapwmed, scale0p1, scale10, E1, E3 and V2 all reproduce to the stated rounding, as do m = 0.0759, the categories and the mean gains. The E1 threshold f* matches the modified take-off condition Vmax kclim f(1-f)^(1+cap) > kdiff Km, and qss_c0 matches too. `prob._logit_fstar` and `evaluate_mt.fstar` both route to it. The V3 trigger is still not met when residuals are centred per series (fold means -0.69, +1.61, -0.15).

## Findings

1. **BLOCKING (addendum 1 text).** `phase7_diagnostics_summary_dev.md:101-108`; code `diagnostics_mt.py:230`. The aligned residuals are not centred, so the bin means mix level offsets with changes in which series fill each bin. Series means run from -1.81 (C018a) to +1.18 (C064b), and the bin beyond 6 d holds only C018a, C064b and C106a. With residuals centred per series (the shape score's own scale):
   - The aligned pre-peak-to-peak bins read -0.74, -0.02, +0.30, +0.59, against -1.29, -0.02, +0.80, +1.10 unaligned. The hump **halves; it does not disappear**.
   - The post-peak bin means are -0.11 and +0.15, so the -0.62 / -1.29 "shortfall" comes from level offsets.
   - Measured from each series' own peak, the observed decline is faster than the aligned forecast in 6 of 7 series (all but the 4-point C020). C064b is -0.05, not "slower".

   "Lab-dependent in sign", and the link to E1 that rests on it, are not supported. Fix: centre `ra` per series, re-bin, rewrite lines 101-108 ("alignment halves the hump; the forecast stays too broad around the peak"), and drop the E1 sentence.

2. **SHOULD-FIX.** `phase7_dev_results.md:79-83`. The E1 P09 fit has **Vmax at its bound** (`bounds_pass` False), so under the section 8 rules that fit fails acceptance. Cap and Vmax trade off. This is not disclosed, and "does not help" rests on that fold. Two more points:
   - cap >= 1e-3 cannot represent a slower decline.
   - "Training set holds the four P04 series" does not explain the difference: P05's training set holds them too. What changes in P09 is that C064a/b are in training.

   Fix: disclose all three points.

3. **SHOULD-FIX.** In the `--unres-scale` runs only the comparator is refit. `--reuse-fit` (`evaluate_mt.py:223-228`) keeps the model fit, trained on unscaled values, but SITAR is refit on the rescaled training series (C020, C064a/b). That is why P09's S_comp moves (0.344 to 0.365 / 0.350) even though C106a is not rescaled. A x10 scale is 2.3 log units against a lab-scale prior SD of 0.6, so a refit model would differ. `phase7_dev_results.md:54` and deviations row 42 ("fits unchanged; only ... the scored values change") are inaccurate. Fix: say so, or refit the model when the CPU is free.

4. **SHOULD-FIX.** `--gap-stat` changes only the model's pooling. The SITAR cold shift `bbar` stays the lab-weighted mean (`evaluate_mt.py:278`). The bolded P05 "win" (`phase7_dev_results.md:60`) compares a median-pooled model against a mean-pooled comparator. Fix: apply the same statistic to `bbar` (cheap; no ODE fits) or state the asymmetry, and remove the bold.

5. **SHOULD-FIX.** Deviations log rows 42-43:
   - Both rows have 4 cells under a 5-column header, so the **Label column is missing**.
   - Row 43 says "written here before each is run", but git shows E1 code at 3886a94 (12:41), the E1 P04 result at 2bda36b (13:02) and the row at 97bbb63 (13:23). Only the STATUS entry (6e89d25) came before the run.

   Fix: add the label cells ("post hoc", "exploratory") and state that the E1 row was added after its P04 fold ran.

6. **SHOULD-FIX (over-claiming).**
   - "7 series, 4 labs" (`diagnostics_summary:133`): the held-out evidence is 7 series from **3** labs, since P10 is training-only.
   - "Roughly competitive" (`:133`) and "ties or beats" (`:124`) need context. Form differences (±10 d) are +0.008 (P04), -0.025 (P05) and +0.262 (P09). Those ties use shifts optimised on the scored points, which hit the search edge for C111 and C064b, and P05 benefits from SITAR's two-humped template.
   - The table totals (`:118`) are unweighted series means at the middle T (P04 0.868 / 0.827 against the official 0.897 / 0.877; gap 0.195 against 0.188). Label them.
   - Timing's share depends on the shift range: 0.11 of 0.195 at ±10 d, 0.13 at ±6 d.
   - `phase7_dev_results.md:98-101` says the shared mechanistic shape separates the model from SITAR. Addendum 2 says P04/P05 form ties and the loss is timing. Reconcile the two.

7. **MINOR.** E3 (`phase7_dev_results.md:93-101`):
   - The cold forecast uses scale 0 and the shape score ignores level, so E3 can act only indirectly. It also widens the prior SD from 0.6 to 1.0 at the same time. "Shared peak height is not what separates" is therefore too strong.
   - "Fails the section 10 rule as a variant": section 10 says exploratory items are never tested. Write "would not meet".

8. **MINOR (code).**
   - `summarise_dev_mt.py:12-13`: a garbled `sys.path` line and a duplicate import.
   - The `:5` docstring example (`--variant lolo_V2_mt`) globs nothing; the working tag is `V2_mt`. Assert that 3 folds were found.
   - `base_start` (`evaluate_mt.py:184`) chooses the E3 mapping by `nl_base == len(prob.labs)`. That would mis-map if the series count equals the base lab count. It is harmless now (4/7/8 against 3/4/4), but key it on the E3 flag.
   - `group_gap:106-109` returns a median before checking `v2`, so `--v2 --gap-stat median` silently drops V2. Raise an error instead.
   - The summariser recomputes m per set (scale10: 0.0705). Section 11.2 defines one m; use 0.076 throughout. No category changes.
   - Critique A's range is given as +0.19 to +0.42 at `:68` but +0.02 to +0.41 at `:140`.

## Overall judgement

The verdict arithmetic is sound. The rule script implements sections 10 and 11.2/11.3 correctly, every number reproduces, and the primary verdict (1 tie, 2 losses; fails) stands. The post-hoc and exploratory runs are labelled as never changing the verdict. The interpretive layer is weaker:
- The time-aligned residual addendum draws its post-peak and "timing explains the pre-peak hump" conclusions from uncentred residuals. Centred, they do not hold.
- The two post-hoc sensitivities treat the model and SITAR differently.
- The E1 P09 fit fails acceptance without saying so.

With 7 held-out series from 3 labs and oracle-tuned shifts, the honest reading is narrower: timing is a large share of the gap in P04/P05, and the form loss in P09 is real. "Competitive shape" should not be claimed. Fix items 1-6 before these sections feed any abstract.
