# Review: Model-IT 2027 extra candidates X1-X3, and ranking of all seven abstracts

AI-written (Claude, independent fact-checker and committee-style referee), 2026-12-13 (started 22:16 EST by the system
clock; resumed after a network outage). Read-only review: no file other than this one was written, nothing was run
or committed. Sources are listed per claim. An AI referee cannot know the real committee's decisions; the verdicts
below are judgements, not predictions with known accuracy.

Sources checked: `docs/model_it_extra_candidates_DRAFT.md`; `docs/ailsa_craig_error_budget_RESULTS_20261213.md`
(sections 1-4); `docs/ailsa_craig_deviations_log.md` (all rows dated 2026-12-13, including the 16:52 time-stamp
correction); `results/ailsa_craig_fixes/dev4/error_budget_dev.csv` (lab means recomputed here: R0 1.127, R1 0.699,
R1b 0.581, R2 0.495, R3 0.389); `results/ailsa_craig_fixes/error_budget_control.csv`, `error_budget_variants.csv`,
`warm_censored_dev.csv`; `research_notes/Ailsa Craig onset prediction fixes/source_covariates.md`;
`docs/model_it_2027_abstracts_DRAFT.md` (A, H, E, D finals); `docs/ailsa_craig_STATUS.md` (test-B timing); on
`origin/claude/micro-tom-f6191f` (tip 1070008, 22:01): `cultivar_models/micro-tom/docs/micro-tom_model_it_facts_sheet.md`
and `cultivar_models/micro-tom/results/phase7_dev_results.md`.

Mechanical checks (body only, whitespace split): X1 292, X2 299, X3 256 words, all at or under 300. No en or em
dashes in any body. No "pre-registered", "validated", "first", "digital twin", "outperforms", "significant" or
"beats SITAR". X1's "beat all four locked competitors" refers to the Ailsa Craig competitors (flat forecast, two
average curves, template), which do not include SITAR, so it is allowed. Titles add 15, 16 and 19 words.

---

## Task 1. Fact-check

Severity: **must-fix** = wrong, mislabelled, provenance or banned-wording problem; **should-fix** = missing caveat or
overclaim a referee would catch; **minor** = wording.

### X1. Three-cultivar synthesis

| # | Claim in X1 | Verdict | Source / note |
|---|---|---|---|
| 1 | AC locked after LOLO development, tested once on four curves from two laboratory groups; beat all four locked competitors on a log-shape score in both groups (0.49 and 0.29 against 0.63 to 0.96) | Numbers correct. **Must-fix (missing disclosure):** A states the shape score was "chosen after development" and that the model was slightly worse than the best competitor in development (0.58 against 0.53). X1 drops both, which makes the locked result look stronger than A, the fact-checked source, allows | A (final) |
| 2 | Micro-Tom: tied once, lost twice to a shape-invariant growth-curve model (0.947 against 0.759) | Numbers correct. **Should-fix:** the flat curve (0.883) and the peak-aligned mean (0.772) also beat the model on the mean; X3 gives the flat number, X1 does not. **Must-fix (label):** the facts sheet and `phase7_dev_results.md` say the primary result counts as a verdict only once every verdict set agrees; sens_sd2, sens_kd25, sens_avo, sens_t4 and fallback are still running. Say "so far" | Facts sheet s.2; phase7 "Verdict sets" |
| 3 | Momotaro: eight curves from one laboratory could not identify the activation energy; estimate ran to its 20 kJ mol⁻¹ bound (upper limit 24, against 59), traced post hoc to one harvest lot whose peaks barely moved | Numbers and "post hoc" label correct. **Minor:** a profile interval of 20 to 24 is narrow, so "could not identify" is an interpretation D itself avoids; D says the estimate "hit its lower bound". Use D's wording | D (final) |
| 4 | "each with digitised published data and a hash-locked protocol" | Correct for all three | A, D, facts sheet s.1 |
| 5 | "Exploratory diagnostics point to one weak part" | **Should-fix (overclaim):** the same AC budget gives a 35 % structural floor (the symmetric-peak limit), a second weak part. "Point mainly to ripening onset" is accurate | RESULTS s.4 |
| 6 | AC development data, onset and level (oracle) 56 %, rate transfer 9 %, mostly from the only 25 °C laboratory | Correct and provenance-clean (four-lab set, no test-A series): 38 % + 18 % = 56 %, order-independent; 9 % from MA16 (R2 0.804 against R3 0.465) | dev4 CSV, recomputed; log row 17:06 |
| 7 | Micro-Tom: starting state from the observed peak day cut error by 45 %; with the same information scored level with the growth-curve model | Numbers correct (0.937 to 0.518; 0.513 against 0.491 pooled). **Must-fix (label):** this is an oracle that uses the scored series' own peak day; the facts sheet forbids presenting oracle numbers without saying so. X1 labels the AC oracle but not this one | Facts sheet s.3 and s.6 |
| 8 | "In both cultivars, onset fitted to early readings usually made forecasts worse" | True (AC warm worse than cold in 4/5 labs for base and capacity, uncensored and censored; Micro-Tom improves only in P05). **Must-fix (provenance):** the AC warm checks ran on the six-lab set, which contains the test-A labs BTI and HZAU; two of the five scored labs are test-A labs, post hoc. X1 gives no provenance note | RESULTS s.3 and correction; log rows 22:05, 22:45; phase7 "informed early points" |
| 9 | Most AC source curves carried no harvest-maturity measure beyond a stage label | Correct: 5 of 13 series report harvest age (two of them population averages); 3 of the 9 development series do | source_covariates.md Q1 |
| 10 | "The transferred kinetics largely travelled" | **Must-fix (overclaim):** contradicted within the abstract by the Micro-Tom loss, the Momotaro activation energy at its bound, and the 25 °C transfer cost. The supported statement is narrower: between laboratories at the same temperature the rates carried over (AC four-lab set) | RESULTS s.4 |
| 11 | "Locked tests on new 'Ailsa Craig' and 'Micro-Tom' laboratories are scheduled for 2027" | **Should-fix:** Micro-Tom is "scored no earlier than 1 June 2027", but AC test B has one eligible new cluster so far, and Amendment 1 moved intake to close at six cold groups or 2027-11-30, possibly after the conference. A's checked wording is "a second hash-locked test on new laboratories is collecting data" | STATUS line 218; facts sheet s.1 |
| 12 | Salami risk | X1 reuses A's headline numbers and D's headline numbers, and includes X2's and X3's key results. It cannot go in with A, D, X2 or X3 | |

### X2. Ailsa Craig error budget

| # | Claim in X2 | Verdict | Source / note |
|---|---|---|---|
| 1 | Nine digitised curves, four laboratories, 20 and 25 °C, LOLO | Correct (CAN09, GAM20, SAL07 at 20 °C; MA16 at 25 °C) | RESULTS s.4; source_covariates |
| 2 | "Successive oracle rungs fitted, to each held-out curve itself, its ripening onset, then its overall level, then all rates" | **Must-fix (wrong description):** the last rung (R3) does not fit rates to each held-out curve; it uses one in-sample fit on all nine series, then best onset and level per curve. The level is a per-curve log offset | Log row 19:15; RESULTS s.1 |
| 3 | Cold-start error 1.13; onset 38 %, laboratory level 18 %, rate transfer 9 %, floor 35 % | Numbers correct (recomputed: 38.0, 18.1, 9.4, 34.5 %). **Must-fix (missing disclosure):** attribution depends on order. With level first, level is 48 % and onset 8 %. The closing claim ("binding constraint is the starting state") rests on the onset-first order. Report the order-independent sum (56 %) or both orders. **Minor:** "laboratory level" should be "level" (fitted per curve) | Log row 17:06 |
| 4 | Not labelled exploratory or post hoc | **Must-fix (label):** the four-lab budget was declared before running but after test A and after the six-lab result ("post hoc in timing", log row labelled 23:55). The time-stamp correction (row 16:52) adds that some declarations and results share a commit, so "declared first" rests on the written order. Say "exploratory, run after the locked test" | Log rows 23:55 (label), 16:52 |
| 5 | 20 °C labs 0.12/0.11, 0.43/0.38, 0.63/0.60; 25 °C lab 0.80/0.47 | Correct (CAN09 0.118/0.110; GAM20 0.429/0.383; SAL07 0.628/0.599; MA16 0.804/0.465) | dev4 CSV, recomputed |
| 6 | "In a post hoc six-laboratory check that included later test curves, halving or doubling the switch rate raised error by 0.21 to 0.32, so the rates are identifiable" | Numbers correct (kclim_ref x0.5 +0.318, x2 +0.211). **Must-fix (provenance wording):** the test-A curves are not "later test curves"; they are the already-scored locked-test curves, also inside the in-sample fit. **Must-fix (overclaim):** "the rates are identifiable" goes beyond the control. Two perturbations improved R2 (Vmax x2, Km_clim x0.5) along the known Vmax-Km_clim ridge. It shows the switch rate matters, not that all rates are identifiable | control CSV; log row 20:05 |
| 7 | "The floor matches an analytical limit … observed curves rose a median three times faster" | Median 3.10 on 7 development curves, no test-A data: correct. **Should-fix:** the sources say "consistent with", and the floor includes digitisation noise. "Matches" is an overclaim | Log row 17:20; RESULTS s.1 and caveats |
| 8 | Capacity term cut the floor by about a third but helped only when onset was known | Floor 0.379 to 0.257 (32 %) correct. **Must-fix (provenance and label):** six-lab in-sample fits on all 13 series (test-A curves included), and the variant was chosen after an in-sample shape check among 7 variants; X2 gives neither. **Should-fix:** "helped only when onset was known" is imprecise. Under the warm rule capacity also beat base (0.703 against 0.988), while its cold forecast was slightly worse (0.913 against 0.885). "Not the cold-start error" is exact | variants CSV; RESULTS s.2, s.3; log rows 02:55, 05:05, 20:45 |
| 9 | Two early readings worse than cold in four of five labs, even censored | Correct (1/5 improve, SAL07, every version). Covered by "same six-laboratory set" once item 6 names the test-A labs. The censoring floor was itself chosen after looking at early readings (log row 22:20) | Log rows 22:05, 22:45 |
| 10 | "Most source curves carried no harvest-maturity measure beyond a stage label" | Correct | source_covariates.md |
| 11 | "For transferred climacteric models the binding constraint is the starting state, not the kinetics" | **Must-fix (overclaim):** one cultivar and four labs, order-dependent attribution, a 35 % structural floor and a 25 °C rate-transfer cost. Limit it to "in this transfer" | |
| 12 | Salami risk with A | Same nine curves, same model, same locked test; the symmetric-peak argument and the "median three times faster" number are already in A. The project already decided this material goes to A's talk and paper (RESULTS end note; log row 17:06, "too qualified for a 300-word abstract") | |

### X3. Micro-Tom

| # | Claim in X3 | Verdict | Source / note |
|---|---|---|---|
| 1 | Five-state model, structure kept; series digitised by two independent AI passes | Correct. **Must-fix (abbreviation):** "AI" not spelled out | Facts sheet s.1 |
| 2 | Hash-locked protocol; LOLO cold start; three held-out labs, seven scored series; SITAR, flat curve, peak-aligned mean curve | Correct. **Must-fix (abbreviation):** SITAR not spelled out (SuperImposition by Translation And Rotation) | Facts sheet s.1 |
| 3 | Tied once, lost twice to SITAR (0.947 against 0.759; flat 0.883) | Correct. **Must-fix (label):** verdict sets are still running; the primary result is not yet the final development verdict. **Should-fix:** the aligned mean curve (0.772) is named as a comparator but its score is omitted, and it also beat the model | phase7 "Verdict sets" and mean-score line |
| 4 | Declared tighter laboratory-scale prior variant did not change the verdict | Correct (V4 won P05 but improved 1 of 3 folds; fails the rule) | phase7 V4 |
| 5 | "Exploratory diagnostics located the failure" | **Should-fix (wording to avoid):** facts sheet says "compatible with", not that the error sits in the onset. "Pointed to the cause" or "point to" | Facts sheet s.6 |
| 6 | Peak-day RMS error 5.6 against 6.2 days; same timing error cost the model more | Correct (cold 0.937 against 0.742 at the middle grid temperature) | phase7 oracle section |
| 7 | Starting state from the observed peak day cut error 45 % (0.937 to 0.518); with same onset information, level (0.513 against 0.491) | Numbers correct; the pooled pair is the honest one (the lab mean favours the model only because of P09). **Must-fix (label):** oracle numbers must say they use the scored series ("forecast"/"upper bound" wording rule); X3 says "exploratory" only. **Minor:** 0.937 (lab mean at the middle grid temperature) differs from the 0.947 headline (official fold mean); add a short qualifier so a referee does not read it as an error | Facts sheet s.3, s.6; phase7 line "Series means at the middle grid temperature" |
| 8 | Temperature did not absorb the timing error | Correct (0.933 against 0.937) | Facts sheet |
| 9 | One state sets level and onset; one to three early readings fixed the level, pushed onset later, helped in one of three labs | Correct (improves only in P05) | phase7 "Early points with informative onset priors" |
| 10 | Starting state varied widely within "mature green" | Correct (logit gap 0.08 to 1.18) | Facts sheet |
| 11 | "compatible with an unmeasured ripening onset" | Correct, matches required wording | Facts sheet s.5, s.6 |
| 12 | External test on up to four new laboratories "will be scored from June 2027" | Nearly right; source: "no earlier than 1 June 2027", lab count pending Phase 4 checks. Use "no earlier than" | Facts sheet s.1, s.7 |
| 13 | Opening line "Mechanistic ripening models are expected to transfer better…" | **Minor:** unsupported general claim; "are often assumed to" is safer | |
| 14 | Novelty | X3 claims none. Good: "first transfer" is blocked until Ediati et al. 2024 is read, and timing/form error splitting is not new | Facts sheet s.4 |

### Notes on the four finals (outside the X1-X3 scope; already fact-checked, so only flagged)

- **H:** "Q10 = 2" is not spelled out in v6.1 (the v4 note says it was; the Hass swap appears to have dropped it).
  Abbreviation rule: write "temperature coefficient (Q10) = 2". The "digital twin" keyword remains a Defraeye risk (already noted in the file).
- **E:** the title ("novel 100,000-fold faster … digital twins") is the most promotional of the seven. Committee
  members read hype in titles as a warning sign. The body is honest about failures.
- **D:** "15-25 °C" uses a hyphen as a range; "15 to 25 °C" is consistent with the other abstracts.

---

## Task 2. Referee ranking (committee view: East, Hertog, Verboven, Schouten, Defraeye)

Ranked by expected acceptance and quality, each judged as if submitted on its own (X1-X3 after the Task 3 fixes).

| Rank | Abstract | Likely verdict | Strength (one line) | Main risk (one line) |
|---|---|---|---|---|
| 1 | **H** Hass cold-chain validity | Accept, oral | A mechanistic explanation (loop gain crosses one at 3.9 °C) of where East's own published model fails, tested on independent data from 1964 to 2025 under hash-locked rules | Partly a critique of a committee member's model, and Defraeye may object to "digital twin" used without a live sensor link; the 90 % range widens if more parameters are drawn |
| 2 | **A** Ailsa Craig locked test | Accept, oral likely (poster fallback) | A rare locked, cross-laboratory test of a transferred mechanistic model, with honest development loss and an analytical explanation of the residual failure | Four curves in two groups; shape score chosen after development; one template partly built on test curves |
| 3 | **D** Momotaro identifiability | Accept, poster | Profile likelihood plus concrete design advice (riper lots across 17.5 to 25 °C) is exactly what Hertog and Verboven value | Single laboratory, the activation energy sits at its bound, and the design advice rests on simulation |
| 4 | **E** Hass hybrid machine learning | Accept, poster (oral possible in a computational session) | Real speed gain with honest cross-study failures; fits Defraeye's hybrid-modelling interest | Promotional title; neural posterior criterion met on 5 of 8 barrels; the 1983 transfer failed |
| 5 | **X1** three-cultivar synthesis | Accept, poster (oral only if it replaces A) | The broadest story: same model, three cultivars, a consistent onset diagnosis | Overcrowded, mixes locked-test, development and oracle results from three protocols; dilutes A's locked test; incompatible with A, D, X2, X3 |
| 6 | **X2** error budget | Accept, poster alone; borderline next to A | A clean, provenance-checked oracle decomposition that tells modellers which part to fix | Same data and model as A, so it reads as salami-slicing; exploratory, after the test, order-dependent attribution |
| 7 | **X3** Micro-Tom failed transfer | Borderline to accept, poster | Honest negative result with a matched SITAR comparison and a clear onset mechanism, on independent data | Development only, verdict sets still running, AI-only digitisation, 7 series; the test is not scored until June 2027 |

### Combinations not to submit together

- **X1 with A, D, X2 or X3.** X1 reuses A's and D's headline numbers and contains the core results of X2 and X3.
  Any pair is salami-slicing.
- **X2 with A.** Same nine curves, same model, same locked test; X2 repeats A's symmetric-peak argument and its
  "median three times faster" number. The project already decided this material belongs in A's talk and full paper.
- **X3 with A:** acceptable. Different cultivar and data, and a different question (failure in development
  against SITAR), but the same transferred model. Keep X3's framing distinct and do not quote A's numbers in it.
- **H with E:** acceptable (already judged so). Same source model, but different questions and data: validity
  across temperature and storage against machine-learning inference speed.

### Recommended set for one presenting author

1. **A (oral), H (oral), D (poster).** Three projects, no overlap, and the three strongest texts. If both orals are
   accepted, two full papers are due by 31 July 2027. That is a heavy load for a student in the school year, so
   consider asking for a poster for one of them.
2. **Optional fourth: E (poster)**, if the Hass session is content with its title after a toning-down. Or **X3
   (poster)**, only if the remaining Micro-Tom verdict sets finish and agree before 15 Dec and the Task 3 fixes are
   applied. Do not add both: five in-person presentations raise the salami impression (two Hass, two
   transferred-model tomato) and the workload.
3. **Do not submit X1 or X2.** X1 only makes sense instead of A and D, and that trade loses A's locked test as a
   stand-alone headline and D's design advice. X2 goes into A's talk and full paper.

---

## Task 3. Must-fix replacement text (word counts: body only, whitespace split)

No new claims; every added number or caveat comes from the sources cited above.

### X1 replacement (300 words)

Postharvest models are rarely tested beyond the fruit and laboratory that calibrated them. We transferred the ethylene-driven ripening switch of a published 'Hass' avocado model, keeping its structure, to three tomato (Solanum lycopersicum) cultivars, each with digitised published data and a hash-locked protocol, and asked which parts carry over. For 'Ailsa Craig', slightly behind the best competitor in leave-one-laboratory-out development, then locked and tested once on four curves from two laboratory groups, the model beat all four locked competitors in both groups on a log-shape score chosen after development (0.49 and 0.29 against 0.63 to 0.96). For 'Micro-Tom', across three held-out development laboratories, it has so far tied once and lost twice to a shape-invariant growth-curve model (mean log error 0.947 against 0.759; flat curve 0.883). For 'Momotaro', eight curves from one laboratory left the activation energy at its 20 kJ mol⁻¹ lower bound (upper limit 24, against 59 for avocado), traced post hoc to one harvest lot whose peaks barely moved with temperature. Exploratory oracle diagnostics (bounds using the scored curves, not forecasts) point mainly to ripening onset. In 'Ailsa Craig' development data, each curve's own onset and level removed 56 % of cold-start error; transferring rates between laboratories cost 9 %, mostly at the only 25 °C laboratory. In 'Micro-Tom', setting only the starting climacteric state from the observed peak day cut error by 45 %; given the same information, it scored level with the growth-curve model. Onset fitted to early readings usually made forecasts worse in both cultivars ('Ailsa Craig': post hoc, test laboratories included), and most 'Ailsa Craig' source curves recorded only a stage label for maturity. At one temperature, fitted rates carried over between laboratories; ripening onset did not, and forecasting it needs maturity measured at harvest. New hash-locked tests for both cultivars are pending.

Changes: score "chosen after development" and the development deficit (from A); "so far" for Micro-Tom (verdict sets
running); Micro-Tom oracle now covered by the oracle label; AC early-reading provenance; "one weak part" changed to "mainly
ripening onset"; "kinetics largely travelled" narrowed to the same-temperature finding; Momotaro wording as in D;
test timing as in A and the facts sheet.

### X2 replacement (298 words)

Modellers rarely know whether a transferred model forecasts poorly because of its rates, starting state or structure. We decomposed the cold-start forecast error of the ethylene switch of a 'Hass' avocado model transferred to tomato (Solanum lycopersicum 'Ailsa Craig'), fitted by leave-one-laboratory-out to nine digitised published curves from four laboratories (20 and 25 °C). In this exploratory analysis, run after the model's locked test, oracle rungs fitted each held-out curve's own onset, then its level, then used rates fitted to all nine curves (bounds, not forecasts). Of the cold-start log error (1.13), onset and level together took 56 % (38 % and 18 % with onset first; 8 % and 48 % reversed), rate transfer between laboratories 9 % and a structural floor 35 %. Rates fitted without a laboratory served it almost as well as rates fitted with it in the three 20 °C laboratories (0.12 against 0.11, 0.43 against 0.38, 0.63 against 0.60), but not in the only 25 °C laboratory (0.80 against 0.47). The floor is consistent with an analytical limit: with fast ethylene escape the switch can only draw a peak rising as fast as it falls, whereas observed curves rose a median three times faster. In a six-laboratory set including the locked test's two laboratories, halving or doubling the switch rate raised error by 0.21 to 0.32. There, letting ethylene capacity grow with ripeness (chosen after an in-sample check) cut the floor by about a third but not the cold-start error, and onset fitted to two early readings made forecasts worse than the cold start in four of five laboratories, even with low readings censored. Most source curves gave only a stage label. In this transfer, onset and level limited forecasts more than the rates did, so future tests should measure harvest maturity.

Changes: exploratory/after-test label; correct R3 description; both attribution orders; "laboratory level" changed to
"level"; test-A provenance wording; "rates are identifiable" removed; "matches" changed to "is consistent with"; capacity
term labelled as chosen after an in-sample check and scoped to the six-lab set; conclusion limited to this transfer.
Even fixed, X2 should not be submitted with A.

### X3 replacement (297 words)

Mechanistic ripening models are often assumed to transfer better than data-driven curves, but this is rarely tested across laboratories. We transferred a published five-state 'Hass' avocado ethylene model to dwarf tomato (Solanum lycopersicum 'Micro-Tom'), keeping its structure, and fitted it to published ethylene series digitised in two independent passes by artificial intelligence. Under a hash-locked protocol, leave-one-laboratory-out cold-start forecasts for three held-out laboratories (seven scored series) were compared with a shape-invariant growth-curve model (SuperImposition by Translation And Rotation, SITAR), a flat curve and a peak-aligned mean curve. The mechanistic model tied once and lost twice to SITAR (mean log error 0.947 against 0.759; flat curve 0.883; aligned mean curve 0.772), and a declared variant with a tighter laboratory-scale prior did not change the verdict; the declared sensitivity sets completed so far agree. Exploratory oracle diagnostics, which use each scored series' own peak day and are not forecasts, pointed to the cause. Both methods missed the climacteric peak by days (root-mean-square error 5.6 against 6.2 days), but the same timing error cost the mechanistic curve more. Setting only its starting climacteric state from the observed peak day, with every fitted rate unchanged, cut its error by 45 % (0.937 to 0.518, at the middle assumed temperature); given the same onset information, the two methods scored level (0.513 against 0.491). Temperature did not absorb the timing error. Because one state sets both the starting ethylene level and the onset, one to three early readings fixed the level but pushed the onset later, helping in only one of three laboratories. The starting state needed varied widely within the 'mature green' label. The cross-laboratory deficit is therefore compatible with an unmeasured ripening onset. A locked external test on up to four new laboratories will be scored no earlier than June 2027.

Changes: AI and SITAR spelled out; verdict sets "completed so far"; aligned-mean score added (it was a named comparator);
oracle label; "located" changed to "pointed to"; 0.937 qualified; "no earlier than June 2027"; softer opening.
If the remaining verdict sets finish before submission and agree, replace "the declared sensitivity sets completed so
far agree" with "all declared sensitivity sets agree".
