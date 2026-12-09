# Momotaro arm, Phase 0: context of use and claim table

AI draft (Claude), 2026-12-08, revision 4 (after two independent AI reviews). When approved, its SHA-256 is recorded
in `momotaro_protocol_hashes.md` before Phase 1 (the metadata-only data search) starts. After that, sections 1-5 and
7 change only through a logged deviation that the student approves; section 7 may also receive dated additions
(appended, never edited).

This page was written **before the Phase 1 search** and before any Momotaro ethylene value was digitised or viewed by
this session. What was already known is listed in section 7. The final claim box is assembled from the outcome table
by the rules at the top of section 5; it may not invent new wording.

The hypothesis is the student's own sentence and is kept in a separate file, `momotaro_hypothesis_STUDENT.md`, so the
AI never edits it and this page's hash stays fixed. The student writes it before reading the Phase 1 inventory
(missing that deadline is logged as a deviation, and it must still come before the Phase 2 go/no-go check); its
SHA-256 and commit time are then recorded in `momotaro_protocol_hashes.md`. It cannot change any wording in section 5.

## 1. The question

**Primary question.** For detached Momotaro-series tomatoes, does the transferred Gwanpua ethylene model (Gwanpua,
Qian & East 2018, Postharvest Biol Technol 136:12-22, doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1, 2, 4 and 11,
the climacteric fraction and internal ethylene, as in the Ailsa Craig work), calibrated on one development lab,
forecast the shape of a fruit's postharvest ethylene curve **from its start stage and storage temperature alone (cold
start)** in independent labs **better than a SITAR-type curve** given the same information?

Fixed here: cold start is the primary task; the SITAR-type size-and-shift curve is the primary comparator (chosen
among several exploratory variants as the strongest empirical cold forecaster on Ailsa Craig development data, and
the comparator in the cross-cultivar pooling draft, so it is expected to work against the model); the development
score is the test score; the decision rule applies to external clusters only; the margin's **source** is the Ailsa
Craig frozen margins (no Momotaro data are used to set it). Fixed later in the protocol (Phase 2), before any
Momotaro ethylene value is seen: the exact score, the margin's value and form (for example relative 10 %), the
comparator's settings and information rule, the warm comparator and warm margin D, the parent parameter source, the
observation model for cumulative ethylene, the scoring date and its latest date, and, by a stated rule, whether the
primary model uses a Momotaro estimate of Ea_clim (for example "the E1 estimate if E1 holds, otherwise the avocado
value"). Lower scores are better. "Better" and "worse" in section 5 are judged against the margin; the betting
e-value and the cross-cultivar pooling use the raw sign or raw difference, as their own protocols say.

**Secondary questions** (reported beside the primary result, never in its place):

- **S1, temperature (this cultivar's special value).** Can the development lab's multi-temperature series (about
  12-25 C) estimate tomato's own climacteric activation energy (Ea_clim) instead of borrowing the avocado value, and
  does an external lab with two or more temperatures agree with it (agreement rule fixed in the protocol)?
- **S2, warm start.** After the first two measurements are known: is the model not worse than the protocol's warm
  comparator by more than the warm margin D (non-inferiority)?
- **S3, cold stress test.** At 5 C, below the claim domain: does the model predict no take-off (take-off = the
  predicted climacteric fraction crosses the take-off threshold f* within the observed storage window)? Outside the
  fitting domain and its outcome is already known (section 7), so descriptive only.
- **Colour** is recorded in the inventory; it is exploratory with no claim unless the protocol names it as a
  secondary analysis and fixes its wording there.

## 2. Context of use

- **Use:** a research comparison of model structures, and one cultivar component of the cross-cultivar pooled
  analysis (`docs/cross_cultivar_pooling_protocol_DRAFT.md` in the main folder, written by the coordinating session,
  never by this arm).
- **Decisions it informs:** none outside research; not a storage, shipping or trade decision tool.
- **Cost of being wrong:** a misleading research claim, which is why every outcome's wording is fixed now.

## 3. Domain (where any claim applies)

| Item | Inside the claim domain | Outside (excluded, or descriptive only) |
|---|---|---|
| Fruit | Detached, untreated, wild-type fruit of the cultivar as defined below; the untreated control arm of a treatment study counts | Transgenic or mutant lines, treated arms (1-MCP, added ethylene, modified atmosphere, CO2, wounding), on-vine series, colour-only data |
| Cultivar | **Primary: the declared 'Momotaro'-series F1 cultivar group**, its members listed in the protocol on breeding / seed-source grounds before any test figure is seen. **Sensitivity: strict 'Momotaro'.** If the group cannot be justified on breeding grounds, the arm stops (outcome N1) | Every claim says "Momotaro-series cultivar group", never "Momotaro" alone |
| Start stage (time origin) | Mature green: counts toward G. Breaker or later: counts toward G **only if** the protocol pre-specifies its starting state without any Momotaro test data; otherwise reported as a labelled secondary | Stage unknown: only under the protocol's rule |
| Temperature | Constant storage, 12-25 C | Below 12 C (for example 5 C) or above 25 C: descriptive only. Chilling then rewarming: excluded. No stated temperature: only under the protocol's temperature-grid robustness rule |
| Measurement | Ethylene production rate, or cumulative ethylene (the protocol picks the primary way to fit cumulative data and names the other as a sensitivity) | Internal ethylene only; a single time point; stage series without a storage time axis |

## 4. External labs, go/no-go and the claim ceiling

- **Research-grade target:** at least 6, ideally 8, independent external lab clusters. **Momotaro alone cannot reach
  it.** The starting inventory has 1 confirmed cluster (NARO NFRI / Chiba / Iwate, planned as development) and at most
  3 possible primary test clusters (Hokkaido, not partly exposed under the rule below; Okayama and Seoul Tech only if
  confirmed by metadata). Korea is partly exposed and cannot be a primary test.
- **Partly exposed (rule fixed now):** a cluster is partly exposed if any statement known before the protocol freeze
  describes the direction, timing, size or shape of its untreated air-control ethylene series. Partly exposed clusters
  never count toward G.
- **G** = the number of **primary test clusters**, counted on the protocol's originally fixed scoring date:
  independent clusters that qualify under the frozen protocol, are not partly exposed, lie in the claim domain (or
  enter under the temperature-grid robustness rule), and pass the protocol's digitisation tolerance rule. A cluster
  that cannot pass that rule (judged only by the agreement statistics of the sealed digitisation, never by values or
  fit) is listed as unscored with its reason. G is recomputed in the same way for every sensitivity set.
- **Go/no-go (the brief's Momotaro block, applied literally; checked after Phase 2 by metadata only).** The arm goes
  ahead only if all hold: (0) the development cluster has at least one series of at least 4 ethylene points, mature
  green start, stated temperature, cultivar accepted; (1) the protocol's cultivar definition, fixed on breeding
  grounds before any test figure is seen, accepts the Momotaro-series rows; (2) the Hokkaido paper has an air-control
  series of at least 4 points; (3) Choi & Bae (Korea) has at least 4 points from mature green; (4) at least one
  further cluster is confirmed by metadata as counting toward G under sections 3-4 (cultivar accepted, an untreated
  air-control time series of at least 4 points, in the domain, a breaker start only under the breaker rule), so that
  at least 2 primary test clusters exist. The brief names Okayama and Seoul Tech for (4); an unexposed cluster found by
  the documented Phase 1 search counts by the same rule (decided now, before the search). Condition (3) is kept
  because the brief requires it, even though Korea is not a primary test: if it fails, the arm stops even when (4)
  would give 2 primary clusters. One development cluster is allowed for this arm.
- **Development:** 1 cluster, **calibration only**: no leave-one-lab-out, no tuning, no development decision rule.
  Splits between experiments inside that lab are within-lab fit checks, never independent validation.
- **Ceiling by G** (smallest exact one-sided sign-flip p = 2^-G):

| G | Analysis | Evidence grade | Strongest wording allowed |
|---|---|---|---|
| 0 | Not evaluable | none | "Not tested externally." |
| 1-2 | **Descriptive only**: scored once, reported, no confirmatory verdict (smallest p 0.5 at G = 1, 0.25 at G = 2) | hypothesis-generating | "In k of G independent labs, the model's score was better / worse than the comparator's." |
| 3-5 | Estimation only (smallest p 0.125, 0.0625, 0.031; at G = 5 a test is reported as not decisive): each lab difference, the mean difference with a t interval (df = G - 1, level fixed in the protocol) that decides the row, and a Bayesian summary reported descriptively | estimation, imprecise | See rows T5-T7 |
| 6 or more (not expected) | Exact one-sided sign-flip test as fixed in the protocol | pre-specified external test | "Forecast cold-start shape better than the pre-specified comparator in a pre-specified external test of G labs" (only if the test passes) |

- **Never allowed, whatever happens:** "validated", "proven", "generalises", "works for Momotaro", "significant" or
  "confirmatory" (with G under 6), and "pre-registered" unless the protocol is deposited on an independent registry
  such as OSF (otherwise: "pre-specified, hash-frozen (private-repository timestamp)").
- **Activation energy (S1):** a single-lab estimate unless an external lab reproduces it by the protocol's rule; even
  then, "consistent with one external lab", not "validated".

## 5. Outcome table

**How the claim box is built.**

1. The rows form families: Go (N1, N2, or "go"), Development (D1-D3), Primary (T1-T8, X1, X2), Partly exposed (P1,
   P2), Warm (W1-W4), Activation energy (E1-E3), Stress test (C1-C3) and Colour (K1). Within each family the rows are
   mutually exclusive and cover every case; where two conditions could hold at once, **X2 takes precedence over X1,
   which takes precedence over T1-T8**. The claim box quotes exactly one row from each family that applies.
2. Rows are chosen on the primary set. The same classification, with G recomputed, is run on every named sensitivity
   set (for example strict 'Momotaro'); a set with G = 0 maps to X1.
3. If any set maps to a different row in a family, the box quotes both rows and adds "not robust to [set]". The
   headline uses the less definite row, in this order from least to most definite: X1/X2 < T2, T4, T7a, T7b <
   T1, T3, T5, T6 < T8 (test passed). If the two rows are equally definite but point in opposite directions (T1 vs T3,
   T5 vs T6), the headline is "direction not robust to [set]" with no direction stated.

"The model" = the transferred Gwanpua model package as frozen in the protocol (mechanism plus its start-stage rule).
"The comparator" = the protocol's primary cold comparator (the SITAR-type curve). d = model score minus comparator
score (negative favours the model). Per cluster, "better" means d < -margin, "worse" means d > +margin, otherwise "no
clear difference". In each sentence k + m + n = G (better, worse, no clear difference).

| # | Outcome | Evidence grade | Wording allowed |
|---|---|---|---|
| N1 | **No-go after Phase 2** | none | "The Momotaro arm stopped at its pre-specified go/no-go: condition [n] failed ([reason]), so no external test was possible. No model was fitted to Momotaro data and no Momotaro result exists." Then the options: (a) a single-lab calibration study labelled as such, (b) wait for more data, (c) drop the cultivar. The draft protocol and inventory are hashed and committed as they stand. |
| N2 | No-go, then the student chooses option (a) | calibration only | "Single-lab calibration study: how well the model can be fitted to one lab's Momotaro data. Calibration is not validation; nothing is claimed about other labs." Any activation energy: "a single-lab estimate". |
| D1 | Calibration passes the protocol's acceptance checks | calibration only | "Within one lab (calibration, not validation), the model's score was [x] against the comparator's [y]." A result favouring the comparator does not stop the arm. |
| D2 | A check fails (a parameter at a bound, or not identifiable) and the protocol's pre-specified fallback passes | calibration only | "The model could not be calibrated to the protocol's standard ([which check]); the pre-specified fallback [name] passed and was used." |
| D3 | The fallback also fails | calibration only | "Neither the primary nor the fallback calibration met the protocol's standard ([checks]); the frozen fallback fit was still tested, so the external result below is conditional on that failure." |
| T1 | 1 ≤ G ≤ 2, better in every cluster | hypothesis-generating | "In a pre-specified, hash-frozen (private-repository timestamp), once-only external test on G independent lab clusters, the model's cold-start score was better than the comparator's in G of G. Descriptive only: with G clusters no significance claim is possible." |
| T2 | 1 ≤ G ≤ 2, any combination not in T1, T3 or T4 | hypothesis-generating | Same sentence with "better in k, worse in m, no clear difference in n, of G". |
| T3 | 1 ≤ G ≤ 2, worse in every cluster | hypothesis-generating | Same sentence with "worse in G of G", plus: "On these labs, the transferred model package did not beat the empirical comparator." |
| T4 | 1 ≤ G ≤ 2, no clear difference in every cluster | hypothesis-generating | "In G of G independent labs the model and the comparator did not differ by more than the pre-specified margin. Descriptive only." |
| T5 | 3 ≤ G ≤ 5, the whole t interval for the mean d lies below -margin | estimation | "The interval for the mean difference lay entirely beyond the margin in the model's favour (estimation only, no significance claim, G labs)." |
| T6 | 3 ≤ G ≤ 5, the whole interval lies above +margin | estimation | "The interval for the mean difference lay entirely beyond the margin in the comparator's favour (estimation only, no significance claim, G labs)." |
| T7a | 3 ≤ G ≤ 5, the whole interval lies within ±margin (endpoints included) | estimation | "No clear difference: the interval lay entirely within the pre-specified margin (estimation only, G labs)." |
| T7b | 3 ≤ G ≤ 5, any other interval (it crosses a margin; an endpoint exactly at a margin counts as inside) | estimation | "Inconclusive: the data are compatible with differences on both sides of the margin (G labs)." |
| T8 | G ≥ 6 | pre-specified test | The section 4 wording only if the protocol's primary test passes; otherwise "not shown to be better than the comparator". |
| X1 | G = 0 on the scoring date (including when every cluster is unscored), a scorer guard fails, or the frozen data cannot be read | none | "Not evaluable: [reason]." Sealed data are kept for a later analysis under the protocol's rule. |
| X2 | Scoring not yet allowed: the other arm has not frozen or stopped, or the frozen pooling protocol is missing or its hash does not match | none | "Not yet scored: [reason]." If unmet on the scoring date, scoring happens at the first date it is met (logged as a deviation; G is still counted on the originally fixed date); if still unmet on the protocol's latest date, the outcome becomes X1. |
| P1 | A partly exposed cluster is scored as a labelled secondary test (only if the protocol allows it) | none (secondary) | "Secondary, partly exposed (its qualitative outcome was known before the protocol was frozen), reported separately, not counted in any verdict." |
| P2 | No partly exposed secondary test (not allowed by the protocol, or no such cluster qualifies) | none | "No partly exposed secondary test." |
| W1 | Warm start, 1 ≤ G ≤ 2 | hypothesis-generating, secondary | "Warm start (secondary, descriptive): not worse than [warm comparator] by more than D in k of G labs, worse by more than D in m of G." |
| W2 | Warm start, 3 ≤ G ≤ 5 | estimation, secondary | If the upper end of the t interval for the mean warm d is below D: "Warm start (secondary): consistent with non-inferiority to [warm comparator] at margin D (estimation only, G labs)"; otherwise "Warm start (secondary): non-inferiority at margin D not shown (G labs)." |
| W3 | Warm start, G ≥ 6 (fixed sequence: tested only if T8 passed) | pre-specified test, secondary | "Not worse than [warm comparator] by more than D in a pre-specified external test of G labs" if the test passes; "non-inferiority not shown" if it fails; "not tested (the cold test did not pass)" otherwise. |
| W4 | Warm start not evaluable | none | "Warm start not evaluable: [reason]." |
| E1 | Ea_clim estimated with a finite profile interval, not at a bound, recovery bias within the protocol's limit | single-lab estimate | "Single-lab estimate of tomato Ea_clim: value (interval; recovery bias b), from one lab cluster." |
| E2 | Anything other than E1 | none | "One lab's data did not determine tomato's activation energy ([reason]); the avocado value was kept." |
| E3 | External check of E1: agrees / disagrees by the protocol's rule / no external lab with 2 or more temperatures qualified | descriptive | "Consistent with one external lab" / "not reproduced in an external lab" / "not tested externally". |
| C1 | 5 C stress test: the model predicts no take-off | descriptive | "Outside the fitting domain; the model predicted no take-off at 5 C, matching the observed outcome (no ethylene burst), which was known before the protocol." |
| C2 | 5 C stress test: the model predicts a take-off | descriptive | "Outside the fitting domain; the model predicted a take-off at 5 C, which does not match the observed outcome (no ethylene burst), known before the protocol." |
| C3 | 5 C stress test not evaluable (no usable 5 C series, or no prediction possible) | none | "Stress test not evaluable: [reason]." |
| K1 | Colour | exploratory | "Exploratory, no claim" unless the protocol names a colour analysis and fixes its wording. |

Every scored or unscored cluster is reported with its reason. When a series is excluded by a rule, results with it
included are also reported. The Momotaro result is reported first and unchanged; any pooled cross-cultivar result
gets its own box and evidence grade.

## 6. Hypothesis

Written by the student, in their own words, in `momotaro_hypothesis_STUDENT.md` (see the top of this page). The AI
does not write or edit it.

## 7. What was already known when this page was written (prior exposure, Weston et al. 2019)

Known to this session from `research_notes/Next two tomato cultivars pipeline/third_cultivar_inventory.md` and
`reports/Next two tomato cultivars pipeline.md` (written by earlier AI research sessions from abstracts and search
summaries; no figure was read). The partly-exposed rule in section 4 is applied to each:

- **Korea (Choi & Bae 2007):** in all treated groups and the control, ethylene "rose sharply after 2 days". This
  describes the control's ethylene timing, so the cluster is **partly exposed** and cannot be a primary test.
- **Development cluster (NARO / Chiba / Iwate):** at 5 C there was no ethylene burst and no reddening; a sigmoid of
  a* against cumulative ethylene fitted well at 15 and 25 C (R^2 0.982 and 0.989); storage temperature changed the
  colour-to-cumulative-ethylene relationship (Suga 2014). Development data may be seen; recorded for completeness.
- **Hokkaido (Suparlan, Himoto & Itoh 2001):** a search summary said 15 C under 6 % O2 + 4 % CO2 was the best storage
  condition and ethylene was measured every 2 days over 12 days. "Best condition" weakly implies the air control did
  worse on quality; this was noted and judged to concern quality, not the direction, timing, size or shape of an
  air-control ethylene series, so the cluster is **not partly exposed**.
- **Okayama (Nakatsuka 1998):** ethylene rates by harvest stage (no storage time axis) in a free paper; not a time
  course, so not partly exposed for a time-course test. The Okayama group (Kubo) also appears in the Micro-Tom
  inventory (Tsukuba/Okayama); a lab in both arms is recorded and keeps both entries in any pooling.
- **Seoul Tech (Park, Kim & Shin 2016):** design facts only (breaker harvest, 20 C, 15 days); not partly exposed. As
  a breaker-start cluster it counts toward G only under the breaker rule in section 3.
- **Ailsa Craig results:** every Ailsa Craig development and test-A result is known to this session and shaped the
  pipeline: the SITAR-type curve beat the model on Ailsa Craig development data, and on test A the model had a better
  (lower) cold-start score than the functional mean curve (not the SITAR-type curve, which was not scored there) in
  both clusters, a hypothesis-generating result. They are not Momotaro data.
- **Not yet checked (Phase 1 does this):** whether any Momotaro series already appears in the project's older
  workbooks, catalogues or git history. Findings are appended here with a date.

## 8. What happens next

1. Approval of this page; its SHA-256 is recorded.
2. Phase 1: documented, metadata-only search and inventory. Possible test papers are handled only by a metadata
   subagent that reports design facts, never values or curve shapes.
3. The student writes the hypothesis before reading the Phase 1 inventory, and before the go/no-go check.
4. Phase 2: the protocol, then the go/no-go check. If it fails, the arm stops with outcome N1 and the honest options.
   An OSF deposit is offered at the protocol freeze.
