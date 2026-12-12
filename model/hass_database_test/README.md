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
