# Final blocking-only check of protocol draft v0.8

AI review (fresh subagent; read the protocol, the claim page, the v0.7 confirmation findings, and read-only
`model/ailsa_craig/fit_ac.py` and `evaluate_ac.py`), 2026-12-13. Summary written by Claude.

**v0.7 blocking items**
- Section 5 stop rule: FIXED.
- Section 8 bounds, the 1 % rule, the SHA-256 and f*: FIXED. The bounds match LOG_LO/LOG_HI, the code is unchanged
  since the tag, and the parent SHA-256 at the tag matches.

**Remaining blocking item:** section 8's f0 "gap scale" and gap bound do not exist in `fit_ac.py`, which fits logit
f0 in [-8, 6]; gap floors exist only in `evaluate_ac`. Fix: logit f0 in [-8, 6]; the test fails if logit f0 <=
logit f*(T).

**Should-fix**
1. The f* profile interval range (0, 1).
2. The fold-win margin for variants is m_dev.
3. kclim_ref is at T_REF = 283 K.
4. "Stops after Phase 2" vs assessment at the Phase 3 freeze.
5. The SITAR warm-start priors (`templ_warm` SD 5 and 1).

**Verdict:** not yet; one line fixes it, and then it is research-grade to freeze (pending the student's hypothesis
sentence).

**Resolution:** all six items are fixed in draft v0.9 (deviations log, 2026-12-13).
