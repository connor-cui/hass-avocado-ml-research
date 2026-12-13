# Fact-check and humanizer read: abstract D, "Text v5.3" (2026-12-13, 17:55 by `date`)

AI-written (Claude), independent read-only check of `docs/model_it_abstract_D_v5_DRAFT.md` line 26 (Text v5.3).
Scope: (a) the seven must-fix items of `docs/reviews/factcheck_20261213_abstract_D_v51.md`; (b) the new within-lab
sentence against `results/phase6/within_lab_checks.json` block `e2_loto` and protocol sections 7-9; (c) the phrase
"it survived alternative starts and likelihood offsets" against `docs/momotaro_phase6_diagnosis.md`,
`results/phase6/explore_variants.json` and `results/phase6/offset_sensitivity.json`; (d) word count; plus a humanizer
read. Numbers re-read from the JSON files with `python -I`. Nothing under `sealed\` was opened. The draft was not edited.

Word count (whitespace tokens, line 26): **299** (matches the draft's note). v5.2 body: 286.

## (a) The v5.1 must-fix items in v5.3

| # | v5.1 must-fix | v5.3 | Status |
|---|---|---|---|
| 1 | "five-state" -> ethylene module | "the ethylene module of the Gwanpua 'Hass' avocado model" | fixed |
| 2 | 60 -> 120 days, **and add the assumptions** (Ea 59, assumed maturity spread) | 120 days fixed; assumptions absent. The 39 % (`newlot_peak.json`, horizon 120, by_ea 59, s0.3, p_no_peak 0.3855; 44 % at s0.5) now follows the "There" sentence about high activation energies, so a reader will take it as a high-Ea result | **half fixed** (must-fix M3) |
| 3 | scope "colder storage adds nothing" to high Ea | "There, colder storage added no information" scopes it to the above-threshold regime | fixed in scope; "no information" still absolute for a local Fisher result (humanizer H5) |
| 4 | "single-laboratory estimate" + "calibration, not validation" | both present | fixed |
| 5 | label the peak-day explanation and the 5 %/80 % split as post hoc | "Post hoc diagnosis traced this..." covers the peak days; the 5 %/80 % sentence follows directly | fixed (the split rides on the adjacent label) |
| 6 | within-lab clause only from an `e2_loto` block | block now exists and is used, not the E1 numbers | fixed, but see M1 and M4 |
| 7 | state the simulation noise | "(residual SD 0.15)" | fixed |

## (b) The new within-lab sentence

`e2_loto` (Ea_clim held at 59 in every fold), shape score = centred log(y + 0.1) RMSE, lower is better:

| Held out | Model | SITAR-type | d = model - comparator | Margin (10 % of comparator) | Class |
|---|---|---|---|---|---|
| 15 °C | 1.082 | 1.328 | -0.245 (18.5 % better) | 0.133 | better |
| 20 °C | 0.844 | 1.224 | -0.379 (31.0 % better) | 0.122 | better |
| 25 °C | 2.061 | 0.678 | +1.383 (model 3.04 x the comparator) | 0.068 | **worse** |

- Numbers in the draft's note are right. "Predicted the held-out curve's shape" is fair: the score is centred, so it
  measures shape, not level, and the held-out series is predicted cold-start from the training fold's shared f0.
- **"not at 25 °C" is not honest enough.** Under the protocol's own margin (section 9) the 25 °C fold is "worse", and
  by a factor of three, against gains of 18 % and 31 %. "Not at 25 °C" reads as roughly even. State it as worse.
- "Reported only, no verdict" (section 9): the sentence draws no conclusion, which is right; it should keep that once
  the 25 °C result is stated plainly. Under E2 the check tests theta and kclim only (section 9, last bullet); the
  comparator's time axis uses the same Ea 59 (section 8, change 1), so both curves share the temperature scaling and
  the comparison is between mechanistic and empirical shape.
- **"Shape-invariant growth curve"**: technically fair. SITAR is a shape-invariant model (one spline shape shifted in
  time and scaled in size); in the cold-start check it is the development mean curve h(t25 - b_bar) with a = 0,
  rescaled by the Arrhenius factor (section 8). But "growth curve" is human-growth vocabulary and hides that it is
  empirical. "An empirical shape-invariant curve" is plainer and the same length.
- The E1 block shows the same 25 °C pattern (model 0.94 vs 0.31), so the 25 °C weakness does not depend on the Ea
  reading. The 25 °C fold also has the fewest training data (A1 is all at 25 °C, so it is left out; 15 and 20 °C only).

## (c) "it survived alternative starts and likelihood offsets"

Variants in the diagnosis (all post hoc, labelled there):

| Variant | Ea | At bound | Profile (prior-free) |
|---|---|---|---|
| frozen primary | 20.3 | yes | 20 (cut) - 23.7 |
| phi0 (Gwanpua's own small initial efflux: an **initial condition**, not optimiser starts) | 20.0 | yes | 20 (cut) - 21.4 |
| log offset c = 1.0 (only c = 1.0 is in `offset_sensitivity.json`; c = 0.5 is named in its note but has no row) | 21.4 | no | not computed |
| drop01 (influence diagnostic, "not a fit anyone should use") | 23.9 | no | 20 (cut) - 29.1 |

- **"alternative starts"** will be read as optimiser multi-starts (the primary fit already used 8). The variant was a
  different initial condition. v5.2's "alternative start conditions" was clearer; v5.3's trim lost the meaning.
- **"likelihood offsets"** is plural; one alternative offset was fitted.
- **"it"** is ambiguous (the estimate? the temperature contrast?).
- **"survived"**: fair for "stayed low" (20.0 and 21.4 against 59), not for "stayed at the bound" (c = 1.0 is off the
  bound). Including drop01 the range is 20.0-23.9, still far below 59, but drop01 is a leverage check and should not
  be counted as a robustness variant. "Stayed low" is accurate and less dramatic.

## Must-fix

- **M1. 25 °C result understated.** "not at 25 °C" -> "and three times worse at 25 °C" (shape score 2.06 vs 0.68,
  class "worse" under the 10 % margin). Same edit: "a shape-invariant growth curve" -> "an empirical shape-invariant
  curve" (0 words).
- **M2. Variant clause misdescribed.** "it survived alternative starts and likelihood offsets" -> "the estimate
  stayed low under another initial condition or log offset" (one initial-condition variant, one offset, c = 1.0;
  Ea 20.0 and 21.4).
- **M3. 39 % lacks its conditions** (carried over from v5.1 must-fix 2). Add "at 59 kJ mol⁻¹ and an assumed
  maturity spread"; without it the figure reads as part of the high-Ea "There" regime.
- **M4. "Reproduced the climacteric peak" overstates** (v5.1 claim 12, still unfixed). The fitted peak days were 10, 9
  and 7 against observed 7, 7 and 6, which the abstract itself quotes. Restate as a share of error: "Only 5 % of
  squared error lay at the climacteric peak; 80 % lay in ..." (0 words; also removes a not-X-but-Y).
- **M5. Misattached clause.** "split across the three temperatures that peaked on days 7, 7 and 6" says the
  temperatures peaked. -> "one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6"
  (0 words).
- **M6. Supporting files still missing (not text; before submission).** No `results/phase6/e1e2_decision.json`, no
  E2 refit in `primary_fit.json` (keys: note, gate, primary, laplace_sd_ea, profile_ea, profile_log_theta). The
  `within_lab_checks.json` note still says the E1/E2 decision "waits for the criterion-4 recovery study" and that
  only the block matching `e1e2_decision.json` is the protocol's check. The diagnosis (criterion 3 fails, so E2) is
  correct, but "the protocol kept the avocado value" and the use of `e2_loto` need the decision file, the saved E2
  refit and a corrected note. (Same as v5.1 framing risk 7.)

## Should-fix (not applied in the replacement)

- "three riper lots at 17.5, 20 and 25 °C" reads as one lot per temperature; the design is three lots each **split
  across** 17.5, 20 and 25 °C (`design_high_ea.json`, "+3 split lots 17.5/20/25 f0 0.35"). "split across" costs 1 word.
- Add "within-laboratory" before "leave-one-temperature-out" (protocol section 9 wording: "a within-lab temperature
  check"); 1 word. The replacement has 3 spare words, so this and the previous item both fit (299/300).
- "more than halved" holds with no timing random effect or a lot-level clock (e.g. Ea 75: 9.5 -> 3.8; 90: 10.0 ->
  4.5); with a per-series clock (tau 0.3) it does not (75: 10.9 -> 8.7). Keep the claim at the series-free level in
  the paper and say which.
- "squared error" -> "weighted squared error" if a word frees up.
- The phi0 variant shows about two thirds of the pre-climacteric misfit comes from the start condition (38.9 % ->
  14.2 %); worth a clause in the paper, not needed in the abstract.
- The opening novelty claim still rests on web searches only; run the Scopus query before submission (v5.1 item 2).
- The old "Title (working)" on draft line 18 ("A take-off threshold decides...") is still in the file; v5.1 found it
  unsupported by the real fit. Mark it superseded so it is not submitted by mistake.

## Humanizer read (AI tells in v5.3)

| # | Tell | Text | Minimal replacement | Words |
|---|---|---|---|---|
| H1 | staged hook | "show the opposite failure: once..." | "show that once..." | -2 |
| H2 | dramatic verb | "it survived" | "the estimate stayed low" (M2) | in M2 |
| H3 | not-X-but-Y + inflated verb | "The model reproduced ... but not ..." | "Only 5 % ... lay at ...; 80 % lay in ..." (M4) | 0 |
| H4 | coined compound, one-line moral closer | "; transferred kinetic parameters need identifiability checks and threshold-aware experiments." | Dropped (word buy-back); the opening now carries "identifiability", and the abstract ends on the required "This is single-laboratory calibration, not validation." If the student wants it back: "...and experiments planned around the take-off threshold" | -9 |
| H5 | absolute claim from a local result | "colder storage added no information" | "colder storage left the expected standard deviation unchanged, but ... more than halved it" | 0 |
| H6 | roundabout opener | "yet whether sparse data can determine it is rarely checked when models move between fruits" | "but values transferred between fruits are rarely checked for identifiability" (the novelty report's safe wording) | -5 |
| - | checked, kept | triad "cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior" | three separate measured results, not padding; keep | 0 |
| - | checked, kept | "calibration, not validation" | required qualifier; keep | 0 |
| - | checked, kept | "against classic Arrhenius design advice" | literature-backed (Cunha & Oliveira 1997; Bernaerts et al. 2000); keep | 0 |

Other buy-back: "(residual SD 0.64 on the log scale)" -> "(residual SD 0.64, log scale)", -2.

Budget: 299 + M1 3 + M2 4 + M3 9 - H1 2 - H4 9 - H6 5 - 2 = **297**.

## Proposed replacement text (297 words; must-fix and humanizer changes only)

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and, under a hash-locked protocol, fitted it to eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C), profiling the activation energy. The single-laboratory estimate ran to its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. Only 5 % of squared error lay at the climacteric peak; 80 % lay in the near-zero pre-climacteric phase and slow post-climacteric tail (residual SD 0.64, log scale). With the avocado value, leave-one-temperature-out fits predicted the held-out curve's shape better than an empirical shape-invariant curve at 15 and 20 °C and three times worse at 25 °C. Simulations of this design (residual SD 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, profile intervals widen three- to fourfold and estimates lean on the prior. There, colder storage left the expected standard deviation unchanged, but three riper lots at 17.5, 20 and 25 °C more than halved it, against classic Arrhenius design advice. New-lot forecasts should be take-off probabilities (at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days) rather than dates. This is single-laboratory calibration, not validation.
