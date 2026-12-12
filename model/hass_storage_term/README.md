# Candidate storage term (E-AGE): blind test on the sealed database groups

AI-written (Claude), 12 Dec 2026, at the request of the Model-IT abstract session (item 4, and the honest
replacement for item 5). Student review pending. Nothing here is submitted.

## What was done, in order (all commits on main)

1. **Development, seen data only.** In the 13 database sources already scored, the frozen model (M0) is wrong in a
   temperature-dependent way after storage. Centred residuals: 0-2 °C −0.60, 3-7 °C −0.17, 8 °C+ +0.51
   (`dev_residuals.py`). Terms added on top of M0's own storage dynamics did not help much (LOSO 0.30-0.35).
   Replacing those dynamics with an "equivalent age" did (LOSO 0.250, against M0 0.373, FIT 0.248, BLIND 0.407).
2. **Candidate E-AGE (one fitted parameter).** Storage advances ripening by t_eq = 0.35 × days × 2^((T−20)/10)
   days-at-20 °C. Post-storage days = M0 unstored days × (1 − t_eq / 8.04). M0 still supplies the ripening-temperature
   effect.
3. **Preregistered and pushed before any sealed value was read** (d03f791): protocol, scorer, frozen predictions for
   every sealed condition, kappa and the frozen empirical competitor. Deviations logged before extraction (898f95d).
4. **Blind double extraction** of the three sealed groups (Dixon 2008, Vazquez-Lopez 2022, Rodriguez Alarcon 2021).
   Two independent readers agreed on 80 of 80 rows (c3249ff, 8e9f980).
5. **Scored once** (`results/score_sealed.json`).

## Preregistered result

| Comparison (S blocks: 4 Dixon lots + 1 Vazquez) | Mean error (a vs b) | a − b [95% block bootstrap] | Verdict |
|---|---|---|---|
| **P1** E-AGE vs M0 | 0.151 vs 0.172 | −0.020 [−0.057, 0.012]; better in 3 of 5 blocks | **NO DIFFERENCE** |
| **P2** E-AGE vs BLIND | 0.151 vs 0.204 | −0.052 [−0.102, −0.006]; 4 of 5 | **BEATS** |
| E-AGE vs FIT-ALL (secondary) | 0.151 vs 0.268 | −0.116 [−0.152, −0.066]; 5 of 5 | BEATS |
| M0 vs BLIND (secondary) | 0.172 vs 0.204 | −0.032 [−0.106, 0.018] | NO DIFFERENCE |

**Verdict: the candidate storage term did not pass its blind test** (the rule needed both P1 and P2). It beat
"storage has no effect" and the empirical fit, but did not beat the frozen mechanism on the preregistered metric.

Secondary, ripening temperature (Rodriguez Alarcon 2021, 9 RH × drop blocks, one source; 4 °C rows drop out because
M0 never ripens there, so each block compares 10 vs 22 °C only; endpoint is a colour-based export limit, not
eating-ripe): M0 vs Q10 = 2 **LOSES** (0.400 vs 0.273, +0.127 [0.054, 0.163]); M0 vs FIT-ALL LOSES (+0.210
[0.041, 0.336]); M0 vs BLIND NO DIFFERENCE (+0.142 [−0.099, 0.370]). These blocks share one thesis and probably the
same fruit batches, so this is one experiment, not nine.

## Post hoc, descriptive only (`posthoc/dixon_vs_control.py`; written after the score was known)

The preregistered metric centres each Dixon block of 11 rows (10 stored, 1 unstored). It therefore mostly scores the
pattern among the 10 storage conditions and largely hides the storage effect itself. Looking at the storage effect
directly (each stored row against its own lot's unstored control):
- All **40 of 40** stored rows ripened sooner than their own control (lot means: 8.97 d unstored; about 6 d after
  14 d at 1-5 °C; about 5.5 d after 28 d).
- M0 predicted *longer* ripening after storage for 24 of the 40 (all of 1-3 °C), the wrong sign seen in development.
- Mean absolute error of the log ratio to control: E-AGE 0.143, M0 0.463, BLIND 0.451.

This supports the direction the development data found: M0's in-storage dynamics withhold storage credit at low
temperature. It is not a test. The metric was chosen after seeing the result, it covers one source (4 lots), and
it does not change the preregistered verdict.

## Honest reading for the abstract

- Allowed: "A one-parameter storage term built on development data beat a no-storage-effect baseline in a
  preregistered blind test on sealed data, but did not beat the frozen mechanism on the preregistered metric."
- Allowed, labelled post hoc: "On the blind data, all 40 stored lots ripened faster than unstored fruit, while the
  mechanism predicted slower ripening after 1-3 °C storage."
- Not allowed: "the storage blind spot is fixed", or any claim that E-AGE "beats the mechanism".
- The 8 °C rows (Vazquez, 3 rows) favour M0 and FIT-ALL over E-AGE. The literature's warning (softening nearly stops
  below about 8 °C) is consistent with that, but 3 rows settle nothing.

## Files

`protocol_storage_term.json` (+ hashes), `dev_residuals.py`, `fit_kappa.py`, `fit_fitall.py`, `freeze_sealed.py`,
`frozen_sealed.json`, `score_sealed.py`, `extraction_task.md`, `extraction_A/`, `extraction_B/`,
`adjudicate_sealed.py`, `extracted_sealed.csv`, `results/score_sealed.json`, `deviations_storage_term.json`,
`posthoc/`.

## Corrections after audit B (appended 12 Dec 2026; `audit_storage_B.md`). These supersede the wording above.

1. **Counting.** The storage test used **two** sealed data sets (Dixon 2008, 4 lots; Vazquez-Lopez 2022, 1 lot); the
   third sealed group was the temperature test. "40 of 40 stored rows" means **40 storage treatments within 4 lots**,
   not 40 lots; "24 of 40" means 6 conditions × 4 lots.
2. **What E-AGE is in this test.** Every storage block has one ripening temperature, so M0's contribution cancels when
   blocks are centred. Here E-AGE is a one-parameter empirical storage rule using the same feature as FIT-ALL, not a
   repair of the mechanism's equations.
3. **Power.** In each 11-row Dixon block the storage effect enters only through the single control row (about 1/11
   weight); the whole Dixon P1 gap (−0.033) comes from that row (−0.029). This was foreseeable from Methods before the
   freeze and is a design weakness of the preregistered metric.
4. **Five blocks cannot carry a verdict.** No exact paired test on 5 blocks reaches two-sided p < 0.05 (P2 sign-flip and
   Wilcoxon p = 0.125; t interval [−0.129, 0.024]). P2's BEATS turns into NO DIFFERENCE if the poorly constrained
   Vazquez control is set at ≤ 1.0 d or Vazquez is dropped; P1 turns into BEATS if Vazquez is dropped or the censored
   32 d row is kept. **Neither verdict is robust: report "did not pass; too small to separate the models".**
5. **Balancing post hoc result.** On the same Dixon data, E-AGE predicted the 28-vs-14-day difference about 2.6 times too
   large (observed −0.10 log units, E-AGE −0.27, M0 +0.02). This is the risk logged before extraction (linear growth vs
   the literature's plateau), and it happened. So E-AGE got the direction and most of the size of the storage effect,
   but overstated its growth with duration.
6. **Development forms tried** (disclosed in the protocol, now here too): linear-in-days × temperature, log-duration,
   chilling threshold (Tc grid 4-8 °C), equivalent age with Q10 1.5 / 2 / 2.5; a band-pass chilling state was
   considered and rejected. Q10 = 2 was kept although 2.5 scored marginally better. E-AGE only tied the FIT rule in
   development (0.250 vs 0.248). The development LOSO numbers came from interactive runs; only `dev_residuals.py`,
   `fit_kappa.py` and `fit_fitall.py` are saved scripts.
7. **Temperature test caveats.** The endpoint is an external-colour export limit scored on 2 fruit every 2 days; the
   22 °C runs were at room temperature; in 7 of 9 blocks the 10 °C and 22 °C runs come from different harvest batches;
   the 4 °C runs reached the colour limit although M0 never ripens at 4 °C, and the rule drops them. Quote it only as
   "one thesis using a colour-based export limit found a smaller 10-vs-22 °C difference than the model predicted",
   never as a failure of the model's temperature response.
8. **Sentences allowed in an abstract** (audit B): "A one-parameter storage rule fitted on 13 development sources,
   replacing the model's storage dynamics, was scored once on two sealed storage data sets (five lots). It did not
   pass: its error (0.151) was lower than the frozen model's (0.172) and than no storage effect (0.204), but with five
   lots from two sources neither difference was robust." Post hoc, labelled: "in all four lots of one blind data set,
   every storage treatment ripened sooner than the unstored control, while the model predicted slower ripening after
   1-3 °C storage."

## Further corrections after audit A (appended 12 Dec 2026; `audit_storage_A.md`). These also supersede the text above.

1. **Undisclosed coding rule that decides P1.** The hashed protocol says only "not reached = censored". The extraction
   task (written minutes after the hash, before extraction) also counted "ripe at removal" as censored, and this was
   not logged. It dropped the Vazquez 8 °C / 32 d row. Scored as 0 d instead, P1 becomes BEATS (−0.051
   [−0.093, −0.012]) and fix_supported would be true. Keeping the 24 d row (0.09 d, floored to 0.5) while dropping the
   32 d row is inconsistent. The rule was fixed before extraction and went *against* the candidate, so the
   preregistered verdict (not passed) is kept; it is logged as a deviation and must be reported with the result.
2. **Dixon-only reverses the pattern.** Without the single Vazquez block, P1 is BEATS and P2 NO DIFFERENCE. With it,
   P1 is NO DIFFERENCE and P2 BEATS. The test's outcome rests on one 4-row, figure-read block whose values fall inside
   the first one or two 2-day sampling intervals.
3. **"E-AGE beats FIT-ALL" is not a claim.** The protocol lists it as secondary, "reported, no claim". It is removed
   from the verdict.
4. **Development LOSO numbers.** Audit A's saved re-check (`audit_scripts/loso_check.py`, finer kappa grid) gives
   E-AGE 0.255 (I had reported 0.250 from an interactive run with a 0.05 grid), kappa range 0.35-0.39, and 0.255-0.256
   for Q10 1.5-2.5. M0 0.373 and BLIND 0.407 reproduce exactly. Use 0.255. The conclusions are unchanged.
5. **Post hoc section.** Each lot's 10 stored rows share one control value, so the 40 ratios are not independent; M0 is
   no better than BLIND on that metric (0.463 vs 0.451).
6. **Temperature test, more caveats.** The colour endpoint does not behave like ripening: 4 °C lots reached the limit
   as early as 10 °C lots, and 22 °C outlasted 10 °C in 2 of 9 blocks. The 9 blocks come from about 4 harvest batches.
   The direction (M0 worst) holds under both alternative endpoints audit A tried.
7. **Hashes.** The four JSON outputs were hashed as Windows (CRLF) working-tree files; git stores LF. A Linux
   reproducer must convert line endings before comparing.
8. **Database oddity (not this test).** CamposGutierrez2020 is "full text never obtained" in `sealed.json` but is a
   development source in the analysis table. To be checked in the database README.

**Final wording for the abstract (both audits):** "A one-parameter storage rule fitted on 13 development sources was
scored once on two sealed storage data sets (five lots). It did not pass its preregistered test; with five lots from two
sources and one decisive coding choice, the comparison was too small to separate it from the frozen model or from no
storage effect." Post hoc, labelled: "in all four lots of one blind data set, every storage treatment ripened sooner
than the unstored control, while the model predicted slower ripening after 1-3 °C storage."
