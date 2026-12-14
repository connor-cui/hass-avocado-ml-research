# Model-IT 2027 abstract D, v5 (DRAFT, not submitted)

AI-written draft (Claude), 2026-12-13, for the student to edit and submit from their own ISHS account. The student
must read, change and own the final text. Limit 300 words, no figures or tables, abbreviations spelled out.
Basis: `reports/Momotaro abstract novelty and gaps.md` (framing, safe wording) and `docs/abstract_D_end_goal.md`.

**Outcome sentences written and committed before the Phase 6 real-data fit finished**, so neither reads as chosen
after the fact. Exactly one of A/B/C is used, by this rule (decided now):
- **A** if the Ea_clim-prior-free 95 % profile interval is closed inside the bounds (20-150 kJ/mol);
- **B** if its upper side is open (cut at the bound) and the lower side closed;
- **C** if neither side is closed, or the fit fails E1 criteria 1-3 (E2: avocado value kept).
Whichever outcome occurs, the word "estimate" is qualified "single-laboratory" (claim page N2/E1), and the E1/E2
decision (criterion-4 recovery) is reported as it stands at submission; if criterion 4 has not finished, the
sentence says "recovery check in progress" rather than implying E1.

## Title (working)

A take-off threshold decides which data can carry the temperature sensitivity of tomato ripening: profile
likelihood for a climacteric ethylene model transferred from avocado

## Text v5.6: CURRENT, adds the cross-experiment folds (13 Dec 19:20 by `date`)

Title: *What one laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene
model transferred to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and asked what eight published curves from one laboratory (154 points; 15-25 °C) can identify, profiling the activation energy under a hash-locked protocol. The single-laboratory estimate hit its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. The climacteric peak held 5 % of squared error; the near-zero pre-climacteric phase and slow post-climacteric tail held 80 % (log-scale residual standard deviation 0.64). With the avocado value, within-laboratory leave-one-temperature-out fits predicted held-out curve shapes better than an empirical shape-invariant curve at 15 and 20 °C but three times worse at 25 °C, and worse in one of two cross-experiment transfers. Simulations of this design (residual standard deviation 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, intervals widen three- to fourfold and estimates lean on the prior. There, against Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it. New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days. This is single-laboratory calibration, not validation.

298 words. Why: the protocol's within-lab check (section 9) has two parts, leave-one-temperature-out and the two
experiment folds; v5.5 reported only the first, which would be selective. E2 experiment folds
(`results/phase6/within_lab_checks.json`, `e2_experiment_folds`, finished about 18:30): A3 to A1 (five A1 curves),
mean shape score model 2.31 vs SITAR-type 1.35 (worse); A1 to A3 at 25 °C, 1.26 vs 1.32 (5 %, inside the 10 % margin:
no clear difference). Hence "worse in one of two cross-experiment transfers". To make room: "15-25 °C" in the data
parenthesis (the three temperatures are still named by the A3 sentence and the 15/20/25 results), "hit" for "ran
to", "intervals" for "profile intervals", "classic" dropped, the error-share sentence recast to avoid opening with a
numeral. Number list otherwise identical to v5.5 and all required qualifiers present (script check 19:20).

## Text v5.5: superseded by v5.6, after the committee-style referee review (13 Dec 18:07 by `date`; `docs/reviews/referee_20261213_abstract_D_v54.md`)

Title: *What one laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene
model transferred to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and asked what eight published curves from one laboratory (154 points; 15, 20 and 25 °C) can identify, profiling the activation energy under a hash-locked protocol. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. Only 5 % of squared error lay at the climacteric peak; 80 % lay in the near-zero pre-climacteric phase and slow post-climacteric tail (log-scale residual standard deviation 0.64). With the avocado value, within-laboratory leave-one-temperature-out fits predicted held-out curve shapes better than an empirical shape-invariant curve at 15 and 20 °C but three times worse at 25 °C. Simulations of this design (residual standard deviation 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, against classic Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it. New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days. This is single-laboratory calibration, not validation.

299 words. Rewording only: the number list is identical to v5.4 and every required qualifier is present (checked by
script 18:07). Changes: title says "identify" and names the parameter; sentence 2 states the question (what one
laboratory's curves can identify), so D no longer opens with the same move as A; "SD" spelled out (ISHS abbreviation
rule); "but three times worse at 25 °C"; "against classic Arrhenius design advice" now covers the colder-storage
result; the 39 % conditions follow a colon; "ethylene" dropped before "curves" (restoring it gives exactly 300).
Referee verdict: accept, poster more likely than oral; the talk must answer why 59 is kept although 20-24 excludes it,
possible enclosure-ethylene or maturity confounds, and how the simulations' f0 0.24 relates to the real fit's 0.10.
Do not use the old line-18 title.

## Text v5.4: superseded by v5.5, after the second fact-check and humanizer read (13 Dec; `docs/reviews/factcheck_20261213_abstract_D_v53.md`)

Working title: *What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred
to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and, under a hash-locked protocol, fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), profiling the activation energy. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. Only 5 % of squared error lay at the climacteric peak; 80 % lay in the near-zero pre-climacteric phase and slow post-climacteric tail (residual SD 0.64, log scale). With the avocado value, within-laboratory leave-one-temperature-out fits predicted the held-out curve's shape better than an empirical shape-invariant curve at 15 and 20 °C and three times worse at 25 °C. Simulations of this design (residual SD 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it, against classic Arrhenius design advice. New-lot forecasts should be take-off probabilities (at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days) rather than dates. This is single-laboratory calibration, not validation.

299 words (limit 300). This is the review's proposed replacement plus two of its should-fix edits ("within-laboratory",
"split across"). Changes from v5.3: 25 °C stated as "three times worse" (protocol class "worse"); the peak claim
restated as error shares (the fitted peaks fall on days 10, 9, 7 vs observed 7, 7, 6, so "reproduced" overstated
it); "another initial condition or log offset" replaces "alternative starts and likelihood offsets"; the 39 % now
names its assumptions (59 kJ/mol, assumed maturity spread); "empirical shape-invariant curve"; the closing
recommendation clause ("transferred kinetic parameters need identifiability checks and threshold-aware
experiments") was dropped for space; the student may restore it in place of another phrase.
Supporting files still to finish before submission: `results/phase6/e1e2_decision.json` and the saved E2 refit
(Phase 6 rerun after the running steps end).

## Text v5.3: within-lab clause filled from the E2 block (13 Dec, 17:49 by `date`)

Working title: *What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred
to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, yet whether sparse data can determine it is rarely checked when models move between fruits. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and, under a hash-locked protocol, fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), profiling the activation energy. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot split across the three temperatures that peaked on days 7, 7 and 6; it survived alternative starts and likelihood offsets. The model reproduced the climacteric peak (5 % of squared error) but not the near-zero pre-climacteric phase or slow post-climacteric tail (80 %; residual SD 0.64 on the log scale). With the avocado value, leave-one-temperature-out fits predicted the held-out curve's shape better than a shape-invariant growth curve at 15 and 20 °C, not at 25 °C. Simulations of this design (residual SD 0.15) show the opposite failure: once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, colder storage added no information, but three riper lots at 17.5, 20 and 25 °C more than halved the expected standard deviation, against classic Arrhenius design advice. New-lot forecasts should be take-off probabilities (39 % of simulated lots showed no 15 °C peak within 120 days) rather than dates. This is single-laboratory calibration, not validation; transferred kinetic parameters need identifiability checks and threshold-aware experiments.

299 words (limit 300). The new sentence reads `results/phase6/within_lab_checks.json` block `e2_loto` (Ea_clim held
at 59, the protocol's check under E2): shape score model vs SITAR-type curve 1.08 vs 1.33 (15 °C, model better by
18 %), 0.84 vs 1.22 (20 °C, 31 %), 2.06 vs 0.68 (25 °C, model about three times worse); the protocol's margin is
10 %. Within-lab checks are "reported only, no verdict" (protocol section 9), so the sentence states results and
draws no conclusion; never call it validation. The E2 experiment-fold block is still running and is not used.
Other trims from v5.2: "it survived alternative starts and likelihood offsets"; "split across the three
temperatures"; "therefore" dropped. Next: humanizer pass on the final text, then a short second fact-check of the
changed sentences only.

## Text v5.2: after the independent fact-check (13 Dec; `docs/reviews/factcheck_20261213_abstract_D_v51.md`)

Working title: *What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred
to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, yet whether sparse data can determine it is rarely checked when models move between fruits. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and, under a hash-locked protocol, fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), profiling the activation energy. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot split across 15, 20 and 25 °C that peaked on days 7, 7 and 6; it persisted under alternative start conditions and likelihood offsets. The model reproduced the climacteric peak (5 % of squared error) but not the near-zero pre-climacteric phase or the slow post-climacteric tail (80 %; residual SD 0.64 on the log scale). [WITHIN-LAB CLAUSE, E2 block, about 20 words.] Simulations of this design (residual SD 0.15) show the opposite failure: once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, colder storage added no information, but three riper lots at 17.5, 20 and 25 °C more than halved the expected standard deviation, against classic Arrhenius design advice. New-lot forecasts should therefore be take-off probabilities (39 % of simulated lots showed no 15 °C peak within 120 days) rather than dates. This is single-laboratory calibration, not validation; transferred kinetic parameters need identifiability checks and threshold-aware experiments.

279 words without the bracketed clause (limit 300). Fact-check must-fix items addressed: (1) "five-state" ->
"ethylene module"; (2) 39 % is for 120 days (newlot_peak.json, Ea 59, assumed maturity SD 0.3); (3) the colder-storage
claim scoped to high values ("There"); (4) "single-laboratory estimate" and the N2 sentence restored; (5) diagnosis
labelled post hoc; (6) within-lab clause still waits for the E2 block (do not use E1 numbers); (7) simulation noise
stated (residual SD 0.15 vs real 0.64). Should-fix: "three- to fourfold", "climacteric peak", "carry little
information", "against" instead of "reverses", lower side "cut at 20", "profiling the activation energy".
Still to settle: the maturity-SD condition of the 39 % is not stated in the text (space); add "at an assumed
maturity spread" if the within-lab clause comes in short.

## Text v5.1: outcome C with the real numbers (13 Dec, after the primary fit; not yet fact-checked)

Working title: *What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred
to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but whether sparse published
data can determine it is rarely checked when models are transferred between fruits. We transferred the Gwanpua
five-state ethylene model from 'Hass' avocado to tomato (*Solanum lycopersicum* 'Momotaro') and fitted it, under a
hash-locked protocol, to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), with
profile-likelihood intervals throughout. The estimate ran to its lower bound (20 kJ mol⁻¹; profile interval 20-24,
against 59 for avocado) because one harvest lot split across the three temperatures peaked on days 7, 7 and 6, so
the protocol kept the avocado value. The model reproduced the ethylene burst (5 % of the squared error) but not the
near-zero pre-climacteric phase or the slow post-climacteric tail (80 %). [Within-lab clause, E2 block: fitted on
two temperatures, the model predicted the third with a lower shape error than a shape-invariant growth curve at
[..] °C but not at [..] °C.] Simulations at the same sampling plan show the opposite failure at high values: once
fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity, higher for riper fruit),
cold data stop carrying information, profile intervals widen about fourfold and estimates lean on the prior. The
threshold reverses classic Arrhenius design advice: colder storage adds nothing, while riper lots split across
17.5, 20 and 25 °C more than halve the expected standard deviation. It also means a new lot's forecast should be a
take-off probability (39 % of simulated lots showed no 15 °C peak within 60 days) rather than a date. Transferred
kinetic parameters need identifiability checks, and experiments designed around the ripening threshold.

Notes for the fact-check: the within-lab clause must use the E2 block (`within_lab_checks.json`, `e2_loto`); the E1
reading was 15 °C 0.57 vs 0.69, 20 °C 0.71 vs 0.95, 25 °C 0.94 vs 0.31. All synthetic numbers assumed sigma 0.15;
the real fit's sigma is 0.64, so they are "at the assumed noise level" (say so if space allows). "62 kJ/mol": exact Ea at which f*(15 C) = f0 = 0.24 with the Ailsa Craig theta and kclim (53 at f0 0.20, 73 at 0.30; computed 12-13 17:03 with momotaro.model.fstar); bracketed by the map (15 C takes off at 59, not at 70). "Fourfold": map
widths 12 kJ/mol at Ea 59 vs 37-47 at 70-100 (`results/evaluation/cliff_curve.json`). "More than halve": 10.0 ->
4.5 kJ/mol at Ea 90 (`results/evaluation/design_high_ea.json`). "39 %": `results/evaluation/newlot_peak.json`.

## Text v5.0 (placeholders in [brackets]; written before the fit)

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, yet for tomato it has not, to
our knowledge, been estimated with an interval, and parameters transferred between fruits are rarely checked for
identifiability. We transferred the Gwanpua five-state ethylene model from 'Hass' avocado to tomato (*Solanum
lycopersicum* 'Momotaro'), fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and
25 °C) and used profile-likelihood intervals throughout.
**[A]** The single-laboratory estimate was [X] kJ mol⁻¹ (95 % profile interval [L]-[U]), against 59 kJ mol⁻¹ in
avocado.
**[B]** The data bounded the activation energy below at [L] kJ mol⁻¹ but set no upper limit.
**[C]** The data did not determine the activation energy, so the avocado value was kept.
Simulations at the same sampling plan explain this: because of the model's take-off threshold, above about
85 kJ mol⁻¹ fruit at 15 °C cannot start their ethylene burst, cold data stop carrying information, and the
activation energy is underestimated (by 12 kJ mol⁻¹ at 90) with an open upper interval; curvature-based error bars
were up to 2.2 times narrower than profile intervals. The threshold reverses classic Arrhenius design advice: at
high values, colder or longer storage adds nothing, while riper lots split across 17.5, 20 and 25 °C more than halve
the expected standard deviation. It also changes what a forecast should be: with a modest maturity spread, 39 % of
simulated new lots showed no 15 °C peak within 60 days, so forecasts should give a take-off probability and a
peak-day distribution, not one date. Combining biological-age (timing) and maturity terms kept interval coverage in
8 of 8 synthetic between-lot scenarios, at 32-45 % wider intervals. [Within-lab check clause: fitted on two
temperatures, the model's cold-start shape score at the third was [x] against a shape-invariant curve's [y].]
This is single-laboratory calibration, not validation; [one exploratory external laboratory: clause or omit].

## To fill and check before the student submits

- [x] (done in v5.1: cliff 62 kJ/mol at f0 0.24, closed but ~fourfold wider intervals, prior pull) **Correction (identifiability map, 12-13):** with noise-free data at true Ea 90 (15 C cannot take off)
      the prior-free minimiser is 90.0 and the profile interval 66.9-112.3 is closed; the mode under the frozen
      N(59, 20^2) prior is 82.1. So at this design the underestimate is prior pull where cold data are flat, not an
      open interval. Rewrite the "open upper interval" clause once all truths in `results/evaluation/cliff_curve.json`
      are in (e.g. "the estimate leans on the prior and its interval widens ~[k]-fold").

- [x] Phase 6 primary fit (12-13 ~16:40): Ea_clim mode 20.3 kJ/mol at the lower bound -> **outcome C** by the rule
      above (E1 criterion 3 fails). Real-data facts available for the C sentence: A3's one harvest lot peaked on days
      7, 7 and 6 at 15, 20 and 25 C; residual SD 0.64 on the log scale; 80 % of the misfit is pre-burst baseline and
      post-peak tail (`docs/momotaro_phase6_diagnosis.md`). Ea-prior-free 95 % profile interval (saved 12-13): **20 (cut at the lower bound) to 23.7 kJ/mol**, so under the frozen model and likelihood the data exclude the avocado 59; protocol outcome stays E2 (criterion 3). Any sentence using the upper limit must carry the misfit (sigma 0.64) and the confounds (enclosure ethylene, maturity mix) and must not call it a measured tomato Ea.
- [ ] E1/E2 status (`results/phase6/recovery_criterion4_summary.json`).
- [ ] Within-lab clause (`results/phase6/within_lab_checks.json`, the block matching E1/E2).
- [ ] External clause only if the scorer was reviewed, hashed and run once (protocol section 10); else omit.
- [ ] "12 kJ mol⁻¹ at 90", "2.2 times", "more than halve" (10.0 -> 4.5), "39 %", "8 of 8", "32-45 %": trace to
      result files; replace "about 85" with the identifiability-map value (`results/evaluation/cliff_curve.json`).
- [x] "Not, to our knowledge, estimated with an interval": checked 12-13 (`research_notes/Momotaro abstract novelty
      and gaps/tomato_ea_prior_values.md`): no published tomato Ea or Q10 for ethylene found; the claimed Sanders & de
      Wild-derived value could not be traced (the candidate SciRP 2023 paper is on moisture sorption; exact-phrase
      search found nothing). Sanders & de Wild 2003 full text not seen (abstract only). Nearest value: Hass avocado
      ethylene production 63.8 ± 4.9 kJ/mol (Sonawane et al. 2024). Keep "to our knowledge"; a Scopus query before
      submission is still advised.
- [ ] Word count ≤ 300 (title excluded); independent fact-check; humanizer pass on the final text.
