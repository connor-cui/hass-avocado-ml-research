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
| D | Momotaro: identifiability of temperature sensitivity (simulation only) | Borderline; poster | Poster |

**Multiple papers from one project:** allowed, if each answers a different question. The first draft split Hass into
two abstracts (ripening temperature; storage history). The AI referee judged that split likely to read as
salami-slicing (same frozen model, one shared data set, and each needs the other's contrast), so they are merged into
H, which is stronger. A, H and D come from three different projects and do not overlap. Submit A and H first; add D
only if you can present a third item.

Not included: Micro-Tom (no model results yet), the original 5-point cherry-tomato model (no better than a straight
line under leave-one-out), and the Hass direct-ML work (exploratory, mostly negative).

**Checks done:** one AI referee review and two AI fact-check passes against the source files (13 then 10 fixes applied). Word counts (plain): A 289, H 295, D 295 (by whitespace; if ROSA counts more, cut a parenthesis). **Wording rules applied:** no "pre-registered" (the freezes are hash-frozen in a
private repository, not an external registry, until the OSF registration exists); the shape score is disclosed as
chosen after development; post hoc results are labelled; second digitisations are called independent, not blind or
human (they were AI re-measurements; say so in the full paper); mechanism statements are hypotheses.

---

## FINAL VERSIONS: clear and bold (recommended for submission)

Written so a horticulturist outside modelling can follow them, with the novelty and the strongest true results first.
Every number is from the plain versions further down, which are the checked fact base. Earlier "bold" drafts are in
git history (commit 4a6c757).

### A (final). Ailsa Craig

**Title:** Can a ripening model built for avocado predict tomato? A locked, one-shot test across laboratories

**Abstract:**

Fruit-ripening models are almost always built and tested on one species, so whether they work on another crop
is rarely known. We took the core of a published avocado model, which describes how fruit switch on production of
ethylene, the gas that drives ripening, and moved it to tomato (Solanum lycopersicum 'Ailsa Craig'), keeping the
avocado temperature settings and refitting three shared parameters, with other inputs set for tomato. Nine tomato ethylene curves from four
laboratories at 20 and 25 °C were digitised from published figures. After development with each laboratory held out
in turn, the model, its competitors and the scoring rule were locked with a cryptographic hash, so nothing could
change, and tested once on two laboratory groups never used to fit the avocado model, predicting each curve from ripeness
at harvest alone (temperature assumed 19 to 25 °C). Scoring used a scale-free shape error on log ethylene, set before
the test. In development the avocado model was unremarkable (0.58, against 0.53 for the best competitor). In the
locked test it beat all four competitors in both groups (0.49 and 0.29, against at best 0.73 and 0.63, from a template
partly tuned on test curves), cutting the error of the best average-curve method by 41 to 59 %. A post hoc analysis
credits the gain to the size of the ethylene burst rather than its timing, and sensitivity analysis shows that predicted
timing depends mostly on the assumed gas-exchange rate and temperature, not on the borrowed avocado temperature setting. With two test groups
this is a strong direction rather than a proven effect, but it suggests that the switch-like structure of ripening,
refitted for tomato, can carry from avocado to tomato. A second locked test and a two-temperature experiment
are in preparation.

### H (final). Hass

**Title:** Six decades of avocado data put a ripening model to the test: it handles ripening temperature but fails
after cold storage

**Abstract:**

Avocado packers and shippers need to know how temperature and cold storage change when fruit will ripen. Ripening
models promise to answer this, but are rarely tested on data they were not built from. We took the temperature
response of a published 'Hass' avocado (Persea americana) model, calibrated at 5 to 20 °C, and tested it unchanged
against independent experiments spanning six decades (1964 to 2025). For each historical data set the main rules
were locked with a cryptographic hash before a single scoring; later comparisons are labelled post hoc. For ripening
temperature, the model cut the error of a forecast that ignores temperature fivefold at 12 to 24 °C (mean absolute
log-ratio error 0.077 against 0.387) and beat it in two of four data sets, running level overall with simple Q10
and Arrhenius rules. Cold storage told a different story. After 10 days at 15 instead of 6 °C the model predicted
65 to 79 % shorter shelf life, where 9 to 31 % was observed. After 2 to 5 weeks at 4 to 10 °C, simply assuming
storage had no effect was more accurate on matched fruit groups (0.100 against 0.277). Across a provisional database
of 13 sources and 136 storage conditions the model did no better than that assumption (0.373 against 0.407) and
narrowly trailed an empirical storage rule (0.248). A post hoc audit (still being checked) uncovered a pattern: the model got
the storage effect backwards at 0 to 2 °C, too weak at 4 to 7 °C and too strong from 8 °C upward. This points to a
temperature-specific process missing from the model, plausibly chilling-triggered ripening, and makes storage history
the key frontier for shelf-life prediction. Until it is solved, simple storage rules are the safer guide.

### D (final). Momotaro

**Title:** How reliable are temperature effects estimated from published ripening curves? A simulation stress test
in tomato

**Abstract:**

Ripening models use the activation energy to say how much faster fruit ripen when it is warmer. It is often borrowed
from other fruits or fitted to a few published curves without checking whether the data can pin it down. We
stress-tested this on the sampling plan of eight published ethylene curves for tomato (Solanum lycopersicum
'Momotaro'; 154 measurements at 15, 20 and 25 °C), generating artificial data sets from a ripening model with known
activation energies (35, 59 and 90 kJ mol-1) and recovering them. Under ideal conditions estimates
were close to the truth on average (median estimate-to-truth ratios 1.02, 0.99 and 0.93), but quick curvature-based error bars were
1.3 to 2.2 times narrower than profile intervals. The two cooler temperatures carried the information: removing the 15 °C curve erased 78 % of the precision and
removing 20 °C 56 %, and activation energy traded off almost perfectly against the ripening trigger level
(correlation -0.95 to -0.99). At the assumed settings, above about 85 kJ mol-1 the model allows no ethylene burst at 15 °C,
so high values are underestimated. Small, plausible differences in timing between fruit batches proved decisive: a
10 % spread made the estimate more than five times less precise (standard deviation 3.5 to 19.0 kJ mol-1) and cut
interval coverage from 11 of 12 in a matched control to 4 of 12. A batch timing term restored precision (5.2 kJ
mol-1; 11 of 12) when batches differed in speed, but not when they differed by a delay (7 of 12; bias -6 kJ mol-1).
For sparse literature data like these, temperature effects are far less certain than single fits suggest; reliable
values need several cold temperatures, batch timing terms and honest error bars. No real Momotaro data were fitted.

---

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
