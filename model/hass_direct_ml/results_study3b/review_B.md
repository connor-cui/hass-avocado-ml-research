# Study 3b, independent review B (procedure, interpretation)

AI reviewer (Claude subagent), 7 Dec 2026. Read files and git history only.

**Verdict: Study 3b FAILED at the sampler-validation gate** (1/20 converged, >= 18 required; the gate is conjunctive, so passing coverage does not rescue it). Primaries A and B were never tested: the study has no answer, which is not "no effect".

## Procedure
- Protocol committed 8a18f66; hash 77b17aaa... matches. Code committed before running (5ef5f8c); HMC/diagnostic/validation code unchanged up to the result commit 04ea2bb (only EmulatorV2 and gates added).
- Emulator v1 failed (0.0631 > 0.05); pipeline stopped. Amendment 1 hashed and committed (06b09d0) before v2 training; v2 passed (0.0168). Accepted as legitimate engineering, but it reversed a preregistered "Kill if it fails" and must be called a deviation that reversed a kill.
- LOBO launched and refused by the gate; no real barrel sampled.

## Deviations / notes to log
1. Synthetic truths clipped at +/-3 (np.clip) rather than drawn from the barrier model.
2. Re-run-once clause ambiguous for validation runs; not applied. Cannot change the verdict (9 runs have R-hat >= 1.07 with ESS <= 45).
3. Sampler as implemented: 64-step cap bound nearly every iteration (mean 60.3-64.0), so jitter was effectively off; integration time ~0.15-1.5; acceptance 0.91-0.96 vs target 0.8.

## Why it failed
Shown: all 19 failures fail on R-hat (max divergence 0.65%). Three groups: near-miss slow mixing (0, 2, 3, 4, 10, 14, 17, 19); one chain fully separated (6, 11, 12, 15, 18; R-hat ~1.53 is the analytic value for one of four chains in a separate rank region); severe (1, 5, 9, 16; plus 7, 8 moderate) with the smallest steps and the most draws beyond +/-3, against the stiff barrier (curvature ~400). The 64-step cap is the shared amplifier (Stan allows up to 1,023).
Speculative: a real second mode/ridge (non-identifiability); an inverse funnel under small sigma; short final adaptation window. Per-chain log density, traces and true sigma were not saved.

## What may be concluded
This model + this diagonal-metric HMC with a 64-step cap does not reliably converge even on its own simulated data. Nothing about whether hierarchical pooling helps; not "hierarchical Bayes is infeasible" (no mature sampler tried). Coverage (67/80; 90/100) is not calibration evidence: unconverged runs, prior-like samplers also cover, non-independent pairs, wide binomial error, clipped truths. Report descriptively.

## Further attempts
Not within Study 3b. Any change (library NUTS, dense metric, higher cap, more iterations, reparameterisation, truncated truths) is a new, separately preregistered post hoc study ("Study 3c"), with attempts capped, primaries unchanged, diagnostics saved, and the known barrel outcomes noted. Study 3b stays FAILED whatever 3c finds.
