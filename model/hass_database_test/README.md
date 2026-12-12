# Database test: frozen temperature factor on the open Hass ripening database

AI-written (Claude), 12 Dec 2026. Preregistered (`protocol_database_test.json`, hashes pushed in `df941e5` before
freezing or scoring). Predictions frozen (`a440b70`) and lot labels hashed (`27d490f`) before the single scoring
run (`07004f1`). **Status: scored once. AI audits pending. Provisional until the student's hand check of the database.**

## What was tested

Within each fruit lot in the database, can the frozen Gwanpua mechanism predict how days-to-ripe change:
- **T blocks:** when only the ripening temperature changes (the paper's headline).
- **S blocks:** when only the storage history changes (temperature and duration of cold storage; the weak spot in holdouts 3–4).

Competitors:
- **BLIND:** "nothing changes" within a lot.
- **FIT-LOSO:** an empirical temperature/storage rule fitted on all *other* sources.
- **Q10-2:** a textbook rule.

The score is the mean absolute error of block-centred log days, averaged over sources.

The evidence is **out-of-sample but not fully blind**:
- The model was fitted on none of these sources, and sources used before are excluded.
- The AI coordinator had seen summary values of many sources while building the database.
- Only the unseen-source sub-analysis is blind.

## Results (single preregistered run)

**Storage history (S): 38 blocks, 13 sources, 136 observed conditions**

| | Mean error (log days) |
|---|---|
| M0 FACTOR (frozen mechanism) | 0.373 |
| BLIND (no storage effect) | 0.407 |
| FIT-LOSO (fitted rule, other sources) | 0.248 |

- **H3: M0 vs BLIND = NO DIFFERENCE.** Difference −0.035, 95% CI −0.132 to 0.066. M0 was better in 9 of 13 sources.
- **H4: M0 LOSES to FIT-LOSO.** Difference +0.125, 95% CI 0.007 to 0.238. M0 was better in 3 of 13 sources.
- **Secondary results:**
  - The fitted rule beats BLIND (−0.16, CI −0.28 to −0.045), so cold storage really does shorten the remaining time to ripe, and a simple rule captures it.
  - The mechanism's signed error is +0.24 (observed storage effect larger than predicted). This is the direction holdout 3's auditors found: the model makes too little ripening progress during cold storage.
  - 85% of observed values fell inside M0's nominal 90% interval (n = 136).
- **Unseen sources only** (5 sources, blind): M0 vs BLIND no difference (−0.091, CI −0.27 to 0.095); M0 loses to FIT-LOSO (+0.219, CI 0.072 to 0.37).
- **Eating-ripe endpoint only** (10 sources): no difference against either competitor.

**Ripening temperature (T): not testable here.**
- Only **one block from one source** (Donadon 2009: unstored fruit, shelf life at 10, 15 and 22 °C) met the preregistered rules.
- The other ripening-temperature sources were excluded:
  - Sibeko 2024: fixed evaluation day.
  - Benitez 2021: pooled lots.
  - WUR 2005 and Lemmer 2005: non-air or multi-step storage.
- On that one block, M0 erred more than BLIND or Q10-2 (0.246 vs 0.145 and 0.151). A one-source bootstrap has a zero-width interval, so the printed "LOSES" verdicts for H1/H2 are **uninformative and must not be quoted as a result**. The FIT-LOSO T rule had no other source to learn from, so it equals BLIND.

## What this adds to the paper (AI reading; the student writes the conclusions)

- **Storage history.** The broadest test so far (13 sources) agrees with holdouts 3–4:
  - The frozen mechanism's storage response is too weak.
  - A two-parameter rule fitted on other papers predicts storage effects better.
  - The mechanism is not distinguishable from assuming no storage effect.
- **Headline (ripening temperature).** The database cannot test it. The headline still rests on the four blind holdouts.

## Limits

- **Coarse bootstrap.** It resamples sources (13 for S), so the intervals are coarse. One source (Vuthapanich 1995) contributes 15 of the 38 S blocks but counts once.
- **Endpoints differ.** Endpoints are mixed (eating-ripe, climacteric peak, shelf life). Centring within blocks removes their scale, but not differences in how they respond to storage.
- **Lot labels.** These were made by a separate AI agent that never saw the outcome table, but it did see some numbers in source text while reading Methods (`deviations_database_test.json`).
- **Floor at 0.5 d.** Observations and predictions are floored at 0.5 d before logs.
- **Unaudited and provisional.** The two AI audits are still pending, and the database hand check is not done.

## Files

- `protocol_database_test.json` and `protocol_database_test_hashes.json`
- `freeze_database.py` → `frozen_database.npz/.json`
- `lot_assignment_task.csv` (value-free) → `lot_assignment.csv`
- `score_database.py` → `results/score_database.json`
- `deviations_database_test.json`

## Corrections after the two AI audits (12 Dec 2026, appended; text above left as first written)

Both audits (`audit_database_A.md`, `audit_database_B.md`) returned **CONFIRMED WITH CORRECTIONS**.
- Every number reproduced independently.
- The order of events was confirmed (GitHub push log).
- The scorer was unchanged after hashing.

These corrections supersede the text above:

1. **Storage direction: withdrawn.** "Signed error +0.24 … too little ripening progress during cold storage" and "storage response is too weak" do not hold up.
   - The +0.24 averages over *blocks*, and Vuthapanich 1995 supplies 15 of the 38. Counting sources equally, as the main metric does, it is +0.015 (7 of 13 sources positive), and −0.11 without Vuthapanich.
   - The error depends on storage temperature:
     - At 0–2 °C the model gets the direction wrong: it predicts storage lengthens the time to ripe, but fruit ripen sooner.
     - At 4–7 °C its effect is too weak.
     - At 8 °C and above it predicts too much ripening.
   - The model has no chilling-driven ripening pathway, which is a plausible reason for the cold-end error (a hypothesis, not tested).
2. **H3 (vs "no storage effect") is INCONCLUSIVE, not parity.** It was robust to every alternative labelling audit B tried.
3. **H4 (loses to the fitted rule) is a narrow, fragile loss.**
   - The direction was the same in every variant (+0.085 to +0.165).
   - The verdict flips to NO DIFFERENCE under any of these:
     - a 0.25 d floor;
     - eating-ripe endpoints only;
     - pooled-composite lots;
     - dropping any one of 5–6 of the 13 sources.
   - A sign test on 3 of 13 sources gives p ≈ 0.09.
   - The fitted rule has **one** usable parameter per block type (k for storage), not two. Its LOSO estimates are stable (−0.10 to −0.14).
4. **The unseen-only sub-analysis is "coordinator-unseen", not blind.** The lot-labelling agent saw outcome numbers in 3 of its 5 sources (Chaplin 1984, Chirinos 2022, Villanueva 1990).
5. **Ripening temperature was not testable under the preregistered eligibility rules.** The data themselves don't rule out a test. The protocol expected about 5 temperature sources and got 1.
   - **The one block (Donadon 2009) is a weak test.** Its endpoint is how long the skin looks acceptable, not softening, and its 10 °C value is cut off by the 21-day observation window.
   - **Benitez 2021 and WUR 2005 Exp 2 were excluded under unevenly applied rules.** Audit B found uneven handling of brief pre-storage steps, transport and "pooled" lots.
   - **Post hoc and descriptive only (not to be quoted as a result):** on those excluded temperature series, the mechanism did clearly better than "no effect" and than Q10 = 2. Both sources are seen or exposed, and 2–3 sources are too few for any verdict.
6. "Cold storage really does shorten the remaining time" should read "on average across these sources".
7. Coverage was computed by pooling both chambers' draws. The protocol's union-of-intervals definition gives **86.0%**, not 85.3%.
8. The commit message of `a440b70` says 106 conditions. The frozen files hold **102** (unstored rows collapse to one condition per ripening temperature).

**What a referee would still attack:**
- only 13 clusters for S and 1 for T;
- mixed endpoints, though audit B found that shifting the peak endpoints made the model look worse, not better;
- the 0.5 d floor on 0-day values;
- coordinator exposure;
- the pending student hand check.

**Fixes for any rerun:**
- A versioned, preregistered amendment that applies the eligibility rules evenly, or a test on sealed/unseen temperature data.
- Effect sizes with intervals, plus leave-one-source-out results, endpoint strata and a mixed-model check.
- A figure of errors by storage temperature.
