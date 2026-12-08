# Study 3c v2 phase-0 failure: AI audit (8 Dec 2026, Claude subagent, read-only)

**Verdict.** The phase-0 failure is genuine and computed correctly; "Study 3c v2 STOPPED at phase 0 / FAILED" is the
correct status. The root cause is a protocol design error: the iteration budget was too small for the ESS rule. It is
not a code bug, and it does not show that Pyro NUTS is unreliable. No further attempt is allowed under the protocol's
`attempt_limit`.

**Checks.**
- Hashes match, and the hash came before the run.
- ArviZ axis convention (chain, draw) is correct. `rhat(method="rank")` in arviz_stats 1.3.3 already returns
  max(bulk, folded).
- The banana potential and its truth (mean [0, 1], variances [1, 2.25]) are correct. The Gaussian truths are
  consistent.
- The recording subclass does not change the sampler.
- On the banana, the moment checks passed (max z 1.33, variance error 15%, 2 divergences in 4,000). Only R-hat 1.021
  and bulk ESS 255 failed. Bulk ESS 255 is about 6% efficiency, so an R-hat near 1.02 is ordinary noise at that ESS.

**Defects** (none invalidates the failure):
1. **Medium-high, design.** The protocol and code use 1,000/1,000 iterations, reduced from the draft's 1,500/2,000
   with no stated reason and no check against the self-test rule. That budget cannot reliably give ESS ≥ 400 on a
   curved target.
2. **Medium.** The `study3c2.py` docstring says the model was "chosen by the preregistered 3c-D rules" and describes
   `Reduced`, but the protocol's model is `BatchAge`.
3. **Low-medium.** The batch-age pilot was not saved as an artifact; it is now saved in
   `results_study3c2/pilot_batchage.log`. The switch departs from 3c-D R1/R2/R5 (which kept V_max and kclim per barrel
   and shared only kdiff) and was not described as a departure.
4. **Low.** `lobo` stops through a FileNotFoundError instead of a clean message; the outcome is correct.
5. **Low.** The interpreter is not recorded in `selftest.json`. (The traceback paths point to the base Python 3.12
   stdlib that `.venv_dl` is built on, which is expected for a venv.)

**What may be concluded.** Study 3c v2 gives no hierarchical posterior, no tau_f estimate and no primary result. It
says nothing about whether pooling batch age helps, or about mechanism versus GP. The only finding is methodological:
at 1,000/1,000 iterations, Pyro NUTS with a dense metric gave accurate moments but too little ESS on a 2-D banana to
meet the preregistered rule.
