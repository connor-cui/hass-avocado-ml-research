# Momotaro arm, Phase 0: context of use and claim table

AI draft (Claude), 2026-12-08, revision 2. **Status: under review; not yet binding.** When approved, its SHA-256 is
recorded in `momotaro_protocol_hashes.md` before Phase 1 (the metadata-only data search) starts. After that, sections
1-5 change only through a logged deviation that the student approves.

This page was written **before the Phase 1 search** and before any Momotaro ethylene value was digitised or viewed by
this session. What was already known is listed in section 7. The final claim box copies the row of the outcome table
(section 5) that matches the result; it may not invent new wording.

The hypothesis is the student's own sentence and is kept in a separate file, `momotaro_hypothesis_STUDENT.md`, so
that the AI never edits it and this page's hash does not change when it is written. It must be written, and its hash
recorded, before the protocol is frozen (Phase 3) and before any Momotaro ethylene value is digitised.

## 1. The question

**Primary question.** For detached Momotaro tomatoes, does the transferred Gwanpua ethylene model (Gwanpua, Qian &
East 2018, Postharvest Biol Technol 136:12-22, doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1, 2, 4 and 11, the
climacteric fraction and internal ethylene, as in the Ailsa Craig work), calibrated on one development lab, forecast
the shape of a fruit's postharvest ethylene curve **from its start stage and storage temperature alone (cold start)**
in independent labs **better than a SITAR-type curve** given the same information?

Fixed here: cold start is the primary task; the SITAR-type size-and-shift curve is the primary comparator (it was the
strongest empirical cold forecaster on Ailsa Craig development data and is the comparator in the cross-cultivar
pooling draft, so choosing it works against the model); the development score is the test score; the decision rule
applies to external clusters only, with margins taken from the Ailsa Craig frozen margins (no Momotaro data used to
set them). Fixed later in the protocol (Phase 2), before any Momotaro ethylene value is seen: the exact score, the
comparator's settings and information rule, the margin, the interval, the parent parameter source and the
observation model for cumulative ethylene.

**Secondary questions** (reported beside the primary result, never in its place):

- **S1, temperature (this cultivar's special value).** Can the development lab's multi-temperature series (about
  12-25 C) estimate tomato's own climacteric activation energy (Ea_clim) instead of borrowing the avocado value, and
  does an external lab with two or more temperatures agree with it (agreement rule fixed in the protocol)?
- **S2, warm start.** Forecasting after the first two measurements are known, against the protocol's warm comparator.
- **S3, cold stress test.** At 5 C, below the claim domain: does the model predict that ripening does not take off?
  Outside the fitting domain and its outcome is already known (section 7), so descriptive only.
- **Colour** is recorded in the inventory and modelled only if the protocol names it as a secondary analysis.

## 2. Context of use

- **Use:** a research comparison of model structures, and one cultivar component of the cross-cultivar pooled
  analysis (`docs/cross_cultivar_pooling_protocol_DRAFT.md` in the main folder, written by the coordinating session,
  never by this arm).
- **Decisions it informs:** none outside research; not a storage, shipping or trade decision tool.
- **Cost of being wrong:** a misleading research claim, which is why every outcome's wording is fixed now.

## 3. Domain (where any claim applies)

| Item | Inside the claim domain | Outside (excluded, or descriptive only) |
|---|---|---|
| Fruit | Detached, untreated, wild-type fruit of the cultivar as defined in the protocol; the untreated control arm of a treatment study counts | Transgenic or mutant lines, treated arms (1-MCP, added ethylene, modified atmosphere, CO2, wounding), on-vine series, colour-only data |
| Cultivar | Fixed in the protocol on breeding / seed-source grounds before any test figure is seen: strict 'Momotaro', or a declared 'Momotaro'-series F1 cultivar group ('Momotaro York', 'Super Momotaro' and similar). The other definition is a named sensitivity | With the series definition primary, every claim says "Momotaro-series cultivar group", never "Momotaro" alone |
| Start stage (time origin) | Mature green (primary); breaker or later reported as its own group if present | Stage unknown: only under the protocol's rule |
| Temperature | Constant storage, 12-25 C | Below 12 C (for example 5 C) or above 25 C: descriptive only. Chilling then rewarming: excluded. No stated temperature: only under the protocol's temperature-grid robustness rule |
| Measurement | Ethylene production rate, or cumulative ethylene (the protocol picks the primary way to fit cumulative data and names the other as a sensitivity) | Internal ethylene only; a single time point |

## 4. External labs, go/no-go and the claim ceiling

- **Research-grade target:** at least 6, ideally 8, independent external lab clusters. **Momotaro alone cannot reach
  it.** The starting inventory has 1 confirmed cluster (NARO NFRI / Chiba / Iwate, planned as development) and at most
  1-3 possible external clusters that are not already exposed (Hokkaido; Okayama and Seoul Tech only if their cultivar
  is confirmed by metadata). Korea is partly exposed and cannot be a primary test (section 7).
- **G** = the number of **primary test clusters** on the protocol's fixed scoring date: independent clusters that
  qualify under the frozen protocol, are not partly exposed, and lie in the claim domain (or enter under the
  temperature-grid robustness rule).
- **Go/no-go (from the brief's Momotaro block; checked after Phase 2, by metadata only):** the arm goes ahead only if
  (1) the protocol's cultivar definition, fixed on breeding grounds before any test figure is seen, accepts the
  Momotaro-series rows; (2) the Hokkaido paper has an air-control series of at least 4 points; (3) Choi & Bae (Korea)
  has at least 4 points from mature green; and (4) at least one of Okayama or Seoul Tech is confirmed as a
  Momotaro-series test cluster, so that at least 2 primary test clusters exist. Otherwise the arm stops after Phase 2
  (outcome N1). One development cluster is allowed for this arm.
- **Development:** 1 cluster, **calibration only**: no leave-one-lab-out, no tuning, no development decision rule.
  Splits between experiments inside that lab are within-lab fit checks, never independent validation.
- **Ceiling by G:**

| G | Analysis | Evidence grade | Strongest wording allowed |
|---|---|---|---|
| 0 | Not evaluable | none | "Not tested externally." |
| 1-2 | **Descriptive only**: scored once, reported, no confirmatory verdict (smallest exact one-sided p: 0.5 at G = 1, 0.25 at G = 2) | hypothesis-generating | "In k of G independent labs, the model's score was better / worse than the comparator's." |
| 3-5 | Estimation only: each lab difference, the mean with the protocol's interval, a Bayesian summary | estimation, imprecise | "Consistent with an advantage" / "consistent with a disadvantage" / "inconclusive" |
| 6 or more (not expected) | Exact one-sided sign-flip test as fixed in the protocol | pre-specified external test | "Forecast cold-start shape better than the pre-specified comparator in a pre-specified external test of G labs" (only if the test passes) |

- **Never allowed, whatever happens:** "validated", "proven", "generalises", "works for Momotaro", "significant" or
  "confirmatory" (with G under 6), and "pre-registered" unless the protocol is deposited on an independent registry
  such as OSF (otherwise: "pre-specified, hash-frozen (private-repository timestamp)").
- **Activation energy (S1):** a single-lab estimate unless an external lab reproduces it by the protocol's rule; even
  then, "consistent with one external lab", not "validated".

## 5. Outcome table: every possible outcome and the wording it allows

"The model" = the transferred Gwanpua model as frozen in the protocol. "The comparator" = the protocol's primary cold
comparator (the SITAR-type curve). Per cluster, "better" or "worse" means the score differs by more than the
protocol's margin; otherwise "no clear difference". In each sentence k + m + n = G (better, worse, no clear
difference).

| # | Outcome | Evidence grade | Wording allowed (copied into the final claim box) |
|---|---|---|---|
| N1 | **No-go after Phase 2** | none | "The Momotaro arm stopped at its pre-specified go/no-go: only X independent lab clusters qualified, so no external test was possible. No model was fitted to Momotaro data and no Momotaro result exists." Then the options: (a) a single-lab calibration study labelled as such, (b) wait for more data, (c) drop the cultivar. The draft protocol and inventory are hashed and committed as they stand. |
| N2 | No-go, then the student chooses option (a) | calibration only | "Single-lab calibration study: how well the model can be fitted to one lab's Momotaro data. Calibration is not validation; nothing is claimed about other labs." Any activation energy: "a single-lab estimate". |
| D1 | Development calibration meets the protocol's acceptance checks | calibration only | "Within one lab (calibration, not validation), the model's score was [x] against the comparator's [y]." A result favouring the comparator does not stop the arm; the external test still goes ahead. |
| D2 | Calibration fails an acceptance check (a parameter at a bound, or not identifiable after the protocol's pre-specified fallback) | calibration only | "The model could not be calibrated on the development lab to the protocol's standard: [which check]. The pre-specified fallback [name] was used." The test uses the fallback; the claim names it. |
| T1 | G = 1-2, model better in every cluster | hypothesis-generating | "In a pre-specified, hash-frozen (private-repository timestamp), once-only external test on G independent lab clusters, the model's cold-start score was better than the comparator's in G of G. Descriptive only: with G clusters no significance claim is possible." |
| T2 | G = 1-2, mixed | hypothesis-generating | Same sentence with "better in k, worse in m, no clear difference in n, of G". |
| T3 | G = 1-2, model worse in every cluster | hypothesis-generating | Same sentence with "worse in G of G", plus: "On these labs, the transferred structure did not beat the empirical comparator." |
| T4 | G = 1-2, no clear difference in every cluster | hypothesis-generating | "In G of G independent labs the model and the comparator did not differ by more than the pre-specified margin. Descriptive only." |
| T5 | G = 3-5, the interval for the mean difference lies entirely on the model's side | estimation | "Consistent with an advantage of the model over the comparator (estimation only, G labs)." |
| T6 | G = 3-5, the interval lies entirely on the comparator's side | estimation | "Consistent with a disadvantage of the model (estimation only, G labs)." |
| T7 | G = 3-5, the interval includes no difference | estimation | "Inconclusive: compatible with an advantage, no difference or a disadvantage (G labs)." |
| T8 | G of 6 or more | pre-specified test | The section 4 wording only if the protocol's primary test passes; otherwise "not shown to be better than the comparator". |
| X1 | Not evaluable: no primary cluster on the scoring date, a scorer guard fails, or the frozen data cannot be read | none | "Not evaluable: [reason]." Sealed data are kept for a later analysis under the protocol's rule. |
| X2 | Scoring not allowed yet: the other arm has not frozen or stopped, or the frozen pooling protocol is missing or its hash does not match | none | "Not yet scored: [reason]." Nothing is scored until the condition is met. |
| P1 | A partly exposed cluster (for example Korea), if the protocol allows a labelled secondary test | none (secondary) | "Secondary, partly exposed (its qualitative outcome was known before the protocol was frozen), reported separately, not counted in any verdict." |
| W1 | Warm start (S2) | as T-rows, secondary | The matching T-row with "warm-start" and "secondary" added. |
| E1 | Ea_clim estimated with a finite interval, not at a bound, recovery bias reported | single-lab estimate | "Single-lab estimate of tomato Ea_clim: value (interval; recovery bias b), from one lab cluster." |
| E2 | Ea_clim not identifiable from the development lab | none | "One lab's data did not determine tomato's activation energy; the avocado value was kept." |
| E3 | An external lab agrees / disagrees with the Ea estimate by the protocol's rule | descriptive | "Consistent with one external lab" / "not reproduced in an external lab". |
| C1 | 5 C stress test | descriptive | "Outside the fitting domain; descriptive; the observed outcome (no ethylene burst) was known before the protocol." |

Every scored cluster is reported, whatever it shows. When a series is excluded by a rule, results with it included are
also reported. A verdict-type statement counts only if the primary and sensitivity sets agree; if they disagree, both
are reported and the claim says so. The Momotaro result is reported first and unchanged; any pooled cross-cultivar
result gets its own box and evidence grade.

## 6. Hypothesis

Written by the student, in their own words, in `momotaro_hypothesis_STUDENT.md` (see the top of this page). The AI
does not write or edit it.

## 7. What was already known when this page was written (prior exposure, Weston et al. 2019)

Known to this session from `research_notes/Next two tomato cultivars pipeline/third_cultivar_inventory.md` and
`reports/Next two tomato cultivars pipeline.md` (written by earlier AI research sessions from abstracts and search
summaries; no figure was read):

- **Korea (Choi & Bae 2007):** in all treated groups and the control, ethylene "rose sharply after 2 days". The
  qualitative outcome is known, so this cluster is partly exposed and cannot be a primary test.
- **Development cluster (NARO / Chiba / Iwate):** at 5 C there was no ethylene burst and no reddening; a sigmoid of
  a* against cumulative ethylene fitted well at 15 and 25 C (R^2 0.982 and 0.989); storage temperature changed the
  colour-to-cumulative-ethylene relationship (Suga 2014). Development data may be seen; recorded for completeness.
- **Hokkaido (Suparlan, Himoto & Itoh 2001):** a search summary said 15 C under 6 % O2 + 4 % CO2 was the best storage
  condition and ethylene was measured every 2 days over 12 days. This ranks the modified-atmosphere arms on quality;
  it says nothing about the shape of an air-control ethylene curve. The protocol decides by a stated rule whether it
  makes the cluster partly exposed.
- **Okayama (Nakatsuka 1998):** ethylene rates by harvest stage (no time axis) in a free paper. The Okayama group
  (Kubo) also appears in the Micro-Tom inventory (Tsukuba/Okayama); a lab in both arms is recorded and keeps both
  entries in any pooling.
- **Ailsa Craig results:** every Ailsa Craig development and test-A result is known to this session and shaped the
  pipeline (including that the SITAR-type curve beat the model on Ailsa Craig development data and that the model won
  the 2-cluster test A on cold start). They are not Momotaro data.
- **Not yet checked (Phase 1 does this):** whether any Momotaro series already appears in the project's older
  workbooks, catalogues or git history.

## 8. What happens next

1. Approval of this page; its SHA-256 is recorded.
2. Phase 1: documented, metadata-only search and inventory. Possible test papers are handled only by a metadata
   subagent that reports design facts, never values or curve shapes.
3. Phase 2: the protocol, including the cultivar definition, then the go/no-go check. If the go/no-go fails, the arm
   stops with outcome N1 and the honest options. The student's hypothesis must be written before the protocol is
   frozen; an OSF deposit is offered at the freeze.
