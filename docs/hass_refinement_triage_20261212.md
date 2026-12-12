# Hass refinement triage, 12 Dec 2026 (requests from the Model-IT abstract session)

AI-written (Claude). This logs, for each of the six holes the abstract session found, whether the fix is worth doing
and why. Decisions were made by the AI under the standing "decide, don't ask" rule; the student can overrule any.

## Claims the abstracts asked about (checked against `model/hass_direct_ml/README.md`, Study 1)

| Claim | Verdict | Caveat that must travel with it |
|---|---|---|
| UDE 80.4 Hz is 24 % below the published mechanism (105.6) and 14 % below the refit (93.9) | **Yes** (80.45 vs 105.6 = 23.8 %; vs 93.9 = 14.3 %) | Same 5-fold CV by fruit, 18 °C Spain. The UDE does not beat pure ML (GP 78.8, MLP 79.9, ridge 80.4). |
| UDE lowest on Chile 12 °C (143.1 vs MLP 146.5, mechanism 161.7, GP 183.6) | **Yes** | Secondary analysis; the Chile data set had been viewed before; one data set. |

## The six items

1. **2b exact MCMC on the other 8 barrels: DOING (running).** Biggest credibility gain for abstract E. Protocol and
   scripts hashed and pushed before any run (`protocol_reference_repair.json`, commit 25cd14b). All 10 barrels,
   4 ensembles x 16 walkers x 12,000 steps; the frozen 2b posteriors are compared unchanged. Labelled reference
   repair; the 2b verdict is not changed.
2. **2c reference repair: DOING (running).** Same commit. The 3 inadequate Eaks references get 32 walkers x 30,000
   steps; the frozen 2c network is compared unchanged. Labelled reference repair; the 2c verdict (NOT MET) stands.
3. **UDE out-of-distribution fix: literature first, then at most one fix, development data only.** Any fix would be
   scored on the ethylene-dosed treatment that has already been seen, so it can only be reported as post hoc and
   exploratory, never as a test. Decide after the literature pass whether one cheap fix is worth it.
4. **Storage term with a blind test: DOING.** The sealed draw of 11 Dec (`data/hass_ripening_db/sealed.json`,
   d9815bf) holds Dixon et al. 2008, whose Methods describe storage at 1, 2, 3, 4 or 5 °C for 14 or 28 d, then
   ripening at 19.5 °C. That is the exact band where the frozen storage behaviour is wrong-signed, so a candidate term
   built on development data only can get a genuinely blind test. Vazquez-Lopez 2022 (8 °C air storage, 0-32 d)
   covers the band where the model over-corrects. Steps: literature pass, then build the term on already-seen data
   only, freeze its predictions for the sealed conditions, preregister and push, and only then extract the sealed
   values (double blind extraction) and score once.
5. **Even-eligibility amendment: NOT DONE as a preregistered test; reported as post hoc instead.** Reason: its
   result is already known. Audit B (`model/hass_database_test/audit_database_B.md`, table 1b, variant V5′) already
   scored every relabel together: T blocks 5 / sources 3, M0 − BLIND −0.108 [−0.36, 0.10], M0 − FIT −0.057
   [−0.23, 0.08], so no verdict with 3 sources. A "preregistered, score once" amendment written after seeing that
   would be preregistration in name only. The honest fix is a blind temperature test: the third sealed group
   (Rodriguez Alarcon 2021, Guatemala) holds constant ripening at 4, 10 and 22 °C, which is a within-lot temperature
   contrast for the frozen factor. Caveat: its endpoint is export acceptability, not eating-ripe. It will be added
   to the same preregistration as item 4 if its design passes the eligibility rules from Methods alone.
6. **Warm-temperature pattern: DONE, post hoc** (`model/hass_temperature_eval/posthoc_warm/`, commit c100310).
   Over all 7 already-scored rows at 24-27 °C, Q10 = 2 beat the frozen factor in only 2 (both Nthai batches: mid
   0.021 vs 0.108, late 0.260 vs 0.347); the factor beat Q10 in 5 (Erickson 24 and 27 °C, Hopkirk 1991 and 1992,
   Nthai early). So "Q10 beats the model at 25 °C" is one data set, not a pattern. But the temperature-blind rule
   beat the factor in 4 of 7, which is the real warm-side weakness. Post hoc; no new scoring.
