# Hass abstracts: end goal and plan (13 Dec 2026)

AI-written (Claude). Student request (13 Dec): make the Hass abstracts for Model-IT 2027 as strong and novel as
possible, find the current deficits, deep-research the paths, then build the results. Deadline 15 Dec 2026.

## End goal (definition)

Two submission-ready Hass abstracts, H (mechanistic model) and E (hybrid machine learning), each at most 300 words,
that a Model-IT referee would rate as a clear, new contribution. "Done" means all of these hold:

1. **One headline finding per abstract, stated in the title**, that the literature search did not find already
   published (checked by deep research, "to our knowledge" kept).
2. **Every number comes from a committed file** and is listed in a source table under the abstract.
3. **Each result carries its true status**: hash-locked test, post hoc analysis, development (cross-validated) or
   exploratory. Nothing is called a test that was not scored once under locked rules; no "pre-registered".
4. **A horticultural use is stated** (what a packer, storage manager or modeller can do with it).
5. **Two independent critiques** (referee-style and fact-check) pass, with fixes applied.
6. Strength comes from new results and sharper framing, never from dropping misses or rounding up.

## Current deficits (from SCORECARD.md and DIAGNOSIS.md)

- **H reads like a report card.** It lists six tests with mixed verdicts and ends "storage history is the next target".
  There is no single new finding, and the title ("multi-decade stress test") promises breadth rather than discovery.
- **H's storage failure is unexplained in the abstract.** Since 13 Dec we know why: the published equations contain an
  ethylene-loop threshold at T* = 3.9 °C (production activation energy 59 kJ/mol against diffusion 19 kJ/mol). Below
  it stored fruit lose internal ethylene in the model; above it autocatalysis runs away in storage. The observed
  storage errors follow that pattern (wrong sign at 0-2 °C, too strong from 8 °C). This is a property of the equations
  (exact), and its link to the data is post hoc.
- **No repair yet.** Zero-parameter patches (basal ethylene, lot scaling) and competence creep in the ripening state
  did not help on development data. A storage memory that enters outside the ethylene loop has not been tried.
- **E's MCMC clause is interim.** Replace "three of five barrels so far" with the pooled 10-barrel result (8 adequate
  references, 5 of 8 within 0.25; misses all on k_diff). The Eaks 1983 reference repair (C1-C3) is running.
- **Small-n caution.** Holdout tests are small; no powered fresh literature set exists (research note 3).

## Paths to the end goal (to refine after deep research)

1. Reframe H around the threshold: "a hidden 3.9 °C ethylene-loop threshold explains where a published avocado model
   fails after cold storage", with the temperature successes as the contrast. Needs a novelty check.
2. Pre-declare 3-5 structural repairs (from research), evaluate by nested leave-one-source-out on development data,
   and report the best honestly as development evidence. A repair that removes the threshold and improves storage
   error would give H a positive second half.
3. Strengthen the threshold claim without new data: parameter-draw band for T* (done: 90 % range -9.9 to 13.1 °C,
   66 % of draws between 0 and 12 °C), global sensitivity of T* to each parameter, and a physiology check (no
   evidence of ethylene loss in cold Hass storage; research note 1).
4. Update E with the pooled MCMC result and the Eaks repair; consider whether k_diff (the parameter both the network
   and the threshold hinge on) gives E and H a shared thread without overlap.
5. Large metric pass to locate which model part fails (state, rate, endpoint, temperature term), then research-led fixes.

## Rules kept

Sealed sets stay sealed; dev or already-viewed data only; method-evaluation process for every method; commit and
push after every step; nothing public or submitted without the student's OK.

**Wording correction (13 Dec, from the deep-research report).** The 59 kJ/mol is the activation energy of k_clim, the
climacteric-switch rate; Gwanpua et al. fixed the biosynthesis activation energy at 0. Read "production Ea" above as
"climacteric-switch (k_clim) Ea". T* = 3.9 C lies 1.1 C below the 5 C lower calibration temperature, so it is an
extrapolation of the published fit; it is a property of the model, not a measured physiological threshold.
