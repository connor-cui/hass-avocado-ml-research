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
