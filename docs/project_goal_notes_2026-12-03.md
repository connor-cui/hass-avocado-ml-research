# Project goal notes (verbatim, 2026-12-03)

Saved verbatim on 2026-12-04 at the user's request (first pasted 2026-12-03). It is the guideline for the
whole project (Hass headline + Ailsa Craig tomato second case). The user later dropped ISEF itself
but keeps these guidelines for rigour.

Correction kept outside the verbatim text: Crossref for doi 10.1016/j.postharvbio.2017.10.002 lists the
authors as Gwanpua, Qian & East (2018), so the citation claim in section 0 is itself wrong. The
existing "Gwanpua 2018" citation stands. The tomato numbers in section 2 are from 3 Dec, before the bug fixes.

---

```text
here's the ultimate goal:

HASS → TOMATO TRANSFER: ISEF 2027 SCOPE NOTES   (Dec 3, 2026)

0. FIX FIRST
 - Wrong citation: the avocado model is East, Qian & Gwanpua (2018),
   Postharvest Biol. Technol. 136:12-22, doi 10.1016/j.postharvbio.2017.10.002.
   Gwanpua is third author. Your AGENTS.md and SUMMARY.md still say "Gwanpua 2018".
 - Projects were disqualified at ISEF 2025 and 2026 for fabricated citations.
   Check every reference yourself, by DOI.

1. THE PROJECT IN ONE LINE
 - Claim: one temperature factor, taken from the published firmness pathway and
   fixed BEFORE testing, lets Hass shelf-life forecasts carry over to a storage
   temperature the model never saw. Temperature-blind ML can't do this.
 - Tomato is the second case. It tests whether the model's STRUCTURE carries
   across species and labs. It is NOT a second temperature test, because the
   Ailsa Craig (AC) data only span 20-25 °C and the activation energy (Ea)
   can't be estimated from that (confidence interval 1,800-100,000 J/mol).
 - Category: CBIO → Computational Biomodeling.
   Fallback: PLNT → Plant Physiology, but plant judges expect wet-lab data.

2. WHAT YOU ACTUALLY HAVE (by strength of evidence)
 DECISIVE, pre-registered (one comparison only):
   Train 20 °C → test 10 °C, end of shelf life (S1 T5):
   temperature-blind ML MAE 11.79 days vs 2.89 days with the factor (≈4.1×).
   Difference −8.9 days [−9.7, −8.1].
   Caveat 1: with one training temperature, "thermal ML" is just blind ML ×
             2.63, and the ML is close to a population mean. The physics
             does the generalising, not the learner.
   Caveat 2: the reverse direction (S2 T5) went the WRONG way, 3.38 → 4.36,
             because of an unequal eligibility window.
   Caveat 3: the exact text of the hashed protocol wasn't archived.
 MIXED / FAILED (pre-registered):
   Other comparisons are mixed. Learned temperature warp vs temperature-as-input:
   failed (+0.49 days). H3 (room temperature slower than 20 °C): failed.
 FRAGILE: H1 colour ratio 2.94, inside the frozen range 2.71-6.65, but
   shifting day 0 by one day gives 2.55 (falsified). Day 0 is undefined.
 NOT FALSIFIED: H2 ratio 2.5, inside 2.13-4.60.
 EXPLORATORY:
   - "Removes 70-90% of the error" is generous: 62-73% for S1, 89-92% for S2.
   - Semi-Markov model 1.94 vs 4.34 days (gain is a lag, not per-fruit skill).
   - Neural parameter estimator: 8 ms vs 14-17 min MCMC (met its criterion,
     but was designed after the first version failed).
   - Per-fruit skill is weak: C-index 0.5-0.69; intervals cover 0-44%.
 TOMATO: fails its own predictive gate.
   Error (cold / warm start): mechanism 1.62 / 0.76; naive 0.88 / 1.32;
   template 0.95 / 0.56. A plain average curve (0.746-0.841) beats every model.
   Main cause is an evaluation bug: pooled starting ripeness 0.1375 sits just
   below the 20 °C take-off threshold 0.1396, so those fruit were predicted to
   never ripen. A rough fix gives ≈0.88; it still needs a full refit.
   Test set A: ≈2 independent clusters, only BAR12 shows a full rise.
   CHY24-30H series has the wrong time origin.
 WITHDRAWN: 5 claims (listed in SUMMARY.md). Never present them.

3. NOVELTY
 - Literature: all the pieces exist; the combination looks open.
     East 2018: validated only on a subset of its own experiment, no held-out
       temperature.
     Van de Poel 2014 (tomato ethylene kinetics): no colour or firmness.
     Tijskens/Schouten tomato colour and firmness models: no ethylene.
     Guo et al. 2026 (PBT 234:114103, kinetics-informed NN, tomato): tested
       extrapolation over TIME only. This is the closest paper; position
       against it.
     Cross-species transfer has only been tried with image classifiers.
   Nobody found has: added ML terms to a ripening ODE AND tested held-out
   temperatures, moved a fitted ripening ODE to another species, or
   validated across labs.
   Based on about 16 searches. Run "cited by" checks on East 2018 and Guo 2026.
 - Must read: arXiv 2610.09726 (2026). It uses the same Xavier Hass photo set
   (426 fruit, not your 478; reconcile the counts) and is about leakage.
   It doesn't take your headline, but it is prior art on the same data.
 - ISEF 2014-2026: about 35 ripening/postharvest/spoilage finalists. NONE built
   a kinetic model or tested transfer, and none centred on avocado.
   Warning: no 1st Award ever in this niche. Best results were 2nd Awards:
   PLNT046 (tomato coating, self-collected, replicated) and ENEV074.
   Physics + ML alone didn't place (EBED021T, watermelon acoustics, unplaced).

4. ISEF ELIGIBILITY (2026-27 rules)
 - Project window: research from Jan 2026 to May 2027, at most 12 months.
   Your Oct-Dec work is inside it.
 - No prior approval needed (no humans, animals, hazardous agents). The fair's
   review board (SRC) reviews after the work, before competition.
 - Forms: 1, 1A, 1B, Research Plan, and the NEW Form 2A (everyone who helped +
   AI prompt log). Form 3 is recommended.
   Renumbered: old 1C → 2C (research institution), old 2 → 2B (Qualified
   Scientist; you don't need one).
 - DATE PROBLEM: the plan and the 1B signatures must come BEFORE
   experimentation, and the start date = when data work began (~Oct 2026).
   NEVER backdate; that counts as forgery.
   Option A: sign now with true dates, record the real start on 1A, and
     disclose it in writing to the fair SRC (also src@societyforscience.org).
   Option B: plan only the Dec-onward phase and treat earlier work as
     background. Risky, because the headline comes from that earlier work.
 - Continuation: if the earlier cherry-tomato work was ever entered at a fair,
   you need Form 7 + last year's abstract and plan, and the board shows only
   this year's work.
 - Georgia Tech: the supervisor fills in Form 2C AFTER the work, saying what
   you did vs what you only observed, and "independent project" vs "part of
   our research". The abstract can't name the lab or mentor.
   NO local file records the group's role. Write it down now, agree it with
   the supervisor, and make Forms 1A, 2A and 2C match.
 - AI rules: AI code is OK only if you cite which parts are AI-written AND keep
   a prompt log. AI may NOT write the plan, abstract or poster, create
   citations, or interpret data. Export your Codex and Claude transcripts.
   Re-implement the headline analysis yourself.
 - Data: published and digitised data are allowed with full citation.
   Data you request from authors counts as unpublished: you need written
   permission, list it on 1A as "Other", and name it in the plan up front.

5. DATA WITHOUT COLLECTING IT YOURSELF
 - No public dataset has tomato or avocado ripening at more than one storage
   temperature AND ethylene. Your digitised set stays the main ethylene source.
 - The project-state audit proposed your own Hass harvest. DROPPED, per your
   no-collection rule. Cost: new-artifact lever ~1.5-2/3 instead of 2.5, and
   outside-validation lever ~2/3 instead of 2.5.
 - Get most of it back with BLIND data: freeze and hash forecasts first, then
   receive data you've never seen, then score once.
   1. Ciptaningtyas et al. 2022 (Sci Rep 12:8241): 75 tomatoes, 3 cultivars,
      12/15/20/25/30 °C, daily colour (a*) + photos. Ask the authors for
      per-fruit series. This would make a REAL tomato temperature test.
      No ethylene or firmness. The avocado hue pathway already overshoots,
      so a failure is possible; pre-register it as informative.
   2. Xavier authors: day-0 definition (fixes H1), other harvests, 426 vs 478.
   3. Newly digitised multi-temperature studies: Hass cold storage, Schouten
      (constant 4-24 °C and stepwise), Tijskens 1994. Freeze the extraction
      protocol first.
   4. Cranfield CORD Hass images: check whether they're the 360 fruit you
      already have. Mango (CORD 25381456) is an optional third species.
   AVOID: East 2018 authors' data for testing (circular: it's the model's
     own calibration data). Kiwifruit (ripens without ethylene in cold).
     Kaggle avocado set (synthetic).
 - Best artifact you can build without collecting: an open, provenance-checked
   multi-temperature, multi-lab ripening compilation with a data card.

6. GRAND AWARD LEVERS (0-3 scale, judgment: now → reachable by May)
   L1 named method beaten by a factor  1.5 → 2.5  (blind ≥3× repeat of S1 T5)
   L2 new artifact                     1   → 1.5-2 (open compilation)
   L3 mechanism                        2.5 → 3    (take-off threshold;
                                                   firmness vs hue pathway)
   L4 validation beyond test split     1   → 2    (frozen forecasts, blind data)
   L5 second case                      0.5 → 2    (tomato + Ciptaningtyas)
   L6 deployable tool                  0   → 1.5  (shelf-life calculator,
                                                   after fixing the intervals)
   L7 uncrowded question               2   → 2.5  (verified: no ISEF precedent)
   Today: 2nd-3rd profile. Factor-level win on blind data: 1st is possible.
 - Methods to beat: temperature-blind ML (the headline); East 2018 hue pathway
   (shows which pathway transfers); population median/average curve (the
   hardest honest baseline). Don't headline the image CNN; a lookup table
   already matches it.
 - Key figure (you make it): mean error at the unseen temperature for each
   method, Hass on blind data + tomato panel, with a take-off-threshold inset.
 - Interview questions to prepare: why S2 went the wrong way; why "thermal ML"
   is just a constant; why day 0 matters; why tomato Ea can't be identified;
   what Georgia Tech did.

7. TIMELINE
 Dec 3-10   Find your affiliated fair + its AI policy; run the Rules Wizard;
            email the SRC about the Oct start; decide continuation status;
            write the Georgia Tech contribution statement; sign forms with true
            dates; write your plan; start notebook + prompt log.
            Send data requests yourself (Ciptaningtyas, Xavier).
 Dec 8-20   Re-derive by hand: the scale factors, the eligibility artifact,
            the take-off threshold. Reproduce 11.79/2.89 days and 0.1375 vs
            0.1396 in YOUR own script. Run cited-by checks; read 2610.09726.
 Dec 15-31  Tomato fixes (threshold-aware cold start + full refit, average-
            curve baseline, repaired decision rule, CHY24 time origin; test B
            becomes descriptive only). Hash 3 protocols: tomato, Hass blind
            data, tomato temperature. ARCHIVE the hashed text this time.
 Jan 4-10   Score tomato test A ONCE, by institution cluster.
 Jan 4-31   Digitise new studies under the frozen protocol. DATA CUTOFF Jan 31.
 Feb 1-21   Score each blind set once; apply the kill criteria; fix the
            intervals; build the calculator.
 Feb 22-Mar 20  Write the abstract and poster yourself; check every DOI.
 Late Mar-Apr   Regional fair; interview drills; supervisor fills Form 2C.
 Apr-May 7      ISEF paperwork; add only data your plan already named.
 (The May 8-14 ISEF dates and the regional fair date are UNVERIFIED.)

8. KILL CRITERIA (pre-register these)
 - Blind data: the factor isn't ≥2× better than temperature-blind ML (lower
   bound >1.5×), or it loses to the scaled median → drop the "factor" headline
   and present an honest negative result (3rd-4th at best).
 - Jan 31 and no new blind data → present the Xavier re-analysis as
   exploratory only; claim no confirmation.
 - Tomato doesn't at least tie the average curve on test A → keep it as an
   informative failure (peak timing transfers, curve shape doesn't).
 - Ciptaningtyas: transferred colour factor loses → report it as a species
   boundary for the hue pathway.
 - Feb 15: you can't reproduce or explain the headline without notes → don't
   headline it.
 - SRC rejects the Oct-Dec work → rescope to the Dec-onward phase.

commit everything to github while working so that ew can keep track of progress
```
