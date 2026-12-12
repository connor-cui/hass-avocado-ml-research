# Combined results: frozen temperature factor (M0) in four preregistered blind holdouts

AI-written (Claude); every number traced to its source file

Compiled 11 Dec 2026 from the four holdout folders and `reports/SUMMARY.md`. No analysis was re-run; the few
numbers that are not stored as a single JSON key were recomputed from per-row JSON values (marked "computed" in the
source trace) by `D:/hass_ripening_db_sources/_combined_table_tmp/verify.py`. The database test is not included
(still being audited). Student review pending.

**How to read it**
- "M0" is the frozen Gwanpua, Qian & East (2018) temperature factor: chamber-0.0 central run, milestone firmness
  ≤ 15 N. It is called FACTOR or phys in holdout 1, ORIGINAL in holdout 2 and M0 FACTOR in holdouts 3-4.
- Unless stated otherwise, the error is the mean over targets of |ln observed ratio − ln predicted ratio|. The
  READMEs call this "mean log error" or "MAE".
- **Verdict columns.** "Preregistered verdict" is the label the hashed scorer produced. "After audits" is the
  reading that the audit files or the README's appended corrections put in its place.
- **Folder shorthand:** H1 = `model/hass_blind_holdout/`, H2 = `model/hass_blind_holdout2/`,
  H3 = `model/hass_blind_holdout3/`, H4 = `model/hass_blind_holdout4/`.
- Every number in a row is traced under the same row ID in the "Source trace" section below the table.

## Table

| ID | Test | Data source (paper, year, what was varied) | Primary preregistered target(s) | n (effective n) | Error metric | Frozen factor (M0) | Temperature-blind | Simple rule(s) | Preregistered verdict | Verdict after audits/corrections | Post hoc? | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-1 | Holdout 1, D1 primary (HA, HB) | Erickson & Yamashita 1964, Calif. Avocado Soc. Yearbook 48:92-95. One harvest at 12 constant temperatures (6-39 °C); ripening temperature varied; firmness by plunger, eating-ripe ≤ 10 g | Ratio of days to ripe at T vs at 21 °C for T = 12, 15, 18, 24 °C. HA: count of observed ratios inside the frozen 90% interval. HB: M0 beats blind | 4 temperatures. One harvest, shared 21 °C denominator, and the 21 °C reference is interval-censored between days 8 and 10. Audit B: a 3/4 sign test gives one-sided p ≈ 0.31 | HA: inside count. HB: per-temperature wins and mean log error | 3/4 inside; mean 0.077; beats blind at 3/4 | 0.387 | Q10 = 2 is the secondary hypothesis HC (row 1-2) | HA PASS; HB PASS | HA "PASS (marginal)": 18 °C clears its lower bound by 0.013, and HA becomes MIXED within digitisation resolution or with the half-firmness milestone. HB PASS is robust (A-only and B-only also pass) | No | README: the study is "POST HOC for the project as a whole, but the target data sets had never been seen". The temperatures lie inside the model's 5-20 °C calibration range (except 24 °C). AI digitisation, not hand-checked |
| 1-2 | Holdout 1, D1 primary, HC (secondary) | as 1-1 | Q10 = 2 comparison; no pass/fail in the protocol | 4 | Mean log error; wins | 0.077; beats Q10 at 3/4 | — | Q10 = 2: 0.141 (better than M0 at 18 °C) | none (descriptive by protocol) | Audit B: "Q10 = 2 would also pass HB"; "suggestive with n = 4" | No (preregistered secondary) | |
| 1-3 | Holdout 1, D1 primary, half-firmness milestone (sensitivity) | as 1-1 | Same as 1-1 with the model milestone firmness_half_day | 4 | as 1-1 | 2/4 inside; mean 0.131; beats blind 3/4 | 0.387 | Q10 = 2: 0.141 (M0 beats it at 1/4) | HA MIXED; HB PASS | Unchanged (audit B: "HA depends on the milestone; HB does not") | No (preregistered sensitivity) | |
| 1-4 | Holdout 1, D1 extended | as 1-1 | Same ratios for D1 temperatures in [5, 30) °C | 6 scored (9, 12, 15, 18, 24, 27 °C). 6 °C did not ripen within 32 d and was not scored | as 1-1 | 4/6 inside; mean 0.116; beats blind 4/6 | 0.451 | Q10 = 2: 0.217 (M0 beats it at 5/6) | HA MIXED; HB FAIL (needed 5/6) | Unchanged. Audit B: 21, 24 and 27 °C all fall in the same day-8 to day-10 bracket, so the 24 °C miss is "not robust" (but see holdout 3 correction 5, Inconsistency 7) | No (preregistered secondary set) | |
| 1-5 | Holdout 1, D1 high-temperature check | as 1-1 | 30 and 33 °C, reported separately and "NOT counted as a test" (declared limitation) | 2. The two values share one reading, so they are not independent. 36 and 39 °C did not ripen | as 1-1 | 0/2 inside; mean 0.584 | 0.163 | Q10 = 2: 0.891 | Not a test by protocol. The scorer still prints HA FALSIFIED, HB FAIL | "Declared limitation, confirmed, not a counted falsification" | No | See Inconsistency 9 |
| 1-6 | Holdout 1, D2 | Hopkirk et al. 1994, NZ J Crop Hort Sci 22:305, 1991 experiment. 10 d at 6 °C, then ripening at 15/20/25/30 °C; ripening temperature varied; days to fully ripe | Ratios 15, 25, 30 °C vs 20 °C (secondary data set; descriptive) | 3 (30 °C lies in the declared high-temperature region) | as 1-1 | 1/3 inside; mean 0.272; beats blind 1/3 | 0.224 | Q10 = 2: 0.410 (M0 beats it at 3/3) | HA FALSIFIED; HB FAIL | Unchanged. 30 °C showed abnormal ripening | No (preregistered secondary) | |
| 1-7 | Holdout 1, D2 without 30 °C | as 1-6 | — | 2 (15, 25 °C) | as 1-1 | 1/2 inside; mean 0.166 | 0.304 | Q10 = 2: 0.237 | — | Audit B: "post-hoc sensitivity only" | **Yes** | |
| 1-8 | Holdout 1, hardest baseline, D1 primary | as 1-1. Fitted rules use only Xavier 2024 training fruit (10 vs 20 °C) | FACTOR vs FIT-T3 (preregistered in `protocol_hardest_baseline.json` before computing) | 4 | Mean log error; wins | 0.077 | 0.387 | **FIT-T3** (Arrhenius, Ea 63.2 kJ/mol, Xavier T3 10/20 ratio 2.5): 0.125, M0 wins 4/4. **FIT-T5** (Ea 58.5 kJ/mol): 0.120. **FIT-SLOPE** (Ea 50.4 kJ/mol): 0.132. **Q10 = 2:** 0.141 | FACTOR BETTER (vs FIT-T3) | "Matched or modestly beat"; 12 °C is effectively a tie; "Do NOT claim 'the mechanism beats fitted temperature rules'" | **Yes** (protocol written after D1/D2 were scored) | The Xavier ratio is coarse (20 °C median = 4 whole days), so Ea is uncertain by about ±20% (audits A/B) |
| 1-9 | Holdout 1, hardest baseline, secondary sets | as 1-1 and 1-6 | Same comparisons on D1 extended, D2 and the half-firmness milestone | Extended 6; D2 3; half-firmness 4 | as 1-8 | **Extended:** 0.116. **D2:** 0.272. **Half-firmness (D1 primary):** 0.131 | **Extended:** 0.451 (NO CLEAR DIFFERENCE, 4/6). **D2:** 0.224 (NO CLEAR DIFFERENCE, 1/3) | **Extended:** FIT-T3 0.178 (FACTOR BETTER 5/6); FIT-T5 0.183; FIT-SLOPE 0.203; Q10 0.217. **D2:** FIT-T3 0.459 and FIT-T5 0.438 (both NO CLEAR DIFFERENCE, 2/3); FIT-SLOPE 0.402 (FACTOR BETTER 3/3); Q10 0.410. **Half-firmness vs FIT-T3:** 0.125 (factor wins 2/4) | As listed | Audit B: FIT-T3 wins at 9 °C; on D2 the factor loses to blind; half-firmness gives NO CLEAR DIFFERENCE | **Yes** | |
| 1-10 | Holdout 1, post hoc baseline checks | as 1-1 | — (not preregistered) | 4 (and the 3-point 12-18 °C subset) | Mean log error | **21 °C reference 9.91 d:** 0.077 (12-18 °C: 0.046). **9 d:** 0.142. **8 d:** 0.260. **10 d:** 0.077 | — | **Ref 9.91 d:** ORACLE (Ea fitted on D1 itself, 55.1 kJ/mol) 0.117; MATCHED-SLOPE (factor's own 10/20 ratio, no levelling off) 0.141; FIT-T3 0.125 (12-18 °C: 0.080). **Ref 9 d:** FIT-T3 0.143. **Ref 8 d:** FIT-T3 0.260; MATCHED-SLOPE 0.219 | — | README: the edge comes from shape and is fragile; at 9 d it ties FIT-T3; "at 8 d the factor loses" (see Inconsistency 3) | **Yes** | |
| 2-1 | Holdout 2, P1 (25 °C) | Nthai 2017, MSc thesis, Univ. of Limpopo (hdl:10386/3955). One South African farm; 28 d at 5.5 °C, then ripening at 16/21/25 °C; ripening temperature (and harvest batch) varied; days to 50% ripe (Sinclair ≤ 25), sampled every 2 d | ln error of r(25/21) per batch: ORIGINAL (M0) vs CAPPED (warm-side cap, T_cap 20.5 °C) | 3 batches. Protocol expected 6, but the 2014 and 2015 tables are printed identically | Mean log error; batch wins | 0.170 | 0.324 | CAPPED 0.324 (identical to blind: the cap predicts 1.00). Q10 and FIT-T3 are secondary (row 2-3) | ORIGINAL BETTER (cap 0/3 wins): cap refuted | Unchanged. P1 was "effectively ORIGINAL vs temperature-blind"; "only 2 of the 3 wins are robust" (audit B) | No | |
| 2-2 | Holdout 2, P2 (16 °C) | as 2-1 | ln error of r(16/21) per batch: ORIGINAL vs temperature-blind | 3 batches (need 3 wins). The mid and late 16 °C source rows are identical. The late 21 °C reference reached only 53% by day 6 | as 2-1 | 0.265; 2/3 wins | 0.384 | Secondary (row 2-3) | NO CLEAR DIFFERENCE: the cold-side replication did not pass | Unchanged | No | |
| 2-3 | Holdout 2, secondary | as 2-1 | Coverage; Q10 = 2 and FIT-T3 baselines | 3 batches | Mean log error; 90% coverage | 16 °C: 0.265, coverage 2/3. 25 °C: 0.170, coverage 2/3 | 25 °C: 0.324 (ORIGINAL BETTER 3/3) | **16 °C:** Q10 = 2 0.269 (ORIGINAL wins 2/3, NO CLEAR DIFFERENCE); FIT-T3 0.260 (ORIGINAL wins 1/3, NO CLEAR DIFFERENCE). **25 °C:** Q10 = 2 0.141; FIT-T3 0.150. CAPPED 25 °C coverage 0/3 | As listed | "The factor does not beat simple temperature rules … It clearly beats ignoring temperature." Coverage caveat: 52/400 and 94/400 draws ripen during the hold, which pins bounds at 1.00 (audit A) | No (preregistered secondary) | |
| 2-4 | Holdout 2, P2 without the late batch | as 2-1 | — | 2 batches | as 2-1 | 0.131; 2/2 wins | 0.488 | — | — | Reported as a post hoc sensitivity | **Yes** | |
| 3-1 | Holdout 3, P1 (temperature after 6 °C hold) | Hopkirk et al. 1994, 1992 Table 3. 4 × 22 fruit held 10 d at 6/15/20/25 °C, then ripened at 15-25 °C; hold and ripening temperatures varied; shelf life = per-fruit mean days to "fully ripe" | SL(T\|6)/SL(20\|6) for T = 15, 18, 25 °C. TRANSFERS needs M0 < BLIND and M0 ≤ HOPKIRK-1991 + 0.05 | 3 ratios from 4 cell means (shared denominator). No SE is printed; audits infer a log-ratio SE of about 0.05-0.10 | MAE of ln ratio | 0.204 | 0.109 | Q10 = 2 0.212; FIT-T3 0.272; HOPKIRK-1991 (same lab's 1991 ratios; 18 °C interpolated) 0.192; M1 HIER-SENS 0.2035; M3 THERMAL 0.199 | DOES NOT TRANSFER (fails the M0 < BLIND condition) | Label unchanged and robust: chamber 0.1 gives 0.182, a +1/+2 d endpoint offset gives 0.18/0.17, and BLIND still wins. Narrowed: "a much flatter effect" (1992 Q10 ≈ 1.1), not "no effect". The M0-BLIND gap is about 1.5 SE; resampled, M0 beats BLIND in only 0.4-11% of draws. Ranking: BLIND beat every rule; H-1991 and M3 narrowly beat M0, M1 tied, Q10 and FIT-T3 lost | No | M1/M3 were trained on Hopkirk 1991. The 25/20 miss repeats the 1991 miss (same model value 0.766) |
| 3-2 | Holdout 3, P2 (storage history) | as 3-1 | SL(T\|15)/SL(T\|6) for T = 15, 20, 25 °C. SUPPORTED needs direction ≥ 2/3 and M0 < BLIND | 3 | MAE of ln ratio; direction | 1.091; direction 3/3; 0/3 inside 90% intervals | 0.199 ("hold temperature has no effect") | Not applicable (P1-only competitors) | INCONCLUSIVE | Frozen label kept, but "the magnitude prediction failed": predicted losses 65-79% vs observed 9-31%. Audit B: "refuted in magnitude". Direction is weak evidence and not significant at 15 °C ripening | No | |
| 3-3 | Holdout 3, P3 (intervals) | as 3-1 | M0 vs M1 interval coverage and IS90 on P1; no calibration claim | 3 | 90% coverage; interval score (α = 0.1) | Coverage 1/3; IS90 2.399 | — | M1: coverage 1/3; IS90 1.375 | Descriptive only | README correction 10: 0.25 is the prior scale; the fitted between-set SD is about 0.095 | No | |
| 3-4 | Holdout 3, S1 (warm holds, secondary) | as 3-1 | Scored only where the model is not ripe at transfer (deviation 1: ≤ 0.1 d = ripe) | 1 valid row, SL(25\|15)/SL(20\|15) | \|ln\| error | Model 0.914 vs observed 1.319: error 0.366, outside interval | — | — | Qualitative for warm holds | Correction 9: the only valid row missed. Other S1 rows are void, although `score3.json` still lists numbers for them | No (preregistered secondary) | See Inconsistency 10 |
| 3-5 | Holdout 3, post hoc maturity check | as 3-1 | — | 6 ratios scored | \|ln\| error | f0 fitted to one cell: 0.169 (default 0.24). 15/20 becomes 1.77 (observed 1.13). MAE 0.436 over 6 ratios. E0: no root | — | — | — | "One knob at central parameters" only (correction 11) | **Yes** | |
| 4-1 | Holdout 4, P1 (storage duration) | Hopkirk et al. 1994, 1990 Table 1. 4 × 11 fruit stored 2-5 wk at 0/2/4/6/10 °C, then ripened at 20 °C; storage temperature × duration varied; 20 cells. P1 and P2 use 4, 6 and 10 °C | SL(T,w)/SL(T,2 wk) for T ∈ {4, 6, 10} °C, w ∈ {3, 4, 5}. ADEQUATE needs M0 < BLIND and M0 < EMP-1992 | 9 targets; M0 defined on 7. P1+P2: 17 ratios from 12 means, "about 4-6" effective contrasts; P1 n_eff ≈ 4.5 of 9 (audit B) | MAE of ln ratio | 0.277 (n = 7) | 0.544 (n = 9) | EMP-1992 (rate summation fixed from the 1992 table): 1.591 (n = 9) | ADEQUATE | NOT ADEQUATE under every handling. **Matched 7 cells:** M0 0.277, blind 0.100, EMP 1.550. **Symmetric ≤ 0.1 d rule:** blind 0.133 (n = 8). **0.1 d floor:** M0 0.606, blind 0.544 | No | The preregistered verdict comes from unequal cell sets. One 0.1 d cell (10 °C × 5 wk) makes up 78% of blind's summed P1 error |
| 4-2 | Holdout 4, P2 (storage temperature) | as 4-1 | SL(T,w)/SL(6 °C,w) for T ∈ {4, 10} °C, w = 2-5 wk | 8 targets; M0 defined on 6 (n_eff ≈ 5.3 of 8) | MAE of ln ratio | 0.345 (n = 6) | 0.720 (n = 8) | EMP-1992: 0.825 (n = 8) | ADEQUATE | Depends on how ripe-at-removal is handled. **Matched:** M0 0.345, blind 0.152, EMP 0.408 (NOT ADEQUATE). **Symmetric rule:** blind 0.238, EMP 0.358 (NOT). **0.1 d floor:** M0 0.691, blind 0.720 (ADEQUATE by 0.03) | No | At chamber 0.1, EMP-1992 beats the model on matched P2 (row 4-6) |
| 4-3 | Holdout 4, H1 (directional) | as 4-1 | Observed P1 ratio below model's. CONFIRMED ≥ 6 of 9; REFUTED ≤ 3 | 7 defined cells | Count | 4 of 7 below model | — | — | MIXED | "MIXED by count"; every clear miss goes the other way (the model over-predicts storage loss at 6-10 °C) | No | Protocol says "≥ 6 of the 9"; the scorer rescales the count to 9 (Inconsistency 13) |
| 4-4 | Holdout 4, 90% coverage | as 4-1 | Reported; no calibration claim | P1 9; P2 8 | Coverage | P1 8/9; P2 6/8. Defined cells only: 7/7 and 5/6 | A same-width interval centred on 1 covers 8/9 and 7/8 | — | Reported | "Uninformative" | No | |
| 4-5 | Holdout 4, S1 (0 and 2 °C, secondary) | as 4-1 | Same ratios at 0 and 2 °C (below the calibration range; chilling possible) | 14 | MAE of ln ratio | 0.193 | 0.146 | EMP-1992: 0.813 | No decision rule | Authors attribute the long 0-2 °C shelf lives to chilling-related uneven ripening | No (preregistered secondary) | S2 (1991 storage series) is VOID: "data not shown" |
| 4-6 | Holdout 4, audit sensitivities | as 4-1 | — | Matched cells | MAE of ln ratio | **Chamber 0.1:** P1 0.395 (n = 6); P2 0.475 (n = 5). **+1/+2 d offset:** P1 0.213/0.178; P2 0.247/0.199. **4-6 °C P1 only:** 0.118 | **Chamber 0.1:** P1 0.098; P2 0.116. **4-6 °C P1:** 0.098 | **EMP-1992 at chamber 0.1:** P1 1.559; P2 0.282 | — | Matched-cell loss to blind holds under chamber choice and additive offset. With the 0.1 d floor and +2 d, all-cell P1 flips to M0 0.524 < blind 0.544 | **Yes** | |

## Source trace

Abbreviations: `S1` = `H1/results/score.json`, `HB` = `H1/results/hardest_baseline.json`,
`PC` = `H1/results/posthoc_baseline_checks.json`, `S2` = `H2/results/score2.json`, `S3` = `H3/results/score3.json`,
`S4` = `H4/results/score4.json`. In S1, `P` = `D1.primary.mean.firmness_below_15N_day`.

- **1-1**
  - **Results.** 3/4, 0.077, 0.387, 3/4 and HA/HB: `S1:P.{n_inside, mean_err_phys, mean_err_blind, n_phys_beats_blind, HA, HB}`.
  - **A-only / B-only:** `S1:D1.primary.A|B.firmness_below_15N_day.{HA, HB}` (both PASS/PASS).
  - **Margin 0.013:** `S1:P.rows[T_C=18].observed` (1.1947) − `interval90[0]` (1.1815); also `H1/results/audit_A_procedure_code.md`.
  - **Wording.** "PASS (marginal)": `H1/deviations_blind_holdout.json` `verdict_notes` and `H1/README.md` "What this means". Sign test p ≈ 0.31: `H1/results/audit_B_interpretation.md` "Main caveats".
  - **Status.** POST HOC wording: `H1/README.md` status line. Primary set definition: `H1/protocol_blind_holdout.json` `scored_sets.primary`.
- **1-2**
  - 0.141 and 3/4: `S1:P.{mean_err_q10, n_phys_beats_q10}`.
  - 18 °C: `S1:P.rows[T_C=18].phys_beats_q10 = false`.
  - No pass/fail: protocol `hypotheses.HC`. Quote: `audit_B_interpretation.md` "Baselines".
- **1-3**
  - Numbers: `S1:D1.primary.mean.firmness_half_day.{n_inside=2, mean_err_phys=0.1308, n_phys_beats_blind=3, mean_err_blind, mean_err_q10, n_phys_beats_q10=1, HA=MIXED, HB=PASS}`.
- **1-4**
  - Numbers: `S1:D1.extended.mean.firmness_below_15N_day.{n_scored=6, n_inside=4, n_phys_beats_blind=4, mean_err_phys=0.1161, mean_err_blind=0.4509, mean_err_q10=0.2169, n_phys_beats_q10=5, HA=MIXED, HB=FAIL}`.
  - 6 °C: same `rows[T_C=6].note`.
  - Bracket: `audit_B_interpretation.md` "Main caveats".
- **1-5**
  - Numbers: `S1:D1.high_temperature_check.mean.firmness_below_15N_day.{n_inside=0, mean_err_phys=0.5841, mean_err_blind=0.1634, mean_err_q10=0.8912, HA, HB}`.
  - Shared reading: identical `rows[30, 33].observed` = 1.1775; `audit_B_interpretation.md`.
  - Not a test: protocol `scored_sets.high_temperature_check`. Verdict wording: `deviations_blind_holdout.json` `verdict_notes`.
- **1-6**
  - Numbers: `S1:D2.D2.mean.firmness_below_15N_day.{n_inside=1, n_phys_beats_blind=1, mean_err_phys=0.2724, mean_err_blind=0.2238, mean_err_q10=0.4099, n_phys_beats_q10=3, HA=FALSIFIED, HB=FAIL}`.
  - Abnormal 30 °C: `H1/README.md` Results.
- **1-7**
  - Computed as the mean of `err_phys`, `err_blind` and `err_q10` over `S1:D2.D2.mean.firmness_below_15N_day.rows[T_C=15, 25]` (0.1660 / 0.3041 / 0.2367); inside 1/2 from the same rows.
  - Label: `audit_B_interpretation.md` "Verdicts".
- **1-8**
  - Errors: `HB:comparisons["D1_primary|mean"].errors.{FACTOR, FIT-T3, FIT-T5, FIT-SLOPE, Q10=2, BLIND}.mean_err`.
  - Wins and verdict: `HB:comparisons["D1_primary|mean"].factor_vs.FIT-T3.{factor_wins=4, verdict}`.
  - Ea values: `HB:fitted_Ea_J_mol`. Ratio 2.5: `HB:xavier.T3.ratio`.
  - Post hoc: `H1/protocol_hardest_baseline.json` `written_before`.
  - Wording: `H1/results/hardest_baseline_audit_B.md` "Honest claim". ±20%: same file; coarse ratio: `hardest_baseline_audit_A.md`.
- **1-9**
  - Extended and D2: `HB:comparisons["D1_extended|mean"|"D2|mean"].errors.*.mean_err` and `.factor_vs.*.{factor_wins, verdict}`.
  - Half-firmness: `HB:comparisons["D1_primary|mean"].errors.FACTOR_halffirm.mean_err` = 0.1308. The 2/4 wins are computed from the `per_T` of FACTOR_halffirm vs FIT-T3 under the protocol's decision rule.
  - Audit statements: `hardest_baseline_audit_B.md` "Verdicts".
- **1-10**
  - Ref 9.91 d: `PC:reference_scored_9.91_d.primary_12_15_18_24.{FACTOR, FIT-T3, MATCHED-SLOPE, ORACLE (in-sample)}.mean` and `ORACLE.Ea_kJ`; 12-18 °C from `.cold_12_15_18`.
  - Other references: `PC:reference_9_d / reference_8_d / reference_10_d.primary_12_15_18_24.*.mean`.
  - Wording: `H1/README.md` "Post hoc checks".
- **2-1**
  - Numbers: `S2:mean.P1_capped_vs_original_25C.{n=3, mean_err.ORIGINAL=0.1700, mean_err.CAPPED=0.3238, wins=0, losses=3, verdict}`.
  - Blind: `S2:mean.secondary.original_vs_blind_25C.mean_err.BLIND`.
  - Effective-comparison note: `H2/results/audit_B_interpretation.md` and `H2/deviations_holdout2_postscore.json` id 5.
  - Batch count: `H2/deviations_holdout2.json` id 1.
- **2-2**
  - Numbers: `S2:mean.P2_original_vs_blind_16C.{mean_err.ORIGINAL=0.2653, mean_err.BLIND=0.3841, wins=2, verdict}`.
  - Duplicate row and 53%: `deviations_holdout2_postscore.json` ids 3-4.
- **2-3**
  - Coverage: `S2:mean.secondary.coverage`.
  - 16 °C baselines: `S2:mean.secondary.original_vs_q10_16C` and `.original_vs_fit_16C` (`mean_err`, `wins`, `verdict`).
  - 25 °C Q10 / FIT-T3: computed as the mean over `S2:mean.rows[*].T25.{Q10=2, FIT-T3}.err` (0.1409 / 0.1503; the same values appear in `H2/README.md` Results and `audit_B_interpretation.md`).
  - Quote: `H2/README.md` "What this means". Draw caveat: `H2/results/audit_A_procedure_code.md`.
- **2-4**
  - Computed from `S2:mean.rows[batch=early, mid].T16.{ORIGINAL, BLIND}.err`.
  - 2/2: `deviations_holdout2_postscore.json` id 3.
- **3-1**
  - MAEs: `S3:P1_MAE`. Verdict: `S3:decisions.P1`.
  - Rule: `H3/protocol_holdout3.json` `decision_rules.P1`.
  - Robustness: `H3/audit_holdout3_A.md` §4. Q10 ≈ 1.1, ~1.5 SE and 0.4-11%: `H3/README.md` "Corrections" item 1. Ranking: item 2. SE inference: `H3/audit_holdout3_B.md` §2. 0.766: `S3:P1[2].preds["M0 FACTOR"]`.
- **3-2**
  - MAE: `S3:P2_MAE`. Direction: `S3:P2[*].direction_match`. Coverage: `S3:P2[*].M0_inside` (all false). Verdict: `S3:decisions.P2`.
  - Loss percentages: 1 − `S3:P2[*].preds["M0 FACTOR"]` and 1 − `S3:P2[*].obs`; README correction 6.
  - "Refuted in magnitude": `audit_holdout3_B.md` Verdict.
- **3-3**
  - `S3:decisions.P3.{M0_coverage, M0_IS90, M1_coverage, M1_IS90}`. Prior scale: README correction 10.
- **3-4**
  - `S3:S1[4]` (`target "SL(25|15)/SL(20|15)"`, `model_central`, `obs`, `abs_err`, `M0_inside`).
  - Void rule: `H3/deviations_holdout3.json` id 1; README correction 9.
- **3-5**
  - `H3/results/posthoc_maturity.json` `f0.{fitted_value, default, ratio_MAE_8_unfitted, n_scored}`, `f0.ratios["SL(15|6)/SL(20|6)"].pred`, `E0.error`.
  - Scope: README correction 11.
- **4-1**
  - Preregistered numbers: `S4:P1_MAE`. Verdict: `S4:decisions.P1`.
  - Matched / symmetric: computed from `S4:P1[*].abs_err`, agreeing with `H4/README.md` and `H4/audit_holdout4_B.md` issue 2. Floor: `audit_holdout4_A.md` issue 1 and audit B issue 2 table.
  - 78%: audit B issue 1. Effective n: README correction 5 and audit B issue 4.
- **4-2**
  - `S4:P2_MAE` and `S4:decisions.P2`; matched / symmetric computed from `S4:P2[*].abs_err`.
  - Handling table: audit B issue 2. Summary: README correction 2.
- **4-3**
  - `S4:decisions.H1`. Rule: `H4/protocol_holdout4.json` `hypothesis_H1`. Context: README correction 11; audit B issue 5.
- **4-4**
  - `S4:decisions.{P1_coverage90, P2_coverage90}`; defined-cell counts computed from `S4:P1|P2[*].inside90`.
  - Benchmark: README correction 6; audit B issue 6.
- **4-5**
  - Computed as the mean of `S4:S1[*].abs_err` (14 rows; same values in `H4/README.md` matched table). S2: `S4:S2 = []`; `H4/deviations_holdout4.json` n 3.
- **4-6**
  - Chamber 0.1: `audit_holdout4_A.md` issue 6 and audit B issue 7. Offsets: audit A issue 5. 4-6 °C: audit A issue 3 and README correction 4.

## Inconsistencies found

Places where a holdout README, its score JSON (or protocol/deviation files), and `reports/SUMMARY.md` disagree. These
are listed, not resolved.

1. **SUMMARY, warm side (lines 16, 23, 29, 35) vs holdout READMEs.**
   - Line 16 says the factor "over-predicts the speed-up" above about 20 °C. Line 23 says behaviour above 20 °C is
     "unresolved because the data sets disagree". Line 35 lists "too much speed-up above about 20 °C" as a main
     systematic error.
   - H2 README (audit B) says "'Over-predicts above ~20 °C' no longer holds".
   - H3 README correction 5 says 25 °C is never faster than 20 °C in any Hopkirk pair, and that the model's 25/20 miss
     repeats. It does not reconcile this with Nthai (H2 25/21 observed 0.87, 0.74, 0.58 vs model 0.83).
   - The SUMMARY carries both readings without saying which supersedes which.
2. **SUMMARY line 35 ("too little ripening at cold-storage temperatures") vs H4 README corrections 10-11.**
   - H4 withdrew the "relation to holdout 3" paragraph as a finding, noting that H3's "too slow at 6 °C" was a post
     hoc reading.
   - H4 found the model over-predicts shelf-life loss during storage at 6-10 °C, the opposite direction.
   - SUMMARY line 140 reports holdout 4 but line 35 was not updated. Holdout 4 is also placed under "Confirmatory
     evidence so far", not with holdouts 1-3 under claim 1.
3. **H1 README "at 8 d the factor loses" vs `posthoc_baseline_checks.json`.**
   - At reference 8 d on the primary set, FACTOR is 0.2600 and FIT-T3 is 0.2603, a tie with the factor marginally
     lower (`reference_8_d.primary_12_15_18_24`).
   - The factor loses only to MATCHED-SLOPE (0.219), to the in-sample ORACLE (0.162), and to FIT-T3 on the 12-18 °C
     subset (0.219 vs 0.189).
4. **SUMMARY line 32, "beats temperature-blind forecasts on 3 of 4 external Hass data sets".**
   - This count does not follow from the preregistered verdicts in the four score files:
     - Hopkirk 1991 (H1 D2): HB FAIL, and blind has the lower mean error (0.224 vs 0.272; `S1:D2...`).
     - Nthai 16 °C: NO CLEAR DIFFERENCE (`S2:mean.P2_original_vs_blind_16C`).
     - Hopkirk 1992: blind wins (`S3:P1_MAE`).
   - It matches only if D2 is restricted post hoc to ≤ 25 °C (row 1-7) and Nthai is judged on mean error or on 25 °C.
   - I could not find the "3 of 4" figure in the holdout files. `model/hass_temperature_eval/EVALUATION.md` (not
     audited here) reports "9/10 wins" instead.
5. **SUMMARY line 22 vs H2 README.** SUMMARY says the factor "ties" simple Q10 / fitted Arrhenius rules on Nthai. The
   H2 README table says that at 25 °C "the simple rules are slightly better" (0.170 vs 0.141 / 0.150).
6. **H1 README, D2 hardest baseline.** The README says that on D2 "the factor shows no clear difference from the
   fitted rules". `hardest_baseline.json` gives NO CLEAR DIFFERENCE vs FIT-T3 and FIT-T5, but FACTOR BETTER (3/3)
   vs FIT-SLOPE.
7. **H1 audit B / deviations vs H3 README correction 5.**
   - H1 calls the D1 21-27 °C plateau "a sampling artefact" (`deviations_blind_holdout.json` `verdict_notes`;
     audit B). SUMMARY line 16 and H2's cap rationale rely on that reading.
   - H3 correction 5 says the pattern "should be re-examined", but no H1 file has been updated.
8. **H1 README internal staleness.** "What this means" says "The hardest baseline … is still open". The later
   "Hardest baseline" section of the same README reports it as done.
9. **H1 `score.json` vs protocol/README for the high-temperature set.**
   - The scorer prints HA "FALSIFIED" and HB "FAIL" for 30-33 °C.
   - The protocol says this set is "NOT counted as a test", and the README calls it a "declared limitation,
     confirmed".
10. **H3 `score3.json` S1 rows vs README.**
    - `score3.json` lists S1 `abs_err` values of about 5 for warm-hold rows, and a spurious hit (`abs_err` 0.0,
      `M0_inside` true) for SL(25|20)/SL(20|20).
    - Under deviation 1 these rows are void (README correction 9). The JSON does not flag them.
11. **H3 `posthoc_maturity.json`.** The key `ratio_MAE_8_unfitted` sits next to `n_scored: 6`. Warm-hold cells are
    dropped as NaN (README correction 11).
12. **H3 `deviations_holdout3.json` `"logged": "UTC 04:4x"`.** This is later than its own commit (04:32 UTC). The
    README (correction 12) says it should read 04:32 / 04:3x; the JSON itself is unchanged.
13. **H4 protocol vs scorer for H1.**
    - The protocol says CONFIRMED needs "≥ 6 of the 9 P1 cells". The scorer rescales to k·9/n over 7 defined cells.
    - The verdict is MIXED either way (audit B issue 5).
    - Three other rules exist only in the hashed scorer: chamber-0.0 central, model-only dropping of undefined cells,
      and dropping ripe-at-transfer draws from intervals (README correction 12).
14. **H4 `score4.json` decisions vs README corrections.** `decisions.P1` and `decisions.P2` = "ADEQUATE". README
    corrections: P1 NOT ADEQUATE under every handling; P2 handling-dependent. SUMMARY lines 130-134 follow the
    corrections.
15. **H4 `deviations_holdout4.json` header vs deviation 3.**
    - The header note says deviations were "logged BEFORE any … table was opened".
    - Deviation 3 is marked "after extraction, BEFORE scoring" (audit A issue 11; README correction 12).
16. **H4 README original text vs `score4.json`.** These were corrected in the README's appended section; the
    original text is kept above the corrections:
    - "0-6 C ratios 0.85-1.03" conflicts with `S4:S1[2].obs` = 1.324 (0 °C × 5 wk).
    - "beats the 1992 empirical rule everywhere" conflicts with cells where EMP-1992 has the lower error, e.g.
      `S4:P2[3]` (4 °C/6 °C, 5 wk: EMP 0.080 vs M0 0.276) and `S4:P2[4]` (0.033 vs 0.037).
17. **H3 README original text vs its own corrections.** Several first-pass claims were superseded by the appended
    corrections (README items 1-8; audits A §5 and B §4):
    - "every temperature-aware rule" also beat the factor;
    - 1991 Q10 "2.2-2.7";
    - "between-season variation larger than any model error";
    - "biggest miss yet";
    - "about 7 d";
    - "slow lots";
    - "all fruit fully ripe".

    SUMMARY lines 24-29 follow the corrected readings.
18. **Minor SUMMARY wording.**
    - Line 13 says "9-18 °C than at about 21 °C" next to "3 of 4 primary temperatures". The primary set is 12, 15,
      18 and 24 °C; 9 °C is in the extended set (the H1 README uses the same wording).
    - Line 3 says "Every analysis below was planned in advance", but several listed items are post hoc (hardest
      baseline, H3 structural findings); these are labelled individually.
    - The title date reads "2 Dec 2026" although the file reports results up to 11 Dec.
