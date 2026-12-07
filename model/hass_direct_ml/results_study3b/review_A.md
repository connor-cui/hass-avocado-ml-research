# Study 3b, independent review A (code: sampler, log density, diagnostics, validation)

AI reviewer (Claude subagent), 7 Dec 2026. Read code and JSON only; tested a copy of the diagnostics on known synthetic chains.

**Verdict: the kill is valid.** No bug in the sampler, log density or diagnostics could turn the result into a pass. Coverage passed (mu 0.8375; log tau/log sigma 0.90); convergence alone failed, and the chains genuinely do not mix.

## Checks (all correct)
- HMC (study3b.py 162-223): momentum covariance M = 1/minv, kinetic energy p'M^-1 p/2, leapfrog half/full/half, full-Hamiltonian Metropolis per chain, NaN/inf/energy error > 1000 rejected, dual averaging as Hoffman & Gelman 2014 (t0 10, gamma 0.05, kappa 0.75), step frozen at exp(lbar) after warm-up, Stan-style windows 75-100 ... 850-1450 with shrinkage and dual-averaging reset, 50-iteration term buffer.
- Log density (141-152): priors, HalfNormal Jacobians on log scale, masked likelihood, barrier as protocol.
- Diagnostics (227-283): axes correct; rank-normalised split, folded, Geyer ESS. Known-chain test: iid 1.0003/7943; AR(0.9) 1.004/416 (true ~421); one chain of four separated 1.5287/7.15; two-vs-two 1.733/6.06. Real runs 6, 11, 12, 15, 18 (R-hat 1.52-1.54, ESS ~7) match "one chain apart"; run 9 matches two-vs-two; runs 1 and 16 worse.

## Defects (none verdict-changing)
1. Re-run-once rule not applied to validation runs (291-318); protocol ambiguous (rule sits under "required per fold"). Even if all nine borderline runs (0, 2, 3, 4, 7, 10, 14, 17, 19) passed on re-run, the total would be 10/20.
2. Synthetic theta clipped at +/-3 instead of drawn from the barrier density (line 300); 0-5 clipped values per run, unrelated to failure (run 13, the pass, had most clipping).
3. Trajectory length set from the median step size across chains (line 179): chains with small steps get shorter integration time. Valid kernel.
4. The 64-step cap dominated (60-64 mean steps every run): realised integration time ~0.15-1.5 instead of 0.75-2.25; jitter effectively off. Protocol setting, not a bug.
5. Acceptance 0.91-0.96 vs target 0.8 (conservative exp(lbar)); typical.
6. No antithetic ESS correction; negligible.

## Likely cause
Very stiff barrier (scale 0.05) forces small steps; tiny sigma draws (runs 1 and 16: 0.023, 0.011) give very concentrated posteriors; with the 64-step cap chains stay in separate regions.

Caveat: the kill shows this preregistered model + sampler configuration cannot be validated, not that no sampler could.
