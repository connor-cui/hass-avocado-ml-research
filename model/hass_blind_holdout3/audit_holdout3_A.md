# Audit A: blind holdout 3 (Hopkirk et al. 1994, 1992 Table 3)

AI-written (Claude, adversarial audit A), 10-11 Dec 2026. Student review pending. No existing file was edited.
Scratch scripts are in `D:/holdout_sources/audit3_A_scripts/` and outputs in `D:/holdout_sources/audit3_A_scratch/`.
Both are outside the repository and are not committed.

## Verdict

- **Procedure: sound.** The hashes match, the commit order is right, the machinery is unchanged, and the scorer
  reproduces `score3.json` exactly.
- **Extraction: correct.** I made a third, independent read from the page image. All 10 shelf-life values, every
  row/column assignment and all the ANOVA cells agree with reads A and B. There is no 25 -> 20 row.
- **Scoring: correct.** It follows the frozen rules. The P1 and P2 MAEs recompute exactly.
- **Write-up: needs corrections before it is used.** The README gets several numbers and comparisons wrong, and it
  leaves out caveats that the paper itself prints. The main headline, that the frozen factor failed P1 by the frozen
  rule, survives every check. The wording around it overstates both how new the failure is and how certain it is.

## 1. Ordering and hashes

- **Hashes.** The SHA-256 of `protocol_holdout3.json`, `freeze_holdout3.py` and `score_holdout3.py` matches
  `protocol_holdout3_hashes.json` in three places: commit `d635dfd`, current `main`, and the working copy.
  - Other files differ from `main` only in CRLF line endings. I checked this by stripping `\r`.
- **Commit order on `main`** (times are -0500):
  - `d635dfd` 23:24:41: protocol, freezer and scorer.
  - `055fb24` 23:32:32: frozen npz/json and the deviation log.
  - `162c151` 23:35:57: extraction A.
  - `c132210` 23:37:20: extraction B, merge and score.
  - `985aa93` 23:38:39: README and post hoc.
- **Freeze record.** `frozen_utc` is 04:32:03 UTC, 29 s before the freeze commit. `npz_sha256` in the json matches
  the committed npz.
- **Deviation log.** It was committed in `055fb24`, before extraction A, and was not changed afterwards. Two problems:
  - **Timestamp typo.** Its `"logged"` field says "UTC 04:4x", but the commit is 04:32:32 UTC (file mtime 23:32
    local). As written, the log appears to post-date its own commit. It should say 04:3x. The change of a timing
    claim must be recorded as a correction, not silently edited.
  - **Ordering not evidenced in git.** Extraction B was committed in the same commit as the score. Git therefore
    cannot show that read B was finished before scoring. B agrees exactly with A and with my read, so nothing
    depends on this. The README's step list should still not imply separate commits.
- **Deviation 1 (0.1 d threshold).** It was decided after the predictions were seen but before any data. It affects
  only the qualitative S1 reporting, so it is acceptable.
  - Note that `score3.json` still contains S1 `abs_err` values of about 5 for the warm holds, because the scorer
    applies the literal "> 0" rule. Anyone reading the JSON directly should be told to ignore those rows (see
    required correction 9).

## 2. Freezer machinery and the predictions used

- **The freezer calls only unchanged code.** It uses `freeze_grid.draws/job` and `freeze_holdout.run_tol`.
  - Last change on `main`: 8 Dec for both files.
  - `mechanism.py` last changed on 2 Dec. Its recorded hash `ca527e…` is the CRLF working-copy hash, and it is the
    same hash all 8 frozen files in holdouts 1-3 record.
- **Strong check.** The `hold6` cells for 15/20/25 C in `frozen_holdout3.npz` are **bit-identical** to holdout 1's
  `frozen_grid_D2.npz`. This holds for the central values and all 400 draws × 2 chambers, with the same NaN pattern
  and a maximum difference of 0.0.
- **The scorer reads `frozen_holdout3.npz` directly.** I re-ran the hashed scorer unchanged on copies of the npz and
  `extracted3.json` in a scratch tree. The output equals the committed `results/score3.json` exactly.
- **"0.02 d = ripe at transfer".** The day grid is `linspace(0.02, 80, 4000)`, so 0.02 d is the grid's first point.
  The deviation's reading is correct.

## 3. Extraction (checked against the source)

- **Method.** I dumped the OCR layer with pypdf (system Python, `-I`). I wrapped the page-5 CCITT G4 stream in my
  own TIFF header and decoded it with Pillow (`.venv_dl`). I then read Table 3 on the full-resolution crop.
- **Shelf-life values, storage -> ripening °C** (the image is the authority):

  | Storage | Ripening | Days | Duncan |
  |---|---|---|---|
  | 6 | 15 / 18 / 20 / 25 | 11.3 / 11.8 / 10.0 / 10.4 | none |
  | 15 | 15 / 20 / 25 | 10.3 / 6.9 / 9.1 | a / b / a |
  | 20 | 20 / 25 | 5.0 / 5.0 | none |
  | 25 | 25 | 6.1 | none |

  All 10 values match A, B and `extracted3.json`. The merge (A = B exactly) follows the frozen rule.
- **25 -> 20 row: absent, not blank.** Table 3 has only one 25 °C storage row (ripened at 25), followed by the
  across-storage ANOVA rows. The Methods sentence implies this cell exists, so the absence is a real gap in the
  paper. Both extractors recorded it correctly as null.
- **Shelf-life ANOVA cells**, confirmed on the image:
  - Within 6 °C storage: **blank**.
  - Within 15 °C storage: P < 0.05.
  - Within 20 °C storage: blank.
  - Across storage at 15 °C ripening: **blank**. The P < 0.05 on that row belongs to stem-end rot. The OCR misplaces
    it, and extractor A caught that.
  - Across storage at 20 and 25 °C ripening: P < 0.001.
- **No SE, SD or LSD is printed.** Design: 4 replicates × 22 fruit (1992). The 1991 experiment had 3 × 22.
- **Things in the table that the README does not use:**
  - **Uneven ripening** ("failure of the flesh to soften normally"), after the 6 °C hold:
    0% (15) / 13% (18) / **37% (20)** / **76% (25)**.
    - After the 15 °C hold: 14 / 28 / 75%.
    - In 1991 it was only 1% at 20 °C and 77% at 25 °C.
    - The endpoint is softness judged by hand-squeezing, so this temperature-dependent softening disorder directly
      contaminates the shelf-life endpoint. It does so at 25 °C, and in 1992 also at the 20 °C reference cell.
  - **Within the 15 °C-hold group, 25 °C ripening took longer than 20 °C** (9.1a vs 6.9b, significant). The same
    group also has the most uneven ripening at 25 °C. The model's S1 ratio there is 0.91; observed is 1.32.

## 4. Scorer correctness and independent recomputation

- **Ratio definitions match the protocol.** P1 is SL(T|6)/SL(20|6) for T = 15, 18, 25. P2 is SL(T|15)/SL(T|6) for
  T = 15, 20, 25.
- **Intervals.** Each is the union of the two chambers' 5-95% draw quantiles. The central value uses chamber 0.0, as
  in holdouts 1 and 2. IS90 uses α = 0.1 (penalty 20) on the log scale. Correct.
- **Decision rules are implemented as frozen.**
  - P1 = TRANSFERS only if M0 < BLIND and M0 ≤ HOPKIRK-1991 + 0.05.
  - P2 = SUPPORTED / REFUTED / INCONCLUSIVE, exactly as written.
- **HOPKIRK-1991 baseline.**
  - Taken from the 1991 Table 2: 15.8 / 9.2 / 8.6 d, giving 15/20 = 1.717 and 25/20 = 0.935.
  - 18/20 = exp(0.4·ln 1.717) = 1.242. This is correct log-linear interpolation between 15 and 20 C, but it is an
    interpolation, not an observation.
- **M1/M3 training set (`run_lodo.point_set`).** Erickson 9/12/15/18, Hopkirk-1991 15/25, Nthai early and mid 16/25,
  and Xavier 10 °C (training only). This matches the protocol.
  - Fitted values: M3 Tb = 4.07 °C. M1 posterior: s0 ≈ 1.00, τ median 0.095, s_new 90% range 0.74-1.26.
  - Note that both models are trained on the same lab's 1991 points.
- **Independent recomputation** (my own script, from table values and the frozen json central days):

  | Family | M0 | BLIND | Q10 = 2 | HOPKIRK-1991 | M1 | M3 | FIT-T3 |
  |---|---|---|---|---|---|---|---|
  | P1 MAE | **0.204** | **0.109** | 0.212 | 0.192 | 0.2035 | 0.199 | 0.272 |
  | P2 MAE | **1.091** | **0.199** | — | — | — | — | — |

  These match `score3.json`. The decisions are applied correctly: P1 = DOES NOT TRANSFER (it fails only the BLIND
  condition), and P2 = INCONCLUSIVE (direction 3/3, but MAE far worse than BLIND).
- **Robustness**, all post hoc:
  - Using chamber 0.1 as the central value: P1 M0 = 0.182 and P2 = 1.52.
  - Adding a 1-2 d "fully ripe" offset to every model day count, because the endpoint is 1-2 d after eating-ripe
    while the model stops at 15 N: P1 = 0.18 / 0.17 and P2 = 0.83 / 0.66.
  - BLIND still wins every case, so neither decision depends on these choices.
  - The P1 failure is a **slope** failure. M0 is too long at 15 °C and too short at 25 °C, so an error in the shared
    20 °C denominator cannot rescue it.
  - The least-squares 1992 sensitivity on the M0 log-factor is s ≈ 0.25. The single-point values are inconsistent:
    0.30, 1.13 and −0.15.

## 5. README claims

| # | Claim | Finding |
|---|---|---|
| a | "So did every temperature-aware rule, including the same lab's own 1991 ratios" | **Wrong or garbled.** M0 (0.204) *beat* Q10 = 2 (0.212) and FIT-T3 (0.272). M1 (0.2035) "beat" M0 by 0.0004, which is a tie. M3 0.199 and 1991 0.192 were slightly better. Only BLIND was clearly better. |
| b | "implied Q10 about 1.0-1.3" (1992) | **Selective.** 15→20 = 1.28 and 15→25 = 1.09, but 18→20 = 2.29 and 20→25 = 0.92. Shelf life is longer at 18 °C than at 15 °C, so the response is non-monotonic. The paper's ANOVA within the 6 °C-hold group is **blank**: no significant ripening-temperature effect in 1992. The README never says this. |
| c | "Same lab… gave Q10 about 2.2-2.7 in 1991" | **Not supported.** 1991 values: 15→20 = 2.95, 20→25 = 1.14, 15→25 = 1.84. `EVALUATION.md` gives Hopkirk overall as 1.17. The 1991 response was steep on the cold side and nearly flat on the warm side. |
| d | "Between-season variation is larger than any model-vs-data error seen so far" | **False.** The largest between-season difference is ln(1.717/1.13) = 0.42 at 15/20, and only 0.11 at 25/20. Earlier model errors reached 0.5-0.6 (30-33 °C, `EVALUATION.md`). This holdout's own P2 errors are 0.87-1.47. |
| e | "the biggest miss yet" | **Overstated.** Holdout 2's 16 °C MAE was 0.265, above 0.204. What *is* new is that M0 lost to the temperature-blind rule. |
| f | 25/20 miss framed as season variation | **Misleading.** 25/20 was 0.93 in 1991 and 1.04 in 1992. M0 predicted the *identical* 0.766 both times (bit-identical cells). The 25 °C miss repeats the known warm-side miss and is confounded by uneven ripening (76-77% in both years). Only the 15/20 ratio (1.72 vs 1.13) shows a real season difference. |
| g | "hierarchical prior (between-set SD 0.25…) was too narrow" | **Wrong quantity.** 0.25 is the prior scale on τ. The fitted τ is about 0.095 and s_new spans 0.74-1.26 (90%). 1992's implied s ≈ 0.25 lies far outside that range. |
| h | "M1 intervals: wider" | Mostly true. At 15/20 the log widths are equal (0.47 vs 0.47); M1 is only shifted. |
| i | S1: "about 15 d total at 20 °C, against the model's about 7 d" | The model's constant-20 °C time to 15 N is **8.0 d** (I computed it with `run_tol`). Part of the gap is the endpoint: "fully ripe" is 1-2 d past eating-ripe, while the model stops at 15 N. |
| j | "storage dynamics are too fast for slow lots" | **The lot is not clearly slow.** SL(20 after 6 °C) was 10.0 d in 1992 and 9.2 d in 1991. The model gives 7.26 d for both. The model is faster than Hopkirk's endpoint in both seasons. |
| k | P2 "supports the model's direction" | **Weak evidence.** Almost any account predicts "warm storage uses up shelf life". The paper's across-storage ANOVA at 15 °C ripening is blank, so 1 of the 3 direction matches is not statistically established. The magnitude failed badly: the model predicted a 65-79% reduction against an observed 9-31%, with 0/3 inside the 90% intervals. |
| l | "Two independent AI reads… `162c151`, `c132210`" | B is in the scoring commit (see section 1). The student has not hand-checked the values; this audit read is a third AI read, not a human one. |
| m | Missing caveats | n = 3 per family. Replicates 4 × 22 (1991: 3 × 22). No SE printed. "Mean time for all fruit to reach fully ripe", judged by hand-squeezing by one assessor. The 18 C 1991 value is interpolated. M1/M3 are trained on Hopkirk 1991. The same-lab baseline also failed. |

**Rough noise scale.** This is an assumption-laden inference, not a printed value. Within the 15 °C-hold group,
Duncan's test separates 9.1 from 6.9 (2.2 d) but not 10.3 from 9.1 (1.2 d). That bounds the SE of a treatment mean
at about 0.4-0.7 d, so the SE of a log ratio is about 0.05-0.10. On that scale:

- The 18-vs-15 inversion (0.04) is noise.
- M0's misses at 15/20 and 25/20 (about 0.29-0.31) are about 3+ SE, so they are probably real.
- The M0-vs-BLIND MAE gap (0.095, n = 3) is only about 1.5 SE. It is suggestive, not decisive.

**Is "does not transfer" fair?** As the result of the frozen rule, yes, and it is robust to chamber choice and to
the endpoint offset. As a scientific claim, it should be narrowed:

- The new information is essentially one ratio (15/20).
- The 25 °C component repeats a known warm-side miss, and that cell is endpoint-confounded.
- The season's response is itself non-significant and non-monotonic.

## 6. Post hoc maturity check (`posthoc_maturity.py`)

- **Labelling: correct.** The docstring says "POST HOC … NOT a test". The README section says "after scoring; not a
  test". It was committed after the score.
- **Implementation: correct.**
  - The state indices match `mechanism.initial_state`: y[1] is the climacteric fraction (0.24), and y[2]/y[3] are the
    active and precursor softening enzymes (0.5 / 99.5).
  - At the E0 default the fit gives 7.26 d, which reproduces the frozen SL(20|6).
  - The reported numbers (f0 = 0.169; 15/20 = 1.77; P2 = 0.35/0.48/0.58; warm holds ripe on removal) match the JSON.
- **Problems:**
  1. The key `ratio_MAE_8_unfitted` scores **6** ratios, not 8. Also, 4 of those ratios use the fitted SL(20|6) as
     their denominator, so they are not strictly "unfitted".
  2. The warm-hold cells come out as 0 d, and the script turns them into NaN, which drops them from the MAE. The
     0.436 therefore leaves out the model's worst cells. The README does mention qualitatively that they still
     ripen during the hold.
  3. E0 was searched only in [0.01, 0.50], the slowing direction. That is the right direction, but the claim needs
     its actual size: lowering E0 to 0.01 moves SL(20|6) only from 7.26 to 7.34 d.
  4. The test uses central parameters, chamber 0 and one knob at a time. "One f0 knob cannot explain 1992" is only
     shown under those conditions. It also leaves out the endpoint offset and the uneven-ripening confound, which
     may explain part of the pattern without any model change.
  5. Treating f0 as "maturity" is an interpretation, not something the data validate.

## Required corrections (README and logs; record them as corrections, do not rewrite history)

1. Replace "So did every temperature-aware rule…" with the full P1 MAE list. State that M0 beat Q10 = 2 and FIT-T3,
   tied M1, and lost slightly to M3 and Hopkirk-1991, and clearly to BLIND.
2. Add that the paper's ANOVA finds **no significant ripening-temperature effect** after the 6 °C hold in 1992, that
   the response is non-monotonic (18 °C > 15 °C), and that no SE is printed. Give the rough noise scale with its
   assumption.
3. Fix the 1991 Q10 statement to 2.95 (15→20) and 1.14 (20→25). Say that the seasons differ only on the cold side,
   and that the 25/20 miss repeats 1991 (identical model value 0.766).
4. Delete or correct "Between-season variation is larger than any model-vs-data error seen so far" and "the biggest
   miss yet". Say instead "the first time the factor lost to the temperature-blind rule".
5. Correct the M1 description: τ prior scale 0.25 vs fitted τ ≈ 0.10. Give s_new's 90% range of 0.74-1.26 against
   1992's implied s ≈ 0.25.
6. Add the uneven-ripening confound (0/13/37/76% after the 6 °C hold) and the endpoint mismatch ("fully ripe" 1-2 d
   past eating-ripe vs 15 N). Give the sensitivity result that neither changes the decisions. Move uneven ripening
   out of "student task" and into the results, because Table 3 already shows it.
7. P2: keep INCONCLUSIVE as the frozen-rule label, but state plainly that the **magnitude prediction failed**
   (0/3 inside the 90% intervals, 5× worse than "no effect"). Say that the direction agreement is weak evidence and
   that it is not significant at 15 °C ripening.
8. S1: the model gives 8.0 d at constant 20 °C, not about 7 d. Drop "slow lots", since SL(20|6) is 10.0 d in 1992 vs
   9.2 d in 1991.
9. Add a correction note for the deviation log's "UTC 04:4x" to say 04:3x (commit 04:32:32 UTC). Say in the README
   that extraction B was committed with the score, and that the S1 `abs_err` values about 5 in `score3.json` should
   be ignored under deviation 1.
10. Post hoc: rename or annotate `ratio_MAE_8_unfitted` (6 scored, warm holds excluded). Narrow the conclusion to
    "one knob at central parameters".
11. Footnote the table: the 1991 18 °C value is interpolated, and M1/M3 were trained on Hopkirk 1991. Note the 25 -> 20
    cell is in the Methods but missing from Table 3.
