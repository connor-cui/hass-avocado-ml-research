# Pre-freeze review 2 of 2: methods and statistics review of protocol draft v0.6

AI review (a fresh subagent that read the protocol, the claim page, the inclusion differences, the inventory and the
clusters), 2026-12-13. Summary written by Claude. Not a human review.

**Verdict: not yet.** The design is sound: the split rule and exposure readings are mechanical, development and test
are kept apart, and the wording matches the G tiers. But five gaps leave room for choices after values are seen.
Each can be fixed by rewording.

**BLOCKING**
1. **When H1 passes is undefined (11.1 vs claim page 6b).** State that H1 is tested only at G >= 6, by a sign-flip
   test of mean d >= 0 (no margin). At G 3-5, an interval below 0 is not a pass. H2: sign-flip on d_j(warm) - D.
2. **Which package goes to the test (sections 10, 13.3).** Variant passes, multiple passes, V3's trigger, and the
   V1/V5 overlap with the verdict sets are all open. Fix: always score the primary package; a passing variant is a
   labelled secondary.
3. **The Bayesian summary is underspecified (11.3).** It needs:
   - the units and log base of d, and the likelihood N(mu, tau^2) with the within-lab SE handling;
   - which tau scale gives the single P;
   - the definition of "development between-lab SD", with a floor;
   - the computation method, committed before scoring.
4. **The temperature grid applies to the model only (11.4).**
   - The comparator should be evaluated at each grid T with the same weights, with d_j(T) defined.
   - The tie rule for mixed labs (P04) is missing.
   - The development "labs improved" count is not covered.
5. **Phase 4 design exclusions can be decided by people who saw values (section 2).**
   - Define X3 now: a sealed jar during the measurement incubation is not X3; sealed for the whole storage period is.
   - Ambiguous Methods: keep the series and label it.
   - A metadata-only subagent decides from Methods text.
   - Also report results with the excluded series included (claim page section 5).

**SHOULD-FIX**
- **Section 3 vs claim page 3 (DPA).** The paper's own stage label decides; log the conflict.
- **Section 6.** Do weights enter the test lab mean? Is a sparse series in a test lab scored?
- **Section 8 fit acceptance.**
  - An objective tolerance and the definition of a failed profile interval.
  - Whether recovery and scale-symmetry are pass/fail or reported only.
  - Full-development fits vs fold fits.
  - The definition of a cold-start model failure (11.5).
- **Section 5.** Go/no-go is assessed once, at Phase 3. If Phase 4 later leaves fewer than 2 folds, claim page 6d
  applies.
- **Section 4.** Name the earlier full-text contacts with test papers (C300, C153, the C132 Results text, the C017
  download), and give the row for screener-strict combined with any-series (G = 2, descriptive).
- **Section 5 Pisa.** C111 went to development by cluster rule (c), so claim page 6e is moot for Pisa.
- **Section 8.** Confirm that no test lab contributed to the Ailsa Craig parent fit.
- **11.8.** Late clusters only through the frozen search with metadata-only screening; and what happens if nothing is
  scored by 2027-11-30 (claim page 6c).
- **11.3.** The detectable effect: 80 % power, one-sided 0.05, t-based.
- **Section 8.** Avocado values in the identifiable parameterisation.
- **Precondition.** The student's hypothesis addendum must exist before the freeze.

The t interval at G 3-4 assumes normality, which cannot be checked, and it is wide. That is acceptable at the
estimation tier with the claim page's wording.
