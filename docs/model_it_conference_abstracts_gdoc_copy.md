# Google Doc "conference title abstracts": local copy

## Tab 1

**Where can a ripening model be trusted in the cold chain? An ethylene-loop threshold near 4 °C in a published 'Hass' avocado model**

Rank 1 of 7 (AI referee). Likely verdict: Accept, oral. Preference: Oral (Day 3, Modelling for post-harvest management and quality). Words: 296 of 300.

Keywords: Persea americana, linear stability, activation energy, cold storage, digital twin, model structure

Note: Drafted in the Hass session and checked by two AI reviews. Before submitting, consider spelling out Q10 (temperature coefficient) and dropping the "digital twin" keyword, since committee member Defraeye defines a twin by its live sensor link. Main risk: it critiques a committee member's published model.

Cold-chain digital twins reuse published ripening models outside their calibration, rarely mapping their validity. We tested an ethylene-driven 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C, unchanged on independent experiments from 1964 to 2025 under hash-locked rules, asking where and why it fails. Across ripening temperature it beat a temperature-blind forecast on two of four data sets (1964: mean absolute log error 0.077 against 0.387) and lost on two, matching Q10 = 2 overall. After cold storage it lost to assuming no storage effect in two of four tests and was indistinguishable in two. Its errors reversed with storage temperature (post hoc; log ratio of days to ripeness, stored against least-stored, observed against predicted: -1.00 against +0.15 after 0 to 1 °C, three sources; -0.95 against -1.59 after 8 to 10 °C, four sources). Linear stability analysis of the published equations explains the model's reversal. The climacteric-switch rate rises with temperature faster than ethylene loss through the skin (activation energies 59 against 19 kJ mol-1), so the ethylene loop's gain falls on cooling and, at published values, crosses one at 3.9 °C, below the calibration range (90 % range -9 to 13 °C over five independently drawn loop parameters). In ethylene-free air, as scored, four weeks below 2.7 °C cut the model's internal ethylene tenfold and above 5.0 °C raise it tenfold; real fruit stored at 0 to 12 °C ripened faster afterwards. To our knowledge this property of the model has not been reported. Refitting the loss activation energy or adding three declared storage terms did not reduce leave-one-source-out error in log days to ripeness (development; 0.627 against 0.635 for the original; empirical storage-age rules 0.41). Twins can use its temperature response within the calibration range, but not its post-storage shelf-life predictions.

## Tab 2

**Can an avocado ripening model forecast tomato ethylene? A locked test in laboratories not used for fitting**

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300.

Keywords: Solanum lycopersicum, climacteric ethylene, model transfer, leave-one-laboratory-out, out-of-sample forecasting, digitised literature data

Note: Fact-checked and refereed. Main risk: only four test curves from two laboratory groups, and the shape score was chosen after development. Do not submit together with X1 or X2.

Mechanistic fruit-ethylene models are typically calibrated and validated in one laboratory; the 'Hass' avocado model we transfer was calibrated and validated on a single fruit batch. We asked whether its ethylene-driven ripening switch can forecast tomato (Solanum lycopersicum 'Ailsa Craig') ethylene in laboratories never used for fitting, which, to our knowledge, no transferred mechanistic climacteric-ethylene model has faced. Keeping the avocado activation energies, we refitted three shared kinetic parameters to nine digitised published curves from four laboratories (20 and 25 °C). After leave-one-laboratory-out development, we locked the model, four competitors (flat forecast, two average curves, empirical template) and a shape score (log-ethylene error ignoring overall level, chosen after development) with a cryptographic hash, then tested once on four curves from two laboratory groups, predicting each from its starting ripeness stage and an assumed temperature. Slightly worse than the best locked competitor in development (0.58 against 0.53; lower is better), the model beat all four in both test groups, including a template partly designed on test curves (0.49 and 0.29 against 0.63 to 0.96). Absolute log error, on which it had trailed even the flat forecast in development, ranked it lowest on all four curves. Given two early readings, a template stayed better in one group. Post hoc, its lead over the flat forecast and the best development competitor held for every combination of assumed test temperatures (19 to 25 °C). Analytically, when ethylene leaves the fruit quickly, as assumed for tomato, the transferred switch can only draw a peak rising as fast as it falls, whereas development curves rose a median three times faster than they fell. The switch therefore forecast the shape of unseen curves but cannot yet draw tomato's steep rise. Two groups give a direction, not proof; a second hash-locked test on new laboratories is collecting data.

## Tab 3

**What one laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene model transferred to tomato**

Rank 3 of 7 (AI referee). Likely verdict: Accept, poster. Preference: Poster. Words: 298 of 300.

Keywords: Solanum lycopersicum, 'Momotaro', activation energy, profile likelihood, parameter identifiability, experimental design

Note: From the Momotaro session, after two fact-checks and a referee review. One laboratory only, and the activation energy sits at its lower bound. It writes "15-25 °C" with a hyphen; "15 to 25 °C" would match the other abstracts. Do not submit together with X1.

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (Solanum lycopersicum 'Momotaro') and asked what eight published curves from one laboratory (154 points; 15-25 °C) can identify, profiling the activation energy under a hash-locked protocol. The single-laboratory estimate hit its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. The climacteric peak held 5 % of squared error; the near-zero pre-climacteric phase and slow post-climacteric tail held 80 % (log-scale residual standard deviation 0.64). With the avocado value, within-laboratory leave-one-temperature-out fits predicted held-out curve shapes better than an empirical shape-invariant curve at 15 and 20 °C but three times worse at 25 °C, and worse in one of two cross-experiment transfers. Simulations of this design (residual standard deviation 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, intervals widen three- to fourfold and estimates lean on the prior. There, against Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it. New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days. This is single-laboratory calibration, not validation.

## Tab 4

**Hybrid scientific machine learning for avocado ripening digital twins: a novel 100,000-fold faster Bayesian inference framework**

Rank 4 of 7 (AI referee). Likely verdict: Accept, poster (oral possible in the computational session). Preference: Poster (or oral in the computational session). Words: 300 of 300.

Keywords: Persea americana, 'Hass', neural posterior estimation, uncertainty quantification, Markov chain Monte Carlo, fruit firmness, ethylene

Note: The most promotional title of the seven; a plainer title would be safer. Its speed criterion was confirmed on 5 of 8 barrels. It will be replaced by the Hass session's version 6 only if a verified version arrives before 15 Dec 12:00 EST.

Fruit-ripening digital twins need mechanistic models that run in real time and match machine learning on accuracy, but calibration is slow and their fixed equations can trail black-box methods. We asked whether neural networks inside a published mechanistic 'Hass' avocado (Persea americana) ripening model deliver both, and whether the gains survive a new study, judging each hybrid against criteria fixed before training. An amortised neural posterior estimator, our second design after a Gaussian version failed, returns the full ethylene-parameter posterior for any of the source study's 10 barrels. It met its criterion (calibrated on 1,000 held-out simulations, within 0.25 of exact Markov chain Monte Carlo sampling on two barrels) at about 100,000 times the speed (8 milliseconds against 14 to 17 minutes); longer runs confirm it on 5 of 8 barrels with adequate references (misses 0.32 to 0.91). A neural softening-rate term inside the model's firmness equation reached a cross-validated error of 80.4 Hz on laser-vibrometer firmness of 300 fruit, matching a Gaussian-process black box (78.8 Hz) and 14 to 24 % lower than the refitted and published mechanism (93.9 and 105.6 Hz), with the mechanism left intact. It had the lowest error of all models on a previously viewed Chilean data set at 12 °C (143.1 Hz). Applied frozen to an unseen 1983 study, a design-conditioned estimator missed the exact posterior by about 1.3 on the log scale of the ethylene diffusion parameter (limit 0.3) on both series with an adequate reference, and its four-reading forecasts trailed published parameters in all four series. The neural firmness term failed on an unseen ethylene treatment (226.7 Hz). Hybrids therefore deliver real-time inference and black-box accuracy within a study, which may suit fruit grown and stored like the calibration batch, and cross-study transfer is the problem ripening digital twins must now solve.

## Tab 5

**One avocado ripening model, three tomato cultivars: what transfers across laboratories and what does not**

Rank 5 of 7 (AI referee). Likely verdict: Accept, poster (oral only if it replaces A). Preference: Oral. Words: 300 of 300.

Keywords: Solanum lycopersicum, climacteric ethylene, model transfer, leave-one-laboratory-out, ripening onset, harvest maturity

Note: An alternative to submitting A and D. Never submit it with A, D, X2 or X3. Broadest story, but crowded.

Postharvest models are rarely tested beyond the fruit and laboratory that calibrated them. We transferred the ethylene-driven ripening switch of a published 'Hass' avocado model, keeping its structure, to three tomato (Solanum lycopersicum) cultivars, each with digitised published data and a hash-locked protocol, and asked which parts carry over. For 'Ailsa Craig', slightly behind the best competitor in leave-one-laboratory-out development, then locked and tested once on four curves from two laboratory groups, the model beat all four locked competitors in both groups on a log-shape score chosen after development (0.49 and 0.29 against 0.63 to 0.96). For 'Micro-Tom', across three held-out development laboratories, it has so far tied once and lost twice to a shape-invariant growth-curve model (mean log error 0.947 against 0.759; flat curve 0.883). For 'Momotaro', eight curves from one laboratory left the activation energy at its 20 kJ mol⁻¹ lower bound (upper limit 24, against 59 for avocado), traced post hoc to one harvest lot whose peaks barely moved with temperature. Exploratory oracle diagnostics (bounds using the scored curves, not forecasts) point mainly to ripening onset. In 'Ailsa Craig' development data, each curve's own onset and level removed 56 % of cold-start error; transferring rates between laboratories cost 9 %, mostly at the only 25 °C laboratory. In 'Micro-Tom', setting only the starting climacteric state from the observed peak day cut error by 45 %; given the same information, it scored level with the growth-curve model. Onset fitted to early readings usually made forecasts worse in both cultivars ('Ailsa Craig': post hoc, test laboratories included), and most 'Ailsa Craig' source curves recorded only a stage label for maturity. At one temperature, fitted rates carried over between laboratories; ripening onset did not, and forecasting it needs maturity measured at harvest. New hash-locked tests for both cultivars are pending.

## Tab 6

**Where does a transferred ripening model fail? An error budget for cold-start forecasts of tomato ethylene**

Rank 6 of 7 (AI referee). Likely verdict: Accept as a poster on its own; borderline next to A. Preference: Poster. Words: 298 of 300.

Keywords: Solanum lycopersicum, model transfer, error decomposition, ripening onset, identifiability, model structure

Note: Same data as A, so submit it only if A is not submitted. Exploratory analysis, run after the locked test.

Modellers rarely know whether a transferred model forecasts poorly because of its rates, starting state or structure. We decomposed the cold-start forecast error of the ethylene switch of a 'Hass' avocado model transferred to tomato (Solanum lycopersicum 'Ailsa Craig'), fitted by leave-one-laboratory-out to nine digitised published curves from four laboratories (20 and 25 °C). In this exploratory analysis, run after the model's locked test, oracle rungs fitted each held-out curve's own onset, then its level, then used rates fitted to all nine curves (bounds, not forecasts). Of the cold-start log error (1.13), onset and level together took 56 % (38 % and 18 % with onset first; 8 % and 48 % reversed), rate transfer between laboratories 9 % and a structural floor 35 %. Rates fitted without a laboratory served it almost as well as rates fitted with it in the three 20 °C laboratories (0.12 against 0.11, 0.43 against 0.38, 0.63 against 0.60), but not in the only 25 °C laboratory (0.80 against 0.47). The floor is consistent with an analytical limit: with fast ethylene escape the switch can only draw a peak rising as fast as it falls, whereas observed curves rose a median three times faster. In a six-laboratory set including the locked test's two laboratories, halving or doubling the switch rate raised error by 0.21 to 0.32. There, letting ethylene capacity grow with ripeness (chosen after an in-sample check) cut the floor by about a third but not the cold-start error, and onset fitted to two early readings made forecasts worse than the cold start in four of five laboratories, even with low readings censored. Most source curves gave only a stage label. In this transfer, onset and level limited forecasts more than the rates did, so future tests should measure harvest maturity.

## Tab 7

**Anatomy of a failed transfer: an avocado ripening model forecasting 'Micro-Tom' tomato ethylene in laboratories not used for fitting**

Rank 7 of 7 (AI referee). Likely verdict: Borderline to accept, poster. Preference: Poster. Words: 297 of 300.

Keywords: Solanum lycopersicum, 'Micro-Tom', model transfer, leave-one-laboratory-out, SITAR, ripening onset

Note: Can be submitted alongside A. Development data only. Add it only if the remaining Micro-Tom sensitivity sets finish and agree before 15 Dec; then change "the declared sensitivity sets completed so far agree" to "all declared sensitivity sets agree".

Mechanistic ripening models are often assumed to transfer better than data-driven curves, but this is rarely tested across laboratories. We transferred a published five-state 'Hass' avocado ethylene model to dwarf tomato (Solanum lycopersicum 'Micro-Tom'), keeping its structure, and fitted it to published ethylene series digitised in two independent passes by artificial intelligence. Under a hash-locked protocol, leave-one-laboratory-out cold-start forecasts for three held-out laboratories (seven scored series) were compared with a shape-invariant growth-curve model (SuperImposition by Translation And Rotation, SITAR), a flat curve and a peak-aligned mean curve. The mechanistic model tied once and lost twice to SITAR (mean log error 0.947 against 0.759; flat curve 0.883; aligned mean curve 0.772), and a declared variant with a tighter laboratory-scale prior did not change the verdict; the declared sensitivity sets completed so far agree. Exploratory oracle diagnostics, which use each scored series' own peak day and are not forecasts, pointed to the cause. Both methods missed the climacteric peak by days (root-mean-square error 5.6 against 6.2 days), but the same timing error cost the mechanistic curve more. Setting only its starting climacteric state from the observed peak day, with every fitted rate unchanged, cut its error by 45 % (0.937 to 0.518, at the middle assumed temperature); given the same onset information, the two methods scored level (0.513 against 0.491). Temperature did not absorb the timing error. Because one state sets both the starting ethylene level and the onset, one to three early readings fixed the level but pushed the onset later, helping in only one of three laboratories. The starting state needed varied widely within the 'mature green' label. The cross-laboratory deficit is therefore compatible with an unmeasured ripening onset. A locked external test on up to four new laboratories will be scored no earlier than June 2027.

## Notes tab

How many to submit, and which

Limit: Model-IT 2027 sets no cap on the number of abstracts per person. Each must be at most 300 words, in English, with no tables or figures and with abbreviations spelled out. The presenting author submits each one from their own ISHS account by 15 December 2026. Every accepted abstract must be presented in person, and each oral presentation needs a full paper by 31 July 2027. In practice the limit is what you can present and write up.

Recommended set: H (oral), A (oral) and D (poster). If both orals are accepted, two full papers are due by 31 July 2027, so you could ask for a poster for one of them. An optional fourth is E or X3 as a poster, not both.

Do not submit together: X1 with A, D, X2 or X3, and X2 with A. They reuse the same results and would read as one study split into several abstracts.

Ranking: an independent AI referee, acting as the committee, judged each abstract on its own. The ranks are a judgement, not a forecast of the committee's decision.

All seven texts were drafted by AI (Claude) from the project's checked results. Read, edit and own each one before submitting. Local copies: docs/model_it_2027_abstracts_DRAFT.md and docs/model_it_extra_candidates_DRAFT.md.
