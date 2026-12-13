# Fact-check: abstract D, "Text v5.1" and its working title (2026-12-13)

AI-written (Claude), independent read-only fact-check of `docs/model_it_abstract_D_v5_DRAFT.md` lines 21-41.
The draft's "Notes for the fact-check" were treated as hints; every number below was re-read from the result files
or recomputed. Recomputation: `momotaro.data.load_development()` + `momotaro.fit.predict_all` at
`primary_fit.json["primary"]["params"]` with `Spec()` (phase shares, model peak days), `momotaro.model.fstar` with
`momotaro.model.AC` (cliff), plus direct reads of the evaluation JSONs. Nothing under `sealed\` was opened; the
excluded papers were not read. Scripts were kept in the session scratchpad, not in the repository.

Word count of v5.1 as drafted (lines 26-41, placeholder included): 287 of 300. The fixes below add words, so some
must be bought back elsewhere (suggestions at the end).

## Claim table

| # | Claim (v5.1) | Source file:location | Recomputed / found value | Verdict | Suggested exact rewording |
|---|---|---|---|---|---|
| 1 | Working title "What one laboratory's data can carry: profile likelihood for an avocado ethylene model transferred to tomato" | protocol s.13 (N2); diagnosis | Matches the single-lab calibration framing | correct | Keep. (The older "Title (working)" on line 18, "A take-off threshold decides...", is not supported by the real fit: the A3 lot took off at all three temperatures, so the threshold did not decide the real-data result. Do not use it with v5.1.) |
| 2 | "whether sparse published data can determine it is rarely checked when models are transferred between fruits" | `reports/Momotaro abstract novelty and gaps.md` l.23 (safe wording "rarely checked for identifiability") | Report's own safe wording; rests on web searches only (no Scopus/WoS) | correct (hedged) | Keep, or the report's exact form: "...and parameters transferred between fruits are rarely checked for identifiability." Run the Scopus query the report advises before submission. |
| 3 | "the Gwanpua **five-state** ethylene model" | `momotaro/model.py` docstring l.1 ("Gwanpua 2018 Eqs. 1, 2, 4, 11"); `model/ailsa_craig/simulate_ac.py` l.7-8 ("restates ONLY the ethylene part"); protocol s.7 "Structure" (climacteric fraction f, internal ethylene C) | The fitted model has **two states** (f, C). The five-state architecture in the root AGENTS.md is the full avocado quality model (adds hue-enzyme and hue states), which this arm does not fit (no colour data) | **wrong** | "We transferred the ethylene module of the Gwanpua 'Hass' avocado ripening model (climacteric state and internal ethylene) to tomato..." |
| 4 | "fitted it, under a hash-locked protocol" | `docs/momotaro_protocol_hashes.md` row 12-10; protocol header | SHA-256 of the frozen file recomputed: 76180f41...0759, matches the ledger; frozen 2026-12-10 (commit e4d7e28), before any Momotaro ethylene value was viewed; ledger itself says timestamps are private-repo commits, "not an independent registry" | correct | Keep "hash-locked protocol". Never "pre-registered". Note for the student: the protocol was written after a failed go/no-go (outcome N2), which the full paper must say. |
| 5 | "eight published ethylene curves from one laboratory (154 points; 15, 20 and 25 °C)" | `data/development/final/*.csv`; `momotaro/data.py` DEV_META; protocol s.2 and s.12 (cluster DEV) | 8 series, 22+22+21+22+18+19+15+15 = **154** points; A1 = 5 single-fruit traces, **all at 25 °C**; A3 = one lot at 15/20/25 °C; A1 and A3 are one lab cluster by the s.2 rule | imprecise | The temperature contrast rests on three curves from one lot. Suggested: "...to eight published ethylene curves from one laboratory (154 points: one harvest lot at 15, 20 and 25 °C and five single fruit at 25 °C)". |
| 6 | "with profile-likelihood intervals throughout" | `design_high_ea.json` note; report s.8d | The design result (claim 15) is a local Fisher SD, not a profile interval | imprecise | "...with profile-likelihood intervals for the activation energy." |
| 7 | "The estimate ran to its lower bound (20 kJ mol⁻¹ ..." | `primary_fit.json` primary.params.ea, at_bound.ea | Mode 20.29 kJ/mol, flagged at bound (within 1 kJ/mol, protocol s.7) | correct, but **unqualified** | The draft's own rule (l.12) and claim page N2 require "single-laboratory": "The single-laboratory estimate ran to its lower bound..." |
| 8 | "profile interval 20-24" | `primary_fit.json` profile_ea | lo 20.0 (**cut at the bound**), hi 23.71, prior-free minimiser 20.03 | imprecise | "(Ea-prior-free 95 % profile interval from the bound to 24 kJ mol⁻¹)". The draft's own checklist (l.83) requires any use of the upper limit to carry the misfit (residual SD 0.64) and the confounds (enclosure ethylene, maturity); v5.1 uses 24 without them. Minimum: "conditional on a model that fitted poorly (claim 11)" or drop "24" and keep only "at its lower bound". |
| 9 | "against 59 for avocado" | `simulate_ac.py` l.24 (Gwanpua 2018 Table 2); novelty report l.73 (59 ± 7.8) | 59 kJ/mol | correct | Keep. |
| 10 | "because one harvest lot split across the three temperatures peaked on days 7, 7 and 6" | `A3-F2-*.csv`; diagnosis l.23-38 | Observed peak days 6.995, 6.995, 6.0 (onset day 2 at all three); model peak days at the fit 10.1, 8.6, 7.3. The "because" is a **post hoc** diagnosis; supported by the drop01 / phi0 / offset variants (low Ea survives all three) but not a tested cause; possible confounds (enclosure ethylene, riper-than-mature-green fruit) are untested | correct numbers, **unlabelled post hoc** | "...a post hoc diagnosis traced this to one harvest lot, split across the three temperatures, that peaked on days 7, 7 and 6". |
| 11 | "so the protocol kept the avocado value" | protocol s.7 (E1 rule, "Under E2 the primary model is refitted with Ea_clim fixed at 59"); s.13 E2 wording | E2 holds by criterion 3 (at bound); criteria 1 (interval cut at 20, not strictly inside) and 2 (Laplace SD unavailable, Hessian not PD) also fail, so criterion 4 cannot rescue E1. E2 sentence in s.13: "One lab's data did not determine tomato's activation energy ([reason]); the avocado value was kept." **But:** the E2 refit (Ea fixed at 59) is not yet in `primary_fit.json` and `results/phase6/e1e2_decision.json` does not exist yet | correct by rule; supporting files incomplete | Make the reason the protocol's rule, not the peak days: "...so, by the hash-locked rule (estimate at a bound), the avocado value was kept for calibration." Run and save the E2 refit and the decision file before submission. Note the tension a reviewer will see: the interval (20-24) excludes 59 under this model, yet 59 is kept; the rule's reason must be explicit. |
| 12 | "The model reproduced the ethylene burst (5 % of the squared error)" | diagnosis table l.42-49; recomputed with `predict_all` | Peak ± 1 point: **4.7 %** of weighted SSE (24 points); the rise carries 15.5 % (42 points). "Burst" reads as rise + peak (20 %) | imprecise | "The model fitted the climacteric peak (5 % of the weighted squared error)". "Reproduced" also overstates timing: fitted peak days were 10, 9, 7 against observed 7, 7, 6. |
| 13 | "...but not the near-zero pre-climacteric phase or the slow post-climacteric tail (80 %)" | diagnosis l.42-56; recomputed | 38.9 % + 41.0 % = **79.9 %** (28 + 60 points) | correct, needs a label | Post hoc diagnosis; and the diagnosis variants show about two thirds of the pre-burst share comes from the protocol's quasi-steady-state start, not the model structure (phi0 variant: 38.9 % -> 14.2 %). If space: "...(80 %; post hoc, much of the first from the start condition)". |
| 14 | [Within-lab clause, E2 block, "at [..] °C but not at [..] °C"] | `results/phase6/within_lab_checks.json` | **No `e2_loto` block exists**; only E1 blocks (E1 LOTO: model 0.57/0.71/0.94 vs comparator 0.69/0.95/0.31; lower = better, centred log RMSE). The file's note also says E1/E2 "waits for the criterion-4 recovery study", which contradicts the diagnosis (E2 already fixed by criteria 1-3) | **unsupported** (pending) | Leave out until the E2 block exists. When filled, use the s.13 wording: "Within-lab temperature check: fitted on two of A3's temperatures, the model's cold-start shape score at the third was [x] against the comparator's [y]", labelled as a within-laboratory check, not validation. Never quote the E1 numbers as the protocol's check. |
| 15 | "Simulations at the same sampling plan show the opposite failure at high values" | `results/evaluation/cliff_curve.json` note | Development design, noise-free expected data with per-point SD sqrt(0.15² + sd_dig²), Ailsa Craig theta and kclim, f0 0.24, frozen prior N(59, 20²) | correct but **noise level unstated** | Add "at the assumed noise level": "Simulations with the same sampling plan (residual SD 0.15, a quarter of the real fit's 0.64) show..." |
| 16 | "once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity, higher for riper fruit)" | `momotaro.model.fstar`, `AC`; cliff_curve.json takeoff_truth | Recomputed: f*(15 °C) = 0.24 at **62.4** kJ/mol (f0 0.20: 53.1; 0.30: 72.5); f* undefined (no take-off at any maturity) above 84.5. Map: 15 °C takes off at 59, not at 70 | correct | Keep; "at the assumed maturity" is essential. Optional: "at the assumed tomato parameters and maturity". (Under the real fit's own theta, kclim and f0 = 0.10 the same crossing is at about 30 kJ/mol; see framing risk 6.) |
| 17 | "cold data stop carrying information" | report s.8d caveat; cliff_curve.json | All prior-free profile intervals stay **closed** at truths 70-100; a no-take-off record still bounds Ea from below | imprecise (overstated) | "cold data carry little information" |
| 18 | "profile intervals widen about fourfold" | cliff_curve.json prof_lo/prof_hi | Widths: 45: 13.2; 59: 12.2; 70: 37.4; 80: 45.9; 85: 47.2; 90: 45.4; 100: 42.5 kJ/mol. Ratio to Ea 59: **3.1-3.9** | imprecise | "profile intervals widen three- to fourfold" |
| 19 | "estimates lean on the prior" | cliff_curve.json mode_with_prior vs truth | Modes 68.0, 74.7, 78.1, 82.1, 90.4 at truths 70, 80, 85, 90, 100 (2-10 kJ/mol low, toward the prior centre 59); prior-free minima equal the truth (noise-free) | correct | Keep; optional "(2-10 kJ mol⁻¹ low)". |
| 20 | "The threshold reverses classic Arrhenius design advice" | novelty report l.33 (Cunha & Oliveira 1997; Bernaerts et al. 2000: D-optimal designs favour temperature extremes) | Literature-supported as "runs against"; the project result holds only at high Ea (claim 21) | imprecise (strong verb, missing scope) | "At high activation energies the threshold runs against the classic advice to use the coldest temperatures:" |
| 21 | "colder storage adds nothing" | `design_high_ea.json` rows; report s.8d | At true Ea 75, 85, 90, 100 (f0 0.24): 12 °C arm and 15 °C to day 40/60 leave the Fisher SD unchanged (e.g. 10.02 at Ea 90). **Not tested at Ea 59 for these designs, and at Ea 59 extra 15/20/25 °C split lots do help (3.0 -> 1.95).** Local Fisher only; a long no-take-off record can still narrow the lower profile side | **wrong as a general statement** (true only at high Ea, local) | "...a 12 °C arm or a longer 15 °C record added no local information at 75-100 kJ mol⁻¹ (simulated)" |
| 22 | "riper lots split across 17.5, 20 and 25 °C more than halve the expected standard deviation" | design_high_ea.json lot_level_rows | Three added lots, f0 0.35, frozen model: Ea 90: **10.0 -> 4.5** (55 % cut); Ea 75: 9.5 -> 3.8. With per-series clocks (tau 0.3): 11.3 -> 7.8 (not halved); lot clock: 11.0 -> 4.7. At Ea 59: 3.0 -> 1.7 (not halved). File note: "absolute SDs at Ea >= 85 are not intervals"; ranking is the intended use | imprecise (missing scope: high Ea, three lots, frozen model, local Fisher, synthetic) | "...while three riper lots split across 17.5, 20 and 25 °C more than halved the expected (Fisher) standard deviation at 90 kJ mol⁻¹" |
| 23 | "39 % of simulated lots showed no 15 °C peak within **60 days**" | `results/evaluation/newlot_peak.json` (horizon_days 120; by_ea.59.predictive.s0.3.15.p_no_peak = 0.3855); report s.8c | **38.6 % within 120 days**, at Ea 59, prior-centre parameters (Ailsa Craig theta and kclim, f0 0.24), assumed between-lot maturity SD 0.3 (logit). At SD 0.5: 44 %. "60 days" is an error copied from the novelty report l.35 (written before the 12-13 code-review correction) | **wrong** (horizon) and missing assumptions | "(with an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days at 59 kJ mol⁻¹)". Also correct the novelty report l.35 and v5.0 if reused. |
| 24 | "rather than a date" / "take-off probability" | report s.8c; `momotaro/predict.py` | Report recommends take-off probability plus peak-day distribution among lots that take off | correct | Optional: "a take-off probability and a peak-day distribution rather than a date". Novelty report: claim this as "bringing" the two-part forecast to mechanistic ripening models, not "first". |
| 25 | "Transferred kinetic parameters need identifiability checks, and experiments designed around the ripening threshold." | — | Recommendation, not a finding | correct | Use "take-off threshold" for consistency. |
| 26 | Missing: "calibration is not validation" | protocol s.13 N2 (word for word); AGENTS.md; draft l.12 | v5.0 had the sentence; v5.1 dropped it | **missing (must add)** | Add: "This is single-laboratory calibration, not validation." |

## Framing risks

1. **Must-fix wording rules broken.** v5.1 drops "single-laboratory" before "estimate" (draft rule l.12, N2) and drops
   "calibration, not validation" (N2 word for word). Both were in v5.0.
2. **Post hoc results not labelled.** The causal "because ... peaked on days 7, 7 and 6" and the 5 %/80 % phase split
   come from the post hoc diagnosis (`docs/momotaro_phase6_diagnosis.md` says so in its first lines). One word
   ("a post hoc diagnosis") covers both.
3. **Synthetic results read as general findings.** Claims 15-23 are simulated at residual SD 0.15, f0 0.24 and the
   Ailsa Craig parameters; the real fit has SD 0.64 and f0 0.10. "Colder storage adds nothing" and "more than halve"
   lost their "at high values" scope from v5.0. The 39 % carries an assumed maturity spread and the wrong horizon.
   Say "simulated" once at the start of the block and "at the assumed noise level" once.
4. **"Five-state" misdescribes what was fitted** (two-state ethylene module). East co-wrote the model and sits on the
   committee (novelty report l.5), so this will be noticed.
5. **Keeping 59 while the interval excludes 59.** A reader sees "profile interval 20-24 ... so the protocol kept the
   avocado value" as a contradiction. State the reason as the hash-locked rule (estimate at a bound), and either
   attach the misfit to the 24 or drop the upper limit. Do not call 20-24 a measured tomato Ea.
6. **The "opposite failure" framing may hide a link.** Under the real fit's own theta, kclim and f0 (0.10), f*(15 °C)
   reaches f0 at about 30 kJ/mol (recomputed here, exploratory, not a profile computation). The misfit report already
   notes the lot "sat just above its take-off threshold at every temperature". So the threshold may also shape the
   real-data upper limit; "opposite failure at high values" should not imply the real fit is far from the threshold.
   No change to v5.1 is required, but the "62 kJ mol⁻¹" must stay tied to "the assumed maturity".
7. **Files behind the E2 claim are incomplete.** No `e2_refit` in `primary_fit.json`, no `e1e2_decision.json`, no
   `e2_loto` block; `within_lab_checks.json`'s note still says E1/E2 waits for criterion 4. Fix before submission.
8. **"Hash-locked" is fine; keep it.** No "pre-registered", "validated", "digital twin" or unqualified "first" in
   v5.1 (checked). The A/B/C outcome rule was committed at 15:15 (b6b1bd2), 17 minutes before the fit result was
   committed (c83cb29, 15:32), while the fit was running; v5.1's added causal detail is not part of the pre-committed
   C sentence and is post hoc.

## Must-fix list (short)

1. "five-state" -> "the ethylene module (climacteric state and internal ethylene) of the Gwanpua avocado model".
2. "within 60 days" -> "within 120 days", and add the assumptions (Ea 59, assumed maturity spread SD 0.3).
3. "colder storage adds nothing" -> scope to high Ea (75-100 kJ/mol, simulated, local Fisher).
4. Add "single-laboratory" before "estimate" and the sentence "This is single-laboratory calibration, not validation."
5. Label the A3 peak-day explanation and the 5 %/80 % split as post hoc.
6. Within-lab clause: omit until the `e2_loto` block exists; never fill it with the E1 numbers.
7. Say once that the simulations assumed residual SD 0.15 (the real fit: 0.64).

Should-fix: "about fourfold" -> "three- to fourfold"; "burst" -> "peak"; "stop carrying" -> "carry little";
"reverses" -> "runs against"; "more than halve" -> add "three lots, at 90 kJ mol⁻¹"; "throughout" -> "for the
activation energy"; mark the profile interval's lower side as cut at the bound; note that the temperature contrast
is one lot (A1 is all at 25 °C).

Words to buy back (about 40 needed): drop "with profile-likelihood intervals throughout" (the title says profile
likelihood); shorten the opening clause to "Ripening forecasts in the cold chain depend on the activation energy of
climacteric onset, but transferred values are rarely checked for identifiability"; drop "(2-10 ...)" style
parentheticals; drop the closing recommendation sentence if needed.
