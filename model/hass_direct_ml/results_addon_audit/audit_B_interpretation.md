# Add-on T and Add-on Blend: AI audit B (interpretation and procedure), 8 Dec 2026

AI adversarial audit by a Claude subagent, read-only.

## Verdicts (recomputed)
- **Add-on T.**
  - Rule A (inactivation term, M2) is NOT MET: 0.919× M0, better in 4/5 folds, worse at 30 °C.
  - Rule B (GP-learned correction, M3) is NOT MET: 1.355×.
  - Rule C: the best baseline is B3 (0.95); the nearest-temperature (B1, 1.12) and interpolation (B2, 1.21) baselines also beat M0 and M2.
  - Rule A is met only in the 40 °C text-bound sensitivity.
- **Add-on Blend.**
  - Non-inferiority to F4 is met: −0.283 + 1.833 × 0.255 = +0.185 < 0.5.
  - Superiority is not shown: [−0.86, +0.29].

## Procedure
- **Blend.** Clean timing: the protocol and code were hashed and pushed (8dbe9b3) before the results were written. The weakness is that the protocol was written with the component scores known.
- **Add-on T: one real deviation.** Only the protocol was hashed. `addon_T.py` was written after the hash and committed (5433fd3) after a smoke test showed one fold's held-out scores for every arm.
  - No code change after that look is evident, but it cannot be proven.
  - Impact is low: the look favoured M2, and both rules still failed, so it cannot have produced a false positive.
  - It must be logged as a deviation. Future smoke tests should use synthetic or training-only data.
- **Smoke-test side finding.** A one-start M0 fit gave 2.447 on the 35 °C fold against 1.940 with 8 starts. Differences between optimizer starts (about 0.5 RMS) exceed the M2 − M0 mean gain (0.12).
- **Ledger.** The ledger had no add-on entries.

## What may and may not be claimed
- **Add-on T: the inactivation term is a trade-off driven by overfitting, not a real improvement.**
  - Training cost roughly halves, but held-out RMS improves only 8%, and the 30 °C fold gets about 2.9× worse.
  - Teq ranges over 25.1-34.7 °C and dH over 136-438 kJ/mol (up to 738).
  - Folds with 35 and 40 °C in training place Teq at 25-28 °C, which pushes m(20 °C) to 0.73-0.82. The preregistered check m(20) ≥ 0.9 fails in 3 of 5 folds.
  - Peak ratio at 35 °C: M2 is worse than M0 (6.4× vs 4.7×).
  - **The commit wording "fixes the 40 C direction (peak 14x->0)" is misleading.** The term overcorrects at 40 °C to about 1e-4 (roughly 10^4× too low). The log(+0.01) floor hides this in the RMS.
  - The text-bound "met" cannot be promoted: its 40 °C score is largely a floor artefact.
- **GP-learned arm (M3).** Its failure is informative about this design. The zero-mean GP over 4 support points is confounded with log V_max and reverts to an arbitrary baseline off the training temperatures. It fits well in training but is unstable held-out (peak ratio 3e-6 at 20 °C). A defensible ML correction would need an anchored mean and many more temperatures.
- **Blend: the result was largely predetermined by convexity.**
  - The known gap capped the point estimate at about +0.12.
  - In 6/10 barrels, blend − F4 is exactly half of F5m − F4.
  - The −0.28 comes from the averaging bonus in 4 barrels, mainly 2 and 5.
  - Part of the gain is narrower intervals (coverage 0.915 vs 0.949).
  - The WIS "superiority" is a secondary result with no multiplicity control and mostly algebraic. The blend's edge over F5m on WIS is −0.016 and untested.
  - Not allowed: "adding the mechanism improves the GP", "the blend is better", or any validated or general non-inferiority claim.

## Suggested wording
The suggested paragraphs for each study are adopted in the README, lightly edited.
