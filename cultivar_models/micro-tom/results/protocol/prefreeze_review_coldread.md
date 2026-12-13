# Pre-freeze review 1 of 2: cold read of protocol draft v0.6 (findings to fix in v0.7)

AI review (a fresh subagent that read only `docs/micro-tom_protocol_DRAFT.md`), 2026-12-13. Summary written by Claude.
Not a human review. Status: **to be fixed by rewording in v0.7, together with review 2 (methods/statistics, still
running)**.

**MUST-FIX**
1. **Section 11: the verdict cannot be computed from the protocol alone.**
   - d_j has no stated sign or form, and the margin m of 11.2 is never used.
   - s_j in E is undefined.
   - There is no win/loss/tie rule with m, and no H1 pass criterion at G 3-5.
   - The verdict wording points to claim-page rows. (These are defined in claim page sections 5-6; restate them in
     the protocol.)
2. **Missing consequences.**
   - Section 10: what happens if a variant passes, or several pass, or the package loses to SITAR in development?
   - Section 8: what a "transfer failure" leads to (the claim page 6c and section 5 say: a loss in every test lab,
     and the fallback is scored as a labelled secondary).
3. **Fold count.**
   - Section 8 hard-codes 3 folds, but section 5 lets Phase 4 change the count, and the strict structure gives 2.
   - The 75 % rule is undefined at 1-2 folds.
   - The go/no-go wording should say "development clusters" vs "folds" consistently.
4. **"Qualifying" is ambiguous (section 5).**
   - "Counts for the test only under 11.4" is unclear.
   - "Cultivar confirmed" vs the background rule (Volcani); section 15 #4 still says "(if cultivar confirmed)".
5. **Test scoring is not specified.**
   - Which series in a test lab are scored.
   - Whether the mock or sparse weights apply.
   - How the comparator handles unstated temperatures on the 11.4 grid.
6. **Section 11.8.** What happens if the conditions are unmet on 2027-11-30. Clusters joining by addendum is
   discretionary, so labs could be added after development results are seen.
7. **Section 16.** The hypothesis sentence is missing (the student owes it).

**SHOULD-FIX**
- Section 3: "DAA alone does not set a stage" vs "immature green (for example 32 DPA)". There is no class for
  constant temperatures outside 20-26 C. Does X4 cover 12.5 C?
- Section 5: an unexposed cluster with only sparse primary series goes to development (spends a test lab).
- Section 8: fit acceptance mixes reported items with pass/fail tests; "best objective" needs a tolerance; f* is
  missing from the transfer table.
- Sections 10 and 13: V3's "systematic post-peak residual" is undefined; "3 x the 10 % margin" doesn't say 10 % of
  what.
- Header: "before any value is viewed" overclaims, given the seen and partly exposed series.
- Section 15 #6: "mock-only" contradicts sections 5-6 (P04 also has C018a and C117).
- Section 2, Phase 4: only item 4 and X3 are covered, not a stage axis or a temperature found by a digitiser.
- Undefined terms: Phases 3/4/7/8, pooling protocol, partly exposed, QSS, "Gwanpua v2", "bug fix 11", four-source
  check, tolerance, sigma_t.

**MINOR**
- Section 15 table order; the basic screener-contact rule is not listed there.
- Section 11.3: power is given at G 6/8 while the expected G is 3-4; the figures need a source (the claim page,
  section 4).
- Section 8: "measured tomato density" overclaims for 1000.
- V5 duplicates the likelihood sensitivity.
- The Bonferroni divisor ("variants tried") is chosen after results.
- Section 2: "memory rule" and "AGENTS.md" are internal jargon.
