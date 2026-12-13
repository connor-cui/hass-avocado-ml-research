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
