# Blind holdout 2: AI audit B (interpretation), 8 Dec 2026, Claude subagent, read-only

## Verdicts
The verdicts are correct.

- **P1: ORIGINAL BETTER at 25 °C** (mean log error 0.170 vs 0.324; 3/3 batches).
  - The test was effectively original vs temperature-blind. T_cap = 20.5 °C is below the 21 °C reference, so the capped
    model predicts exactly 1.0 and its interval is the single point [1, 1].
  - Only 2 of the 3 wins are robust. The early-batch win (0.873 vs 0.827, decision point about 0.909) is within
    interpolation and sampling noise. The late batch rests on a shaky 21 °C reference.
- **P2: NO CLEAR DIFFERENCE at 16 °C** (0.265 vs 0.384 against temperature-blind; 2/3 wins, 3 needed). The cold-side
  replication did not pass. The original's 16 °C interval [1.0, 2.06] starts at the blind forecast, so its coverage is
  weak evidence.

## What can be claimed
- **The warm-side cap is refuted.** The observed 25/21 ratios are 0.87, 0.74 and 0.58. The cap was fitted largely to
  D1's 24/27 °C sampling artefact. Retire it; do not refit it on Nthai.
- **The factor's warm side is not identified.** Hopkirk 25/20 = 0.935 (the model was too fast), while Nthai shows 0.87,
  0.74 and 0.58 (about right or too slow). The pooled mean signed log error is about −0.05, so there is no consistent
  bias. The spread between data sets (cold-storage length, milestone, sampling interval, orchard) is larger than the
  model error. On Nthai at 25 °C, Q10 = 2 (0.141) and FIT-T3 (0.150) were slightly better than the original (0.170).
- **Cold side.**
  - The late 16 °C series (0, 0, 33, 70, 100%) is a character-for-character copy of the mid 16 °C series, probably a
    second copying error in the source. The late 21 °C reference reached only 53% at its last sampled day (day 6).
  - The late batch is kept as preregistered. A sensitivity without it gives the original 2/2.
  - The early and mid batches hint that the model under-predicts the cold slowdown after cold storage (the same as D2
    at 15 °C). This is a hypothesis only.
  - On the cold side the original ties the simple rules: 0.265 vs Q10 0.269 vs FIT-T3 0.260.

## Headline consequences
- "Over-predicts above ~20 °C" no longer holds; the data sets disagree.
- "Fragile edge over fitted rules" becomes "no edge".
- "Works on the cold side" is weakened.

**Defensible claim:** the frozen mechanism's temperature sensitivity is about as good as a textbook or fitted Q10 /
Arrhenius rule, and clearly better than ignoring temperature.

**Suggested headline:** "Taken unchanged from a published ripening mechanism, a temperature factor predicted how Hass
ripening time changes between about 9 and 25 °C in two blind tests on independent data. It clearly beat a
temperature-blind forecast but did no better than a simple Q10 or fitted Arrhenius rule, and above 20 °C the data
sets disagree too much to say whether it is biased."

## Next
A further holdout would need daily sampling around 20-25 °C and fruit without long cold storage. The preregistration
did its job: it stopped a bad patch (the cap).
