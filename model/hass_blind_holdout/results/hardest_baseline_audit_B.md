# Hardest baseline: AI audit B (interpretation), 8 Dec 2026, Claude subagent, read-only

## Verdicts
The mechanical verdicts are correct. Four wordings need fixing:

- **12 °C is effectively a tie** (2.277 vs 2.262, below the digitisation resolution).
- **At 9 °C, FIT-T3 wins** (extended set).
- **D2:** FACTOR vs FIT-T3 is NO CLEAR DIFFERENCE, and FACTOR loses to the temperature-blind forecast (0.272 vs 0.224).
- **Half-firmness milestone:** NO CLEAR DIFFERENCE.

## What survives
- **Setting 24 °C aside** (12-18 °C): FACTOR 0.046 vs FIT-T3 0.080. The edge rests on 15 and 18 °C, about 5% in ratio
  at each.
- **The source of the edge is shape.** The factor's temperature response levels off at warmer temperatures. No
  single-Ea Arrhenius rule can do that, even one fitted in-sample (oracle about 0.117), and one forced to the factor's
  own 10/20 ratio does worse (about 0.140). Two training temperatures can fix a slope but never curvature, and the
  mechanism supplies a curvature prior.

## What weakens it
- **The shared 21 °C reference** is interval-censored between days 8 and 10. At 9 d the two are tied, so the edge is
  inside the reference uncertainty.
- **The data's curvature is noisy** (9 vs 12 °C disagree).
- **The edge depends on the milestone.**
- **The warm side is over-predicted by every rule.**
- **The comparison is post hoc,** and the pure-Arrhenius baseline family favours the factor. This is defensible but
  must be disclosed.
- **Calibration source is confounded with "mechanism":** firmness-calibrated vs a visual-index-calibrated fit. The
  factor's 10/20 ratio (2.79) is steeper than every Xavier estimate (2.07-2.5).
- **The fitted Ea is coarse:** integer-day medians make it uncertain by about ±20%.
- **Small n:** n = 4, with non-independent errors.

## Honest claim
The mechanism **matched or modestly beat** temperature rules fitted to the project's own training fruit. The only
identifiable reason is its levelling-off shape. Do NOT claim "the mechanism beats fitted temperature rules."

## Suggested follow-ups
1. Code the oracle and matched-slope controls. Done: `posthoc_baseline_checks.py`.
2. Run the reference at 8, 9 and 10 d. Done: same script.
3. Fit an Arrhenius rule on Gwanpua's published 5-20 °C firmness times, to separate structure from calibration data.
   Open.
4. Report the 12 °C tie and the D2 loss to blind. Done in the README.
