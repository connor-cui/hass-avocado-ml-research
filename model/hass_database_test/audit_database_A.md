# Audit A: database test (independent, adversarial)

AI-written (Claude, audit agent A), 12 Dec 2026. I edited no existing file. My scratch scripts are in
`D:/hass_ripening_db_sources/_audit_dbtest_A/`: `hashcheck.py`, `hashcheck2.py`, `elig.py`, `labels.py`, `rescore.py`,
`detail.py`, `sens.py`, `cover.py`, `tcand.py`, `rescore_floor.py` and `t_explore.py`. I wrote `rescore.py` from the
protocol text. It does not import or copy `score_database.py`.

## 1. Order of events and hashes

**Push times (server side).** I took these from GitHub's repository activity API for `main`. That log records the
time GitHub received each push. Local commit dates can be set by hand, so they prove nothing on their own.

| Push (UTC, 12 Dec) | Commit | Content |
|---|---|---|
| 04:10:55 | `df941e5` | protocol, scorer, freezer, `lot_assignment_task.csv`, `input_hash.json`, hash file |
| 04:32:47 | `27d490f` | `lot_assignment.csv` and deviations note |
| 04:36:26 | `a440b70` | `frozen_database.npz/.json` and `freeze.log` |
| 04:37:03 | `07004f1` | `results/score_database.json` and stdout |
| 04:37:37 | `c2a4ad6` | README |

- **Confirmed:** the protocol, scorer, freezer and design file were pushed before any predictions, labels or scores.
- **Confirmed:** lot labels and frozen predictions were both pushed before the scores.
- **Small undocumented deviation (order).** The protocol orders the freeze (step 2) before the lot labels (step 3).
  In practice the labels were pushed 3.5 min before the predictions. The freeze ran from 04:23 to 04:36 UTC (from
  `freeze.log`), so the two steps overlapped. This is harmless, because `freeze_database.py` reads only the value-free
  `lot_assignment_task.csv`. It should still be logged.
- **Not checkable from git:** whether the scorer had ever run on real outcomes before `07004f1`. The dry-run folder
  holds only `fake_*` files, which fits the claim.

**Hashes.** All five entries in `protocol_database_test_hashes.json` match the committed files, with one caveat.
- `protocol_database_test.json` and `freeze_database.py` match the git blob bytes directly.
- `score_database.py`, `lot_assignment_task.csv` and `input_hash.json` match only after converting the blob to CRLF
  line endings. `core.autocrlf=true` on this machine, and the hashes were taken from the CRLF working-tree copies.
- The content is byte-identical after normalising line endings.
- The same applies to `lot_assignment.csv` (recorded f464560d…), to the analysis CSV (`input_hash.json` and
  `results.analysis_sha256` = 03297393…) and to the npz (83bff293…, binary, exact match).
- A referee who checks from a clone with `autocrlf=false` will see three apparent mismatches. Recommendation: state
  in the README that the hashes are of CRLF checkouts, or add a `.gitattributes`.

**Did `score_database.py` change after hashing?** No. It is identical in `df941e5`, `27d490f`, `a440b70`, `07004f1`,
`c2a4ad6`, `main` and the working tree. The freezer, protocol, task file and input hash are also unchanged.

Minor: the commit message of `a440b70` says "106 conditions". The task file and npz have 102.

## 2. Code correctness: independent recomputation

My script reproduces every headline number exactly:
- 222 rows pass the label filters; they collapse to 186 condition cells.
- S: 38 blocks, 13 sources, 136 cells. T: 1 block, 3 cells.

| | Mine | Reported |
|---|---|---|
| S MACLE: M0 / BLIND / FIT-LOSO / Q10-2 | 0.3727 / 0.4073 / 0.2475 / 0.4073 | same |
| H3: M0 − BLIND | −0.0346, CI [−0.1316, 0.0661], 9/13 sources | same |
| H4: M0 − FIT | +0.1252, CI [0.0072, 0.2380], 3/13 sources | same |
| FIT − BLIND | −0.1598, CI [−0.2803, −0.0455], 10/13 sources | same |
| S unseen-only (5 sources) | H3 −0.091 [−0.27, 0.095]; H4 +0.219 [0.072, 0.370] | same |
| S eating-ripe only (10 sources) | H3 −0.047 [−0.160, 0.070]; H4 +0.092 [−0.049, 0.235] | same |
| S signed M0 (mean over blocks) | +0.2414 | same |
| T: M0 / BLIND / FIT / Q10-2 | 0.2460 / 0.1453 / 0.1453 / 0.1508 | same |

The S verdicts do not change with a different bootstrap seed (seed 1 gives H4 CI [0.0084, 0.2361]).

Item-by-item checks:

- **Block construction.**
  - T blocks group by (lot, family, storage T, storage days); S blocks group by (lot, family, ripening T). Each needs
    at least 2 cells. This matches the protocol.
  - Lot ids all carry the source prefix, so no lots are merged across sources.
- **Collapse of duplicate conditions.** Duplicates are averaged on the log scale, after the 0.5 d floor, as the
  protocol says. Two cases are worth noting:
  - Chaplin 1984: ethylene-peak and respiration-peak rows of the same lot are averaged together.
  - Mena-Chacón 2025: "50% of fruit" and "100% of fruit" endpoints of the same lot are averaged together.

  Both follow the protocol wording ("identical conditions"), but they mix endpoint definitions inside a cell.
- **Centring and error.** Both observed and predicted values are centred on their block means. The block error is
  the mean absolute difference. Correct.
- **Source weighting.** Blocks are averaged within a source, then sources count equally. Correct. A block is
  averaged only where M0 is defined, which implements the matched-cell rule.
- **FIT-LOSO.**
  - The code fits `y_c = X_c·coef` with no sign constraint. The protocol writes `−b`, `−k`. The two are
    equivalent (coef = −(b, k)), and the predictions are identical to my explicit `−b, −k` fit.
  - There is no leakage. Each block's coefficients come only from same-kind blocks of other sources, and there is no
    intercept (blocks are centred).
  - Fitted k ranged from 0.103 to 0.144 across folds, so the storage-shortening direction appears in every fold.
  - In S blocks the ripening-temperature column is constant within each block, so b cannot be identified and is
    dropped. FIT-LOSO in S is effectively a **one-parameter** rule, not "two-parameter" as the README says.
  - In T there is only one source, so FIT = 0 = BLIND. This is disclosed.
- **Bootstrap.** Paired, over sources, 10,000 resamples, seed 20261212, percentile 95%. As preregistered.
- **Matched cells.** No S or T block had an undefined central M0 (the only NaN central key, `none_0_5`, is unused).
  - Design weakness: in this machinery "undefined" usually means the model did not reach 15 N within 80 d. That is a
    censored large error, not a missing value, so dropping such blocks favours M0.
  - The excluded WUR 2005 Exp 2 series shows the problem: observed 21 d at 5 °C, while the model never ripens.
  - It had no effect here.
- **0.5 d floor.** Applied to observations before the log and to M0 central values and draws. Correct. The floor
  binds for 6 Chaplin zeros, 2 Donadon zeros and 2 Campos-Gutiérrez values, and for several M0 predictions of
  0.02 d (fruit predicted ripe at transfer).
- **Interval coverage (minor deviation).**
  - The protocol asks for the *union over chambers* of per-chamber 5–95% quantiles.
  - The code pools the 800 draws of both chambers and takes the 5–95% quantiles of the pool.
  - The protocol's definition gives **86.0%** (117/136); the coded pooled version gives 85.3%. The README's "85%"
    therefore uses the unpreregistered definition. The difference is immaterial but should be noted.
  - Undefined draws (mostly "not ripe within 80 d", which `frozen_database.json` labels "failed") are dropped before
    the quantiles, which slightly truncates the upper tail. The mean undefined share per block and chamber was 0.9%
    (max 5.5%).
- **Row eligibility.**
  - Before labels, I applied the protocol rules myself: independent rows, excluded sources removed, untreated arm,
    ripening T recorded, at least 2 conditions per source. That gives 310 rows, all of which are in the 389-row
    task file.
  - The task file also contains 79 rows that fail the "untreated arm" rule: controlled-atmosphere and CA+ethylene
    arms (Quezada 2005, Gómez 2000, Fuentealba 2016, Lemmer 2005), plus 2 Villanueva "control (packaging…)" rows.
  - All 77 CA rows were labelled non-air and so excluded. The 2 Villanueva rows are untreated packaging controls and
    were correctly included.
  - Net effect on scoring: none. But the hashed design file does not implement the protocol's pre-label filter as
    written, and this is not logged.
  - No row in `lot_assignment.csv` differs from the task file or the analysis table in any design field.
- **Latent bug (no effect here).** In both `freeze_database.conditions()` and `score_database.load_rows()`, a row with
  `storage_days > 0` and a blank `storage_T_C` becomes "unstored" (`none_0_rT`). WUR 2005 Exp 3 rows 817–820,
  1034 and 1035 (26 d in a CA reefer at unstated temperature) are such rows. They were labelled non-air, so they were
  never scored. Any rerun after the hand check should treat such rows as ineligible rather than unstored.

## 3. Does the README state the results correctly?

The table numbers, verdicts, source counts and "better in k of 13" counts are all correct. The T section is honest:
- It calls the H1/H2 "LOSES" verdicts uninformative.
- It says FIT-LOSO in T equals BLIND.
- It says the headline still rests on the holdouts.

These sentences go beyond the numbers:

1. **"The mechanism's signed error is +0.24 (observed storage effect larger than predicted). This is the direction
   holdout 3's auditors found: the model makes too little ripening progress during cold storage."** This is the
   main over-claim.
   - The +0.24 is a mean over *blocks*. Vuthapanich 1995 supplies 15 of the 38 blocks, with signed error +0.78.
   - Weighting sources equally, as the primary metric does, the signed error is **+0.015**. The median source is
     +0.097, and only 7 of 13 sources are positive.
   - Without Vuthapanich, the block mean is **−0.11**.
   - Per block, the error is temperature-dependent:
     - **Too weak:** Vuthapanich 7 °C/21 d, Arpaia 5 °C, Fuentealba 5 °C, Villanueva 4 °C, Mena-Chacón 5 °C.
     - **Much too strong, with M0 predicting fruit ripe at transfer:** Lemmer 2010 at 8 °C, Chaplin at 10 °C for
       28–42 d, Donadon at 10–15 °C.
     - **Wrong sign, with stored fruit predicted slower:** Woolf 2003 at 0 °C, Donadon Exp II at 1 °C.
   - The data do not support "too little progress during cold storage" as a general direction. A defensible,
     descriptive and post-hoc reading is: "M0's storage effect has the wrong dependence on storage temperature; on
     balance across sources its signed error is near zero."
   - The README's own Limits says Vuthapanich "counts once", which is true for MACLE but false for the signed
     figure quoted.
2. **"The frozen mechanism's storage response is too weak"** (under "What this adds"). This is unsupported for the
   same reason. Replace it with the H3/H4 results plus the mixed per-source pattern.
3. **"A two-parameter rule fitted on other papers"**: in S blocks only k is identifiable. Say "a one-parameter
   thermal-time storage rule".
4. **"Unseen sources only (5 sources, blind)"**:
   - The lot-assignment agent saw outcome numbers in source text for 3 of these 5 sources (Chaplin 1984,
     Chirinos 2022, Villanueva 1990; see `deviations_database_test.json`), and its labels define the blocks.
   - "Unseen" refers to the coordinator only. Call this subset "coordinator-unseen", not "blind".
   - The protocol makes this subset descriptive, so "M0 loses to FIT-LOSO" there should be worded descriptively
     (5 sources).
5. **H4 "M0 LOSES to FIT-LOSO"** is the correct preregistered verdict and may be reported as such, but the README
   should say it is fragile:
   - The CI lower bound is 0.007.
   - Dropping any one of 6 of the 13 sources (Chaplin, Fuentealba, Lemmer 2010, Villanueva, Vuthapanich, Woolf)
     moves the interval across 0.
   - A 0.25 d floor instead of 0.5 d gives CI [−0.010, 0.239], i.e. NO DIFFERENCE. Floors of 1 d and 2 d keep LOSES.
   - A sign test on 3/13 sources gives p = 0.09.
6. **"The mechanism is not distinguishable from assuming no storage effect"** is acceptable. The protocol requires
   NO DIFFERENCE to be described as inconclusive, not as parity, so "inconclusive (CI −0.13 to 0.07)" would be more
   exact.
7. **"85% of observed values fell inside M0's nominal 90% interval"** should be 86% under the preregistered
   union-over-chambers definition (see §2).
8. **"cold storage really does shorten the remaining time to ripe"** is acceptable. FIT-LOSO beats BLIND and k > 0
   in every fold. "Within these lots" would be more careful.
9. **T paragraph.** This is accurate. One addition would be fair: the only eligible block is an *appearance-limited
   shelf life*, not a firmness endpoint, so it is a poor match for the model's milestone even as a single
   observation.
10. **Header: "hashes pushed in df941e5 before freezing or scoring"** and the sequence of commits are confirmed by
    GitHub's server-side push log (§1).

Exploratory check, **not preregistered and not evidence**. To see whether "T not testable" hides a one-sided picture,
I scored the two excluded temperature series against the frozen central values:
- Benítez 2021, 3 storage arms at 17/20/23 °C: M0 0.06/0.08/0.01 vs BLIND 0.14/0.11/0.10.
- WUR 2005 Exp 2 at 10/15/20 °C: M0 0.01 vs BLIND 0.37. At 5 °C, M0 never ripens but the fruit ripened in 21 d.

So the excluded series would have looked favourable to M0, and the one included block looks unfavourable. This
supports the README's choice to call T untestable in *both* directions. Neither figure should be quoted as a result.

## 4. What a journal referee would attack

1. **Statistical power and inference.**
   - A percentile bootstrap over 13 clusters under-covers. H4 rests on a lower bound of 0.007 and is not robust to
     dropping single sources or to the floor (§3.5).
   - T has n = 1, and the preregistered rule mechanically prints "LOSES" for H1/H2. Overriding that in the README is
     reasonable but post hoc. It belongs in `deviations_database_test.json`, which is currently empty.
2. **Endpoint mismatch.**
   - The model predicts days to firmness ≤ 15 N.
   - Vuthapanich (days to maximum ethylene, 15 blocks) and Chaplin (climacteric peak) are not firmness endpoints, and
     neither is Donadon (appearance-limited shelf life, which includes the only T block).
   - Centring removes scale but not differences in storage response between endpoints. The eating-ripe-only
     subanalysis (10 sources) gives NO DIFFERENCE on both hypotheses.
3. **Left-censored zeros.** Chaplin and Donadon have climacteric or shelf-life values of 0 d (the event happened
   during storage). Treating these as 0.5 d is arbitrary, and the floor choice moves H4 across the boundary.
4. **Matched-cell rule.** Dropping blocks where M0 does not ripen within 80 d treats a gross error as missing (§2).
   It had no effect here but biases future runs in M0's favour.
5. **Exposure.**
   - The database was built by the same coordinator who designed the test.
   - The lot agent saw outcome numbers in 7 sources.
   - The database is provisional, pending the student's 15% hand check.
   - Disclosed, but a referee would want the "blind" wording dropped.
6. **Design file vs protocol.** The pre-label "untreated arm" filter was not applied in the hashed task file (79 CA
   rows). It had no effect, because the labels removed them. Separately, the latent missing-storage-temperature bug
   should be fixed or guarded before the hand-check rerun.
7. **Signed error and weighting.** The direction claim uses block weighting while the primary metric uses source
   weighting. A referee would see this as choosing the weighting that favours the story (§3.1).
8. **Reproducibility details.**
   - CRLF hash convention (§1).
   - The freeze's wall-clock limit makes 23 draws machine-load dependent (counted, negligible).
   - The `frozen_database.json` field `failed` mostly counts "not ripe within 80 d", not solver failures.
9. **Undocumented deviations.** Freeze and label order; pooled vs union coverage; task-file pre-filter; H1/H2 verdict
   override. None changes a number, but the deviations log says `[]`.

## Verdict

CONFIRMED WITH CORRECTIONS. All S and T numbers and verdicts reproduce exactly, the order of events is confirmed, and
the hashes match up to CRLF line endings. The corrections are:
- (a) Withdraw or reword the "+0.24 signed error / too little progress during cold storage" and "storage response is
  too weak" sentences. Source-weighted, the signed error is +0.015 (7/13 sources positive), and the per-block pattern
  depends on storage temperature.
- (b) Rename "unseen (blind)" to "coordinator-unseen", because the lot agent saw values in 3 of those 5 sources.
- (c) Add the fragility of H4: CI lower bound 0.007, flipped by dropping any one of 6 sources or by a 0.25 d floor.
- (d) Report coverage as 86% under the preregistered union definition, or log the pooled definition.
- (e) Change "two-parameter rule" to "one-parameter (k)" for S.
- (f) Log the four undocumented deviations: freeze/label order, coverage definition, task-file pre-label filter and
  the H1/H2 n = 1 verdict override.
- (g) Note the CRLF basis of the hashes, and guard the blank-storage-temperature bug before the hand-check rerun.
