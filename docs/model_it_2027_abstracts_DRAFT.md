# Model-IT 2027 abstracts (DRAFT, not submitted)

AI-drafted (Claude), 2026-12-12, from verified project files. The student reads, edits, and submits each abstract
from their own ISHS account (the presenting author must submit). Nothing has been submitted or paid.

## Conference facts (checked on the official pages, 2026-12-12)

- Deadline **15 December 2026** (submit-an-abstract page and ISHS symposium 845); no time zone stated. The homepage
  also shows an older "7 November" date, so submit early.
- At most **300 words**, English, no tables, pictures or graphs, abbreviations spelled out on first use.
- One ISHS account can submit several abstracts; the abstract charge applies once to the presenting author (waived
  for ISHS individual members). No stated limit on presentations, no age rule, and no AI policy found.
- Accepted presenters register by 30 March 2027; oral presenters must send a full paper by 31 July 2027.

## Recommendation

| # | Abstract | Referee verdict (AI) | Preference |
|---|---|---|---|
| A | Ailsa Craig: avocado ethylene model transferred to tomato, locked external test | Borderline, leaning accept | Oral |
| H | Hass: where the model transfers (ripening temperature) and where it fails (storage history) | Accept (failure is a recognised Model-IT contribution) | Oral |
| D | Momotaro: what one lab's real data can identify (activation energy at its floor; take-off cliff; design advice), v5.6 | Accept (AI committee-style referee); poster more likely than oral | Poster |
| E | Hass hybrid ML: 100,000x faster inference, black-box accuracy, and where they break (added 12-12) | Fact-checked; not refereed | Poster or oral (computational session) |

**Multiple papers from one project:** allowed, if each answers a different question. The first draft split Hass into
two abstracts (ripening temperature; storage history). The AI referee judged that split likely to read as
salami-slicing (same frozen model, one shared data set, and each needs the other's contrast), so they are merged into
H, which is stronger. A, H and D come from three different projects and do not overlap. Submit A and H first; add D
only if you can present a third item.

Not included: Micro-Tom (no model results yet), the original 5-point cherry-tomato model (no better than a straight
line under leave-one-out), and the Hass direct-ML work (exploratory, mostly negative).

**Checks done:** one AI referee review and two AI fact-check passes against the source files (13 then 10 fixes applied). Word counts (by whitespace): A 300 (v5.1), H 298, E 300 (after the 12-13 pooled update), D 298 (v5.6); titles add 14-21 words, so if ROSA counts the title, trim the body. **Wording rules applied:** no "pre-registered" (the freezes are hash-frozen in a
private repository, not an external registry, until the OSF registration exists); the shape score is disclosed as
chosen after development; post hoc results are labelled; second digitisations are called independent, not blind or
human (they were AI re-measurements; say so in the full paper); mechanism statements are hypotheses.

---

## FINAL VERSIONS v4: v3 restructured to the Model-IT guide (recommended for submission)

Novelty claims now rest on the project's literature review (`reports/Ailsa Craig gaps after test A.md`, lines 40, 44
and 48): no avocado-to-tomato transfer (the one cross-species reuse found, apple to avocado, was checked on the same
fruit batch), no fruit-ethylene model validated on another laboratory, no profile-likelihood identifiability analysis
of a fruit-ethylene model, and no published tomato activation energy for ethylene production were found. "To our
knowledge" is kept because that search was limited. Writer and humanizer rules applied: no staged contrasts or one-
line closers, no stock AI vocabulary, active voice, varied sentences; no number, qualifier or claim was weakened.
Earlier versions are in git history (0c1a7a4). Titles (12-12, student request): they describe the project in strong terms rather than stating who won, and
have 14-16 words; "novel" is used only where the body's "to our knowledge, the first" claim or the
new method design supports it. E's "100,000-fold faster" is 8 ms against 14 to 17 min of Markov chain Monte Carlo; A's "across
laboratories" matches the held-out laboratory test; D says "for" published data because the sampling plan is real while
the data analysed were simulated (the body says so). v4 (12-12) checks
each abstract against the student's Model-IT guide (section 10 organisation; section 23 ten characteristics; section
34 checklist): each now has an explicit research question, the horticultural use of the result, 5 to 7 keywords not
repeated from the title, and a presentation preference. Q10 is spelled out. All glorified titles, relative gains and
novelty claims are kept.

### A (final). Ailsa Craig

A v5.1 (13 Dec): v5 (`docs/model_it_abstract_A_v5_DRAFT.md`, from `reports/Abstract A strengthening paths.md`) after an
independent referee review (accept; oral likely, poster fallback) and an independent fact-check against the project
files; every must-fix from both is applied (see the change log in the v5 draft file). v4 is in git history.

**Title:** Can an avocado ripening model forecast tomato ethylene? A locked test in laboratories not used for fitting

**Keywords:** Solanum lycopersicum, climacteric ethylene, model transfer, leave-one-laboratory-out, out-of-sample forecasting, digitised literature data

**Preference:** Oral

**Abstract:**

Mechanistic fruit-ethylene models are typically calibrated and validated in one laboratory; the 'Hass' avocado model we transfer was calibrated and validated on a single fruit batch. We asked whether its ethylene-driven ripening switch can forecast tomato (Solanum lycopersicum 'Ailsa Craig') ethylene in laboratories never used for fitting, which, to our knowledge, no transferred mechanistic climacteric-ethylene model has faced. Keeping the avocado activation energies, we refitted three shared kinetic parameters to nine digitised published curves from four laboratories (20 and 25 °C). After leave-one-laboratory-out development, we locked the model, four competitors (flat forecast, two average curves, empirical template) and a shape score (log-ethylene error ignoring overall level, chosen after development) with a cryptographic hash, then tested once on four curves from two laboratory groups, predicting each from its starting ripeness stage and an assumed temperature. Slightly worse than the best locked competitor in development (0.58 against 0.53; lower is better), the model beat all four in both test groups, including a template partly designed on test curves (0.49 and 0.29 against 0.63 to 0.96). Absolute log error, on which it had trailed even the flat forecast in development, ranked it lowest on all four curves. Given two early readings, a template stayed better in one group. Post hoc, its lead over the flat forecast and the best development competitor held for every combination of assumed test temperatures (19 to 25 °C). Analytically, when ethylene leaves the fruit quickly, as assumed for tomato, the transferred switch can only draw a peak rising as fast as it falls, whereas development curves rose a median three times faster than they fell. The switch therefore forecast the shape of unseen curves but cannot yet draw tomato's steep rise. Two groups give a direction, not proof; a second hash-locked test on new laboratories is collecting data.

### H (final). Hass

H v6.1 (13 Dec), swapped in from the Hass session after its two critiques (main 4dedc21,
`docs/hass_abstracts_v6_DRAFT.md`; audits `model/hass_eval_full/audit_H_v6_referee.md` and `audit_H_v6_factcheck.md`).
The previous final H (v5) is in git history. Open caveats (not in the 300 words): with 0.01 uL/L store ethylene the
model's cold-side ethylene loss disappears; the T* 90 % range widens to about -23 to 22 C if the switch Km and harvest
maturity are also drawn. "Digital twin" appears only as motivation, plus one keyword; Defraeye (committee) defines a
twin by its live sensor link, so the student may drop the keyword.

**Title:** Where can a ripening model be trusted in the cold chain? An ethylene-loop threshold near 4 °C in a published 'Hass' avocado model

**Keywords:** Persea americana, linear stability, activation energy, cold storage, digital twin, model structure

**Preference:** Oral (Day 3, Modelling for post-harvest management and quality)

**Abstract:**

Cold-chain digital twins reuse published ripening models outside their calibration, rarely mapping their validity.
We tested an ethylene-driven 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C, unchanged on
independent experiments from 1964 to 2025 under hash-locked rules, asking where and why it fails. Across
ripening temperature it beat a temperature-blind forecast on two of four data sets (1964: mean absolute log error
0.077 against 0.387) and lost on two, matching Q10 = 2 overall. After cold storage it lost to assuming
no storage effect in two of four tests and was indistinguishable in two. Its errors reversed with storage
temperature (post hoc; log ratio of days to ripeness, stored against least-stored, observed against predicted:
-1.00 against +0.15 after 0 to 1 °C, three sources; -0.95 against -1.59 after 8 to 10 °C, four sources). Linear
stability analysis of the published equations explains the model's reversal. The climacteric-switch rate rises with
temperature faster than ethylene loss through the skin (activation energies 59 against 19 kJ mol-1), so the ethylene
loop's gain falls on cooling and, at published values, crosses one at 3.9 °C, below the calibration range (90 %
range -9 to 13 °C over five independently drawn loop parameters). In ethylene-free air, as scored, four weeks below
2.7 °C cut the model's internal ethylene tenfold and above 5.0 °C raise it tenfold; real fruit stored at 0 to 12 °C
ripened faster afterwards. To our knowledge this property of the model has not been reported. Refitting the loss
activation energy or adding three declared storage terms did not reduce leave-one-source-out error in log days to
ripeness (development; 0.627 against 0.635 for the original; empirical storage-age rules 0.41). Twins can use its
temperature response within the calibration range, but not its post-storage shelf-life predictions.

### E (final). Hass hybrid machine learning

**Title:** Hybrid scientific machine learning for avocado ripening digital twins: a novel 100,000-fold faster Bayesian inference framework

**Keywords:** Persea americana, 'Hass', neural posterior estimation, uncertainty quantification, Markov chain Monte Carlo, fruit firmness, ethylene

**Preference:** Poster (or oral in the computational session)

**Abstract:**

Fruit-ripening digital twins need mechanistic models that run in real time and match machine learning on accuracy, but
calibration is slow and their fixed equations can trail black-box methods. We asked whether neural networks inside a
published mechanistic 'Hass' avocado (Persea americana) ripening model deliver both, and whether the gains survive a
new study, judging each hybrid against criteria fixed before training. An amortised neural posterior estimator, our
second design after a Gaussian version failed, returns the full ethylene-parameter posterior for any of the source
study's 10 barrels. It met its criterion (calibrated on 1,000 held-out simulations, within 0.25 of exact Markov chain
Monte Carlo sampling on two barrels) at about 100,000 times the speed (8 milliseconds against 14 to 17 minutes);
longer runs confirm it on 5 of 8 barrels with adequate references (misses 0.32 to 0.91). A neural softening-rate term inside the
model's firmness equation reached a cross-validated error of 80.4 Hz on laser-vibrometer firmness of 300 fruit,
matching a Gaussian-process black box (78.8 Hz) and 14 to 24 % lower than the refitted and published mechanism (93.9
and 105.6 Hz), with the mechanism left intact. It had the lowest error of all models on a previously viewed Chilean
data set at 12 °C (143.1 Hz). Applied frozen to an unseen 1983 study, a design-conditioned estimator missed the exact
posterior by about 1.3 on the log scale of the ethylene diffusion parameter (limit 0.3) on both series with an
adequate reference, and its four-reading forecasts trailed published parameters in all four series. The neural
firmness term failed on an unseen ethylene treatment (226.7 Hz). Hybrids therefore deliver real-time inference and
black-box accuracy within a study, which may suit fruit grown and stored like the calibration batch, and cross-study
transfer is the problem ripening digital twins must now solve.

### D (final). Momotaro

D v5.6 from the Momotaro session (branch claude/momotaro-054e9b, commit 6b2c72c), swapped in 2026-12-13 19:17. v5.6 adds the
unfavourable half of the protocol's within-lab check (worse in one of two cross-experiment transfers), which v5.5
left out. It
has passed two independent fact-checks, a humanizer read and a committee-style referee review (verdict: accept,
poster more likely than oral). Apart from that clause, v5.5 and v5.6 reword v5.4 only; the numbers were checked identical here. It replaces the
simulation-only v4 (in git history), whose "about 85" cliff was wrong. The external-lab score is still pending and
would add one clause only if it is ready before 15 Dec.

**Title:** What one laboratory's data can identify: profile likelihood for the activation energy of an avocado ethylene model transferred to tomato

**Keywords:** Solanum lycopersicum, 'Momotaro', activation energy, profile likelihood, parameter identifiability, experimental design

**Preference:** Poster

**Abstract:**

Cold-chain ripening forecasts depend on the activation energy of climacteric onset, but values transferred between fruits are rarely checked for identifiability. We transferred the ethylene module of the Gwanpua 'Hass' avocado model to tomato (*Solanum lycopersicum* 'Momotaro') and asked what eight published curves from one laboratory (154 points; 15-25 °C) can identify, profiling the activation energy under a hash-locked protocol. The single-laboratory estimate hit its lower bound (20 kJ mol⁻¹; profile interval cut at 20, upper limit 24, against 59 for avocado), so the protocol kept the avocado value. Post hoc diagnosis traced this to the only temperature contrast, one harvest lot that, split across the three temperatures, peaked on days 7, 7 and 6; the estimate stayed low under another initial condition or log offset. The climacteric peak held 5 % of squared error; the near-zero pre-climacteric phase and slow post-climacteric tail held 80 % (log-scale residual standard deviation 0.64). With the avocado value, within-laboratory leave-one-temperature-out fits predicted held-out curve shapes better than an empirical shape-invariant curve at 15 and 20 °C but three times worse at 25 °C, and worse in one of two cross-experiment transfers. Simulations of this design (residual standard deviation 0.15) show that once fruit at 15 °C cannot cross the model's take-off threshold (above 62 kJ mol⁻¹ at the assumed maturity), cold data carry little information, intervals widen three- to fourfold and estimates lean on the prior. There, against Arrhenius design advice, colder storage left the expected standard deviation unchanged, but three riper lots split across 17.5, 20 and 25 °C more than halved it. New-lot forecasts should be take-off probabilities rather than dates: at 59 kJ mol⁻¹ and an assumed maturity spread, 39 % of simulated lots showed no 15 °C peak within 120 days. This is single-laboratory calibration, not validation.

---

## Pending refinements sent to the Hass ML session (12-12)

On the student's request, the Hass Avocado ML session was asked to refine H and E using the deep-research and
instant-prompt skills. The holes it was sent:
1. E: the MCMC agreement rests on 2 barrels. Extend it to all 10.
2. E: only 2 of 5 Eaks 1983 references are adequate. Repair the references; the network stays frozen.
3. E: the UDE fails on the ethylene-dosed treatment. Try at most one researched fix, on development data only.
4. H: the storage error depends on temperature. Build a candidate chilling term and preregister it on the 3 sealed
   database groups.
5. H: run the even-eligibility amendment so the ripening-temperature headline becomes testable.
6. H: check post hoc whether the Q10 win at 25 °C is one series or a pattern.

It was also asked to confirm two possible extra claims for E:
- 24 % below the published mechanism (80.4 vs 105.6 Hz).
- Lowest error on Chile at 12 °C (143.1 Hz), a data set viewed before.

Update H and E only after its reply and a check of its commits. Interim reply (096834f, checked): both E claims
confirmed and added to E; items 1-2 (MCMC repair) running, 3-4 literature passes running, 5 declined (result already
known; preregistering it now would be in name only), 6 done post hoc (Q10 wins only on Nthai; temperature-blind beats
the model in 4 of 7 warm rows).

## E update: longer MCMC reference, batch B1 (12-12)

The student could not keep the PC on overnight, so the reference repair was cut into batches of about 1 hour. Each
batch is declared before it runs (Amendment 1: b2daf6b) and saved on its own. B1 (dfbc726, checked in
`results_reference_repair/repair_2b_subset.json`) reran T02 and T05 with 4 ensembles x 16 walkers x 12,000 steps.
- Both references are median-adequate (ensemble medians within 0.15).
- Max gap against the frozen 2b network: 0.244 (T02) and 0.140 (T05). All 90 % intervals overlap. The 2b rule is met.
- Caveat for the paper: between-ensemble split R-hat on k_diff is still about 1.40 on both, so the references are not
  strictly converged on that one parameter.

B2 (60529da, checked in `repair_B2.json`):
- T03 met the rule (max gap 0.015; strictly converged, R-hat at most 1.04).
- T01 missed it (max gap 0.315 > 0.3, on k_diff; intervals still overlap; R-hat 1.50 on Vmax).
E then said "within 0.25 of longer exact Markov chain Monte Carlo runs on three of four barrels so far (0.32 on one)".
The miss is reported, not dropped. To stay under 300 words: "Digital twins of fruit ripening" became "Fruit-ripening
digital twins", "It also had" became "It had", and "the model's ethylene parameters" became "the ethylene parameters".

B3 (d3d1796, checked in `repair_B3.json`):
- T04's reference is not median-adequate (spread 0.211), so by rule it is excluded (gap 0.154, reported only).
- T06 is adequate and misses badly (max gap 0.909 on k_diff, 0.60 on k_clim; intervals overlap).
E's sentence was rewritten so the 2b criterion (met on the original two-barrel references) and the repair results are
separate clauses: "longer runs so far confirm it on three of five barrels (misses: 0.32, 0.91)". Trims to stay at
298: "the full ethylene-parameter posterior for any of the source study's 10 barrels", "neural networks inside",
"which may suit fruit grown", "cross-study transfer".

B4 (7717bd8, checked in `repair_B4.json`):
- T08's reference is not median-adequate (spread 0.167), so by rule it is excluded (gap 0.199, reported only).
- T09 met the rule (max gap 0.051; R-hat at most 1.03).
B5 (T10, T11) waits for mains power. E's text is not changed per batch any more (see the warning below); it gets the
pooled 10-barrel summary once B5 and the combine step exist.

**Placeholder warning (after B3):** E's "three of five barrels so far" tally is an interim draft. The Hass session
pointed out that Amendment 2 allows no pooled count until all batches exist, and it logged its own early tally as a
deviation. The abstract has not been submitted. Before submission, replace this clause with the 10-barrel summary
from `reference_repair_combine.py` (after B5). If B5 cannot run before 15 Dec, report the per-barrel results without
pooling them (for example "missed the longer reference on T01 and T06"), so the known misses are not hidden. No unrun
result is claimed.

## H v5 (promoted to the final H on 12-12)

Both Hass audits of the storage-rule blind test are done (B: 671639b; A: 07327d0). The final H uses their
agreed wording, with "hash-locked" in place of "preregistered". Disclosed limits:
- The verdict rests on one figure-read block of four rows.
- An unlogged censoring rule went against the rule; it is now logged as a deviation, and the verdict stays "did not pass".
Left out:
- The 10-vs-22 °C thesis test. The audits say it is not evidence about the temperature response: the colour endpoint
  does not behave like ripening, and the blocks come from about 4 harvest batches.
- "Beats the empirical fit". The protocol listed that comparison as no-claim.
The v4 H is in git history (acc92b6).

## A. Ailsa Craig

**Title:** Does an avocado ethylene model predict tomato ripening curves? A locked external test in 'Ailsa Craig'

**Keywords:** Solanum lycopersicum, mechanistic model, cross-species transfer, external validation, identifiability,
climacteric ethylene, postharvest ripening

**Abstract:**

Mechanistic ethylene models are usually built for one fruit, and whether their structure predicts another species is
rarely tested on independent data. We transferred the two-state ethylene core of a published 'Hass' avocado model
(climacteric fraction and internal ethylene) to tomato (Solanum lycopersicum
'Ailsa Craig'), keeping the avocado activation energies and refitting three shared kinetic parameters. Nine
postharvest ethylene series from four laboratories at 20 and 25 °C were digitised from published figures and
re-measured. After leave-one-laboratory-out development, models, comparators and scoring were frozen by
cryptographic hash and tested once on four series from two laboratory clusters
not used in development. Each curve was predicted from harvest stage and temperature alone and scored by a scale-free shape error
(root-mean-square difference of centred log ethylene; lower is better), chosen after development but before the
test. In development the mechanistic model scored 0.58, against 0.53 for a functional mean curve, 0.60 for a kernel
mean curve, 0.67 for a constant and 0.44 for an exploratory growth-curve model without stage information. In the test it scored 0.49 and 0.29,
against 0.84 and 0.69 for the kernel mean, 0.96 and 0.86 for the functional mean, and 0.73 and
0.63 for a template partly tuned on test curves. A post hoc decomposition traced this advantage to the size of the
rise and fall in three series starting at breaker, not to peak timing. Two kinetic parameters were identifiable only
as a weakly constrained ratio, and the transferred activation energy barely affected predicted timing (total Sobol index at most 0.15).
With two clusters and unreported test temperatures, this is a direction, not a demonstrated effect, and the
transferred temperature parameters remain untested. A second locked test on new laboratories and a two-temperature
experiment are planned.

**Sources:** test A `docs/ailsa_craig_testA_RESULT_20261206.md` (27-31, 59-62, 107-110) and protocol (42-44, 82-85);
development `docs/ailsa_craig_STATUS.md` (64, 104-112), `docs/ailsa_craig_evidence_pack.md` (16, 33-37);
`docs/ailsa_craig_parameter_transfer_table.md` (13-32, 79); `docs/ailsa_craig_deviations_log.md` (46, 62, 74, 77-78); `docs/ailsa_craig_manuscript_SCAFFOLD.md` (86).

---

## H. Hass: ripening temperature versus storage history

**Title:** Where a mechanistic avocado ripening model transfers and where it fails: ripening temperature versus
cold-storage history

**Keywords:** Persea americana, 'Hass', Arrhenius, Q10, shelf life, cold chain, model failure

**Abstract:**

Ripening-room and cold-chain decisions depend on how temperature and storage history change avocado ripening time,
yet mechanistic models are rarely tested outside their calibration data. We applied, without refitting, the
temperature adjustment of ripening rate in a published 'Hass' avocado (Persea americana) model, calibrated at
5 to 20 °C, to historical experiments from 1964 to 2025. Each data set was scored once under rules
frozen by cryptographic hash, using mean absolute log-ratio error of ripening time. For ripening temperature, the model beat a forecast that ignores
temperature in two of four data sets (0.077 against 0.387 at constant 12 to 24 °C) but was not consistently better than a Q10 = 2 rule or an Arrhenius rule fitted to separate fruit
(added after the first scoring). For storage history the model failed. After a 10-day hold at 15 instead of 6 °C it
predicted shelf-life losses of 65 to 79 % where 9 to 31 % were observed. After 2 to 5 weeks at 4 to 10 °C its frozen
"adequate" verdicts compared unequal cell sets; with cells matched, assuming no storage effect was more accurate
(0.100 against 0.277; 0.152 against 0.345). In a provisional leave-one-source-out test (13 sources, 136 storage
conditions) it was no better than assuming no storage effect (0.373 against 0.407) and narrowly worse than an
empirical storage rule (0.248). A post hoc audit found the sign of its error depended on storage temperature: wrong at 0 to 2 °C,
too weak at 4 to 7 °C, too strong at 8 °C and above. The model's temperature response thus carries ripening-temperature effects
about as well as simple rules but cannot represent storage history; we hypothesise missing temperature-specific
processes such as chilling-stimulated ripening. For now, post-storage shelf-life forecasts should rely on empirical
rules.

**Sources:** `reports/combined_results_table.md` rows 1-1 to 1-10, 2-1 to 2-3, 3-1, 3-2, 4-1 to 4-6;
`reports/SUMMARY.md` (154-176); `model/hass_database_test/README.md` (5, 14-35, 83-101).

---

## D. Momotaro: identifiability (simulation only)

**Title:** How much do sparse published ethylene curves reveal about the temperature sensitivity of tomato ripening?
A simulation study

**Keywords:** Solanum lycopersicum, 'Momotaro', activation energy, parameter identifiability, profile likelihood,
climacteric onset, experimental design

**Abstract:**

Activation energies for climacteric onset are often transferred between fruits or fitted to a few published curves,
but are rarely checked for identifiability. We simulated data with the sampling design of eight published ethylene
series for tomato (Solanum lycopersicum 'Momotaro'; 154 points at 15, 20 and 25 °C) from a threshold-type
climacteric model, at known activation energies of 35, 59 and 90 kJ mol-1 (12 replicate data sets each); no real Momotaro values were fitted. Without between-series timing noise, median
estimate-to-truth ratios were 1.02, 0.99 and 0.93;
profile-likelihood intervals covered the truth in 11, 9 and 11 of 12 data sets, while curvature-based standard errors were
1.3 to 2.2 times too small. Dropping the 15 °C series lost 78 % of the precision on activation energy
and dropping 20 °C lost 56 %, and activation energy traded off almost perfectly against the onset threshold
(correlation -0.95 to -0.99). At the assumed onset parameters, above about 85 kJ mol-1 the model allows no
climacteric at 15 °C at all, so the likelihood flattens and high values are underestimated. A 10 % between-series spread in ripening
timing raised the standard deviation of the estimate from 3.5 to 19.0 kJ mol-1 and cut coverage to 4 of 12 (11 of
12 in a matched control), and at 90 kJ mol-1 widened the underestimate to 12 to 13 kJ mol-1 (8 replicates). A series-level timing random effect restored
precision and coverage (5.2 kJ mol-1; 11 of 12) when timing differences were rate changes, but under lags coverage
reached only 7 of 12 and a bias of -6 kJ mol-1 appeared. Activation energies fitted to published curves therefore hinge on the coldest series and on modelling
between-series timing; transferring them requires designed experiments at several cold temperatures and
profile-likelihood intervals.

**Sources:** branch `claude/momotaro-054e9b`, `cultivar_models/momotaro/docs/momotaro_evaluation_report.md`
(sections 2, 5a-5f, 5h; lines 30-50, 84-100, 233, 318-326). The unfinished structure study is not cited.

---

## What only you can do (before 15 December)

1. Read each abstract and change anything that doesn't sound like you; you must be able to explain every sentence.
2. Create your own ISHS account (you create it, not Claude). The abstract charge is due on submission unless you are
   an ISHS individual member; payment is yours to decide with a parent.
3. Optional: email info@model-it2027.org to confirm a high-school presenter is fine (no rule against it was found).
4. In ROSA: title in sentence case, keywords separately, preference (A and H oral, D poster), then press **submit**
   (a saved draft is not submitted) and keep the confirmation email.
5. Authors and affiliation: you and your school. In the full paper, acknowledge AI assistance (no ISHS rule found,
   but it is honest and expected).

## E update: pooled 10-barrel reference repair (12-13)

The Hass session finished B5 and the combine step (origin/main e6c11c7, `results_reference_repair/repair_2b_all.json`,
checked here). Of 10 barrels, 8 have a median-adequate longer reference (4 also strict, R-hat < 1.1). 5 of those 8 meet
the 2b rule (T02 0.244, T03 0.015, T05 0.140, T09 0.051, T11 0.080); 3 miss, all on the ethylene diffusion parameter
k_diff (T01 0.315, T10 0.322, T06 0.909); T04 and T08 are excluded (reference not median-adequate). 90 % intervals overlap
on every adequate barrel. This is a reference repair; the frozen network and the 2b verdict are unchanged.
The interim clause in E was replaced by: "longer runs confirm it on 5 of 8 barrels with adequate references (misses 0.32
to 0.91)". The placeholder warning above is resolved. Body word count: 300 (at the limit). Caveat for a reviewer question: k_diff is also
the parameter whose reference R-hat stays high (1.32 to 1.60 on several barrels), so some of the misses may be reference
uncertainty rather than network error; the abstract does not claim that.
