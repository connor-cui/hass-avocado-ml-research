# Audit A of blind holdout 4 (Hopkirk 1994, 1990 Table 1). Independent AI audit (Claude), 11 Dec 2026

No existing file was edited. The checks were run with `.venv_dl`. Scratch scripts are outside the repo. The page render is in `D:/holdout_sources/audit4_A/`.

## What passed

- **Order (git, branch `main`).** The steps were committed in this order:
  1. `81402f1` (00:24): protocol, freezer and scorer hashed.
  2. `0e86e5a` (16:15:03): deviations 1-2 and the timed wrapper.
  3. `b6d4f16` (16:18:07): frozen npz/json.
  4. `afe3c2e` (16:20:31): reader B.
  5. `cc95300` (16:21:07): reader A, the merge and deviation 3.
  6. `24eeaef` (16:21:53): score and README.

  The earliest extraction render is `extract4_B/p1.png` at 16:18:44 local. That is after the npz was written (16:17:48) and after `b6d4f16`.
- **Hashes.** `protocol_holdout4.json`, `freeze_holdout4.py` and `score_holdout4.py` match `protocol_holdout4_hashes.json` on disk and at all three commits. The npz sha256 matches `frozen_holdout4.json`, and so does the `mechanism.py` sha256 (`ca527e…`; the file is unchanged since 8 Nov). `freeze_grid.py` and `freeze_holdout.py` are identical to `main`. The holdout-4 working-tree files equal `main`, apart from CRLF line endings. Note: on the checked-out branch (`ailsa-craig-tomato`) the folder is untracked, so the README's commit IDs only resolve on `main`.
- **Scorer reproduces.** Re-running `score_holdout4.py` rewrote `results/score4.json` byte-identically.
- **Deviation 2 (120 s limit) had no effect on P1/P2.**
  - I re-ran all 9,624 P1/P2 jobs (4, 6 and 10 C; both chambers; central plus 400 draws) with the original `G.job`, without the patch or the time limit. They are bit-identical to `frozen_holdout4.npz` (42 s).
  - The 0 and 2 C central values are also identical.
  - The 4 timed-out jobs are all at 0-2 C, chamber 0.0 (draws 125 and 396). They remove at most 1 of 400 draws from a few S1 intervals.
  - The 118 NaNs in chamber 0.0 are 4-9 per cell, spread evenly.
- **Extraction is correct.** I rendered p. 307 at scale 4 (`audit4_A/p3_full.png`, `t1_shelf_crop.png`). All 20 shelf-life values and letters match `extracted4.json`, and 10 C x 5 wk is printed "0.1d". The OCR column order gives the same sequence. 1991 is "data not shown" (p. 308), so S2 is VOID as stated.
- **The scorer matches the protocol**: the targets, the EMP-1992 formula, the union-of-chambers 5-95% interval, |ln| MAE and the decision rules. The README's numbers check out: the pre-registered MAEs, coverage 8/9 and 6/8, H1 4/7, and the matched-cell table (P1 0.277/0.100/1.550; P2 0.345/0.152/0.408; S1 0.193/0.146/0.813).

## Issues

**1. Major. "Counting the two dropped 10 C cells would make the model look worse still" is only half true.**

- **Evidence.**
  - At 10 C x 5 wk the model predicts ripe at removal (0.02 d), and the fruit were ripe at removal (0.1 d). That cell is a model *hit*.
  - Under the protocol's own rule (≤ 0.1 d = ripe at transfer), applied to both model and observed:
    - P1 on 9 cells: M0 0.606 vs BLIND 0.544 (the model still loses, narrowly).
    - P2 on 8 cells: M0 **0.691** vs BLIND 0.720 vs EMP 0.825. The model *wins*, so P2 stays ADEQUATE.
  - With the raw 0.02 d values: P1 M0 0.963 and P2 M0 1.064. On P2 the model then loses even to EMP-1992 (0.825).
- **Correction.** "The 4-week cell is a large model miss (ripe-at-removal predicted, 3.2 d observed). The 5-week cell is a model hit (both ripe at removal). On all cells, with ≤ 0.1 d floored on both sides: P1 is NOT ADEQUATE (0.61 vs 0.54) and P2 is ADEQUATE (0.69 vs 0.72). The all-cell verdict depends on how near-zero values are handled. Only the matched-cell result is robust."

**2. Major. The pre-registered ADEQUATE verdicts are mainly driven by one floor-level observation, and the README does not name it.**

- **Evidence.**
  - BLIND's error on 10 C x 5 wk is ln(4.6/0.1) = 3.83 in P1 and 4.09 in P2. That is 0.43 of BLIND's 0.544 P1 MAE and 0.51 of its 0.720 P2 MAE.
  - 0.1 d is below the resolution of daily assessment, so its log is arbitrary: flooring at 0.5 d cuts the error to 2.2.
  - The protocol had no rule for observed near-zero values.
- **Correction.** Add: "The unequal-cell flaw matters because BLIND is charged ~3.8-4.1 log units for 10 C x 5 wk, a floor-level value where log error is ill-defined. The model is excused that cell." Future protocols need a symmetric near-zero rule.

**3. Major. The matched-cell loss rests on one cell (10 C x 3 wk); at 4-6 C the model and BLIND are within noise.**

- **Evidence.**
  - P1 at 4-6 C (6 cells): M0 0.118 vs BLIND 0.098, with medians 0.12 vs 0.09. M0 beats BLIND in 4 of 7 matched P1 cells (all three 4 C cells and 6 C x 3 wk). The 10 C x 3 wk error is 1.234.
  - **Noise.** No SE is printed. The Duncan letters imply within-week critical differences of about 0.5-1.0 d, i.e. an SE of about 0.2-0.35 d per mean. The 6 C series 6.6/5.7/6.8/6.0 is non-monotone, so the noise on between-week P1 ratios is about 0.1 log.
  - The clearly-real misses are 10 C at 3-4 wk, and the P2 4 C/6 C gap at 4-5 wk (model 1.28/1.43 vs observed 0.99/1.08). Table 1 letters show 4 C and 6 C not significantly different at 3, 4 and 5 wk.
- **Correction.**
  - In "What the data say", soften the 6 C bullet: the P1 differences at 6 C (≤ 0.18 log) are within between-week noise.
  - Put the evidence on P2 instead: the model predicts 6 C storage costs much more shelf life than 4 C over 4-5 wk, and the data show no difference. Add the 10 C 3-4 wk misses.

**4. Major. The holdout-3 relationship paragraph ("slow start, then too fast") is not supported.**

- **Evidence.**
  - (a) Holdout 3's "too little ripening at 6 C" is a post-hoc rate-summation reading of 1992 fruit (holdout-3 audit item 7), not a scored result.
  - (b) **Season/lot confound.** Shelf life at 20 C after about 2 weeks or less at 6 C:
    - 1990: 6.6 d (14 d at 6 C).
    - 1991: 9.2 d (10 d).
    - 1992: 10.0 d (10 d).
    - Model: 7.0 d and 7.26 d.

    The model is within 0.4 d of 1990 and 2.7 d short of 1992. The ≥ 2.5 d gap between seasons cannot come from 4 extra days at 6 C (the 1990 slope is ≤ 0.13 d/d). The EMP-1992 rule, which carries 1992's 0.5 d/d storage rate, fails badly on 1990 (P1 MAE 1.55).
  - (c) 1990 has no 0-week control, so holdout 4 cannot observe any "start". It only covers weeks 2-5.
  - (d) Holdout 3 already showed opposite misses *by temperature*: too slow at a 6 C hold, too fast at a 15 C hold (losses 65-79% predicted vs 9-31% observed). Holdout 4's clearest miss is at 10 C, the same direction as 15 C. A temperature-shape reading (storage ripening too steep from 6 to 10-15 C, and 4 C vs 6 C too different) explains the robust misses as well as a time-shape reading does.
  - (e) At 4 C the sign is opposite: observed below model in 3/3 P1 cells. H1, which was derived from holdout 3, predicted under-prediction of loss. The data show over-prediction at 6-10 C. That failed carry-over is itself evidence for season/lot or temperature-shape explanations.
- **Correction.** Replace with: "The holdout-3 and holdout-4 misses differ in sign. Candidate explanations are: (i) wrong time-course of storage ripening; (ii) wrong temperature shape between 4, 6, 10 and 15 C; (iii) season/lot differences (1990 fruit had about 3 d shorter post-6 C shelf life than 1991/1992). Holdout 4 cannot separate these: no 0-week control, one season. No model change should be motivated by (i) alone."

**5. Major. "Ratios … so the unknown lot speed and endpoint offset cancel" is false for an additive endpoint offset.**

- **Evidence.**
  - "Fully ripe" is 1-2 d after eating-ripe; the model endpoint is 15 N. An additive offset pulls the model's ratios toward 1.
  - Adding +1 d / +2 d to the model's days:
    - Matched P1: M0 0.213 / 0.178. Matched P2: M0 0.247 / 0.199. BLIND still wins (0.100 / 0.152).
    - All cells with the 0.1 floor and +2 d: P1 M0 0.524 < BLIND 0.544, so P1 flips to ADEQUATE.
- **Correction.** Write "a multiplicative lot-speed factor cancels; an additive endpoint offset does not". Report this sensitivity: the matched-cell conclusion holds, and the all-cell verdicts flip.

**6. Major. Chamber sensitivity is unreported, and "the model does beat the 1992 empirical rule everywhere" is overstated.**

- **Evidence.**
  - The central prediction uses chamber 0.0. That choice is in the hashed scorer, not in the protocol text.
  - The chamber 0.1 central values are much faster: for example 10 C x 3 wk = 0.02 d and 6 C x 5 wk = 1.06 d.
  - With chamber 0.1: matched P1 M0 0.395 (n=6) vs BLIND 0.098 vs EMP 1.559; matched P2 M0 0.475 (n=5) vs BLIND 0.116 vs **EMP 0.282**. The model loses to EMP-1992.
  - At chamber 0.0, matched P2 M0 beats EMP in only 3 of 6 cells (0.345 vs 0.408 overall). With raw all-cell P2 (issue 1) EMP wins.
  - EMP-1992 is a weak bar anyway: it predicts 0.5 d at 6 C x 5 wk.
- **Correction.** "On matched cells at chamber 0.0 the model's MAE is below EMP-1992's in P1, P2 and S1. That is not true cell by cell, nor at chamber 0.1 for P2." Add a chamber-0.1 row to the matched table.

**7. Minor. The coverage figures (8/9, 6/8) are uninformative and partly undefined.**

- **Evidence.**
  - Two counted P1 cells (10 C x 4/5 wk) have an undefined central value, with 64-85% of draws undefined. Their intervals come only from the surviving draws.
  - The intervals are very wide: 6 C x 4 wk 0.175-1.335; 10 C x 4 wk 0.107-1.355.
  - On defined cells, coverage is P1 7/7 and P2 5/6.
- **Correction.** Report coverage on the defined cells, give the interval widths, and state that wide intervals make coverage cheap.

**8. Minor. "0-6 C: the ratios to 2 weeks are 0.85-1.03" is false.**

- **Evidence.** 0 C x 5 wk is 1.32 (9.8/7.4), and 4 C x 3 wk is 0.845.
- **Correction.** "2-6 C: 0.85-1.03. At 0 C: 0.86-1.32, chilling-affected."

**9. Minor (transparency). Blindness rests on self-report. The README omits the disclosed exposures.**

- **Evidence.**
  - Table 1's full OCR text (all 20 values, in order) has been on disk since 8 Dec at `model/hass_blind_holdout/extraction_B/pages/D2_p3.txt` (inside the project, untracked). Since 10 Dec it has also been in `D:/holdout_sources/tmp_text/D2.txt`, `extract3_A/hopkirk.txt` and `extract3_B/text.txt`.
  - The disclosed exposure line ("no fruit was stored at 0 C") sits in the same p. 307 column, about 12 lines before the result sentence. That sentence says shelf life after 10 C fell with storage, and that "there was no consistent decrease in shelf life with increasing storage time … at lower temperatures."
  - **Mitigating:**
    - the model code is unchanged since 8 Nov;
    - the P1/P2 predictions reproduce bit-identically;
    - H1 was stated in the direction the data contradicted.
- **Correction.** Add the protocol's disclosed exposures and the on-disk OCR copies to the README blindness section. In future, move earlier OCR dumps of a sealed source out of reachable folders before a protocol is written.

**10. Minor. Rules that exist only in the hashed scorer are not stated in the protocol or the README.**

- **Evidence.** These rules are pre-registered only through the scorer's hash:
  - (a) the central prediction uses chamber 0.0;
  - (b) model-undefined cells are dropped for M0 only, which causes the unequal-cell flaw;
  - (c) the H1 count is rescaled to k·9/n;
  - (d) intervals drop draws where the numerator or denominator is ≤ 0.1 d.
- **Correction.** List these in the README as "rules fixed by the hashed scorer, not by the protocol text".

**11. Minor. Small logging inaccuracies.**

- **Evidence.**
  - The `deviations_holdout4.json` note says all deviations were "logged BEFORE any … table was opened". Deviation 3 was logged after extraction.
  - README step 3 cites only `cc95300`; reader B is `afe3c2e`.
  - README step 1 doesn't say the commits are on `main`.
- **Correction.** Fix the note wording and cite both commits.

**12. Minor. The H1 verdict needs context.**

- **Evidence.** MIXED (4/7) combines 3 tiny 4 C cells, which agree with H1 but are within noise, with clear opposite-sign misses at 10 C. If 10 C x 4/5 wk were scored, observed is above model in both, giving 4/9.
- **Correction.** Add: "H1's premise (the model under-predicts storage loss) was contradicted where the effect is large (10 C) and supported only within noise (4 C)."

## Bottom line

The procedure, the blind order, the extraction and the scoring are sound. Deviation 2 did not affect any P1/P2 number.

The README's main "honest reading" holds: on matched cells BLIND beats the model, robustly to chamber and to endpoint offset. Three things should change:
- **Overstated claims:** "worse still" (issue 1), "beats EMP everywhere" (issue 6), "offset cancels" (issue 5) and the 0-6 C range (issue 8).
- **Missing driver:** the pre-registered verdict mainly reflects a single floor-level cell (issue 2).
- **Holdout-3 paragraph:** its "slow start, then too fast" mechanism is one of three readings this test cannot separate (issue 4).

The robust model misses are 10 C storage beyond 2 weeks and the 4 C vs 6 C contrast at 4-5 weeks.
