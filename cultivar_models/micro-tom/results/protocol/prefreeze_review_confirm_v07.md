# Pre-freeze confirmation review of protocol draft v0.7

AI review (fresh subagent; read the protocol, the claim page, the two earlier reviews, the inventory and the
clusters), 2026-12-13. Summary written by Claude. Not a human review.

**Verdict: not yet; one short rewording pass.**
- Every earlier BLOCKING and MUST-FIX item is FIXED, except two that are PARTLY fixed:
  - s_dev has no rule if fewer than 2 folds remain;
  - the hypothesis sentence is still absent (a freeze precondition).
- Roles are unchanged and check out against the inventory (test P03, P13, P17, P27; folds P04, P05, P09; P10
  fit-only; secondary P28 and C132b; C442 unverified design). The G counts are correct.

**BLOCKING**
1. **Section 5.** "Otherwise stop after Phase 2" now follows the Phase 4 sentences; it must attach to the
   freeze-time conditions.
2. **Section 8.** Parameter bounds are unnamed and "1 % of a bound" has no scale. Name `fit_ac.py` LOG_LO/LOG_HI at
   the tag plus an f* bound, define 1 % of the range on the fitting scale, and give the full parent SHA-256.

**SHOULD-FIX**
- Cross-references: the grid rule is 11.3, but sections 3 and 5 say 11.4, and section 10 points to 11.2.
- **m and s_dev:** use grid-weighted scores for mixed folds; name the comparator for variant vs package (m_dev).
- **11.4:** define the sign-flip p; give the 90 % interval at G >= 6 too; specify or drop "power recomputed from
  s_dev".
- **H2:** the model's warm-start fit and the scored points are unspecified.
- **11.8:** add the claim page condition "the other arm's freeze confirmed"; rules for late series from existing
  clusters and for exposed late clusters.
- **Section 8:** the 5-of-100 and f0 > f* tests go beyond the claim page; add one rerun or log a deviation.
- **Log as deviations:** the weighted d_j vs the claim page's plain mean; lab-weight renormalisation in fits.
- **Limitations to record:** normality at G 3-4; the C017 download; the CAN09/UC Davis overlap; unverified point
  counts (G could drop to 2); chilling sources from search excerpts.
- **Minor:** the duplicate precondition line in section 16; the uniform grid's step.
