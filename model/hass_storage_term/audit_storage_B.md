# Independent audit B: storage-term (E-AGE) blind test (scientific validity)

AI-written (Claude, auditor B, skeptical referee), 12 Dec 2026. Done independently; no other audit of this test was
opened. No project file was changed apart from creating this report. All reanalysis ran on copies under
`D:/hass_audit_tmp/B/` (script `scripts/auditB.py`, output `scripts/auditB_out.txt`). **Every reanalysis below is
post hoc.** It tests how robust the preregistered verdicts are and does not replace them.

**Overall verdict: CONFIRMED WITH CORRECTIONS.**
- The procedure is clean: frozen before extraction, hashes match, one scoring run, verdict reported as a failure.
- The scientific reading needs tightening. The test was too small to settle either primary comparison.
- E-AGE is an empirical thermal-time rule, not a repair of the mechanism.
- The abstract draft (H v5) and the README's "allowed" sentences contain over-claims (Finding 12).

---

## Findings

### 1. OK: integrity and order of events
- The SHA-256 of all ten hashed files matches `protocol_storage_term_hashes.json`. The extracted CSV matches
  `extracted_sealed.csv`'s hash in `results/score_sealed.json`.
- Order of events:
  - kappa and the frozen predictions: 19:08 UTC (14:08 local);
  - preregistration commit `d03f791`: 14:11;
  - extraction commits: 18:16;
  - single scoring commit `b235a35`: 18:18.
- I reran `score_sealed.py`'s functions on a copy. P1 [−0.0575, 0.0118] and P2 [−0.1021, −0.0056] match exactly.

### 2. OK: the candidate is non-circular
- κ (0.35) and the form were chosen on the 13 development sources only. None of them is a sealed source.
- No Dixon-group source (Dixon 2003/2004) is in the development set.
- The pre-freeze literature note (`storage_term_forms.md`, committed `a7e9860` at 14:06) says the sealed sources were
  not opened.
- Nothing about the sealed data could have entered κ or the form.

### 3. MINOR: development flexibility is only partly disclosed in the README
Forms tried or considered in development, as reconstructed from the protocol and deviations:

| # | Form | Status |
|---|---|---|
| 1 | Linear add-on on top of M0's storage dynamics | fitted, LOSO 0.30-0.35 (exact value not given) |
| 2 | Log-duration add-on | fitted, same range |
| 3 | Chilling-threshold add-on, Tc scanned over 4-8 °C (a grid: at least 2 and probably about 5 values) | fitted, same range |
| 4 | E-AGE (equivalent age, Q10 = 2) | **chosen**, LOSO 0.250 |
| 5 | Band-pass chilling state (literature) | considered, not fitted |
| – | Q10 sweep 1.5-2.5 for E-AGE | LOSO 0.245-0.250. So Q10 = 2 was *not* the LOSO minimum. Keeping the default was a conservative choice. |

- That is at least **4 fitted families**: roughly 8 or more variants once the Tc grid and the Q10 sweep are counted.
  One more family was considered.
- **What the README discloses:** only "terms added on top … did not help much (LOSO 0.30-0.35)". It does not name
  the three add-on forms, the Tc grid or the Q10 sweep.
- **What the protocol discloses:** it names the forms. The deviations file names the Q10 range.
- **No code reproduces any development LOSO number.** That includes E-AGE's 0.250: `fit_kappa.py` quotes it in its
  docstring but computes only the all-source fit.
- **Consequences:**
  - The 0.250 is a best-of-several score, so it is optimistic.
  - In development E-AGE only **tied** the empirical FIT-LOSO rule (0.250 vs 0.248).
  - None of this biases the sealed test, because selection used development data only.
- **Q10 fixed at 2: OK.** It was a prespecified default and is the same feature as the FIT rule. It was kept even
  though another value scored slightly better.
- **The 8.04 d reference: OK.** It is M0's own unstored 20 °C prediction, not a tuned number. Only κ/8.04 (about
  4.35% of unstored ripening time per 20 °C-equivalent storage day) enters, so it adds no freedom.

### 4. SERIOUS (framing): E-AGE is an empirical rule that replaces the mechanism's storage dynamics
- Every S block has a single ripening temperature: 19.5 °C for Dixon, 21 °C for Vazquez. M0's only contribution to
  E-AGE is a constant factor, M0_unstored(rT), and block centring removes it.
- So **in this test E-AGE's predictions depend only on κ and Q10.** Its storage feature, days × 2^((T−20)/10), is
  exactly the FIT rule's storage feature. E-AGE is a re-parameterised one-parameter thermal-time rule:
  - E-AGE: log(1 − 0.0435·x);
  - FIT-ALL: −0.128·x.
- "E-AGE vs M0" therefore means "a one-parameter empirical storage rule vs the mechanism's own in-storage ODE". It is
  not a test of a repaired mechanism.
- Wording such as "storage term built on the mechanism", "repairs the model's storage response" or "mechanistic
  storage fix" is wrong for this test.
- E-AGE beating FIT-ALL is mostly about functional form. FIT-ALL's exponential form predicts much too large a
  28-vs-14-day effect on Dixon: its stored-only centred error is 0.225, against about 0.095 for the others. It is
  not evidence for the mechanism.

### 5. SERIOUS: the preregistered metric had little power for the effect it was meant to test
Decomposition of the Dixon block errors (mean of the 4 lots, log days):

| Model | Block error | Part due to the control row | Error among the 10 stored rows only (re-centred) |
|---|---|---|---|
| E-AGE | 0.096 | 0.009 | 0.094 |
| M0 | 0.129 | 0.038 | 0.101 |
| BLIND | 0.126 | 0.037 | 0.096 |
| FIT-ALL | 0.236 | 0.031 | 0.225 |

- **The storage effect enters at about one-eleventh weight.** The effect itself is stored vs unstored. It enters
  mainly through the single control row.
- **The Dixon P1 gap comes almost entirely from the control row.** E-AGE − M0 is −0.033 on Dixon. The control-row
  difference alone is −0.029.
- **Among the stored rows, no model beats BLIND.** About 75-90% of every model's score is the pattern among the 10
  stored conditions, and there no model beats "no differences" (0.094 / 0.101 / 0.096). That pattern is mostly noise
  at this resolution.
- **This was foreseeable before the freeze.** The Dixon design (10 stored arms plus 1 control per lot) was known from
  Methods. No power check was done.
- **Wording:** the README's "largely hides the storage effect" is roughly right. More precisely: "the metric weights
  the storage effect at about one row in eleven, so it is dominated by differences among storage conditions that no
  model predicts".

### 6. MINOR: the post hoc storage-vs-control analysis is legitimate but one-sided
**In its favour:**
- The ratio to each lot's own control is the natural target and is the quantity development flagged.
- κ was frozen, so this is a real out-of-sample check of the *main* storage effect.
- The README labels it post hoc and keeps the preregistered verdict.
- As written, it is not a rescue.

**Problems:**
1. **Effective sample size is 4 lots from one source.** Each lot has one control value, and that value enters all 10
   of its ratios.
2. **The counts are inflated:**
   - "40 of 40" counts conditions. The correct statement is "in all 4 lots, all 10 storage treatments".
   - M0's "24 of 40" is a deterministic property of 6 frozen conditions (1-3 °C × 14/28 d) repeated over 4 lots. It is
     not 24 separate errors.
3. **The analysis reports only the dimension E-AGE wins.** On the same data (post hoc):

   | Contrast (log days) | Observed | E-AGE | M0 |
   |---|---|---|---|
   | Stored vs own control, lot means | −0.40 to −0.50 | −0.34 | +0.01 |
   | 28 d vs 14 d (n = 20 pairs) | −0.10 | **−0.27** | +0.02 |
   | 1-2 °C vs 4-5 °C stored | +0.14 | +0.09 | +0.18 |

   - E-AGE gets the direction and about 70-85% of the size of the main effect. M0 gets roughly zero and the wrong sign
     at 1-3 °C.
   - On the duration effect, E-AGE is **2.6 times too large**. This is exactly the risk logged in the deviations
     file, and it materialised. M0 is slightly closer here (|error| 0.12 vs 0.16).
   - On the storage-temperature contrast the two roughly tie.
   - The 3 Vazquez 8 °C rows also favour M0.
4. **The main effect is not new.** Cold storage shortening later ripening is well established in the literature.
   What is informative is that the frozen mechanism gets it wrong at 1-3 °C.

**How to word it:** "Post hoc (metric chosen after scoring): in all four lots of the Dixon data, every storage
treatment ripened sooner than the lot's unstored control. M0 predicted slower ripening after 1-3 °C storage. E-AGE
predicted the direction and most of the size, but overstated the extra effect of 28 vs 14 days." Do not quote
"threefold".

### 7. SERIOUS: inference over 5 blocks from 2 sources cannot support a verdict; do not trust P2's BEATS
- **The bootstrap is too generous at this size.** With 5 blocks the percentile bootstrap has only 126 distinct
  resamples and is anti-conservative.
- **No standard paired test on 5 blocks can reach two-sided p < 0.05.** An exact sign-flip test bottoms out at
  p = 0.0625.

Alternative inference on the same per-block differences (post hoc):

| Comparison | Mean diff | t-based 95% CI | Exact sign-flip p | Wilcoxon p | Sign test |
|---|---|---|---|---|---|
| P1 E-AGE − M0 | −0.020 | [−0.078, 0.037] | 0.375 | 0.44 | 3/5, p = 1.0 |
| P2 E-AGE − BLIND | −0.052 | [−0.129, 0.024] | 0.125 | 0.125 | 4/5, p = 0.375 |
| E-AGE − FIT-ALL | −0.116 | [−0.187, −0.046] | 0.0625 | 0.0625 | 5/5 |

**Sensitivity of P2 (all post hoc):**
- The Vazquez control is a straight-line interpolation between 96.5 N at day 0 and 5.3 N at day 2. Both readers say
  any value from 0 to 2 d fits.
- With the control set to 0.5 or 1.0 d, P2 becomes NO DIFFERENCE. It stays BEATS at 1.5, 1.79 and 2.0 d.
- Dropping Vazquez also gives NO DIFFERENCE (−0.030 [−0.063, 0.007]).

**Sensitivity of P1:**
- Dropping Vazquez turns P1 into E-AGE BEATS M0 (−0.033 [−0.070, −0.003], Dixon only).
- So does adding the censored Vazquez 32 d row as "ripe at removal" (0.5 d): −0.051 [−0.093, −0.012]. That row was
  excluded by the preregistered censoring rule, so this is not a valid amendment. It only shows the fragility.

**Conclusion:**
- Both preregistered verdicts hinge on one 4-row block. That block comes from a single lot, is figure-derived, has a
  poorly constrained control, and includes a 0.09 d value floored to 0.5.
- **The preregistered outcome ("did not pass") stands as recorded.** The honest scientific summary is
  **inconclusive in both directions; the test was underpowered**.
- P2's BEATS should not be quoted as a finding, and "26% lower error than no storage effect" should not be a
  headline.
- P1's NO DIFFERENCE does **not** mean "ties the frozen model". Most of its interval favours E-AGE.

### 8. MINOR: Vazquez block quality
- **Control:** the unstored fruit ripened in 1.79 d at 21 °C. That is extremely fast for Hass and suggests very
  mature fruit, and the value is poorly constrained.
- **No early storage effect:** 8 °C for 8 or 16 d gave 2.26 and 1.92 d, i.e. no shortening at all.
- **24 d row:** 0.09 d, floored to 0.5.
- **32 d row:** censored (ripe at removal), and dropped by the preregistered rule. M0 predicted it correctly
  (0.02 d); E-AGE predicted 2.96 d.
- One lot, firmness read from a figure with a task-default 15 N criterion. The 3 rows at 8 °C settle nothing,
  as the README already says.

### 9. SERIOUS (for wording): the secondary T test (Rodriguez Alarcon 2021) is weak evidence about the headline
**What the data are:**
- **Endpoint:** first sampling day on which the mean external-colour card score (ordinal 1-5) of 2 fruit reaches 3.
  This is an export-appearance limit, not eating ripeness.
- **Sampling:** every 2 d.
- **22 °C runs:** held in a cardboard box at room temperature, not in a chamber.

**Batch confound (new, from reader A's notes):**
- The day-0 CO2 signatures place the runs in 4 harvest batches.
- In **7 of 9** blocks, the 10 °C and 22 °C runs come from **different harvest batches**.
- So most "within-lot" temperature contrasts are confounded with harvest and maturity. The thesis notes that the
  first 6 runs had dry matter below 21%.

**Other features of the data:**
- In 2 of 9 blocks, 22 °C lasted *longer* than 10 °C.
- The observed mean 10/22 °C ratio is about 1.44 (log 0.36). M0 predicts 3.18, Q10 = 2 predicts 2.30.
- At 4 °C the fruit reached the colour limit in 10-26 d, although M0 never ripens at 4 °C. The matched-cell rule
  drops those rows, which hides an endpoint or model mismatch.

**What I checked:** the direction is robust to the readers' alternative endpoint definitions.

| Endpoint definition | M0 | Q10 | FIT | BLIND |
|---|---|---|---|---|
| "Colour stays ≥ 3" | 0.35 | 0.23 | 0.16 | 0.24 |
| Last observed day | 0.35 | 0.20 | 0.08 | 0.23 |

M0 is always the worst of the four.

**What can be said:** "In one thesis using an external-colour export limit, the 10-vs-22 °C difference was much
smaller than the model predicted."

**What cannot be said:**
- that the model's temperature response failed a blind test;
- that Q10 = 2 "beats the mechanism" on temperature;
- that the 9 blocks are 9 experiments;
- anything about eating-ripe timing.

M0 vs BLIND was NO DIFFERENCE. Database audit B found, post hoc, that M0 did well on eating-ripe temperature series.
Reporting this result rather than hiding it is right, but only with the endpoint named.

### 10. OK: Hopkirk 1994 exposure and post-freeze literature compromised nothing
- **Hopkirk is in neither data set.** It is not in the development set and not in the test.
- **κ and the frozen predictions came before the chilling-literature note.** They were fixed at 14:07-14:08 local.
  `avocado_chilling_ripening.md`, which holds the Hopkirk numbers, was written about 14:10 and committed after
  `d03f791`.
- **The pre-freeze note had not opened Hopkirk.** `storage_term_forms.md` lists Hopkirk as "not opened, to keep them
  blind".
- **Both literature notes avoided the sealed sources.** They say the sealed sources and Dixon 2003/2004 were not
  opened.
- **The candidate was not changed after the post-freeze literature**, which is the correct handling.
- **The only cost:** Hopkirk 1990 is lost as a future blind test, and that is correctly logged.
- **Small clarity fix:** deviation 1 is stamped only "before extraction". Add that the exposure came after the
  freeze and did not inform κ or the form.

### 11. MINOR: 80/80 reader agreement shows transcription reliability, not endpoint validity
- Both readers digitised Vazquez Figure 1 from the same PDF vector coordinates. Both chose the same first-day
  colour ≥ 3 rule for Rodriguez Alarcon.
- The endpoint choices are shared assumptions: the 15 N default, and colour 3 rather than the thesis's own
  trend-line vida útil for the 95% RH runs.
- Do not present 80/80 as evidence that the endpoints are right.

### 12. SERIOUS: over-claims in the README and the H v5 abstract draft
In `docs/model_it_2027_abstracts_DRAFT.md` (commit `bbb7887`):

| Draft text | Problem |
|---|---|
| "tested it once … on three sealed data sets" | The storage test used **two** (Dixon, Vazquez). The third is the separate temperature test. |
| "it cut error by 26 % against assuming no storage effect" | Fragile (Finding 7). Should not be the lead result. |
| "all 40 stored lots" | **Factually wrong.** These are 40 storage conditions in 4 lots. |
| "in 24 lots" | Wrong. These are 6 conditions × 4 lots. |
| "the new term cut that error threefold" | A post hoc metric, chosen after scoring. It mostly reflects the main effect that κ was fitted to capture. |
| "a secondary blind test at 10 and 22 °C favoured the Q10 rule" | Must name the colour-based export endpoint and the single thesis. |
| "the next gain in shelf-life prediction lies in modelling storage ageing" | Not supported by an inconclusive test. |
| "one-parameter storage-ageing term" | Should say that it replaces the model's storage dynamics (Finding 4). |

In `README.md`:
- The "allowed" sentence leads with the fragile BEATS.
- The post hoc sentence says "all 40 stored lots". It should be "every storage treatment in all 4 lots".

---

## Sentences the student may use (300-word abstract)

Pick and adapt. Numbers are from `results/score_sealed.json` and `posthoc/dixon_vs_control.json`.

1. "We then fitted a one-parameter storage-ageing rule on 13 development sources. In this rule, cold storage uses up
   ripening time at a rate that doubles every 10 °C, replacing the model's own storage dynamics. We scored it once,
   under hash-locked rules, on two sealed storage data sets (five fruit lots)."
2. "It did not pass its preregistered test. Its error (0.151 log days) was lower than the frozen model's (0.172) and
   than assuming no storage effect (0.204). However, with five lots from two sources neither difference was robust."
3. "Post hoc, in all four lots of the larger sealed data set, fruit ripened sooner after every one of ten cold-storage
   treatments than unstored fruit. The frozen model predicted slower ripening after 1 to 3 °C storage. The new rule
   captured the direction and most of the size of this effect, but overstated the added effect of 28 versus 14 days."
4. "A secondary blind test on one thesis, which used an external-colour export limit rather than eating ripeness,
   found a smaller difference between 10 and 22 °C than the model predicted."
5. Closing: "Cold-storage history is the model's clearest weakness. A larger sealed test is needed to show whether a
   storage-ageing rule fixes it."

## Sentences that would be over-claims (do not use)
- "The storage term fixes / repairs the model's storage blind spot", or "a mechanistic storage fix".
- "E-AGE beats (or ties) the published mechanism on blind data".
- "Passed one of two blind tests", or "significantly beat a no-storage baseline (p < 0.05)".
- "Cut error by 26%" as a headline result.
- "All 40 stored lots ripened faster", or "the model was wrong for 24 lots".
- "Cut the error threefold" (post hoc metric).
- "Tested on three sealed data sets" (for the storage term).
- "The model's temperature response failed a blind test", or "Q10 = 2 beats the mechanism on temperature".
- "Validated across independent experiments" (for this test), "generalises to other sources", or any claim
  beyond Dixon's and Vazquez's conditions.
- "80/80 double extraction confirms the data" as validation of endpoints.
- "The next gain for packers lies in modelling storage ageing".

---

## Required corrections

1. **README "Honest reading".** Replace the allowed sentence with sentences 1-2 above. Change "all 40 stored lots" to
   "every storage treatment in all 4 lots". Add that P2's BEATS is not robust (Finding 7).
2. **README, post hoc section.** Add the balancing results:
   - 28 vs 14 d: observed −0.10, E-AGE −0.27, M0 +0.02 (the logged risk materialised);
   - 1-2 vs 4-5 °C contrast: about a tie;
   - effective n = 4 lots, one source.
3. **README, new limits paragraph.** State that:
   - in the S test E-AGE does not use M0 at all (single ripening temperature per block), so it is an empirical
     thermal-time rule;
   - the Dixon metric weights the storage effect at about 1/11;
   - with 5 blocks no exact paired test can reach p < 0.05;
   - P1 and P2 both flip if the single Vazquez block or its control is changed.
4. **README development paragraph.** List the forms tried: linear, log-duration and chilling-threshold add-ons (with
   the Tc grid), E-AGE, band-pass considered, and the Q10 1.5-2.5 sweep. Note that in development E-AGE tied
   FIT-LOSO (0.250 vs 0.248). Either add the development LOSO script or say the numbers are not reproducible from
   this folder.
5. **README, T secondary.** Add that:
   - 7 of 9 blocks compare 10 °C and 22 °C runs from different harvest batches;
   - the 22 °C runs were at uncontrolled room temperature;
   - the 4 °C rows reached the colour limit although M0 never ripens there;
   - the direction holds under the alternative endpoint definitions.
   Quote it only with the endpoint named.
6. **Abstract H v5** (`docs/model_it_2027_abstracts_DRAFT.md`). Fix every item in Finding 12 before it is used. In
   particular: "three sealed data sets" → two for the storage test; "40 stored lots" / "24 lots" → treatments in 4
   lots; drop "threefold" and the packer sentence; name the colour endpoint for the T test.
7. **Deviations file** (append only). Note that the Hopkirk exposure came after κ and the predictions were frozen.
   Also record that the logged Q10/duration risk materialised (Finding 6).
8. **For any rerun.** Preregister a storage-vs-own-control metric with a power check, and use sources with several
   lots each. Do not reuse these sealed groups (the protocol already forbids a second candidate on them).
