# Digitisation agreement rule (Phase 4 operational detail; fixed before any Micro-Tom value was digitised)

AI-written (Claude), 2026-12-13, ~02:45 EST. This fills in "beyond tolerance" for the `dig-disagree` label (protocol
v1.0, section 6) and the re-digitisation pass (claim page section 5). The same rule applies to development and test
series. It is written before any pass exists.

1. **Matching points.** Each point of pass A is paired with the nearest pass-B point in time. A pair matches in time
   if |t_A - t_B| <= max(0.25 d, 0.5 x the smallest gap between consecutive points of the series). Points with no
   partner are disputed.
2. **Value agreement.** Work in z = ln(y + c), with c from protocol section 7 (0.1 uL kg-1 h-1 for fresh-weight
   rates, otherwise 1 % of the series maximum). A pair agrees if |z_A - z_B| <= max(0.05, 2 sqrt(tA^2 + tB^2)),
   where tA and tB are each pass's reported point tolerance, carried to the z scale.
3. **Final value of an agreeing pair:** the mean of the two passes in z (the geometric mean of y + c, minus c); the
   time is the mean of the two times.
4. **Disputed points** go to a third, independent re-digitisation pass C, which digitises only those points.
   - The final value is the median of A, B and C in z.
   - If C agrees with neither A nor B under rule 2, the point stays disputed.
5. **Series label.** A series with any point still disputed after pass C gets the `dig-disagree` label (weight 0.5).
   It is never excluded for disagreement.
6. **Reported for every series:**
   - the number of points per pass, matched pairs and disputed points (before and after pass C);
   - the median and maximum |z_A - z_B|;
   - the SHA-256 of each pass file and of the final file.
   For test series, the sealed comparator reports only these numbers, never values.
7. **Earlier digitisations** (seen series only: protocol section 4) may serve as pass A or B, labelled, never alone.
