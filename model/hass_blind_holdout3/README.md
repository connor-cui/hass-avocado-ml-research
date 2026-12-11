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
