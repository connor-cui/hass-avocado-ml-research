# Blind holdout 3: Hopkirk et al. (1994), 1992 storage x ripening experiment

AI-written (Claude), 10-11 Dec 2026. Student review pending.

## What was tested

The test used a table nobody in the prediction loop had seen: Table 3, the 1992 data.
- **Design:** 'Hass' fruit were held 10 d at 6, 15, 20 or 25 °C, then ripened at 15-25 °C.
- **Measure:** shelf life in days at the ripening temperature until "fully ripe".
- **Order of steps, each committed before the next:**
  1. Protocol, freezer and scorer hashed: `d635dfd`.
  2. Frozen model predictions, plus deviation log: `055fb24`.
  3. Two independent AI reads of the table, which agree exactly: `162c151`, `c132210`.
  4. Scored once: `c132210`.
- **Prior exposure (disclosed):** an extractor in holdout 1 had these pages open but recorded no 1992 value.

## Results (scored once; `results/score3.json`)

| Ratio | Observed | Frozen factor | Q10 = 2 | Same lab, 1991 | Blind (= 1) |
|---|---|---|---|---|---|
| 15 °C / 20 °C after 6 °C hold | 1.13 | 1.50 | 1.41 | 1.72 | 1.00 |
| 18 °C / 20 °C after 6 °C hold | 1.18 | 1.16 | 1.15 | 1.24 | 1.00 |
| 25 °C / 20 °C after 6 °C hold | 1.04 | 0.77 | 0.71 | 0.94 | 1.00 |
| **P1 MAE (log)** | | **0.204** | 0.212 | 0.192 | **0.109** |

- **P1, temperature transfer to a new season: DOES NOT TRANSFER (frozen rule).** In 1992 the ripening temperature barely
  changed shelf life (implied Q10 about 1.0-1.3). The temperature-blind rule won. So did every temperature-aware rule,
  including the same lab's own 1991 ratios.
  - Hierarchical intervals (M1): wider, but covered only 1 of 3 points.
  - Frozen-factor intervals: also covered 1 of 3. Interval score 2.40 for the factor vs 1.38 for M1.
- **P2, storage history: INCONCLUSIVE (frozen rule).** Compared with the 6 °C hold, a 15 °C hold shortened later
  shelf life in all 3 ripening temperatures. The model predicted that direction. But the size was badly off:
  - observed ratios 0.91, 0.69 and 0.88;
  - model ratios 0.21, 0.29 and 0.35;
  - MAE 1.09 for the model vs 0.20 for "no effect".
- **S1, secondary.** Per deviation 1 (ripe-at-transfer threshold, logged before extraction), the model says fruit held
  10 d at 20 or 25 °C are ripe on removal. The real fruit still needed 5.0-6.1 d.
  So the 1992 fruit ripened about twice as slowly as the model's calibration fruit: about 15 d total at 20 °C, against
  the model's about 7 d.

## What it means

- **A fourth data set where the temperature response differs from the model's, and the biggest miss yet.**
  - The same lab, cultivar and endpoint gave Q10 about 2.2-2.7 in 1991 and about 1.0-1.3 in 1992.
  - Between-season variation is larger than any model-vs-data error seen so far.
  - The frozen factor cannot predict which kind of season is coming. The hierarchical prior (between-set SD 0.25 on the
    sensitivity) was too narrow for this season.
- **The model's storage dynamics are too fast for slow lots.** The 15 °C hold result supports the model's direction
  (warm storage uses up ripening) but not its size.

## Post-hoc exploration (after scoring; not a test): `posthoc_maturity.py` → `results/posthoc_maturity.json`

**Question:** could a single batch "maturity" knob explain 1992? The knob is the initial climacteric fraction f0,
fitted to one cell (SL(20|6) = 10.0 d), giving f0 = 0.169 against the default 0.24.

**Answer: no.**
- Less mature fruit make the model's temperature response *steeper*, not flatter: 15/20 becomes 1.77 against an
  observed 1.13.
- The storage effect shrinks only partly: 0.35/0.48/0.58 against observed 0.91/0.69/0.88.
- Fruit held at 20-25 °C still ripen during the hold.
- The initial softening-enzyme share has almost no effect on this endpoint, so no value of it fits.

Unexplained 1992 features to check against the paper's own discussion (student task):
- uneven ripening;
- disorders at 25 °C;
- time of season;
- the "all fruit fully ripe" endpoint.

## Files
- **Protocol and freeze:** `protocol_holdout3.json`, `protocol_holdout3_hashes.json`, `freeze_holdout3.py`,
  `frozen_holdout3.npz/.json`, `deviations_holdout3.json`.
- **Extraction:** `extraction_A/`, `extraction_B/`, merged `extracted3.json`.
- **Scoring:** `score_holdout3.py` → `results/score3.json`.
- **Post hoc:** `posthoc_maturity.py` → `results/posthoc_maturity.json`.

## Corrections after the double audit (11 Dec; `audit_holdout3_A.md`, `audit_holdout3_B.md`)

The procedure, extraction and scoring passed both audits.
- **Reproduction:** both auditors recomputed every score exactly. Audit A made a third read of the table, which also
  matched.
- **Freezer:** its 6 °C-hold cells are bit-identical to holdout 1's frozen grid.
- **Robustness:** both decisions hold under chamber 0.1 and under a +1-2 d endpoint offset.

The text above overstated or misstated several points. The corrected readings below supersede it.

1. **"No temperature effect" → "a much flatter effect".**
   - The 1992 fit gives Q10 ≈ 1.1 (plausible about 0.9-1.4). The model gives ≈ 1.9, and 1991 fitted over 15-25 °C
     gives ≈ 1.8.
   - The paper's own ANOVA within the 6 °C-hold group is blank (not significant), and 18 °C took longer than 15 °C.
     Both suggest noise of about 0.4-0.8 d per mean (inferred from the Duncan letters; no SE is printed), or 0.05-0.10
     per log ratio.
   - On that scale the frozen factor's two big misses (about 0.3) are probably real, but its gap to BLIND is only about
     1.5 SE. Resampled, the factor beats BLIND in only 0.4-11% of draws.
2. **Ranking.** BLIND beat every temperature model. HOPKIRK-1991 (0.192) and M3 (0.199) narrowly beat the frozen
   factor (0.204), M1 tied it (0.2035), and Q10 = 2 (0.212) and FIT-T3 (0.272) lost to it.
3. **1991 Q10** is 2.95 between 15 and 20 °C and 1.14 between 20 and 25 °C, not "2.2-2.7".
4. **The season difference is real only for 15/20.** The log gap of 0.42 between seasons is about 4-8 SE.
   - For 25/20 the two seasons agree (0.93 and 1.04). The model gives 0.77 both times, so the 25 °C miss **repeats**.
   - "Between-season variation larger than any model error" is false. Earlier errors reached 0.5-0.6, and this test's
     P2 errors are 0.87-1.47. "Biggest miss yet" is also false (holdout 2's 16 °C MAE was 0.265).
   - What is new is that the frozen factor lost to the temperature-blind rule.
5. **Main structural finding: 25 °C is never faster than 20 °C** in any Hopkirk pair: 4 of 4 in 1992 (significantly
   slower after the 15 °C hold) and in 1991. Erickson 1964 is also flat from 21 to 27 °C; that pattern was earlier
   flagged as a "sampling artefact" and should be re-examined.
   - The model always predicts about 0.77.
   - Uneven ripening rose from 0% to 13%, 37% and 76% between 15 and 25 °C in 1992, so the warm-side plateau and the
     ≥ 30 °C "endpoint mismatch" may be the same phenomenon starting lower in disorder-prone lots.
6. **Storage (P2).** The model predicted shelf-life losses of 65-79%; the observed losses were 9-31%. That is about
   4x on the fraction-lost scale, about 3x in days and about 6.5x in log. Coverage was 0 of 3.
   - Getting the direction right is weak evidence: almost any account predicts it, and the paper finds no significant
     difference at 15 °C ripening.
7. **Cold-hold mechanism** (post hoc, rate-summation reading):
   - From harvest to fully ripe took only 15-22 d across all cells.
   - By that reading, 10 d at 6 °C was worth about 5 d at 20 °C. The model gives it about 0.8 d.
   - So the model barely ripens at 6 °C, and that is what drives the P2/S1 failure. The model's from-harvest time at
     20 °C is 8.0 d, not "about 7".
   - "Slow lot" is unsupported: the 6 °C → 20 °C shelf life was 10.0 d in 1992 against 9.2 d in 1991.
8. **Endpoint.** Shelf life is the *mean of each fruit's* time to "fully ripe" (1-2 d past eating-ripe), not "all fruit
   ripe".
9. **S1.** The only validly scored row missed: SL(25|15)/SL(20|15), model 0.91 vs observed 1.32. The other S1 rows are
   void under deviation 1, even though `score3.json` still lists numbers for them, including a fake 0.02/0.02 "hit".
10. **M1.** The 0.25 is the prior scale. The fitted between-set SD is about 0.095 (s_new 90% range 0.74-1.26), while
    1992's implied sensitivity is about 0.25.
11. **Post hoc maturity check.**
    - `ratio_MAE_8_unfitted` scores 6 ratios; the warm-hold cells (0 d) are dropped, so the error omits the model's worst
      cells.
    - The conclusion holds only for f0 and E0 at central parameters.
    - The real problem is structural: almost no ripening at 6 °C, and 25 °C always faster than 20 °C.
12. **Logging.**
    - The deviation log's "UTC 04:4x" should read 04:32 UTC (its commit time).
    - Extraction B was committed together with the score, so git cannot show that B came first. Both reads are identical
      to A, which was committed first.
    - About 2% of 6 °C-hold draws (31 of 1600 at chamber 0.0) failed and were dropped from the intervals.

**Justified next step (both audits):**
- Add **one** temperature-plateau (deactivation) parameter above about 20-22 °C, fitted only on data that exclude both
  Hopkirk seasons.
- Report any gain on 1991/1992 as explanatory, not validation, and preregister a new blind test with cells at ≥ 25 °C.
- **Overfitting to avoid:** fitting rates, energies, f0 or a season knob to the 10 cells of 1992; modelling within-noise
  wiggles; re-scoring this holdout with a revised model.
- The cold-hold problem is larger but rests on one season. It needs a second storage × ripening data set before any
  model change.
