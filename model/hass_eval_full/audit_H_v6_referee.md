# Referee review of abstract H v6 (Model-IT 2027)

AI-written (Claude), 13 Dec 2026. This is a read-only review: no project file was changed except this one. Two small
checks were run in the session scratchpad. They are not committed results, and section 7 gives their exact scope.
Reviewed: `docs/hass_abstracts_v6_DRAFT.md` (H v6 only; the E v6 notes were not reviewed), DIAGNOSIS.md sections 1-12
with the wording correction, SCORECARD.md, `diag_threshold.py`, `threshold_rigour.py`, `threshold_practical.py`,
`repair_harness.py` outputs, `repair_candidates_DECLARED.json`, the matching `results/*.json`, the novelty report,
the two research notes it cites, `mechanism.py`, and the local Gwanpua, Qian & East (2018) PDF (Tables 1-2,
section 3.2).

## Verdict

**Accept after major revision, as a poster. An oral is realistic once the fixes below are made.** The framing as a
validity map fits the venue, the hash-locked testing is unusually careful for Model-IT, and the threshold is a real,
exactly computed property of the published equations. The draft has four problems:

- It overstates the temperature result. The model beat the temperature-blind forecast on only 2 of 4 hash-locked
  temperature data sets, but the draft says it "transferred".
- The cold-side mechanism depends on an assumption the draft never states: ethylene-free store air.
- The uncertainty band is labelled as covering more parameters than it does.
- The repair sentence has a rounding error, an undefined metric, and a "storage memory outside the loop" conclusion
  that its own result does not support.

The draft is 295 words. The replacement in section 6 is 298 words.

## 1. Is the central claim mathematically correct?

**Yes, the core statement is correct.** I checked it against `mechanism.py` and Table 2 of the paper.

- In `rhs`, d(gas)/dt = Vmax·k_clim·g/(0.016+g)·r(1-r) − k_diff·(g − chamber). With chamber = 0, every state with
  g = 0 is an equilibrium, for any r. Linearising in g gives the transverse eigenvalue
  λ = Vmax·k_clim·r(1−r)/0.016 − k_diff. The r-equation is itself proportional to g, so it adds nothing at first
  order. λ = 0 exactly when the loop gain G = Vmax·k_clim·r(1−r)/(0.016·k_diff) equals 1.
- Hand recomputation: G(283 K) = 0.49×0.35×0.24×0.76/(0.016×1.36) = 1.4376. Then
  1/T* = 1/283 + R·ln G/(59000 − 19000) gives T* = 277.08 K = **3.93 °C**, which matches `threshold_rigour.json`.
  At 2.7 °C, λ = −0.0826 d⁻¹, so over 28 d the gas falls by e^(−2.31) = 0.099, a tenfold fall. This confirms the
  2.7 / 5.0 °C practical bounds.
- The finite-difference Jacobian agrees to within 0.2 % away from T*. At 4 °C the gap (0.0064 vs 0.0047 d⁻¹) shifts
  T* by only about 0.02 °C, because dλ/dT ≈ 0.077 d⁻¹ per °C there.
- Table 2 confirms Ea_clim = 59000 ± 7800 J mol⁻¹ (the climacteric-switch rate, not biosynthesis, whose Ea was fixed
  at 0) and Ea_diff = 19000 ± 10000. Calibration was at 5, 10 and 20 °C.

**Four caveats are missing or misstated.**

1. **Ethylene-free store air (major, not stated anywhere in the draft).** The ethylene loss and the slower ripening
   after cold storage both exist only because chamber ethylene is set to 0 (M0's "chamber-0.0" run). With any
   external ethylene c, gas below T* settles at c·k_diff/|λ| instead of decaying. My scratch run (central parameters,
   28 d storage, then 20 °C) gave these results:
   - At 0.01 µL L⁻¹ (10 ppb), internal gas *rises* 1.5-2.3-fold at 1-2 °C, and the post-storage contrast changes
     sign from +0.16/+0.10 to −0.06/−0.07.
   - At 0.1 µL L⁻¹ (the project's own frozen alternative chamber value), the contrast is −0.13/−0.15.
   - The warm-side runaway is unchanged or worse: −0.54 at 7 °C in ethylene-free air, −1.72 at 7 °C with
     0.1 µL L⁻¹.

   So the stability result is exact, but its *cold-side consequence* is conditional on perfectly ventilated or
   scrubbed air. Gwanpua et al. also calibrated with measured exogenous ethylene as an input (their barrels
   accumulated fruit ethylene; section 3.2), so ethylene-free air is itself outside their calibration conditions.
   The model still fails after cold storage either way (−0.07 against an observed −1.00), but "the errors reversed
   because of the threshold" becomes "the errors reversed, in the ethylene-free air we assumed, because of the
   threshold". This must be stated.
2. **"so ... crosses one at 3.9 °C" makes the activation-energy gap carry the whole result.** The 40 kJ/mol gap only
   makes G depend on temperature, which guarantees a crossing somewhere (P(Ea_clim ≤ Ea_diff) = 0.07 %). Where the
   crossing falls is set by the *level* of G: the Sobol first-order index of k_diff is 0.50-0.58, and the reference
   gain is 1.44. The novelty report already makes this point (its second wording correction). The fix is to say
   "the gain falls on cooling and, at published values, crosses one at 3.9 °C".
3. **The 90 % band does not cover "the published parameter uncertainty".** It draws only five loop parameters (Vmax,
   k_diff, k_clim and the two Ea) as independent marginals. Table 2 also gives Km,clim = 0.016 ± 0.007 (44 % SD) and
   fclim,0 = 0.24 ± 0.08. Both enter G directly, and T* is very sensitive to fclim,0 (6.0 °C at r = 0.20, 1.7 °C at
   r = 0.30; `threshold_rigour.json`). My scratch redraw (400,000 draws, same truncation rule) gave:
   - five parameters: about −9.4 to 12.9 °C (committed figure −9.9 to 13.1 °C from 4,000 draws);
   - plus Km,clim and fclim,0: about **−23 to 22 °C**.

   Treating the parameters as independent probably *overstates* the spread, because the joint fit constrains their
   combinations. Either way, the label has to name what was drawn, for example "five loop parameters drawn
   independently". The poster should say that the location is poorly constrained.
4. **The threshold is computed at the model's fixed starting ripeness** (r0 = fclim,0 = 0.24). This is implicit and
   acceptable in 300 words if caveat 3 is fixed. The poster should show T*(r).

The "extrapolation below the 5 °C calibration limit" caveat is present ("below the calibration range"). Of the
draws, 43 % put T* above 5 °C, which is another reason to keep the band in the same sentence. "Model property" is
implied by "of the published equations", which is adequate.

## 2. Overclaims, sentence by sentence

| # | Draft text | Problem | Replacement |
|---|---|---|---|
| a | "Across temperature it transferred" | Under hash-locked scoring it beat the temperature-blind forecast on 2 of 4 external temperature data sets and lost on 2 (Hopkirk 1991, 1992; the 1992 verdict was "does not transfer"). SCORECARD lists "beats a temperature-blind forecast in general" under *does not support*. This is the most serious overclaim. | "Across ripening temperature it beat a temperature-blind forecast on two of four data sets (1964: mean absolute log error 0.077 against 0.387) and lost on two" |
| b | "overall it matched Q10 = 2 and fitted Arrhenius rules" | Close to the scorecard's wording, but "matched" reads as validated parity. Part of the evidence is post hoc (H1-e, TE-1). | "doing about as well as Q10 = 2 overall" |
| c | "never beat assuming no storage effect" | True of the *verdicts*, but M0 had the lower point error in DB-S (0.373 vs 0.407, 9/13 sources) and in ST-1 (0.172 vs 0.204). In the repair harness metric M0 beats BLIND 0.635 vs 0.729 (10/13 sources). A reader who later sees those numbers will think the sentence was spun. | "lost to assuming no storage effect in two of four tests and was indistinguishable in two" |
| d | "(post hoc, 13 sources: ...)" | The two quoted bands come from **3 sources** (≤ 2.5 °C: 12 rows, 5 blocks) and **4 sources** (8-12 °C: 13 rows, 8 blocks), not 13 (`eval_full.json` S.by_storage_T). "log-ratio" needs its reference. | "(post hoc; log ratio of days to ripeness, stored against least-stored, observed against predicted: −1.00 against +0.15 at 0 to 2.5 °C, three sources; −0.95 against −1.59 at 8 to 12 °C, four sources)" |
| e | "A linear stability analysis ... accounts for this pattern." | "This pattern" is the pattern of *errors*. The analysis explains why the *model's* prediction changes sign, and only in ethylene-free air (section 1, caveat 1). It does not explain the error sizes: moving T* to 0 °C made LOSO error worse (0.700 vs 0.635). The novelty report itself says never to write "explains the errors". | "Linear stability analysis of the published equations explains the model's reversal." |
| f | "...so the ethylene loop's gain crosses one at 3.9 °C (90 % range over the published parameter uncertainty −9.9 to 13.1 °C)" | Caveats 2 and 3 in section 1. | "...so the ethylene loop's gain falls on cooling and, at published values, crosses one at 3.9 °C, below the calibration range (90 % range −10 to 13 °C, five loop parameters drawn independently)" |
| g | "In a four-week store the model's internal ethylene falls tenfold below 2.7 °C ... whereas stored fruit show no ethylene loss." | (i) This holds only in ethylene-free air. (ii) The cited note (`cold_storage_ethylene_physiology.md`) says there is **no published internal-ethylene time series for 'Hass' at 0-12 °C**. The evidence is basal *production* at 5 °C, where the model itself is near-neutral. "Show no ethylene loss" is absence of evidence presented as evidence. The decisive contrast is the ripening outcome, which is measured. | "In ethylene-free air, four weeks below 2.7 °C cut the model's internal ethylene tenfold and above 5.0 °C raise it tenfold; real fruit stored at 0 to 12 °C ripened faster afterwards." |
| h | "Measured skin permeance activation energies (0 to 16 kJ mol-1) suggest the mismatch is physical rather than a fitting accident." | The values are apple skin permeance to O2, CO2 or ethane ('Braeburn', 'Golden Delicious'), not avocado ethylene. No avocado value exists (the note's own gap). "The mismatch" is ambiguous: it can be read as model against fruit, which permeance data cannot speak to. k_diff also lumps solubility. | Delete (the replacement does this to make room for the required caveats). If words allow: "Apple skin permeances (0-16 kJ mol-1) make a low-energy loss plausible, so re-tuning it is not an obvious fix." |
| i | "To our knowledge, this is the first stability analysis of a calibrated fruit ethylene model." | The search covered the 37 papers citing this model plus a non-systematic look at others. The report lists three gaps: no Scholar/Scopus full-text search, Model-IT proceedings 2008-2019 unread, and the same group's 2021 *low-temperature* kiwifruit model unread, which is the most likely place for a prior result. A category-wide "first" is the claim a referee from that group can refute. | "To our knowledge this property of the model has not been reported." (The threshold_novelty.md wording, shortened.) |
| j | "Neither moving the threshold nor adding three declared storage-memory terms outside the loop improved cross-validated storage error (development: 0.63 against 0.64; empirical storage-age rules 0.41)." | See section 4. | See section 4. |
| k | "Cold-chain twins can use this model's temperature response, but need a storage memory acting outside the ethylene loop before they predict shelf life after cold storage." | (i) "Can use the temperature response" needs the calibration-range limit, given item a. (ii) The prescription is not supported: the one term that was purely outside the loop (A, enzyme priming) made LOSO error worse (0.704 vs 0.635), and the other two act on k_clim, inside the loop. | "Twins can use its temperature response within the calibration range, but not its post-storage shelf-life predictions." |
| l | Title: "A hidden 4 °C ethylene threshold" | "Hidden" suggests concealment. A bare "4 °C" hides a band from about −10 to 13 °C. | "Where can a ripening model be trusted in the cold chain? An ethylene-loop threshold near 4 °C in a published 'Hass' avocado model" |

## 3. Status labels

- **Correct:** the 1964 result is a hash-locked test (H1-a). The band means are marked post hoc. The repair result is
  marked development.
- **Presented as tested when it was not:** "Across temperature it transferred" sits straight after "under
  hash-locked rules". The reader takes it as the hash-locked verdict, and that verdict was 2 of 4. The Q10/Arrhenius
  comparison mixes a hash-locked secondary (H1 HC) with post hoc analyses (H1-e, TE-1). The replacement avoids the
  issue by using the scorecard's "about as well as" wording.
- **Unlabelled post hoc material:** the stability analysis, T*, the band and the tenfold bounds are post hoc and
  model-only. SCORECARD calls the threshold explanation "a post hoc, unaudited diagnosis" (rows D-1/D-2 have no audit
  file). "Linear stability analysis of the published equations" makes the model-only status clear. "Explains the
  model's reversal" is a statement about the model, so no test label is needed. The draft's "accounts for this
  pattern" did need one, which is a second reason to change it.
- **Process gate:** the novelty report's action list requires two independent critiques of the threshold analysis
  (item 6) before any abstract quotes it. Until those are committed, DIAGNOSIS sections 10-12 remain unaudited.
- **Do not cite:** `results/history_match.json` records `n_points: 8`, and its log stops at 500/2049. It is an
  incomplete run. The abstract does not use it; keep it that way.
- The word "hash-locked" is used correctly throughout.

## 4. The repair sentence: is the metric clear?

**No. There are also three factual problems.**

1. **Rounding error.** M0's LOSO MAE is 0.6347, which rounds to **0.63**, not 0.64 (`repair_harness.json`). As
   written, "0.63 against 0.64" invents a 0.01 gain that is not in the data. Quote three decimals ("0.627 against
   0.635"), or say "no change (0.63 for both)".
2. **Undefined metric.** "Cross-validated storage error" does not tell the reader what is measured. It is the
   source-weighted mean absolute error of within-lot log contrasts in days to firmness ≤ 15 N, scored leave one
   source out over 13 sources and 98 contrasts. It is also a different quantity from the 0.077 in the temperature
   sentence and from the DB-S 0.373/0.407. The minimum fix is "leave-one-source-out error in log days to ripeness",
   plus a reference ("for the original").
3. **"Outside the loop" is wrong for two of the three terms.** In the declaration, K is "storage-only damping of the
   climacteric-switch rate k_clim", and C acts "on post-storage k_clim and both enzyme rates". k_clim is the loop's
   own rate constant. Only A is outside the loop, and A alone did worse (0.704). Say "three declared storage terms".
4. **Choice of metric.** On the declared secondary (peak-matched) metric, the nested procedure is *worse* than M0
   (0.678 vs 0.617). Quoting only the primary is acceptable because it was declared first, but do not describe the
   result as "near-equal". "Did not reduce" is the honest summary of both.
5. **Optional context for the poster:** the empirical rules' 0.41 comes from rules that did not pass their own
   hash-locked test (E-AGE, ST-1). That is fine as a development comparison, but do not call them validated.

Replacement: "Refitting the loss activation energy or adding three declared storage terms did not reduce
leave-one-source-out error in log days to ripeness (development; 0.627 against 0.635 for the original; empirical
storage-age rules 0.41)."

## 5. Would Model-IT accept it, and as oral or poster?

- **As drafted:** probably accepted as a **poster**. A careful referee from the Massey group, which built the model,
  would flag item a (transfer), item i ("first"), and the unstated ethylene-free-air boundary. The last one matters
  most, because that group calibrated with exogenous ethylene as a measured input and will notice. Those flags cost
  credibility out of proportion to the words involved.
- **After the fixes:** a solid accept. An oral is plausible on Day 3 (Modelling for post-harvest management and
  quality): the validity-map framing matches the digital-twin theme, the abstract reports honest failures with
  numbers and a named cause (as the 2023 accepted abstracts did), and the student is eligible for Young Minds. The
  main thing still limiting it to a poster is density: about twelve numbers in 300 words. If the organisers want
  fewer, cut the 8-12 °C band first. Keep the 0-2.5 °C band, because it carries the sign reversal.
- Keep the oral preference. Referees grade the abstract; the programme committee assigns the slot.

## 6. Replacement H v6 (298 words by `wc -w`)

**Title:** Where can a ripening model be trusted in the cold chain? An ethylene-loop threshold near 4 °C in a
published 'Hass' avocado model

Cold-chain digital twins reuse published ripening models outside their calibration, rarely mapping their validity.
We tested an ethylene-driven 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C, unchanged on
independent experiments from 1964 to 2025 under hash-locked rules, asking why it fails where it does. Across
ripening temperature it beat a temperature-blind forecast on two of four data sets (1964: mean absolute log error
0.077 against 0.387) and lost on two, doing about as well as Q10 = 2 overall. After cold storage it lost to assuming
no storage effect in two of four tests and was indistinguishable in two. Its errors reversed with storage
temperature (post hoc; log ratio of days to ripeness, stored against least-stored, observed against predicted:
-1.00 against +0.15 at 0 to 2.5 °C, three sources; -0.95 against -1.59 at 8 to 12 °C, four sources). Linear
stability analysis of the published equations explains the model's reversal. The climacteric-switch rate rises with
temperature faster than ethylene loss through the skin (activation energies 59 against 19 kJ mol-1), so the ethylene
loop's gain falls on cooling and, at published values, crosses one at 3.9 °C, below the calibration range (90 %
range -10 to 13 °C, five loop parameters drawn independently). In ethylene-free air, four weeks below 2.7 °C cut the
model's internal ethylene tenfold and above 5.0 °C raise it tenfold; real fruit stored at 0 to 12 °C ripened faster
afterwards. To our knowledge this property of the model has not been reported. Refitting the loss activation energy
or adding three declared storage terms did not reduce leave-one-source-out error in log days to ripeness
(development; 0.627 against 0.635 for the original; empirical storage-age rules 0.41). Twins can use its temperature
response within the calibration range, but not its post-storage shelf-life predictions.

Notes on the replacement:
- The skin-permeance sentence was dropped to make room for the required caveats. Restore it (item h wording) only if
  something else is cut.
- "−10 to 13" rounds the committed −9.9 to 13.1 (4,000 draws). The 200,000 draws in `threshold_rigour.py` do not
  save T* quantiles. Recompute and commit them from that sample before quoting, so the band traces to a file.
- Update the source table: "never beat" becomes "lost in two of four, indistinguishable in two" (H3-b, H4 matched
  cells; DB-S, ST-1). "No ethylene loss" is replaced by the ripening outcome (DIAGNOSIS section 2; SCORECARD ST-3).
  "First stability analysis" becomes "not reported (37 citing works)". The 0.63/0.64 row becomes 0.627/0.635.
- Keywords: consider replacing "external validation" with "model structure", since most of the storage evidence is
  development or post hoc. This is optional.

## 7. Scratch checks run for this review (not committed results)

Both scripts live only in the session scratchpad and use the project `.venv` and the unchanged `mechanism.py`.
- `chamber_check.py`: two-phase runs (28 d at 1/2/4/7/10 °C, then 20 °C) with chamber ethylene 0, 0.01 and
  0.1 µL L⁻¹, central parameters. Cold-side contrast at 1 °C: +0.161 / −0.057 / −0.132. At 7 °C: −0.537 / −0.708 /
  −1.721.
- `band_check.py`: closed-form T* over independent truncated-normal draws. Five loop parameters: 90 % range −9.4 to
  12.9 °C. Adding Km,clim and fclim,0: −22.7 to 22.4 °C.

If the student wants these in the record, they should be rerun as committed post hoc scripts (for example a chamber
sensitivity of the four band means at 0, 0.01 and 0.1 µL L⁻¹), labelled post hoc and model-only.

## Required fixes, ranked

1. Replace "Across temperature it transferred" with the 2-of-4 statement (item a). It overclaims a hash-locked
   result.
2. State the ethylene-free-air condition on the cold-side mechanism (items e and g). With 10 ppb store ethylene the
   model's cold-side sign is already correct, so the "reversal" explanation is conditional.
3. Fix the repair sentence: 0.6347 rounds to 0.63, not 0.64; define the metric; drop "outside the loop", because two
   of the three terms act on k_clim; drop the "storage memory outside the loop" prescription from the last sentence
   (items j and k, section 4).
4. Relabel the band as "five loop parameters drawn independently" and say "at published values" before 3.9 °C
   (item f). Including Km,clim and fclim,0 widens the band to about −23 to 22 °C.
5. Change "accounts for this pattern" to "explains the model's reversal" (item e).
6. Narrow "first stability analysis of a calibrated fruit ethylene model" to "this property of the model has not
   been reported" (item i).
7. Replace "stored fruit show no ethylene loss" with the measured ripening outcome; there is no 'Hass' internal-
   ethylene series at 0-12 °C (item g).
8. Replace "never beat assuming no storage effect" with "lost in two of four tests and was indistinguishable in two"
   (item c).
9. Give the source counts for the bands (3 and 4 sources, not 13), and give the reference for "log-ratio" (item d).
10. Drop or rewrite the skin-permeance sentence: the values are apple O2/CO2 data, not avocado ethylene (item h).
11. Title: drop "hidden" and write "near 4 °C" (item l).
12. Process: commit the two independent critiques of DIAGNOSIS sections 10-12 before submission, and do not cite the
    incomplete `history_match.json` (8 points).
