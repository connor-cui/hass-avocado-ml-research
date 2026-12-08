# Blind holdout: AI audit B (interpretation), 8 Dec 2026, Claude subagent, read-only

## Verdicts
The mechanical verdicts are correct.

- **D1 primary** (12, 15, 18 and 24 °C vs 21 °C): HA PASS (3 of 4 inside) and HB PASS (3 of 4; mean log error 0.077 vs 0.387).
  - Both hold for A-only and B-only digitisations.
  - With the half-firmness milestone, HA becomes MIXED (18 °C just outside), while HB still passes. HA depends on the milestone; HB does not.
- **Extended** (9-27 °C): HA MIXED (4 of 6); HB FAILS (4 of 6 < 5, even though the mean error is lower).
- **High temperature** (30 and 33 °C): 0 of 2 inside. This is the declared limitation, confirmed, not a counted falsification.
- **D2** (15, 25, 30 °C): HA FALSIFIED (1 of 3); HB FAILS.
  - Dropping 30 °C post hoc gives 1 of 2 inside, with a lower error than blind. This is a post-hoc sensitivity only.

## Main caveats
- **The D1 "plateau" at 21-27 °C is a sampling artefact.** All three temperatures share the day-8 to day-10 bracket and one overlapping day-10 marker (9.2 g, at the resolution limit), so each is set to about 9.9 d. Honest statement: they all ripened between day 8 and day 10, so the 24/21 ratio is about 0.8-1.25. The 24 °C prediction (0.84) overlaps that range, so the 24 °C "miss" is not robust. The day-8 firmness points the other way (180 g at 21 °C vs about 93 g at 24/27 °C).
- **The 30 and 33 °C values share one reading,** so they are not independent.
- **Better evidence that the speed-up levels off above 20 °C** comes from D2 at 25 °C: daily assessment gave a ratio of 0.935 against a predicted 0.77 (upper bound 0.87). The shape above 20 °C is not identified.
- **Scope of the cold-side success.** 12-18 °C lies inside Gwanpua's 5-20 °C calibration range. The test shows transfer to a new lab, harvest and decade, not extrapolation in temperature. The 12 °C interval is wide, so the informative hits are 15 and 18 °C. 9 °C is also inside, and 6 °C (did not ripen within 32 d; predicted about 71 d) is consistent but was not scored.
- **Small n.** n = 4, one 1964 harvest, one scan, AI digitisation not yet hand-checked, and a shared denominator. A 3/4 sign test gives one-sided p of about 0.31. This is a pass under the project's preregistered rule, not statistical significance.
- **Exposures** were minor and adequately logged. The predictions were mechanical and fixed before any exposure.

## Baselines
- **Ratio = 1 (temperature-blind) is the weakest sensible baseline, not the hardest.**
- **Q10 = 2 would also pass HB.** The mechanism beats Q10 = 2 on mean log error (0.077 vs 0.141) and at 3 of 4 temperatures; Q10 is better at 18 °C. This is suggestive with n = 4.
- **The open hardest baseline** is a Q10 or Arrhenius rule, or a temperature-aware ML model, fitted only on the project's 5-20 °C training data.

## Suggested headline
"A temperature factor taken unchanged from a published ripening mechanism predicted how much more slowly Hass avocados ripen at 9-18 °C than at about 20 °C in a blind test on an independent 1964 harvest, which a temperature-blind forecast cannot do. It over-predicted ripening speed above about 20 °C, and a simple Q10 rule did nearly as well on the cold side."
