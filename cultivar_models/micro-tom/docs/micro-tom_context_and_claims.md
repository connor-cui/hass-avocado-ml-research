# Micro-Tom arm: context of use and claim page (Phase 0)

**Status: DRAFT, awaiting the student's approval.** AI-drafted (Claude, 2026-12-08) from the session brief v3
(`docs/cultivar_session_brief.md`, tag `cultivar-pipeline-v1`), the report `reports/Next two tomato cultivars pipeline.md`
and its notes. It binds nothing until the student approves it in chat. Its SHA-256 is then recorded in
`micro-tom_protocol_hashes.md` before Phase 1 (the inventory) starts. After approval, the file is changed only by a
dated, logged addendum (`micro-tom_deviations_log.md`); the approved bytes stay identifiable by their hash.

This page is written **before** the documented data search and before any Micro-Tom ethylene value has been digitised
or viewed in this arm. What was already known when it was written is listed in section 6.

## 1. The question

Can the Gwanpua, Qian & East (2018) avocado ethylene model structure (doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1,
2, 4 and 11: climacteric fraction and internal ethylene), with only its fruit-specific parameters refitted for
Micro-Tom, forecast the **shape of the postharvest ethylene curve** of detached wild-type Micro-Tom fruit **in labs it
never saw**, better than the strongest standard empirical curve model (a SITAR-type size-and-shift curve; Cole,
Donaldson & Ben-Shlomo 2010, doi:10.1093/ije/dyq115) given the same information?

The target is **ethylene only**, as for Ailsa Craig. Colour is recorded in the inventory and modelled only if the
protocol names it as a secondary analysis.

**Hypothesis (the student writes this sentence, in their own words):**

> _(to be written by the student; one falsifiable sentence naming what is compared, on which labs, and what result
> would count against it)_

## 2. What the answer is used for (context of use)

- **Use:** a research comparison of model structures: does a structure built for avocado carry across to a second
  tomato cultivar? Not a storage or trade decision tool.
- **Influence on any decision:** none outside the project. The result is one input to the cross-cultivar pooled
  analysis (`docs/cross_cultivar_pooling_protocol_DRAFT.md`, written and frozen by the coordinating session), which has
  its own claim box.
- **Cost of being wrong:** a misleading research claim. That is why section 5 fixes the wording for every outcome now.

## 3. Domain (where any claim applies)

| Dimension | Primary domain | Secondary / outside |
|---|---|---|
| Fruit | Detached, wild-type, untreated (or mock/water/buffer control) Micro-Tom fruit; cultivar confirmed under the protocol's definition | Transgenic lines, treated fruit, on-vine stage series (each point a different fruit picked on the plant) |
| Start stage at time 0 | Mature green (MG) | Breaker-start or stage-axis series, handled by a rule in the protocol |
| Temperature | Constant storage at a **stated** 20-26 C (the stated temperatures of the known candidate series) | 12.5 C (UC Davis arm): a temperature-extrapolation check, partly exposed, secondary. "Room temperature"/unstated: only under the protocol's temperature-grid robustness rule. Chilling or step-temperature arms (5 C, 2.5 C, 5 then 20 C): excluded |
| Output | Ethylene production rate over storage time | Colour (CIELAB hue or a*), cumulative ethylene: not modelled unless the protocol names them |

The model's temperature terms are borrowed (avocado or Ailsa Craig refit, chosen in the protocol), so any claim
outside 20-26 C is labelled an extrapolation.

## 4. Target number of external labs and the claim ceiling

- **Target:** at least 6 independent external lab clusters (the level at which an exact sign-flip test can reach
  p < 0.05; smallest attainable p = 2^-G), ideally 8.
- **Realistic for Micro-Tom alone:** 2 to 4. The starting inventory suggests UC Davis and Akdeniz as clean test
  clusters (G = 2); ARO Volcani and Pisa (temperature unstated) could raise this to G = 4 only if the protocol admits
  them, by rule, before the freeze.
- **Claim ceiling for this arm on its own: descriptive or estimation only, never a significance claim.**
  - G = 2: smallest attainable exact one-sided p = 0.25. G = 3: 0.125. G = 4: 0.0625. G = 5: 0.031 (still reported as
    estimation, as in the Ailsa Craig test-B draft).
  - **With fewer than 3 test clusters on the scoring date the result is descriptive only**: scored once, every lab
    reported, no confirmatory verdict. This is the expected case (G = 2) unless the protocol admits Volcani and Pisa.
- Stronger inference can come only from the pre-declared cross-cultivar pooled analysis, which has its own claim box
  and evidence grade; this arm does not make that claim.

## 5. Every outcome and the wording it allows

Definitions (exact scores, comparator, margins and decision rule are fixed in the protocol, Phase 2, before any value
is seen; this table fixes only the wording):

- **Win (per lab):** the transferred model's primary score is better than the primary comparator's by the protocol's
  margin. **Loss:** the comparator is better by the margin. **Tie/null:** neither.
- A lab where the mechanistic model gives no forecast (fit failure, parameter at a bound that the protocol says
  invalidates it) counts as a **loss** for the model. A lab where the comparator cannot be fitted uses the protocol's
  named fallback comparator, and this is reported.
- **Not evaluable:** a test cluster whose data fail the protocol's digitisation or eligibility rules (decided on
  design facts and digitisation agreement, never on fit) does not count; it is listed with the reason.

### 5a. External test (scored once, on the protocol's fixed date)

| Outcome | Allowed wording | Not allowed |
|---|---|---|
| **G < 3, model better in every test lab** | "In a pre-specified, hash-frozen (private-repository timestamp), once-only external test on G independent labs, the transferred model had lower [score] than the pre-specified comparator in all G labs. With G labs this is descriptive; no significance test is possible (smallest attainable p = 2^-G)." | "outperforms", "validated", "generalises to Micro-Tom", "significant", "confirms" |
| **G < 3, mixed** | "The transferred model was better in k of G labs and worse in G - k; descriptive only." | Any summary direction |
| **G < 3, model worse in every test lab** | "In all G held-out labs the pre-specified comparator had lower [score] than the transferred model; descriptive only." | Explaining it away; dropping a lab; re-scoring with another metric |
| **G = 3-5, model better on average** | "Across G independent held-out labs, the mean difference was [d] (95 % t interval [a, b]); the result is consistent with an advantage of the transferred model, but G labs are too few for a decisive test." Bayesian summary reported beside it | "significant", "shown", "proven" |
| **G = 3-5, null or interval spanning zero** | "Not shown to differ from the comparator; with G labs, differences smaller than about [detectable effect] cannot be detected." | "No difference exists" |
| **G = 3-5, comparator better on average** | "Not consistent with an advantage of the transferred model; the comparator was better on average ([d], [a, b])." | — |
| **G >= 6 (not expected for this arm alone), primary test passes** | "The transferred model forecast [task] better than the pre-specified comparator in a pre-specified, hash-frozen external test of G labs (exact sign-flip p = [p])." | "the mechanism is validated", "proven", "works for tomato" |
| **No-go at Phase 2** (fewer than 3 qualifying clusters, or fewer than 2 development or 2 test clusters under the split rule) | "Micro-Tom could not be evaluated under the pre-specified rules: [counts]. Options: a single-lab calibration study labelled as such, waiting for more data, or dropping the cultivar." The draft protocol and inventory are hashed and committed as they stand | Re-planning the split around data seen since |
| **Scoring date reached with 0 evaluable test clusters** | "Not evaluable: no test cluster met the pre-specified data rules on [date]." | — |

Every outcome is reported with **every lab's difference**, both sensitivity sets named in the protocol, and the
development result, whatever they show. A verdict counts only if it is the same in the primary and sensitivity sets;
otherwise the wording is "depends on [named choice]".

### 5b. Development (leave-one-lab-out on development labs, already-seen data)

| Outcome | Allowed wording |
|---|---|
| Model meets the protocol's development decision rule | "Exploratory, development only: on leave-one-lab-out over [n] development labs (data already seen in earlier project work), the transferred model met the pre-specified decision rule against [comparator]." |
| Comparator better, or rule not met | "On development, the transferred model was not shown to help." **The arm continues to the external test anyway, with this page's wording** (as the brief requires). |
| Fewer than 4 development clusters | Fixed priors, no tuning, no inner cross-validation; any development result is "exploratory, [n]-lab". |

### 5c. Secondary results (never part of the verdict)

| Result | Allowed wording |
|---|---|
| UC Davis 12.5 C arm | "Partly exposed: the source paper reports no obvious climacteric peak at 12.5 C, and this was known before the test. The frozen model [did / did not] reproduce a peak-free curve at 12.5 C." Never called a confirmed prediction |
| Volcani and Pisa, if not admitted to the test by the protocol | "Secondary robustness check under an assumed temperature grid; reported separately, not counted." |
| Anything after scoring | "POST HOC; verdict unchanged." |
| Parameter values | "Conditional on the transferred terms (activation energies, kdiff, lab-scale convention); identifiable combinations only (theta = kdiff Km/Vmax, kclim at 25 C, take-off threshold f*)." |

### 5d. Never claimed by this arm

That the model generalises to all tomatoes or to other cultivars; that it is significantly better from this arm alone;
that Micro-Tom parameters describe wild-type tomato (Micro-Tom carries the dwarf brassinosteroid mutation, a reason to
refit, not transfer, the climacteric-trigger terms); that the result was "pre-registered" (say "pre-specified,
hash-frozen (private-repository timestamp)" unless the protocol is deposited on an independent registry).

## 6. What was already known when this page was written (prior exposure)

Listed so the protocol can classify every series (Weston et al. 2019, doi:10.1177/2515245919848684). Full
per-series audit in Phase 1.

- Mitalo et al. 2023 (Tsukuba/Okayama) and Tobaruela et al. 2021 Fig 1C (USP) are in the old integrated cherry-tomato
  workbook, so **USP and Tsukuba are development-only**.
- The inventory note states that the **UC Davis 12.5 C fruit showed no obvious climacteric peak** over 14 days, so
  that arm is partly exposed and cannot be a primary test.
- The inventory note states rough peak timings for two development series (Hao 2015 about day 5 after MG; Mitalo about
  day 14 at 20 C). Development only, so no test exposure.
- The Ailsa Craig test-B draft lists Micro-Tom as a comparable-cultivar arm; whether any Micro-Tom series was digitised
  during Ailsa Craig work is checked in Phase 1.
- **Open cluster question found while writing this page** (author lists from Crossref only, no values): Su et al. 2015
  (Toulouse, doi:10.1186/s12870-015-0495-4) has one USP author, E. Purgatto, who is also a senior author of the USP
  papers. The brief's rule merges clusters on a shared PI or institute, or at least 2 shared authors. Whether one
  shared senior author merges Toulouse into USP must be fixed **by a written rule in the protocol** before any
  Micro-Tom value is viewed. If merged, development has 2 clusters (USP+Toulouse, Tsukuba); the go/no-go counts still
  hold on the starting inventory (4 qualifying clusters).
- Mitalo 2023 co-author Y. Kubo (Okayama) also appears on an Okayama lead in the Momotaro inventory: a cross-cultivar
  lab, to be recorded.

## 7. Evidence grades used in every later file

**D** descriptive; **E** exploratory (chosen after seeing development results); **P** pre-specified, hash-frozen,
once-only external test (private-repository timestamp); **PH** post hoc (logged before running, never re-scores the
verdict).
