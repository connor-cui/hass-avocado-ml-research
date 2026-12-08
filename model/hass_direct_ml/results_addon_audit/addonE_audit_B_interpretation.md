# Add-on E: AI audit B (interpretation and procedure), 8 Dec 2026, Claude subagent, read-only

**Verdict.** Primary NOT MET. The JSON is right, the procedure was followed (hash 04:24:20, run from 04:24:31), and
the E1-vs-E2 secondary does not show that early readings reveal batch age.

- **Primary.**
  - E1 is 6.3% below E0 (0.709 vs 0.757), better in 6/10 barrels; t95 [−0.195, +0.100], p = 0.50.
  - Almost all of the gain comes from T09 (−0.436). Without T09 the mean gain is −0.005.
  - E1 is worse at k = 1 (+0.121) and k = 3 (+0.030), and worse on MAE at every k. The lack of a gain that grows with
    k looks like noise, not information.
- **E1 vs E2** (−0.30, p = 0.023) is not meaningful evidence for the mechanism.
  - E2 (an unshrunk level shift) is worse than doing nothing, so about 85% of the gap is "E2 hurts".
  - The comparison mixes mechanism with shrinkage; the fair control is a shrunk level shift.
  - Multiplicity: Holm over the 4 k = 2 comparisons gives about 0.09.
  - It does not replicate at k = 1.
  - At most this supports "an unregularised offset from early readings is harmful".
- **E3 (V_max).** Numerically best at k = 2 (0.674; it would have "met"), but it was not the primary and it fails at
  k = 1 and k = 3. It must not be promoted (forking path). The V_max shift is about −0.5 × the fclim0 shift: early
  readings pin down one combined direction, not "age".
- **Per-barrel fclim0 shifts.**
  - The sign changes between k = 1 and k = 2 for T02 and T08.
  - Shifts that stay stable across k still make forecasts worse (T03, T10).
  - There is no temperature pattern.
  - The shifts may absorb gas-boundary errors (assumed gas traces for several barrels).
- **Suggested write-up.** Adopted in the README.
