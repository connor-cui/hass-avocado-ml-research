# Blind holdout 2: AI audit A (procedure and code), 8 Dec 2026, Claude subagent

**Verdict.** No defect changes either verdict: P1 is ORIGINAL BETTER (the cap is refuted) and P2 is NO CLEAR
DIFFERENCE. An independent recomputation matches the scorer to 4 decimals.

- **Order verified:**
  - development fit (f212a13) →
  - protocol, freezer and scorer, hashed (99dfe6f) →
  - frozen predictions (61d7e1c) →
  - extraction B (85d69ed) →
  - extraction A, merge and deviations (7eeeb71) →
  - score (aa7be10).

  The hashes match; order rests on commit times and file mtimes only.
- **Code correct.**
  - The freezer runs two phases: 28 d at 5.5 °C uncapped, then ripening.
  - The cap applies only in the CAPPED branch, and it also caps 21 °C, so CAPPED gives 25/21 = 1.00 for any
    T_cap ≤ 21. The development SSE is flat from 20.5 to 21.
  - The development fit and the scorer rules are as preregistered. The censoring path was never exercised.
- **Merge and deviation verified** from the digitiser outputs. A's 2014 series equal its 2015 series in all 9 cells,
  and A and B agree exactly.
- **MEDIUM, secondary only.** 52 of 400 (chamber 0.0) and 94 of 400 (chamber 0.1) draws reach 15 N within about
  0.3 d of transfer: they ripen during the hold, giving r = 1. This pins the ORIGINAL 16 °C lower bound and 25 °C upper
  bound at exactly 1.00, and makes the CAPPED 25 °C interval [1, 1]. Report coverage with this caveat. 18 failed draws
  were dropped silently.
- **MEDIUM, data.** The mid and late 16 °C series are identical in the source (now in
  `deviations_holdout2_postscore.json`). It drives P2's only loss.
- **LOW.**
  - Construct mismatch: the model's ≤ 15 N milestone vs the observed 50%-ripe time with 2-day sampling.
  - Power: n = 3 with need = 3, so any single loss fails P2.
