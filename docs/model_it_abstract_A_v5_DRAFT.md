# Abstract A v5 (CANDIDATE, not final, not submitted)

AI-drafted (Claude), 2026-12-13, from `reports/Abstract A strengthening paths.md` (deep research: novelty audit,
Model-IT framing, internal inventory). v4 in `docs/model_it_2027_abstracts_DRAFT.md` stays the final version until v5
passes two independent critiques. The student reads, edits and submits.

**Title (recommended):** Can an avocado ripening model forecast tomato? A hash-locked test of mechanistic model transfer in unseen laboratories

**Title (plainer alternative):** Transferring a mechanistic avocado ethylene model to tomato: a hash-locked forecast test in unseen laboratories

**Keywords:** climacteric ethylene, leave-one-laboratory-out, model transfer, locked external test, digitised literature data, postharvest physiology

**Preference:** Oral

**Abstract:**

Mechanistic fruit-ethylene models are typically calibrated and validated on one cultivar in the developing laboratory; the 'Hass' avocado model we transfer, itself adapted from apple, used a single fruit batch. We asked whether its structure, an ethylene-driven ripening switch, can forecast tomato (Solanum lycopersicum 'Ailsa Craig') ethylene in laboratories never used for fitting. To our knowledge, no transferred mechanistic climacteric-ethylene model has been tested this way. Keeping the avocado temperature settings, we refitted three shared rates. We digitised nine published curves from four laboratories (20 and 25 °C). After leave-one-laboratory-out development, we locked the model, four competitors and a log-ethylene shape score (chosen after development) with a cryptographic hash, and tested them once on four curves from two laboratory groups, predicting each from ripeness at harvest alone. The model was slightly worse than the best locked competitor in development (0.58 against 0.53), yet in the test it beat all four in both groups, including a template partly tuned on test curves. Its error was about half and two-thirds lower than the strongest development competitor (0.49 and 0.29 against 0.96 and 0.86); absolute log error, fixed before the test, ranked it lowest in all four curves. Post hoc, the lead over that competitor held for every combination of assumed test temperatures (19 to 25 °C) and came from the size of the rise and fall, not peak timing. Diagnosis shows the limit: at tomato's fast gas exchange the transferred switch can only draw a mirror-image peak, while development curves rose a median three times faster than they fell, so forecast rises were half as steep or less. Ethylene-forming capacity that grows with ripeness reproduced the asymmetry in sample but did not improve held-out forecasts. Two groups give a direction, not proof; a second hash-locked test on new laboratories is under way.

## Changes from v4 and why

- Novelty narrowed to what about 108 citing papers of the Gwanpua apple, kiwifruit and avocado models support
  (OpenAlex and Semantic Scholar, Dec 2026). "The first cross-species test" was dropped: the transferred avocado
  model is itself adapted from apple, and its co-author Andrew East is on the 2027 committee.
- "Normally validated within one laboratory" softened to "typically": Van de Poel et al. 2014 and Phan et al. 2026
  are exceptions.
- Disclosure restored: the shape score was chosen after development.
- Added the test size (four curves, two groups) and the template's partial exposure to test curves, which counts in the model's favour.
- Added absolute log error: fixed before the test, it ranked the model lowest on all four test curves.
- Added the diagnosis: the transferred switch can only draw a mirror-image peak, while tomato rises faster than it falls.
- Closing claim rewritten to match the diagnosis. "Strong direction" became "direction".
- Dropped the 41-59 % average-curve figure, the 98.5 % re-digitisation clause and the "credits burst size" wording.
  Left out on purpose: peak timing (model mid-pack in development), conformal bands (about 18-fold wide), six-lab
  rankings, identifiability (abstract D), the provisional test-C interval, and Micro-Tom (numbers not final).

## Claim table

| Claim in v5 | Source |
|---|---|
| Single fruit batch in the 'Hass' model; adapted from apple | Gwanpua et al. 2018 (local copy, papers/); novelty audit note |
| Narrowed "to our knowledge" | `research_notes/Abstract A strengthening paths/novelty_audit.md` (about 108 citing records screened) |
| Nine curves, four labs, 20 and 25 C; three shared rates refitted | `docs/ailsa_craig_testA_RESULT_20261206.md`; v4 claim table |
| Shape score chosen after development | deviations log (abstracts draft line 34 checklist) |
| 0.58 vs 0.53 in development (best locked competitor) | `docs/ailsa_craig_testA_RESULT_20261206.md` |
| Beat all four locked competitors in both groups; four curves | `results/ailsa_craig_testA/scored/cluster_scores.csv` |
| 0.49 and 0.29 vs 0.96 and 0.86 | same file; v4 claim table |
| Absolute log error lowest on all four curves (1.038 vs 1.091; 0.481 vs 0.875; 0.179 vs 0.360; 0.439 vs 0.766) | `results/ailsa_craig_testA/scored/series_scores_x4.csv`; result file lines 87-90 (reported-only metric in the frozen protocol) |
| Lead held for every assumed-temperature combination (19-25 C) | test-A post hoc temperature analysis (v4: all 28,561 combinations) |
| Gain from the size of rise and fall, not peak timing | `results/ailsa_craig_testA/posthoc/README.md` lines 22-34 |
| Mirror-image peak at fast exchange | derivation; `reports/Ailsa Craig diagnostic fixes.md` (fall/rise half-width ratios 0.999-1.001) |
| Rises a median 3 times faster than falls; forecast rises half as steep or less | deviations log 2026-12-13 17:20 (recomputed from `results/ailsa_craig_diagnostics_dev6/per_series_shape_cold.csv`) |
| Capacity growing with ripeness: asymmetry in sample, no held-out gain | `docs/ailsa_craig_fix_study_RESULTS_20261213.md` (+0.028 [-0.154, 0.210]); deviations log 17:20 correction |
| Second hash-locked test under way | test-B protocol frozen 224fa30 + Amendment 1 |

## v5.1 after both critiques (13 Dec): promoted to the final A

Referee (independent): accept, oral likely. Fact-check (independent, recomputed from the scored and post hoc CSVs).
Fixes applied:
- "three shared rates" -> "three shared kinetic parameters" (Vmax and Km_clim are not rates).
- Warm-start result added ("Given two early readings, a template stayed better in one group"; BTI 0.949 vs 0.528,
  Huazhong 0.749 vs 0.919, verdict mixed).
- The margin is now given against every competitor (0.49 and 0.29 against 0.63 to 0.96; `cluster_scores.csv`), since
  the functional mean collapsed in the test.
- The metric reversal is disclosed: on absolute log error the model trailed even the flat forecast in development
  (1.127 vs 0.936, frozen protocol line 108).
- The shape score is defined.
- "Not peak timing" removed: against the functional mean, the model's peak-day error was smaller on all four curves,
  so the claim held only against the template.
- "Fast gas exchange" -> "as assumed for tomato" (kdiff fixed at 15 per day, not measured).
- "Half as steep or less" and the capacity sentence cut. Both rested on six-lab folds that contain the test-A curves,
  and the capacity null was overstated (pooled error and CRPS improved; per-lab did not).
- Temperature robustness scoped to the flat forecast and the functional mean (both 1.00 of 28,561 combinations); not
  the kernel mean (0.92).
- "From ripeness at harvest alone" -> "from its starting ripeness stage and an assumed temperature".
- "Under way" -> "collecting data" (1 eligible unseen lab so far; evaluable at 3 or more clusters).
- Take-home added: "the switch forecast the shape of unseen curves but cannot yet draw tomato's steep rise".
- Title takes the referee's question form; keywords updated.

New claim-table rows: competitor range 0.63-0.96 and development absolute error 1.127 vs 0.936 (both arithmetic on
committed scores); warm-start result (`docs/ailsa_craig_testA_RESULT_20261206.md` lines 32-33, 45).

Library checks only the student can do: the Ediati 2024 and Waiyanet 2025 methods sections, and a manual Google
Scholar cited-by search on Gwanpua 2018. Either could narrow the "to our knowledge" sentence further.

**Body (300 words):**

Mechanistic fruit-ethylene models are typically calibrated and validated in one laboratory; the 'Hass' avocado model we transfer was calibrated and validated on a single fruit batch. We asked whether its ethylene-driven ripening switch can forecast tomato (Solanum lycopersicum 'Ailsa Craig') ethylene in laboratories never used for fitting, which, to our knowledge, no transferred mechanistic climacteric-ethylene model has faced. Keeping the avocado activation energies, we refitted three shared kinetic parameters to nine digitised published curves from four laboratories (20 and 25 °C). After leave-one-laboratory-out development, we locked the model, four competitors (flat forecast, two average curves, empirical template) and a shape score (log-ethylene error ignoring overall level, chosen after development) with a cryptographic hash, then tested once on four curves from two laboratory groups, predicting each from its starting ripeness stage and an assumed temperature. Slightly worse than the best locked competitor in development (0.58 against 0.53; lower is better), the model beat all four in both test groups, including a template partly designed on test curves (0.49 and 0.29 against 0.63 to 0.96). Absolute log error, on which it had trailed even the flat forecast in development, ranked it lowest on all four curves. Given two early readings, a template stayed better in one group. Post hoc, its lead over the flat forecast and the best development competitor held for every combination of assumed test temperatures (19 to 25 °C). Analytically, when ethylene leaves the fruit quickly, as assumed for tomato, the transferred switch can only draw a peak rising as fast as it falls, whereas development curves rose a median three times faster than they fell. The switch therefore forecast the shape of unseen curves but cannot yet draw tomato's steep rise. Two groups give a direction, not proof; a second hash-locked test on new laboratories is collecting data.

## v5.2 considered and not adopted (13 Dec, 21:30)

An independent drafter added the error-budget finding (rates fitted without a laboratory matched rates fitted with
it once onset and level were oracle-fitted, 0.384 vs 0.379; halving or doubling kclim_ref added 0.21 to 0.32) and
recommended keeping v5.1. Reasons:
- The claim rests on oracle bounds and on test-A data used after the test. That is the provenance the v5.1 critiques cut.
- It displaces the only defence of the assumed test temperature.
- It adds a third error metric.
- "Kinetics transferred" could be misread as part of the locked result.

The capacity-term and warm-task results (deviations log 20:45, 21:15) were also left out: the cold forecast does not
improve, the template still leads the warm task, and the variant was chosen after an in-sample check. All of these
go to the talk and full paper (`docs/ailsa_craig_error_budget_RESULTS_20261213.md`). Decision: **keep v5.1**.

The drafter also corrected the wording: the 0.21-0.32 rise holds for kclim_ref (and for Vmax x0.5 and Km x2). Vmax x2
and Km x0.5 improve slightly, along the Vmax-Km ridge.

v5.2 text, kept for the record:

Mechanistic fruit-ethylene models are typically calibrated and validated in one laboratory; the 'Hass' avocado model we transfer used a single fruit batch. We asked whether its ethylene-driven ripening switch can forecast tomato (Solanum lycopersicum 'Ailsa Craig') ethylene in laboratories never used for fitting, which, to our knowledge, no transferred mechanistic climacteric-ethylene model has faced. Keeping the avocado activation energies, we refitted three shared kinetic parameters to nine digitised published curves from four laboratories. After leave-one-laboratory-out development, we hash-locked the model, four competitors (flat forecast, two average curves, empirical template) and a shape score (log-ethylene error ignoring overall level, chosen after development), then tested once on four curves from two laboratory groups, predicting each from its starting ripeness stage and an assumed temperature. Slightly behind the best competitor in development (0.58 against 0.53; lower is better), the model beat all four in both test groups, including a template partly designed on test curves (0.49 and 0.29 against 0.63 to 0.96). Absolute log error, on which it had trailed even the flat forecast in development, ranked it lowest on all four curves. Given two early readings, a template stayed better in one group. Exploratory six-laboratory cross-validation (test groups included) suggests kinetics transferred: with each held-out curve's starting ripeness and overall level fitted (oracle bounds), parameters fitted without its laboratory matched those fitted with it (0.384 against 0.379), while halving or doubling the climacteric rate constant added 0.21 to 0.32. Analytically, at the fast ethylene escape assumed for tomato, the switch only draws a peak rising as fast as it falls, whereas development curves rose a median three times faster than they fell. The switch forecast unseen curve shapes but cannot yet draw tomato's steep rise. Two groups give a direction, not proof; a second hash-locked test on new laboratories is collecting data.
