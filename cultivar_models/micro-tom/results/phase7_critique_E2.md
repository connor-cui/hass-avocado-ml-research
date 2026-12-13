# Critique E2: fairness and interpretation of the oracle sections (2026-12-13)

DR = `phase7_dev_results.md`. Scripts and the three saved CSVs were read and recomputed read-only; `sealed/` was not opened.

## Findings

1. **BLOCKING: the onset-precision table compares different series sets.** `onset_precision_lolo_primary_mt.csv` has NaN cells (SITAR: C064a from s = 2, all of P05 from s = 4; model: C064a from s = 4; 3 series left at s = 6). One NaN draw spoils a cell (`np.mean`, `onset_precision_mt.py:62`) and `groupby().mean()` (`:68-69`) drops it silently. SITAR's s = 4 value (0.756) averages P04 and P09 only; the dip comes from P05 being missing, not from P09 (DR:268-270). The 6 d row covers 3 series, and the cold-start comparison at DR:265-266 compares 7 series with those 3. *Fix:* count the failed draws, use nanmean inside each series, give n for every cell and recompute DR:256-270.

2. **BLOCKING: "lower than SITAR in 2 of 3 labs, pooled 0.549 vs 0.598" (DR:231-234) is not like-for-like.** C064b and C106a are labelled unreachable: the f0 oracle missed their peaks by 1.29 and 1.17 d, while SITAR was aligned exactly. In P09 exact alignment to a weekly-sampled peak hurts (SITAR 0.344 to 0.779), so the model's "win" there comes from not being aligned. On the 5 reachable series SITAR is better: pooled f0 0.526 against SITAR 0.492. The "unreachable" label is probably a grid artefact. Both sit at grid points 2 and 4 of the linear grid (`oracle_f0_mt.py:23`) and each `peak_range` spans the observed day, so DR:245 is unproven. *Fix:* use a log-spaced grid or root-finding on the peak day and rerun. The head-to-head stays the matched peak-shift pair (0.684 vs 0.694). Report f0 only as a within-model attribution.

3. **SHOULD-FIX: Q1, the extra degree of freedom.** A SITAR size oracle would change nothing: size is additive on the log scale (`baseline_sitar_mt.py:25`) and `shape()` centres z (`evaluate_mt.py:60-62`); there is no velocity effect. The asymmetry is that the model's gap moves timing and also reshapes the peak. The non-timing gain (shift oracle minus f0 oracle) is 0.30 in C064a and close to 0 in P04 (-0.06 to +0.02). It is not tuned to the score (to the model's credit), but SITAR has no matching channel. *Fix:* disclose it; for a fair test give SITAR a time-stretch set by a score-free rule (e.g. observed rise-to-peak time), or compare peak shift with peak shift only.

4. **SHOULD-FIX: "the timing error sits mainly in the cold-start onset state" (DR:235-237).** f0 can absorb the error; that does not locate its source. f0 trades off against kclim, Ea and the 22 C assumed for 3 of 4 P04 series (critique B: f0 weakly identified). *Fix:* run a matching kinetic or temperature oracle (gap fixed, vary T or kclim25 to match the peak). Until then write "compatible with".

5. **SHOULD-FIX: "most of the model's extra cold-start error is peak timing" (DR:206-207).** The model's cold peak-day errors are no larger than SITAR's: RMS 5.6 vs 6.2 d, and in P05 5.9 vs 8.5 d. The same timing error costs the model more. Pooled, its extra error falls from 0.141 to 0.036 when both are aligned. *Fix:* "the model's curve is penalised more by the same timing error; aligning both removes most of the difference".

6. **SHOULD-FIX: maturity reading (DR:240-242).** The low end (0.12) is the second grid point, and the gap also absorbs temperature, unit-offset and lab effects. *Fix:* label the maturity link a hypothesis.

7. **SHOULD-FIX: Q3, "practical target 2-3 days" (DR:267).** The model's rows are complete to 3 d, but in P04 (4 of the 7 series) the model crosses the flat curve between 2 and 3 d (0.662 and 0.736 vs 0.701). The s = 0 reference already contains peak-sampling error (weekly sampling in P09). Errors are unbiased Gaussians, and the step from maturity measure to peak day is not modelled. *Fix:* "in this check, peak-timing errors up to SD 2 d raised the model's error from 0.68 to 0.74, still below the flat curve's 0.87 (lab mean)". Drop "practical target".

8. **MINOR:** `peak_range` hides the coarse grid steps; say under each oracle table that series are unweighted at the middle temperature.

## Abstract claim (300 words; 1-2 sentences)

> In an exploratory check on development data (7 series, 3 held-out labs) that gave each forecast the observed peak day, an upper bound that uses the scored series, the transferred model's shape error fell from 0.94 to 0.68, similar on average to the SITAR comparator's 0.69 (mixed by lab). Most of the model's cold-start deficit therefore disappears once ripening onset is known, which would need a harvest-maturity measure the source studies do not report.

**Phrases to avoid:** "beats / outperforms / lower than SITAR"; "2 of 3 labs"; "matches SITAR"; "kinetics are correct / sound / validated"; "the error sits in the onset state"; "41 % improvement" as a headline; "practical target of 2-3 days"; "within 0.02 of SITAR"; "forecast" for oracle numbers; "upper bound" without "uses the scored series"; "significant"; "test"; "first transfer".
