# Blind holdout 4: Hopkirk et al. (1994), 1990 storage series. AI-written (Claude); the student's own conclusions are still to come.

**What was tested.** Shelf life at 20 C after 2–5 weeks of storage at 0, 2, 4, 6 or 10 C. The data are 20 cells, each 4 replicates of 11 fruit (Table 1). Most targets are ratios, so the unknown lot speed and endpoint offset cancel.

**Blindness and order of steps:**
1. The protocol, freezer and scorer were hashed (81402f1).
2. The predictions were frozen (b6d4f16), before Table 1 was opened.
3. Two independent readers then extracted Table 1. They agree on all 20 cells (cc95300).
4. Scored once. Deviations 1–3 are in `deviations_holdout4.json`: an interrupted run, a hung run that got a 120 s per-job limit, and the 1991 series being "data not shown", which voids S2.

## Pre-registered result (as computed by the hashed scorer)
| | M0 FACTOR | BLIND (ratio = 1) | EMP-1992 |
|---|---|---|---|
| P1 MAE of ln ratio (duration) | 0.277 (n=7) | 0.544 (n=9) | 1.591 (n=9) |
| P2 MAE of ln ratio (storage temperature) | 0.345 (n=6) | 0.720 (n=8) | 0.825 (n=8) |

Pre-registered decisions:
- P1 ADEQUATE.
- P2 ADEQUATE.
- H1 MIXED: the observed value is below the model in 4 of 7 cells.
- 90% interval coverage: P1 8/9, P2 6/8.

## Flaw in that comparison (found at scoring; the decision rule is not changed, the flaw is reported)
The scorer compared mean errors over **different cells**. The model is undefined for 10 C at 4 and 5 weeks, because it predicts the fruit is already ripe when it comes out of storage. Those cells are dropped for the model but kept for the baselines. On the **same cells**:

| | M0 FACTOR | BLIND | EMP-1992 |
|---|---|---|---|
| P1 (7 cells) | 0.277 | **0.100** | 1.550 |
| P2 (6 cells) | 0.345 | **0.152** | 0.408 |
| S1, 0–2 C (14 cells) | 0.193 | **0.146** | 0.813 |

**Honest reading.** The "ADEQUATE" verdicts come from the unequal cell sets. On matched cells, "storage doesn't change shelf life" beats the frozen mechanism. Counting the two dropped 10 C cells would make the model look worse still, not better: at 4 weeks it predicts ripe-at-removal but the observed shelf life is 3.2 d. The model does beat the 1992 empirical rule everywhere.

## What the data say
- **0–6 C:** shelf life hardly falls with longer storage. The ratios to 2 weeks are 0.85–1.03. The model predicts mild declines at 6 C (0.93 → 0.76), which overstates how much ripening happens during storage at 6 C.
- **10 C:** shelf life holds up longer than the model predicts. At 3 weeks the observed ratio is 0.89, against 0.26 from the model. The model's 10 C storage ripening is too fast, but by 5 weeks the fruit really are ripe at removal (0.1 d).
- **Temperature at a fixed duration (P2):** the 4 C / 6 C ratio is about 1 in the data. The model's ratio grows with duration, up to 1.43.

**How this relates to holdout 3 (claim to be checked by the audits):** the two misses point in *different* directions. Holdout 3 found too little ripening during a 10 d hold at 6 C. This test finds too much shelf-life loss over weeks at 6–10 C. So the shape of the model's storage-phase dynamics is wrong (slow start, then too fast), not just its speed. One plateau or rate parameter would not obviously fix both.
- The authors attribute the long 0–2 C shelf lives to chilling-related uneven ripening. The S1 rows are secondary for that reason.

Files: `results/score4.json`, `extracted4.json`, `extraction_A/`, `extraction_B/`, `frozen_holdout4.*`, `deviations_holdout4.json`.

## Corrections after the double audit (11 Dec; see `audit_holdout4_A.md`, `audit_holdout4_B.md`). Appended; the text above is kept as written.
Both audits confirm the following:
- The commit order and all hashes check out.
- The scorer reproduces its output byte-for-byte.
- All 20 Table 1 values match an independent render.
- Deviation 2 (the 120 s limit) had no effect on P1/P2: audit A re-ran all 9,624 P1/P2 jobs with no limit and got bit-identical results. The 4 timed-out jobs are all in S1 (0–2 C).

The corrections:
1. **The pre-registered "ADEQUATE" verdicts hinge on one cell.** At 10 C × 5 wk the observed value is 0.1 d, below daily-check resolution. The temperature-blind baseline is charged about 4 log units there, which is 43–78% of its MAE. The model is excused from that cell.
2. **Verdict under the protocol's own "≤ 0.1 d = ripe at removal" rule.** The audits differ only in how they apply it.
   - **Drop the cell for every competitor (audit B):**
     - P1: model 0.277, BLIND 0.133.
     - P2: model 0.345, BLIND 0.238.
     - Both NOT ADEQUATE.
   - **Count the cell as a model hit (audit A):**
     - P1: model 0.606, BLIND 0.544 (NOT ADEQUATE).
     - P2: model 0.691, BLIND 0.720 (ADEQUATE by 0.03).

   **Robust statement: P1 is lost to "no change" under every handling. P2 depends on how ripe-at-removal is scored.** Recommended for future tests: score log errors only where the observation and all predictions exceed 0.1 d, and tally ripe-at-removal separately.
3. **My sentence "counting the two dropped 10 C cells would make the model look worse still" is withdrawn.** At 10 C × 5 wk the model is a hit, since both model and data say ripe at removal. Only 10 C × 4 wk is a model miss.
4. **The matched-cell loss rests mainly on two misses, not broad failure.**
   - 10 C × 3 wk: model 1.22 d vs observed 4.1 d.
   - The 4 C : 6 C ratio drifts with duration: model up to 1.43, observed 0.99–1.08.
   - At 4–6 C, model and BLIND cannot be told apart on P1 (0.118 vs 0.098; the model wins 4 of 7 matched P1 cells).
5. **Effective sample size is small.** The 17 ratios come from 12 means with shared denominators, which gives about 4–6 independent contrasts. P1 and P2 are one comparison, not two confirmations.
6. **The 90% coverage is uninformative.** An interval of the same width centred on ratio = 1 covers as many cells (8/9 and 7/8). On cells where the model's central value is defined, coverage is 7/7 and 5/6.
7. **"Ratios cancel the endpoint offset" is false for an additive offset.** Only a multiplicative offset cancels. With a +1 or +2 d offset the matched-cell conclusion holds, but the all-cell P1 verdict can flip.
8. **"Beats the 1992 rule everywhere" is overstated.** With the 0.1 µL/L chamber as the central prediction, EMP-1992 beats the model on matched P2 (0.282 vs 0.475). Even at chamber 0.0 the model wins only 3 of 6 P2 cells.
9. **Wording.** "0–6 C ratios 0.85–1.03" should read **2–6 C**; the 0 C × 5 wk ratio is 1.32, and the authors attribute it to chilling.
10. **The holdout-3 paragraph is withdrawn as a finding and restated as a hypothesis**, for three reasons:
    - Holdout 3's "too slow at 6 C" was a post-hoc reading.
    - The seasons differ a lot. Shelf life after 6 C storage was 6.6 d in 1990 against 9.2 d in 1991 and 10.0 d in 1992.
    - 1990 has no 0-week control, so a "slow start" cannot be seen in this test.

    A temperature response that is too steep between 6 and 10–15 C explains the clear misses equally well.
11. **H1 MIXED (4 of 7) needs context.** H1 predicted that observed shelf life would fall below the model. The cells that agree with H1 do so only within noise. Every cell with a clear error (6 C at 4–5 wk, 10 C at 3–4 wk) goes the other way: the model over-predicts the loss of shelf life during storage.
12. **Disclosures.**
    - Blindness rests on the predictor's word. A text extract containing Table 1 had been on disk since 8 Dec (`model/hass_blind_holdout/extraction_B/pages/D2_p3.txt`, `D:/holdout_sources/tmp_text/D2.txt`). I did not open it for this test, but this cannot be proven. The model and its parameters are unchanged since 8 Nov, and H1 was stated in the direction the data contradicted.
    - Four rules exist only in the hashed scorer, not in the protocol text:
      - the central prediction uses chamber 0.0;
      - undefined cells are dropped for the model only;
      - the H1 count is rescaled to 9;
      - intervals drop ripe-at-transfer draws.
    - Deviation 3 was logged after extraction, though before scoring.
    - Reader B's extraction commit is `afe3c2e`.

**Defensible headline (both audits).** On matched cells the frozen model did not beat "storage doesn't change shelf life": 0.28 vs 0.10 on duration and 0.35 vs 0.15 on storage temperature. The pre-registered ADEQUATE verdicts come from unequal cell sets and one sub-resolution cell. What the model got right and wrong:
- **Right:** the 10 C × 2 wk shelf life (4.7 vs 4.6 d), and ripe-at-removal at 10 C × 5 wk.
- **Wrong:** it predicted a 6 C decline that did not occur, and it has fruit ripening in 10 C storage about a week too early.

This is about 4–6 effective data points from one season.
