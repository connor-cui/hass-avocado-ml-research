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
