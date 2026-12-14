# Model-IT 2027: extra candidate abstracts X1-X3 (DRAFT, not submitted)

AI-drafted (Claude), 2026-12-13 22:16 EST, at the student's request ("write more than the maximum; I'll choose"). Each is built only
from verified project results. They overlap with A and D, so see the notes on which combinations to avoid. The
student must read, edit and own any text before submitting. Independent fact-check and referee ranking: docs/reviews/model_it_extra_candidates_review.md; its must-fix replacement texts are applied below.

## X1. Three-cultivar synthesis (use INSTEAD of submitting both A and D; do not submit X1 with D)

**Title:** One avocado ripening model, three tomato cultivars: what transfers across laboratories and what does not

**Keywords:** Solanum lycopersicum, climacteric ethylene, model transfer, leave-one-laboratory-out, ripening onset, harvest maturity

**Preference:** Oral

**Abstract:**

Postharvest models are rarely tested beyond the fruit and laboratory that calibrated them. We transferred the ethylene-driven ripening switch of a published 'Hass' avocado model, keeping its structure, to three tomato (Solanum lycopersicum) cultivars, each with digitised published data and a hash-locked protocol, and asked which parts carry over. For 'Ailsa Craig', slightly behind the best competitor in leave-one-laboratory-out development, then locked and tested once on four curves from two laboratory groups, the model beat all four locked competitors in both groups on a log-shape score chosen after development (0.49 and 0.29 against 0.63 to 0.96). For 'Micro-Tom', across three held-out development laboratories, it has so far tied once and lost twice to a shape-invariant growth-curve model (mean log error 0.947 against 0.759; flat curve 0.883). For 'Momotaro', eight curves from one laboratory left the activation energy at its 20 kJ mol⁻¹ lower bound (upper limit 24, against 59 for avocado), traced post hoc to one harvest lot whose peaks barely moved with temperature. Exploratory oracle diagnostics (bounds using the scored curves, not forecasts) point mainly to ripening onset. In 'Ailsa Craig' development data, each curve's own onset and level removed 56 % of cold-start error; transferring rates between laboratories cost 9 %, mostly at the only 25 °C laboratory. In 'Micro-Tom', setting only the starting climacteric state from the observed peak day cut error by 45 %; given the same information, it scored level with the growth-curve model. Onset fitted to early readings usually made forecasts worse in both cultivars ('Ailsa Craig': post hoc, test laboratories included), and most 'Ailsa Craig' source curves recorded only a stage label for maturity. At one temperature, fitted rates carried over between laboratories; ripening onset did not, and forecasting it needs maturity measured at harvest. New hash-locked tests for both cultivars are pending.

## X2. Ailsa Craig error budget (companion poster to A; same data, different question)

**Title:** Where does a transferred ripening model fail? An error budget for cold-start forecasts of tomato ethylene

**Keywords:** Solanum lycopersicum, model transfer, error decomposition, ripening onset, identifiability, model structure

**Preference:** Poster

**Abstract:**

Modellers rarely know whether a transferred model forecasts poorly because of its rates, starting state or structure. We decomposed the cold-start forecast error of the ethylene switch of a 'Hass' avocado model transferred to tomato (Solanum lycopersicum 'Ailsa Craig'), fitted by leave-one-laboratory-out to nine digitised published curves from four laboratories (20 and 25 °C). In this exploratory analysis, run after the model's locked test, oracle rungs fitted each held-out curve's own onset, then its level, then used rates fitted to all nine curves (bounds, not forecasts). Of the cold-start log error (1.13), onset and level together took 56 % (38 % and 18 % with onset first; 8 % and 48 % reversed), rate transfer between laboratories 9 % and a structural floor 35 %. Rates fitted without a laboratory served it almost as well as rates fitted with it in the three 20 °C laboratories (0.12 against 0.11, 0.43 against 0.38, 0.63 against 0.60), but not in the only 25 °C laboratory (0.80 against 0.47). The floor is consistent with an analytical limit: with fast ethylene escape the switch can only draw a peak rising as fast as it falls, whereas observed curves rose a median three times faster. In a six-laboratory set including the locked test's two laboratories, halving or doubling the switch rate raised error by 0.21 to 0.32. There, letting ethylene capacity grow with ripeness (chosen after an in-sample check) cut the floor by about a third but not the cold-start error, and onset fitted to two early readings made forecasts worse than the cold start in four of five laboratories, even with low readings censored. Most source curves gave only a stage label. In this transfer, onset and level limited forecasts more than the rates did, so future tests should measure harvest maturity.

## X3. Micro-Tom (stand-alone poster; "anatomy of a failed transfer")

**Title:** Anatomy of a failed transfer: an avocado ripening model forecasting 'Micro-Tom' tomato ethylene in laboratories not used for fitting

**Keywords:** Solanum lycopersicum, 'Micro-Tom', model transfer, leave-one-laboratory-out, SITAR, ripening onset

**Preference:** Poster

**Abstract:**

Mechanistic ripening models are often assumed to transfer better than data-driven curves, but this is rarely tested across laboratories. We transferred a published five-state 'Hass' avocado ethylene model to dwarf tomato (Solanum lycopersicum 'Micro-Tom'), keeping its structure, and fitted it to published ethylene series digitised in two independent passes by artificial intelligence. Under a hash-locked protocol, leave-one-laboratory-out cold-start forecasts for three held-out laboratories (seven scored series) were compared with a shape-invariant growth-curve model (SuperImposition by Translation And Rotation, SITAR), a flat curve and a peak-aligned mean curve. The mechanistic model tied once and lost twice to SITAR (mean log error 0.947 against 0.759; flat curve 0.883; aligned mean curve 0.772), and a declared variant with a tighter laboratory-scale prior did not change the verdict; the declared sensitivity sets completed so far agree. Exploratory oracle diagnostics, which use each scored series' own peak day and are not forecasts, pointed to the cause. Both methods missed the climacteric peak by days (root-mean-square error 5.6 against 6.2 days), but the same timing error cost the mechanistic curve more. Setting only its starting climacteric state from the observed peak day, with every fitted rate unchanged, cut its error by 45 % (0.937 to 0.518, at the middle assumed temperature); given the same onset information, the two methods scored level (0.513 against 0.491). Temperature did not absorb the timing error. Because one state sets both the starting ethylene level and the onset, one to three early readings fixed the level but pushed the onset later, helping in only one of three laboratories. The starting state needed varied widely within the 'mature green' label. The cross-laboratory deficit is therefore compatible with an unmeasured ripening onset. A locked external test on up to four new laboratories will be scored no earlier than June 2027.
