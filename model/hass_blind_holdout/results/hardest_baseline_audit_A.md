# Hardest baseline: AI audit A (code), 8 Dec 2026, Claude subagent

**Verdict: PASS.** No defect changes a number or a verdict.

- **Order and hashes.** The hash was stamped (17:46:59) and committed (bea13b9) before the run; the results were
  committed in c81299e. The hashes match, and the dependencies are pinned by earlier commits.
- **Xavier medians.** The Kaplan-Meier medians are correct (checked against an independent tie-grouped KM):
  - T3: 10 d at 10 °C vs 4 d at 20 °C (ratio 2.5);
  - T5: 21 d vs 9 d (ratio 2.333).
  All fruit are used, with no eligibility window, as specified. The Ea-from-ratio, Arrhenius, Q10 and blind rules are
  correct.
- **FACTOR predictions** equal `score_holdout_v2`'s central predictions everywhere (0 mismatches).
- **Independent recompute, D1 primary:**

  | Readings | FACTOR mean error | FIT-T3 mean error | Factor wins |
  |---|---|---|---|
  | mean of A and B | 0.0767 | 0.1248 | 4/4 |
  | A only | 0.0837 | 0.1318 | 4/4 |
  | B only | 0.0695 | 0.1176 | 4/4 |

- **Low-severity issues** (no effect):
  - `factor_ratio_10_20_central` hard-codes key column 2.
  - Ties would count as baseline wins under the reverse rule; no ties occurred.
  - `sys.path` ordering could shadow imports; it doesn't now.
- **For the write-up:**
  - The Xavier ratio is coarse: the 20 °C T3 median is 4 whole days, so a one-day shift would move the fitted
    10/20 ratio to between 2.0 and 3.33.
  - D2 is not uniformly "better or tied". FACTOR vs FIT-T3 and vs FIT-T5 is NO CLEAR DIFFERENCE (2 of 3), and BLIND has
    the lower D2 mean error (0.224 vs 0.272). D2 includes the abnormal 30 °C point.
  - The study is post hoc and descriptive.
