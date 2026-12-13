# Referee review: abstract D, "Text v5.4: CURRENT" (2026-12-13, 18:05 EST by `date`)

AI-written (Claude), independent read-only referee review in the style of the Model-IT 2027 scientific committee
(postharvest and kinetic modellers). Target: `docs/model_it_abstract_D_v5_DRAFT.md`, section "Text v5.4: CURRENT"
(line 26) and its working title. Fact base: `docs/reviews/factcheck_20261213_abstract_D_v51.md` (cited as F1) and
`docs/reviews/factcheck_20261213_abstract_D_v53.md` (cited as F2), `docs/momotaro_phase6_diagnosis.md`,
`results/phase6/`. Sibling: `git show origin/ailsa-craig-tomato:docs/model_it_2027_abstracts_DRAFT.md`, section
"A (final). Ailsa Craig" (read only; no branch was switched). Norms: `reports/Momotaro abstract novelty and gaps.md`
and `research_notes/Momotaro abstract novelty and gaps/model_it_norms.md`. Nothing under `sealed\` was opened.
Word counts are whitespace tokens from `python -I`: v5.4 = 299, v5.5 = 299.

## Verdicts

### 1. Acceptance likelihood: accept; poster more likely than oral

- **Reject is unlikely.** Model-IT is small and orals are a large share (more than 40 talks and 28 posters in 2023;
  50 orals in 2019, per the norms note). The abstract has real data, a stated protocol, a real-data result reported
  as it fell, and plain limits. That is the profile the 2023 Young Minds winners had.
- **Oral is possible, but I would score it poster.** The real-data half is a negative result on a poorly fitting
  model (estimate at the lower bound, residual SD 0.64, the temperature contrast carried by one harvest lot). The
  novel half, the take-off threshold, is simulated at assumed tomato parameters that the real fit does not share
  (F1 framing risk 6: the real fit's f0 is 0.10, not 0.24). A committee looking for an oral wants the two halves to
  explain each other; here they sit side by side. If the same presenter also submits A, which has an out-of-sample
  test and a positive result, a committee will more likely give A the talk and D the poster.
- What would move D towards an oral is not available inside the rules (a real-data link between threshold and fit,
  or the confounds tested). The text cannot buy it with wording.

### 2. Novelty framing in the first two sentences: gap clear, contribution not

Sentence 1 states the stake (cold-chain forecasts need the activation energy of climacteric onset) and the gap
(transferred values are rarely checked for identifiability). Sentence 2 is pure method, and it opens with the same
move as A ("We transferred ... the Gwanpua 'Hass' avocado model to tomato"). A reader of both abstracts learns at
sentence 2 that D is "another transfer"; D's actual question (what one laboratory's data can identify) appears only
in the title. The threshold mechanism, the strongest novelty in the novelty report, comes at sentence 7; that order
is right, because the threshold does not explain the real-data result (the A3 lot took off at all three
temperatures, F1 row 1) and must not be presented as if it did. So the fix is to put the question, not the
mechanism, into sentence 2 (change C2).

### 3. Title: good shape, one word of project jargon

*What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred to tomato.*
The structure works: it leads with the scope limit (one laboratory), names the method, and reads as a different
question from A's *Can an avocado ripening model forecast tomato ethylene? A locked test in laboratories not used
for fitting*. Two weaknesses. "Carry" is this project's internal word (the novelty report's "parameters the data
can carry"); this committee says "identify" (the abstract's own sentence 1 says "identifiability"). And the title
does not say which parameter is profiled, though that parameter is the whole subject. Proposed (C1): *What one
laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene model
transferred to tomato*. Keep it a statement, not a question, so it does not mirror A's question title.
The superseded title on draft line 18 ("A take-off threshold decides...") is still in the file; F1 row 1 found it
unsupported by the real fit. It must not be pasted into ROSA.

### 4. The first two sentences

Sentence 1: keep as is. It is the novelty report's safe wording and does not accuse anyone (East co-wrote the source
model and reported estimate SDs). Sentence 2: accurate, but long and generic; see C2. In v5.4 it is also the only
place that says the eight curves come from one laboratory, so any rewording must keep that.

### 5. Overlap risk with A: low to moderate, manageable

Different cultivar ('Momotaro' vs 'Ailsa Craig'), different data (one laboratory, 15/20/25 °C vs four
laboratories, 20/25 °C), different question (identifiability of the activation energy and experimental design vs
out-of-laboratory forecasting with the avocado activation energies kept) and different main results. That is not
salami-slicing. The visible overlaps are: the same source model and transfer move; hash-locking in both; and D's
leave-one-temperature-out sentence, which uses the same evaluation machinery as A (a shape score against an
empirical template). A committee member who reads both will notice that sentence. The abstracts are in fact
complementary: D's result (one laboratory's data do not determine the activation energy, so the avocado value is
kept) is the reason A can keep the avocado activation energies. Recommendations: (a) make D's question explicit
early (C2), so the two abstracts read as two questions; (b) do not add a cross-reference inside the abstract (new
claim, and it would cost words); (c) the full papers, or the talks, should cite each other and say the same
digitising and scoring code was used.

### 6. What a committee member would query

1. **Keeping 59 while the profile interval (20 to 24) excludes it.** The text says "so the protocol kept the avocado
   value"; a reader sees a contradiction. The answer (the hash-locked rule: estimate at a bound means E2; and the
   model fits poorly, residual SD 0.64) is in the files (F1 row 11) but only implied in the text. Be ready to say it
   in the first minute of the talk. The upper limit 24 is conditional on a misspecified model and should never be
   called a measured tomato value.
2. **Enclosure ethylene and maturity in the A3 lot.** East will ask first whether the fruit sat in a sealed
   desiccator where ethylene accumulated, which would trigger ripening at all three temperatures and flatten the
   temperature response (diagnosis, "Possible reasons, none tested"; F1 rows 8 and 10). The abstract does not
   mention these confounds and, under the rules here, cannot add them. They must be in the talk and the paper.
3. **The profile interval under misfit.** A chi-square cut-off assumes the model is right and the residuals are
   independent; with residual SD 0.64 and structured phase residuals (80 % of error in two phases), the interval is
   probably too narrow. Expect Verboven or Hertog to ask how the threshold was calibrated.
4. **How the simulations relate to the real fit.** The simulations use f0 0.24 and the Ailsa Craig theta and kclim;
   the real fit has f0 0.10, and under its parameters the 15 °C crossing is near 30 kJ mol⁻¹ (F1 framing risk 6,
   exploratory). The real lot sat just above its take-off threshold at every temperature. "Above 62 kJ mol⁻¹ at the
   assumed maturity" is correct as written, but someone will ask whether the threshold also shaped the real upper
   limit. Have the answer ready; do not write "opposite failure" back in.
5. **"Only 5 % of squared error at the peak" with fitted peaks 3, 2 and 1 days late** (10, 9, 7 against 7, 7, 6;
   F1 row 12). The share is weighted, on the log scale, over a peak window of plus or minus one point. Expect the
   question; the abstract no longer claims the peak was "reproduced", which is right.
6. **Biological age.** Hertog will connect "assumed maturity spread" and the new-lot forecast to biological-age
   models (Hertog et al. 2004, 2007). The talk should credit that line of work.
7. **"Against classic Arrhenius design advice."** Fair if scoped; the result is local Fisher information, simulated,
   at high activation energies (F1 rows 20-22). In v5.4 the phrase sits after the riper-lot result, so it reads as if
   the riper lots were the contradiction; C4 attaches it to the whole sentence.
8. **Abbreviation.** ISHS rules (norms note, Q3): spell out every abbreviation on first use. "SD" is never spelled
   out in v5.4 (C5).
9. **Supporting files (not text, before submission).** `results/phase6/` still has no `e1e2_decision.json` and
   `primary_fit.json` has no saved E2 refit (F2 M6). "The protocol kept the avocado value" and the E2
   leave-one-temperature-out numbers rest on them. Also: `offset_sensitivity.json` is modified and uncommitted, and
   now has a second offset row (c = 0.5, Ea 21.3) beside c = 1.0 (Ea 21.4). "Another ... log offset" remains true;
   do not pluralise until that file is reviewed and committed.

## Change table (v5.4 -> v5.5)

All changes are rewordings, re-orderings or cuts. No claim or number is added or removed.

| # | v5.4 | v5.5 | Reason (one line) | Fact-check support |
|---|---|---|---|---|
| C1 | Title: "What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred to tomato" | "What one laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene model transferred to tomato" | "Identify" is the committee's term; names the parameter profiled (title is outside the word count) | F1 row 1 (single-lab framing correct); F1 row 2 ("rarely checked for identifiability"); F1 should-fix "profiling the activation energy" |
| C2 | "...to tomato (...) and, under a hash-locked protocol, fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), profiling the activation energy." | "...to tomato (...) and asked what eight published curves from one laboratory (154 points; 15, 20 and 25 °C) can identify, profiling the activation energy under a hash-locked protocol." | Puts D's question into sentence 2 so the contribution, and the difference from A, is clear early | F1 row 4 (hash-locked protocol, frozen 2026-12-10); F1 row 5 (8 series, 154 points, one laboratory cluster); F1 row 6 / should-fix (profile likelihood for the activation energy) |
| C3 | "(residual SD 0.64, log scale)" | "(log-scale residual standard deviation 0.64)" | Spells out SD (ISHS rule) and saves the word it costs | F1 row 13 / F1 claim 11 note (residual SD 0.64); F2 buy-back line ("residual SD 0.64, log scale") |
| C4 | "the held-out curve's shape better than ... at 15 and 20 °C and three times worse at 25 °C" | "held-out curve shapes better than ... at 15 and 20 °C but three times worse at 25 °C" | "But" marks the contrast honestly; plural matches three folds and saves a word | F2 (b) table (1.08 vs 1.33, 0.84 vs 1.22, 2.06 vs 0.68; class "worse" at 25 °C) and M1 |
| C5 | "Simulations of this design (residual SD 0.15)" | "Simulations of this design (residual standard deviation 0.15)" | Spells out SD; the qualifier and its value are unchanged | F1 row 15 and must-fix 7 (simulation noise 0.15 stated) |
| C6 | "There, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it, against classic Arrhenius design advice." | "There, against classic Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it." | Attaches the contrast with textbook advice to the whole design result, chiefly the colder-storage clause, not only to the riper lots | F1 rows 20-22 (scope: high values, local Fisher, three lots); F2 H5 and should-fix "split across" |
| C7 | "New-lot forecasts should be take-off probabilities (at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % ... within 120 days) rather than dates." | "New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % ... within 120 days." | Removes a 20-word parenthesis that split "probabilities ... rather than dates"; the conditions stay attached to the 39 % | F1 rows 23-24; F2 M3 (59 kJ/mol, assumed maturity spread, 120 days, p_no_peak 0.3855) |
| C8 | "eight published ethylene curves" | "eight published curves" | Word buy-back for C2; "ethylene" is clear from "ethylene module" two lines earlier | F1 row 5 (curves are the ethylene development series) |

Qualifiers kept, checked by string search on v5.5: "single-laboratory" (2), "hash-locked" (1), "Post hoc" (1),
"Simulations of this design (residual ... 0.15)" (1; SD spelled out, see C5), "calibration, not validation" (1),
"assumed maturity" (2), "three times worse" at 25 °C (1). Absent: "pre-registered", "validated", "digital twin".

If the student prefers the literal "(residual SD 0.15)": revert C3 and C5 (v5.5 then 298 words) and accept the
undefined abbreviation as v5.4 had it; defining it in place, e.g. "(residual standard deviation, SD, 0.64 on the log
scale)", costs four words and pushes the text over 300. If the student wants "ethylene" back in C8, v5.5 is exactly 300; leave a
word of margin in case ROSA counts "kJ mol⁻¹" or "°C)," differently.

Changes considered and not made: restoring "show the opposite failure" or adding "a separate limit" before the
simulations (F2 H1 calls it a staged hook, and F1 framing risk 6 warns it may imply the real fit is far from the
threshold); "by the hash-locked rule" for the E2 sentence (F1 row 11; costs two words that are not available);
moving the simulation block earlier (the threshold did not cause the real result, so leading with it would
mislead); cutting the leave-one-temperature-out sentence to reduce overlap with A (it carries the required
25 °C qualifier).

## Text v5.5 (299 words, whitespace tokens via `python -I`)

Title: *What one laboratory's data can identify: profile likelihood for the activation energy of an avocado
ethylene model transferred to tomato*

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and asked what eight published curves from one laboratory (154 points; 15, 20 and 25 °C) can identify, profiling the activation energy under a hash-locked protocol. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. Only 5 % of squared error lay at the climacteric peak; 80 % lay in the near-zero pre-climacteric phase and slow post-climacteric tail (log-scale residual standard deviation 0.64). With the avocado value, within-laboratory leave-one-temperature-out fits predicted held-out curve shapes better than an empirical shape-invariant curve at 15 and 20 °C but three times worse at 25 °C. Simulations of this design (residual standard deviation 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, against classic Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it. New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days. This is single-laboratory calibration, not validation.

## Bottom line

v5.4 is accurate and honest; v5.5 is a modest improvement, not a rescue. The gains are a title in the committee's
vocabulary, the question stated in sentence 2 (which also separates D from A), the abbreviation rule met, and two
clauses re-ordered so their qualifiers attach to the right claim. The acceptance outlook (poster more likely than
oral) does not change with wording; it depends on the confound and misfit questions in section 6, which belong in
the talk and the paper, and on the supporting files being finished before submission.
