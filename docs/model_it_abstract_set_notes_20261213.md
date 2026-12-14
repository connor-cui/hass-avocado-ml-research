# Model-IT 2027 abstract set: cross-arm notes for the revision pass (13 Dec)

AI-written (Claude). Collected from the arm sessions; each item is checked before it changes any abstract text.

## Set-level recommendation (13 Dec, 19:00)

| Order | Abstract | State | Preference | Question it alone answers | Its novelty claim |
|---|---|---|---|---|---|
| 1 | A, Ailsa Craig (v5.1) | Final; referee + fact-check passed | Oral | Can a mechanistic model transferred from avocado forecast tomato ethylene in laboratories not used for fitting? | No transferred mechanistic climacteric-ethylene model tested on unseen laboratories (about 108 citing records) |
| 2 | H, Hass (v6.1) | Final; two critiques passed in the Hass session | Oral | Where in temperature and storage history can a published avocado model be trusted, and why does it fail? | The model's ethylene-loop threshold near 4 C has not been reported (37 citing papers) |
| 3 | E, Hass hybrid ML (v4 + pooled repair) | Waiting for the Hass session's E v6 (Eaks repair; "digital twin" wording) | Poster or computational oral | Can neural components give real-time inference and black-box accuracy inside a mechanistic ripening model? | Method claims only; no "first" |
| 4 | D, Momotaro (v4 in the set; v5 in progress) | Waiting for the Momotaro real-data fit and the cliff-value fix | Poster | Can published tomato curves identify the climacteric-switch activation energy? | Profile-likelihood identifiability, worded "not previously reported for postharvest ripening models" |

Why these four do not overlap:
- **A and H** share the Gwanpua model but answer different questions: transfer to a new species and new laboratories
  (A) versus the validity domain on the original species (H). Their data and tests are disjoint.
- **E** is about inference method and hybrid accuracy on Hass data. It shares no result with H.
- **D** is about identifiability on another tomato cultivar.
- Each abstract makes one "to our knowledge" claim, and no two claims overlap. Identifiability stays with D, the
  threshold with H, and SITAR-type comparisons with Micro-Tom (full paper only).

Micro-Tom is left out of A: its numbers were not final on 13 Dec (reruns after a critique). If they are final by
14 Dec evening, a one-sentence two-cultivar clause can be weighed against A's word limit.

**Student actions before submitting (only the student can do these):**
1. Confirm the deadline in ROSA (15 Dec on the live page).
2. Check Young Minds eligibility with the conveners.
3. Decide on the "digital twin" keyword in H.
4. Optionally, do the library checks (Ediati 2024, Waiyanet 2025, Google Scholar cited-by on Gwanpua 2018) that
   would firm up A's novelty sentence.
5. Read and edit each abstract in your own words, then submit from your own account. Nothing has been submitted.

## Notes from the arms

| # | Source | Note | Affects | Action |
|---|---|---|---|---|
| 1 | Momotaro arm (research note `model_it_norms.md`, branch claude/momotaro-054e9b) | Andrew East (Gwanpua, Qian & East 2018) is on the 2027 scientific committee with Hertog, Verboven, Schouten and Defraeye | all | Use Gwanpua's exact terms |
| 2 | Momotaro + Hass arms | The fitted 59 kJ/mol is Ea_clim (climacteric-switch rate); Gwanpua fixes the ethylene-synthesis activation energy at 0 | A, D, H, E | Check every "activation energy" phrase |
| 3 | Momotaro arm | Defraeye's definition of "digital twin" needs a live sensor link | E (title and two body sentences) | Replace "digital twin" in E unless a sensor link exists |
| 4 | Momotaro arm | Hertog et al. 2004 (PHB, 10.1016/j.postharvbio.2004.05.014) modelled tomato colour at 12/15/18 C with a random biological age (time shift) | D, Micro-Tom text | Cite, no novelty claim for time-shift random effects |
| 5 | Momotaro arm | Profile-likelihood identifiability is nearly absent from Model-IT proceedings; Strouwen, Nicolai & Goos 2022 (PLoS Comp Biol) is the closest postharvest work | D | "to our knowledge, not previously reported for postharvest ripening models" |
| 6 | Momotaro arm | Avoid "validated" for calibration and "confidence interval" for designed envelopes | all | Wording check |
| 7 | Momotaro arm | Live page says 15 Dec; a stale snippet said 10 Nov. Young Minds award needs university/college enrolment | student | Student confirms the deadline in ROSA and asks the conveners before ticking Young Minds |
| 8 | Hass arm | T* = 3.9 C is a model property (1.1 C below the 5 C calibration limit), not a measured threshold; H v6 (main b541fee) replaces H's body; do not change the final H until the checked version arrives | H | Wait |
| 9 | Hass arm | Optional E swap: "every miss on the ethylene-loss parameter k_diff" links E to H (k_diff sets the threshold, Sobol first-order 0.50-0.58) | E | Fit word for word (E is at 300) |
| 10 | This session | Ailsa dev peak timing: the model is mid-pack against frozen competitors (1.60 d vs aligned mean curve 1.35 d), so no peak-timing claim in A | A | Done (deviations log 16:05) |
| 11 | Momotaro arm (13 Dec, identifiability map) | The no-burst cliff at 15 C falls between Ea 59 and 80 kJ/mol at the reference maturity, not "about 85" as abstract D (final v4) says | D | Momotaro fixes in D v5; check before submission |

## Note 12 (2026-12-13 17:20): early readings, two cultivars agree

- **Ailsa Craig** (dev, this branch): fitting onset from two early readings, with the lab level free under a prior,
  is worse than the cold forecast in 4 of 5 labs. Censoring low readings does not rescue it.
  See `docs/ailsa_craig_error_budget_RESULTS_20261213.md`.
- **Micro-Tom** (its branch, as reported by that session): freeing the starting level cuts the damage (error after
  three readings 0.93 to 0.78), but the model still does not beat its own cold start.
- Independently, in both cultivars, early readings mislead the transferred model's onset, and level-onset coupling
  explains only part of it.
- This is for the talk and paper. It is not an abstract claim: dev data only, and Micro-Tom's number is not yet checked here.

## Note 13 (2026-12-13 17:59): D v5.4 in the set, and its overlap with A

- **D v5.4 swapped in** (Momotaro commit 6aa3df1): real Momotaro data fitted, two independent fact-checks passed,
  299 words. Checked here: the word count, no "pre-registered", no dashes, and the "classic Arrhenius design advice"
  claim (sourced in the fact-check to Cunha & Oliveira 1997 and Bernaerts et al. 2000).
- **New overlap risk:** A and D now both transfer the Gwanpua avocado model to tomato. They answer different questions:
  - A: can it forecast ethylene in other laboratories (Ailsa Craig, 6 labs, locked test)?
  - D: what can one laboratory's data identify about its temperature sensitivity (Momotaro, 1 lab, profile likelihood)?
  The data, cultivars and methods do not overlap.
- **For the student:**
  - If you submit both, say in each that it is a separate cultivar and question; the titles already differ in focus.
  - If ROSA or the committee limits one person's abstracts, A and H stay first. D is the poster.
- **Possible cross-reference** (the student's choice, not added): D found ethylene too high before the climacteric
  (80 % of error pre-burst). That matches the Ailsa Craig diagnosis: an early level that is too high, and a slow rise.

## Note 14 (2026-12-13 18:09): D v5.5 adopted; questions to prepare for D

- **Adopted:** D v5.5 (Momotaro a9ddd20). It rewords v5.4 only. Checked here: same numbers, 299 words, no banned
  words. The referee rated the overlap with A low to moderate and found no salami-slicing, because sentence 2 now
  states D's own question.
- **Questions to prepare** (the referee's list, for the student's poster or talk):
  - Why keep 59 kJ/mol when the profile interval of 20-24 excludes it? (The hash-locked protocol rule E2: criteria 1-3 failed.)
  - Could enclosure ethylene or a maturity mix explain the flat temperature response?
  - How does the simulations' f0 0.24 relate to the real fit's 0.10?
  - Credit Hertog's biological-age models.

## Note 15 (2026-12-13 19:17): D v5.6 replaces v5.5

v5.5 reported only the leave-one-temperature-out half of the protocol's within-lab check (section 9). v5.6 adds the
cross-experiment folds: A3 to A1 worse (2.31 vs 1.35); A1 to A3 no clear difference (1.26 vs 1.32, inside the 10 %
margin). It is 298 words. The number list is checked identical, apart from the spelled-out "one of two". Reporting
only the favourable half would have been selective.
