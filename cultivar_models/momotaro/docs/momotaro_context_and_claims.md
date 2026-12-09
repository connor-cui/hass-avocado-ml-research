# Momotaro arm, Phase 0: context of use and claim table

AI draft (Claude), 2026-12-08. **Status: waiting for the student's approval. Not yet binding.**
On approval, the student's hypothesis sentence (section 6) is added, the file's SHA-256 is recorded in
`momotaro_protocol_hashes.md`, and only then does Phase 1 (the metadata-only data search) start.

This page was written **before the Phase 1 search** and before any Momotaro ethylene value was digitised or viewed by
this session. What was already known when it was written is listed in section 7. Once approved, the outcome table
(section 5) is fixed: the final claim box copies the row that matches the result and may not invent new wording.

## 1. The question

**Primary question.** For detached Momotaro tomatoes, does the transferred Gwanpua ethylene model (Gwanpua, Qian &
East 2018, Postharvest Biol Technol 136:12-22, doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1, 2, 4 and 11, the
climacteric fraction and internal ethylene, as in the Ailsa Craig work), calibrated on one development lab, forecast
the shape of a fruit's postharvest ethylene curve **from its start stage and storage temperature alone (cold start)**
in independent labs **better than a SITAR-type curve** given the same information?

The exact score, comparator settings, margins and decision rule are fixed later in the protocol (Phase 2), before any
Momotaro ethylene value is seen. The intent fixed here: cold start is the primary task; the SITAR-type curve is the
primary comparator (the strongest empirical forecaster in the Ailsa Craig development data, and the comparator in the
cross-cultivar pooling draft); the development score equals the test score.

**Secondary questions** (reported, never a substitute for the primary result):

- **S1, temperature (this cultivar's special value).** Can the development lab's multi-temperature series (about
  12-25 C) estimate tomato's own climacteric activation energy (Ea_clim) instead of borrowing the avocado value, and
  does an external lab with two or more temperatures agree with it?
- **S2, warm start.** Forecasting after the first two measurements are known, against the protocol's warm comparator.
- **S3, cold stress test.** Below the claim domain (5 C): does the model predict that ripening does not take off? This
  is outside the fitting domain and its outcome is already known (section 7), so it is descriptive only.
- **Colour** is recorded in the inventory and modelled only if the protocol names it as a secondary analysis.

## 2. Context of use

- **What the result is used for:** a research comparison of model structures, and one cultivar component of the
  cross-cultivar pooled analysis (`docs/cross_cultivar_pooling_protocol_DRAFT.md` in the main folder, written by the
  coordinating session, not by this arm).
- **Decisions it informs:** none outside research. It is not a storage, shipping or trade decision tool.
- **Cost of being wrong:** a misleading research claim. That is why every outcome below has its wording fixed now.

## 3. Domain (where any claim applies)

| Item | Inside the claim domain | Outside (excluded, or descriptive only) |
|---|---|---|
| Fruit | Detached, untreated, wild-type fruit of the cultivar as defined in the protocol | Transgenic or mutant lines, treated arms (1-MCP, added ethylene, modified atmosphere, CO2, wounding), on-vine series, colour-only data |
| Cultivar definition | Fixed in the protocol on breeding / seed-source grounds before any test figure is seen: either strict 'Momotaro' or a declared 'Momotaro'-series F1 cultivar group ('Momotaro York', 'Super Momotaro' and similar). The other definition is a named sensitivity | If the series definition is primary, every claim says "Momotaro-series cultivar group", never just "Momotaro" |
| Start stage (time origin) | Mature green (primary); breaker or later reported as a separate group if present | Stage unknown: only under the protocol's rule |
| Temperature | Constant storage, about 12-25 C | Below 12 C (for example 5 C): stress test only. Chilling then rewarming: excluded. No stated temperature: only under the protocol's temperature-grid robustness rule |
| Measurement | Ethylene production rate, or cumulative ethylene (the protocol picks how cumulative data are fitted) | Internal ethylene only, single time points |

## 4. Target number of external labs, and the claim ceiling

- **Research-grade target:** at least 6, ideally 8, independent external lab clusters. **Momotaro cannot reach it.**
  The starting inventory has 1 confirmed cluster (NARO NFRI / Chiba / Iwate, planned as development) and 0-2 probable
  external clusters that are not already exposed (Hokkaido, plus Okayama or Seoul Tech if their cultivar is
  confirmed). Korea is partly exposed and cannot be a primary test (section 7).
- **Realistic expectation:** the go/no-go after Phase 2 is likely to stop this arm. If it passes, the external test
  will most likely have **G = 2** primary clusters.
- **Development:** 1 cluster, used for **calibration only**: no leave-one-lab-out, no tuning, no development
  decision rule. Splits between experiments inside that lab are within-lab fit checks, never independent validation.
- **Ceiling by number of primary test clusters G on the fixed scoring date:**

| G | Analysis | Strongest wording allowed |
|---|---|---|
| 0 | Not evaluable | "Not tested externally." |
| 1-2 | **Descriptive only**: scored once, reported, no confirmatory verdict (the smallest possible exact one-sided p is 0.5 at G = 1 and 0.25 at G = 2) | "In k of G independent labs, the model's score was better / worse than the comparator's." |
| 3-5 | Estimation only: every lab difference, the mean with its interval, a Bayesian summary | "Consistent with an advantage" / "consistent with a disadvantage" / "inconclusive" |
| 6 or more (not expected) | Exact one-sided sign-flip test, as fixed in the protocol | "Forecast cold-start shape better than the pre-specified comparator in a pre-specified external test of G labs" |

- **Never allowed, whatever happens:** "validated", "proven", "generalises", "works for Momotaro", "significant"
  (with G under 6), "confirmatory" (with G under 6), "pre-registered" (unless the protocol is deposited on an
  independent registry such as OSF; otherwise "pre-specified, hash-frozen (private-repository timestamp)").
- **Activation energy (S1):** a single-lab estimate unless an external lab reproduces it, with "reproduces" defined
  in the protocol before any test value is seen. Even then: "consistent with one external lab", not "validated".

## 5. Outcome table: every possible outcome and the wording it allows

"The model" = the transferred Gwanpua model as frozen in the protocol. "The comparator" = the protocol's primary cold
comparator (the SITAR-type curve). "Better" = lower score by more than the protocol's margin; "no clear difference" =
within the margin.

| # | Outcome | Wording allowed (copied into the final claim box) |
|---|---|---|
| N1 | **No-go after Phase 2** (fewer qualifying clusters than the go/no-go requires) | "The Momotaro arm stopped at its pre-specified go/no-go: only X independent lab clusters qualified, so no external test was possible. No model was fitted to Momotaro data and no Momotaro result exists." Then the options: (a) a single-lab calibration study labelled as such, (b) wait for more data, (c) drop the cultivar. |
| N2 | No-go, then the student chooses option (a) | "Single-lab calibration study: how well the model can be fitted to one lab's Momotaro data. Calibration is not validation; nothing is claimed about other labs." Any activation energy is "a single-lab estimate". |
| D1 | Development calibration, any result | "Within one lab (calibration, not validation), the model fitted with [error] against the comparator's [error]." A development result that favours the comparator does not stop the arm; it is reported and the external test goes ahead. |
| T1 | G = 1-2, model better in every cluster | "In a pre-specified, hash-frozen (private-repository timestamp), once-only external test on G independent lab clusters, the model's cold-start score was better than the comparator's in G of G. Descriptive only: with G clusters no significance claim is possible." |
| T2 | G = 1-2, mixed | Same sentence with "better in k of G, worse in m of G". |
| T3 | G = 1-2, model worse in every cluster | Same sentence with "worse in G of G". "On these labs, the transferred structure did not beat the empirical comparator." |
| T4 | G = 1-2, no clear difference in every cluster | "In G of G independent labs the model and the comparator did not differ by more than the pre-specified margin. Descriptive only." |
| T5 | G = 3-5, interval for the mean difference entirely favours the model | "Consistent with an advantage of the model over the comparator (estimation only, G labs)." |
| T6 | G = 3-5, interval entirely favours the comparator | "Consistent with a disadvantage of the model (estimation only, G labs)." |
| T7 | G = 3-5, interval includes no difference | "Inconclusive: the data are compatible with an advantage, no difference or a disadvantage (G labs)." |
| T8 | G of 6 or more | The test-B style wording in section 4, only if the protocol's primary test passes; otherwise "not shown to be better". |
| X1 | Not evaluable (fewer than 1 primary cluster on the scoring date, a scorer guard fails, or the frozen data cannot be read) | "Not evaluable: [reason]." The sealed data are kept for a later analysis under the protocol's rule. |
| P1 | Partly exposed cluster (for example Korea), if the protocol allows a labelled secondary test | Always "secondary, partly exposed (its qualitative outcome was known before the protocol was frozen), reported separately, not counted in any verdict." |
| W1 | Warm start (S2) | The same T-rows with "warm-start" and "secondary" added. |
| E1 | Ea_clim estimated with a finite interval, not at a bound, recovery bias reported | "Single-lab estimate of tomato Ea_clim: value (interval), from one lab cluster." |
| E2 | Ea_clim not identifiable from the development lab | "One lab's data did not determine tomato's activation energy; the avocado value was kept." |
| E3 | An external lab agrees / disagrees with the Ea estimate by the protocol's rule | "Consistent with one external lab" / "not reproduced in an external lab". |
| C1 | 5 C stress test | "Outside the fitting domain; descriptive; the outcome (no ethylene burst) was known before the protocol." |

Every scored cluster is reported, whatever it shows. Results with an excluded series included are also reported. The
Momotaro result is reported first and unchanged; any pooled cross-cultivar result gets its own box.

## 6. Hypothesis (the student writes this, in their own words)

> _[Student: write one sentence here. It should name what is being compared (the model and the comparator), on which
> fruit and labs, with which kind of forecast, and which direction you expect. It must be possible for the result to
> prove it wrong. Then, in a second sentence, say what you would conclude if it turns out wrong.]_

The AI has not written this sentence and will not edit it.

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
  condition and ethylene was measured every 2 days over 12 days. This is a quality ranking of the modified-atmosphere
  arms, not the shape of an air-control ethylene curve; the protocol decides by a stated rule whether it makes the
  cluster partly exposed.
- **Okayama (Nakatsuka 1998):** ethylene rates by harvest stage (no time axis) in a free paper.
- **Ailsa Craig results:** every Ailsa Craig development and test-A result (including that the SITAR-type curve beat
  the model on Ailsa Craig development data, and that the model won the 2-cluster test A on cold start) is known to
  this session and shaped the pipeline. They are not Momotaro data.
- Not yet checked (Phase 1 does this): whether any Momotaro series already appears in the project's older workbooks,
  catalogues or git history.

## 8. What happens next

1. The student writes section 6 and approves this page. The SHA-256 is recorded; nothing in sections 1-5 changes
   after that without a logged, approved deviation.
2. Phase 1: documented, metadata-only search and inventory. Possible test papers are handled only by a metadata
   subagent that reports design facts, never values or curve shapes.
3. Phase 2: the protocol (including the cultivar definition and the go/no-go check). The go/no-go is expected to bind
   there; if it does, the arm stops with outcome N1 and the honest options.
