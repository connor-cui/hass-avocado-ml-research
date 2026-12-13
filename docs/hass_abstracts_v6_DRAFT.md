# Hass abstracts H and E, v6 (DRAFT, not submitted)

AI-drafted (Claude), 13 Dec 2026, following `reports/Hass abstract novelty and repairs.md` and
`docs/hass_abstract_end_goal.md`. The final H and E (v4/v5) are in `docs/model_it_2027_abstracts_DRAFT.md`, kept by the
abstract session; this file holds the proposed replacements until both independent critiques pass. The student reads,
edits and submits from their own ISHS account. Slots marked [PENDING] wait for runs in progress.

## H v6

**Title:** Where can a ripening model be trusted in the cold chain? A hidden 4 °C ethylene threshold in a published 'Hass' avocado model

**Keywords:** Persea americana, linear stability, activation energy, cold storage, digital twin, model validity, external validation

**Preference:** Oral (Day 3, Modelling for post-harvest management and quality)

**Abstract:**

Cold-chain digital twins reuse published ripening models outside their calibration, rarely mapping where they stay
valid. We tested an ethylene-driven 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C,
unchanged on independent experiments from 1964 to 2025 under hash-locked rules, and asked why it fails where it does.
Across temperature it transferred: on a 1964 series its log-ratio error in days to ripeness was 0.077, against 0.387
for ignoring temperature, and overall it matched Q10 = 2 and fitted Arrhenius rules. After cold storage it
never beat assuming no storage effect, and its errors reversed with storage temperature (post hoc, 13 sources: observed
against predicted log-ratio -1.00 against +0.15 at 0 to 2.5 °C, -0.95 against -1.59 at 8 to 12 °C). A linear
stability analysis of the published equations accounts for this pattern. The climacteric switch speeds up with
temperature faster than ethylene escapes through the skin (activation energies 59 against 19 kJ mol-1), so the
ethylene loop's gain crosses one at 3.9 °C (90 % range over the published parameter uncertainty -9.9 to 13.1 °C),
below the calibration range. In a four-week store the model's internal ethylene falls tenfold below 2.7 °C and rises
tenfold above 5.0 °C, whereas stored fruit show no ethylene loss. Measured skin permeance activation energies (0 to 16
kJ mol-1) suggest the mismatch is physical rather than a fitting accident. To our knowledge, this is the first
stability analysis of a calibrated fruit ethylene model. Neither moving the threshold nor adding three declared
storage-memory terms outside the loop improved cross-validated storage error (development: 0.63 against 0.64; empirical
storage-age rules 0.41). Cold-chain twins can use this model's temperature response, but need a storage
memory acting outside the ethylene loop before they predict shelf life after cold storage.

## E v6 (changes to E v4 only)

- MCMC clause: replace "longer runs so far confirm it on three of five barrels (misses: 0.32, 0.91)" with "against
  longer exact runs on all 10 barrels it agreed within 0.25 on 5 of the 8 with an adequate reference, every miss on
  the ethylene-loss parameter" (`results_reference_repair/repair_2b_all.json`, e6c11c7).
- Eaks 1983 clause: [PENDING C1-C3 reference repair].
- Optional thread with H (one clause, if words allow): "the same parameter sets where the mechanism's storage
  threshold falls".

## Sources (H v6)

| Claim | File |
|---|---|
| 0.077 vs 0.387 (1964) | `model/hass_eval_full/SCORECARD.md` (holdout 1) |
| ties Q10 = 2 and fitted Arrhenius overall | SCORECARD.md, "What the record supports" |
| never beat no storage effect | SCORECARD.md, storage rows |
| band means -1.00/+0.15, -0.95/-1.59 (13 sources) | `model/hass_eval_full/results/eval_full.json` S.by_storage_T; DIAGNOSIS.md section 1 |
| 59 vs 19 kJ/mol, T* 3.9 C, 90 % range | Gwanpua 2018 Table 2; `results/diag_threshold.json`; `results/threshold_rigour.json` |
| tenfold at 2.7 / 5.0 C (28 d) | `results/threshold_practical.json` |
| no ethylene loss in stored fruit | `research_notes/Hass storage ethylene threshold fixes/cold_storage_ethylene_physiology.md` |
| skin permeance Ea 0-16 kJ/mol | `research_notes/Hass abstract novelty and repairs/threshold_novelty.md` |
| first stability analysis (to our knowledge) | threshold_novelty.md (37 citing papers checked) |
| repair sentence: 0.63 vs 0.64, empirical 0.41 | `model/hass_eval_full/results/repair_harness.json` (firm15: NESTED 0.627, M0 0.635, E-AGE-LOSO 0.414, FIT-LOSO 0.411); DIAGNOSIS.md section 12; declaration d397a1b |

---

## H v6.1 (after both critiques, 13 Dec): recommended replacement for the final H

Built from the referee's replacement (`model/hass_eval_full/audit_H_v6_referee.md` section 6), with the fact-check
fixes (`audit_H_v6_factcheck.md`): band labels use the storage temperatures actually in each band (0-1 C; 8-10 C);
the T* band is the committed 400,000-draw five-parameter range (`audit_scripts/band_check.out`: -9.4 to 12.9 C);
"in ethylene-free air (as scored)" is kept because with 0.01 uL/L store ethylene the model's cold-side ethylene loss
disappears (`audit_scripts/chamber_check.out`); the skin-permeance sentence is dropped (apple/pear values, none for avocado).

**Title:** Where can a ripening model be trusted in the cold chain? An ethylene-loop threshold near 4 °C in a published 'Hass' avocado model

**Keywords:** Persea americana, linear stability, activation energy, cold storage, shelf-life prediction, model structure

**Preference:** Oral (Day 3, Modelling for post-harvest management and quality)

**Abstract:**

Cold-chain digital twins could reuse published ripening models as kinetic cores, but their validity is rarely mapped.
We tested an ethylene-driven 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C, unchanged on
independent experiments from 1964 to 2025 under hash-locked rules, asking where and why it fails. Across
ripening temperature it beat a temperature-blind forecast on two of four data sets (1964: mean absolute log error
0.077 against 0.387) and lost on two, matching Q10 = 2 overall. After cold storage it lost to assuming
no storage effect in two of four tests and was indistinguishable in two. Its errors reversed with storage
temperature (post hoc; log ratio of days to ripeness, stored against least-stored, observed against predicted:
-1.00 against +0.15 after 0 to 1 °C, three sources; -0.95 against -1.59 after 8 to 10 °C, four sources). Linear
stability analysis of the published equations explains the model's reversal. The climacteric-switch rate rises with
temperature faster than ethylene loss through the skin (activation energies 59 against 19 kJ mol-1), so the ethylene
loop's gain falls on cooling and, at published values, crosses one at 3.9 °C, below the calibration range (90 %
range -9 to 13 °C over five independently drawn loop parameters). In ethylene-free air, as scored, four weeks below
2.7 °C cut the model's internal ethylene tenfold and above 5.0 °C raise it tenfold; real fruit stored at 0 to 12 °C
ripened faster afterwards. To our knowledge this property of the model has not been reported. Refitting the loss
activation energy or adding three declared storage terms did not reduce leave-one-source-out error in log days to
ripeness (development; 0.627 against 0.635 for the original; empirical storage-age rules 0.41). A twin could reuse its
temperature response within the calibration range, but not its post-storage shelf-life predictions.

**Wording note (13 Dec):** "digital twin" is used only as motivation (a twin could reuse the model), never as a label for
this model or a keyword, because Model-IT committee usage requires a live sensor link (abstract-session note).

**Open caveats for the full paper (not in the 300 words):** T*'s location also moves with the switch Km and harvest
maturity (seven-parameter 90 % range -22.7 to 22.4 C; a crossing exists whenever the k_clim Ea exceeds the loss Ea,
99.9 % of draws); with 0.01-0.1 uL/L store ethylene the cold-side storage effect turns slightly negative (-0.06 to
-0.13 at 1 C) but stays far from the observed -1.00; DIAGNOSIS sections 10-12 now have one referee review and one
fact-check; history matching (n = 2048) is still running and is not cited.

## Sources (H v6.1), replacing the v6 table where they differ

| Claim | File |
|---|---|
| two of four temperature sets; 0.077 vs 0.387; matches Q10 = 2 overall | `model/hass_eval_full/SCORECARD.md` (holdout 1, H3-b, Hopkirk rows; "What the record supports") |
| storage: lost in two of four, indistinguishable in two | SCORECARD.md storage rows (H3-b, H4 matched cells lost; DB-S, ST-1 indistinguishable); referee review section 2 |
| -1.00 vs +0.15 (0-1 C, 3 sources); -0.95 vs -1.59 (8-10 C, 4 sources) | `results/eval_full.json` S.by_storage_T; DIAGNOSIS section 2; fact-check items 3-4 |
| 59 vs 19 kJ/mol; 3.9 C at published values | Gwanpua 2018 Table 2; `results/threshold_rigour.json` |
| 90 % range -9 to 13 C (five loop parameters) | `audit_scripts/band_check.out` (400,000 draws: -9.4 to 12.9) |
| tenfold below 2.7 / above 5.0 C, four weeks, ethylene-free air | `results/threshold_practical.json`; `audit_scripts/chamber_check.out` (0 uL/L row) |
| stored fruit ripened faster after 0-12 C | `results/eval_full.json` S.by_storage_T (all four band means negative) |
| not reported (to our knowledge) | `research_notes/Hass abstract novelty and repairs/threshold_novelty.md` (37 citing works) |
| 0.627 vs 0.635; empirical rules 0.41 | `results/repair_harness.json` (firm15 NESTED, M0, E-AGE-LOSO 0.414 / FIT-LOSO 0.411); declaration d397a1b |
