# Micro-Tom arm: context of use and claim page (Phase 0)

**Version v2.1, 2026-12-08. Submitted for approval.** AI-drafted (Claude) from the session brief v3
(`docs/cultivar_session_brief.md`, tag `cultivar-pipeline-v1`), the report `reports/Next two tomato cultivars
pipeline.md` and its notes. v1 (commit d6b559e) was reviewed by two independent AI reviewers (methods/statistics; cold
read); v2 (3d6f4b0) applied their findings and both re-checked it; v2.1 applies their re-check (see
`micro-tom_deviations_log.md`). Whether this version is approved is recorded **only** in `micro-tom_protocol_hashes.md`
(with its SHA-256), so approving it does not change these bytes. After approval this file changes only by a dated,
logged addendum.

Written **before** the documented data search. No Micro-Tom ethylene curve has been viewed or digitised in this arm.
Some statements about candidate papers (including two rough peak days for development series and one qualitative test
outcome) were already known; they are all listed in section 7.

## 0. In plain words

We take the avocado ethylene model, refit only its fruit-specific numbers on a few Micro-Tom labs, and ask whether it
predicts the ethylene curve of Micro-Tom fruit from **other labs it never saw** better than a standard curve-fitting
method given the same information. Only about 2 such outside labs are expected, so the result will be a careful
description, not a statistical proof. The table in section 6 fixes, now, the words we are allowed to use for every
possible result.

Glossary: **lab cluster** = one independent research group (papers sharing a PI or institute count as one); **G** =
number of external (test) lab clusters; **cold start** = forecast from harvest stage and storage temperature alone;
**SITAR-type curve** = a standard empirical model in which every curve has the same shape, shifted in time and size
(Cole, Donaldson & Ben-Shlomo 2010, doi:10.1093/ije/dyq115); **sign-flip test** = exact test that keeps the size of
each lab's difference d_j but treats its sign (+ or -) as a coin toss, and asks how often the mean difference would be
this favourable by chance (it uses the sizes, so it is not a simple count of wins); **e-value** = a betting score of evidence that stays
valid when labs are added later; **theta, f\*** = the model's identifiable combinations (Phase 5); **prior exposure**
= knowing something about data before the rules for it are fixed (Weston et al. 2019, doi:10.1177/2515245919848684).

## 1. The question

Can the ethylene part of the Gwanpua, Qian & East (2018) avocado model (doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1,
2, 4 and Arrhenius Eq. 11: climacteric fraction and internal ethylene, with the measured production rate computed from
internal ethylene by the diffusion-efflux term, as in `model/ailsa_craig/simulate_ac.py`), refitted for Micro-Tom only
in its fruit-specific parameters, **forecast the shape of the postharvest ethylene production curve of detached
Micro-Tom fruit in external labs it never saw, from harvest stage and storage temperature alone (cold start), better
than the pre-specified SITAR-type curve given the same information?**

- **Why only these equations:** the target is ethylene only, as for Ailsa Craig. The enzyme and hue states (and Eq. 3)
  belong to the colour half and are not used; this is a choice of output, not a change to the model's architecture.
- **The task (primary): cold start.** For each test series, every model receives the harvest (start) stage and the
  storage temperature, and nothing measured in that test lab. The whole rate-versus-time curve is forecast, then
  scored. No test-lab measurement enters any fit before scoring.
- **The score (primary): scale-free curve shape.** Each series' mean log level is removed before scoring (as in the
  Ailsa Craig shape score), so per-lab units and fresh- versus dry-weight basis cannot affect the primary score. The
  exact formula is fixed in the protocol (Phase 2) and is also the development score.
- **The comparator (primary): the SITAR-type curve,** adapted to peaked curves (a common curve on the log scale,
  shifted in time and size), fitted on development labs only. **Equal information:** its time axis is converted to
  25 C-equivalent days with the same borrowed Arrhenius temperature term that the mechanistic model uses, and at
  forecast time its shift and size come from the development labs' MG series (the same start-stage information the
  mechanistic model gets), with no test-lab data. The naive (flat) curve and a peak-aligned mean curve are reported
  beside it, never as the verdict comparator.
- **Secondary task (only if the protocol includes it):** warm start (first two points of a series known), tested only
  after the primary hypothesis passes (fixed sequence), against a comparator and margin named in the protocol.
- **What a win can be credited to:** the **transferred model package**: the structure plus its borrowed terms
  (activation energies, kdiff), its parent parameters (Ailsa Craig refit or avocado, chosen in the protocol), its
  start-stage rule and its scale handling. A win does not isolate the climacteric mechanism. How much a result leans
  on borrowed terms is shown descriptively by the pre-specified parent-source (Ailsa Craig vs avocado) and kdiff
  (10/15/25 d-1) sensitivities. (A "no stage information" contrast, used for Ailsa Craig, is not used: every primary
  series starts at MG, so removing stage information would change neither forecast.)

**Hypothesis (written by the student, in the student's own words):**

> _(to be written by the student; one falsifiable sentence naming what is compared, on which labs, and what result
> would count against it.)_

Rules for adding it (because it must be in the student's own words, it may follow this page's approval): it is added
by a dated addendum, hashed in `micro-tom_protocol_hashes.md` beside the approved hash of this page, **before the
protocol is frozen and before any Micro-Tom value is digitised**; the addendum may only add the sentence; if the
sentence conflicts with sections 1-6, sections 1-6 govern and the conflict is logged. The student is asked to write
it as soon as possible, ideally before Phase 1 ends.

## 2. What the answer is used for (context of use)

- **Use:** a research comparison of model packages: does a package built on an avocado structure, refitted once,
  carry across to a second tomato cultivar? Not a storage or trade decision tool.
- **Influence on any decision:** none outside the project. The result is one input to the cross-cultivar pooled
  analysis (`docs/cross_cultivar_pooling_protocol_DRAFT.md`, frozen by the coordinating session), which has its own
  claim box. A useful answer either way: a loss maps where the transfer breaks.
- **Cost of being wrong:** a misleading research claim, so section 6 fixes the wording for every outcome now.

## 3. Domain (where any claim applies)

| Dimension | Primary domain | Labelled, or outside |
|---|---|---|
| Fruit | Detached, non-transgenic Micro-Tom fruit, cultivar confirmed under the protocol's definition, untreated. Eligible controls: untreated air controls, including the 21 % O2 control arm of a controlled-atmosphere experiment and the untreated arm of a 1-MCP experiment | Mock-, water- or buffer-injected controls are eligible but quality-labelled (possible wound ethylene), with a named sensitivity set that leaves them out. Transgenic lines, treated fruit and on-vine stage series are outside |
| Start stage | Mature green (MG), using each paper's own MG definition (a*/b* ratio, days after anthesis or visual); harvest-maturity spread is a known source of between-lab timing differences | Breaker-start or stage-axis series: handled by a rule in the protocol |
| Temperature | Constant **storage** temperature, stated, 20-26 C (the assay temperature does not define the domain) | 12.5 C (UC Davis): an extrapolation check, partly exposed, secondary; 12.5 C is close to the chilling range commonly cited for MG tomato (source to be verified in Phase 2), so a missing peak may reflect chilling physiology, not only slower rates. Unstated ("room temperature"): only under the protocol's temperature-grid robustness rule. Chilling or step-temperature arms (5 C, 2.5 C, 5 then 20 C): excluded |
| Output | Ethylene production rate over storage time | Colour and cumulative ethylene: not modelled unless the protocol names them |

The model's temperature terms are borrowed, so any result outside 20-26 C is labelled an extrapolation.

## 4. Target number of external labs and the claim ceiling (one-sided tests throughout)

- **Target: at least 6 external lab clusters, ideally 8.** Reasons: it is the project's decision threshold (Ailsa
  Craig test-B draft); power of the exact sign-flip test at one-sided alpha 0.05 is 0.64 at G = 6 and 0.79 at G = 8 for
  an effect of 1 between-lab SD; and G = 6 leaves room for one non-win. (A p below 0.05 first becomes attainable at
  G = 5, and only if every lab is a win: smallest attainable one-sided p = 2^-G, so 0.25 at G = 2, 0.125 at G = 3,
  0.0625 at G = 4, 0.031 at G = 5.)
- **Realistic for Micro-Tom alone: 2 to 4.** The starting inventory suggests UC Davis and Akdeniz as clean test
  clusters (G = 2). ARO Volcani and Pisa (temperature unstated; Volcani's genetic background unconfirmed) could raise
  this to 4 only if the protocol admits them, by rule, before the freeze.
- **Claim ceiling.** For the expected G <= 5: description (G < 3) or estimation (G = 3-5), never a significance claim.
  If G >= 6 on the scoring date, the G >= 6 rows of section 6 apply. **With fewer than 3 test clusters on the scoring
  date the result is descriptive only** (scored once, every lab reported, no confirmatory verdict). The brief governs
  here; the research notes and the Ailsa Craig test-B draft call this case "not evaluable".
- Stronger inference can come only from the pre-declared cross-cultivar pooled analysis, which this arm does not
  claim.

## 5. Definitions used by the outcome table (exact numbers fixed in the protocol)

- **Lab difference** d_j = (model score) - (comparator score) for lab j, the mean over the lab's series; lower scores
  are better, so d_j < 0 favours the model.
- **Per-lab category:** win if d_j < -margin; loss if d_j > +margin; tie otherwise. The margin is fixed in the
  protocol from development data only. A lab whose sign changes anywhere on the temperature grid (unstated
  temperatures) counts as a tie, as in the Ailsa Craig rule.
- **Model failure:** if the mechanistic model gives no forecast for a lab (fit failure, or a parameter at a bound the
  protocol says invalidates the fit), the lab's category is a **loss**, whatever its substitute value. A substitute
  d_j, fixed in the protocol and never favourable to the model (for example, the model is given the worse of the naive
  and comparator scores), is used only in the mean, the interval and the sign-flip test. Results are reported with and
  without that lab. If the comparator cannot be fitted, the protocol's named fallback comparator is used and reported.
- **Transfer failure at Phase 5** (the whole model cannot be fitted identifiably on development data): the primary
  result is a **loss in every test lab** under the rule above. The protocol's pre-specified fallback package (for
  example, parent parameters as fixed priors) is scored as a labelled secondary result, and its wording names the
  fallback package.
- **Not evaluable:** a test cluster is not evaluable **only** for design or eligibility facts (for example, the fruit
  turn out to be treated, or no figure or data can be obtained), never for fit, residuals, unit plausibility or
  digitisation disagreement. Disagreement between digitisation passes goes to a further re-digitisation pass, then to
  a quality label, weight and named sensitivity set, never to exclusion. The list of evaluable clusters, and so G, is
  committed before the scoring run. Where values exist for an excluded cluster, results with it included are also
  reported.
- **Verdict sets:** the protocol lists, before the freeze, exactly which sensitivity sets must agree with the primary
  set (from the brief's families: temperature grid, digitisation 0/1/2 x sd_dig, kdiff 10/15/25, parent source,
  Student-t likelihood). "Agree" means the same row of section 6 and the same per-lab categories. If they disagree, the
  wording is "depends on [named choice]", with both results shown.
- **Interval:** a 90 % two-sided t interval for the mean of d_j (df = G - 1), matching one-sided alpha 0.05. The
  smallest effect detectable with 80 % power at the realised G is computed from the development between-lab SD, as
  the protocol fixes.
- **E-value:** E = product over test clusters of (1 + 0.5 s_j), s_j = +1 win, -1 loss, 0 tie; reported with every
  test. Its largest possible value is 1.5^G (2.25 at G = 2, 5.06 at G = 4), far below the 20 that corresponds to the
  0.05 level, so it is never a claim on its own.
- **Author-supplied data** (for example Akdeniz, "available on request"): whether such data or the digitised figure
  is primary is fixed in the protocol before any request is drafted; requests stay drafts until the student approves.

## 6. Every outcome and the wording it allows

### 6a. External test, primary hypothesis (cold start), scored once on the protocol's fixed date

| Outcome | Allowed wording | Not allowed |
|---|---|---|
| **G = 1** | "In the single external lab, the transferred model package had [win/tie/loss] against the pre-specified comparator (d = [value]). One lab; descriptive only." | Any general direction |
| **G = 2: wins in every lab** | "In a pre-specified, hash-frozen (private-repository timestamp), once-only external test on 2 independent labs, the transferred model package won in both against the pre-specified comparator (d = [values]). With 2 labs no outcome can reach p < 0.05 (smallest attainable p = 0.25); descriptive only." | "outperforms", "validated", "generalises", "significant", "confirms" |
| **G = 2: any other mix** | "[k] wins, [m] ties, [l] losses against the pre-specified comparator (d = [values]); descriptive only." | Any summary direction |
| **G = 2: losses in every lab** | "In both external labs the pre-specified comparator beat the transferred model package (d = [values]); descriptive only." | Explaining it away; dropping a lab; re-scoring with another metric |
| **G = 3-5: 90 % interval entirely below 0** | "Across G independent external labs, the mean difference was [d] (90 % interval [a, b]); [k] wins, [m] ties, [l] losses. This is consistent with an advantage of the transferred model package, but G labs are too few for a decisive test." | "significant", "shown", "proven" |
| **G = 3-5: 90 % interval includes 0** | "Not shown to differ from the comparator (mean [d], favouring [model/comparator]; 90 % interval [a, b]); with G labs, differences smaller than about [detectable effect] cannot be detected." | "No difference exists"; "trend towards" |
| **G = 3-5: 90 % interval entirely above 0** | "The comparator was better on average (mean [d], 90 % interval [a, b]); not consistent with an advantage of the transferred model package." | — |
| **G >= 6: sign-flip test passes (one-sided p <= 0.05)** | "The transferred model package forecast cold-start curve shape better than the pre-specified comparator in a pre-specified, hash-frozen external test of G labs (exact sign-flip p = [p])." | "the mechanism is validated", "proven", "works for tomato" |
| **G >= 6: test fails, mean favours the model** | "Not shown to be better than the comparator (exact sign-flip p = [p]; mean [d], 90 % interval [a, b])." | "nearly significant", "trend" |
| **G >= 6: comparator better on average** | "The comparator was better on average in a pre-specified external test of G labs (mean [d], 90 % interval [a, b])." | — |

For G = 3-5 a Bayesian normal-normal summary (prior fixed in the protocol) is reported in every row with fixed wording
("posterior probability that the model package is better on average: [P]") and never changes which row applies. For
G = 0, see 6c.

### 6b. Secondary hypothesis (warm start), only if the protocol includes it

| Outcome | Allowed wording |
|---|---|
| Primary hypothesis did not pass (including every G < 6 case) | "Warm start: not tested in the fixed sequence; reported descriptively ([counts], d = [values])." |
| Primary passed; warm non-inferiority passes | "The transferred model package was not worse than [comparator] by more than the pre-specified margin [D] (p = [p])." |
| Primary passed; warm non-inferiority fails | "Warm start: non-inferiority to [comparator] not shown (p = [p])." |

### 6c. Outcomes that stop or limit the arm

| Outcome | Allowed wording |
|---|---|
| **No-go at Phase 2** (fewer than 3 qualifying clusters, or fewer than 2 development or 2 test clusters under the split rule) | "Micro-Tom could not be evaluated under the pre-specified rules: [counts]. Options: a single-lab calibration study labelled as such, waiting for more data, or dropping the cultivar." The draft protocol and inventory are hashed and committed as they stand; no re-planning around data seen since |
| **No identifiable transfer at Phase 5** (no fit without a parameter at a bound, or no identifiable fit on development data) | "Under the pre-specified parameterisation the model could not be transferred to Micro-Tom development data: [reason]. Primary result: a loss in every external lab." The fallback package is scored as a labelled secondary: "The pre-specified fallback package ([name]) had [result]; secondary, not the transferred model" |
| **G = 0 on the scoring date** | "Not evaluable: no test cluster met the pre-specified design rules on [date]." |
| **Arm stopped before scoring** (pooling protocol not frozen, the other arm's freeze never confirmed, or the student stops it) | "Not scored; no external result exists. Development results only, labelled exploratory." |

### 6d. Development (leave-one-lab-out on development labs, some already seen in earlier project work)

| Outcome | Allowed wording |
|---|---|
| Model meets the protocol's development decision rule in the primary and verdict sets | "Exploratory, development only: on leave-one-lab-out over [n] development labs, the transferred model package met the pre-specified decision rule against [comparator]." |
| Rule not met, or comparator better | "On development, the transferred model package was not shown to help." **The arm continues to the external test anyway, with this page's wording** (brief, Phase 7) |
| Fewer than 4 development clusters | Fixed priors, no tuning, no inner cross-validation; any development result is "exploratory, [n]-lab" |
| A fold fails or is degenerate (for example only one training lab per fold) | The fold is reported as failed, with its reason; development results are given over the remaining folds and labelled incomplete; the external test still runs |

### 6e. Secondary results (never part of the verdict)

| Result | Allowed wording |
|---|---|
| UC Davis 12.5 C arm | "Partly exposed: the source paper reports no obvious climacteric peak at 12.5 C, known before the test; 12.5 C is near the chilling range. The frozen model [did / did not] forecast a peak-free curve over the observed 14 days ('peak-free' defined numerically in the protocol)." Never called a confirmed prediction |
| Volcani and Pisa, if not admitted to the test | "Secondary robustness check under an assumed temperature grid; reported separately, not counted." |
| Parent-source and kdiff sensitivities | "Descriptive: with [Ailsa Craig / avocado] parent values (kdiff [value]) the result was [row / categories]; shows how much it depends on borrowed terms." |
| Anything after scoring | "POST HOC; verdict unchanged." |
| Parameter values | "Conditional on the transferred terms (activation energies, kdiff, lab-scale convention); only identifiable combinations reported (theta = kdiff Km/Vmax, kclim at 25 C, take-off threshold f*)." |

### 6f. Never claimed by this arm

That the climacteric mechanism itself is validated (a win belongs to the whole package); that the model generalises
to all tomatoes or to other cultivars; that it is significantly better from this arm alone; that Micro-Tom parameters
describe standard (non-dwarf) tomato cultivars (Micro-Tom carries the dwarf brassinosteroid mutation, a reason to
refit, not transfer, the climacteric-trigger terms); that the result was "pre-registered" (say "pre-specified,
hash-frozen (private-repository timestamp)" unless the protocol is deposited on an independent registry).

## 7. What was already known when this page was written (prior exposure)

What was read, and by whom. The protocol classifies every series (the UC Davis classification below is fixed here); Phase 1 checks every series against the four
sources the brief names (`data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`, `data/experimental/ailsa_craig/`,
`data/metadata/artifact_catalog.json`, `git log --all -- data/`) and any research note that states an outcome.

| Item | Read by | What is known | Proposed classification (binding only in the protocol) |
|---|---|---|---|
| Mitalo 2023 (Tsukuba/Okayama), Tobaruela 2021 Fig 1C (USP) | Earlier sessions (old integrated workbook) | Values digitised | Seen: development only |
| Hao 2015 (Toulouse), Mitalo 2023 | Inventory session (AI, 2026-12-08) | Rough peak days: about day 5 after MG (Hao), about day 14 at 20 C (Mitalo) | Development only; no test exposure |
| Tobaruela 2021 Fig 6 (USP) | Inventory session | Magnitude "about 100x below other Micro-Tom sets" (unit flag) | Development only |
| La Plata (Steelheart/Alegre) | Earlier note | Wild-type ripening time 14.0 +/- 0.5 d | Grade C, outside the fit domain |
| **UC Davis, Zhou 2024** | Inventory session read the full text (Methods, Fig 4 legend, Results text) | 12.5 C: "no obvious climacteric peak" over 14 d (while colour developed). By contrast, the 20 C arm implies a climacteric peak occurred, with no timing, height or shape known | 12.5 C arm: **partly exposed**, secondary only. 20 C arm: **not exposed**, by the rule adopted here: knowledge that cannot tell the compared models apart is not a known test outcome. In plain words: both models predict a peak for MG fruit at 20 C, so knowing that one occurred tells us nothing about which model wins. Its timing, height and shape, which decide the score, are unknown |
| Akdeniz, Ustun 2025 | Inventory session read the Springer article page and the Crossref abstract | Design facts only are in the note (20 C, 21 % O2 control, days 5-20, units, n). Whether the page text states anything about the Micro-Tom control's ethylene is unknown and will not be checked by re-reading it | Recorded as possible exposure; Phase 1 asks a metadata-only subagent to report, without values or shapes, whether the abstract or page states a Micro-Tom control outcome |
| Pisa (Shiriaev 2023), Volcani (Kumaran 2025) | Inventory session read the full texts | Design facts (time points, n, enclosure, unstated temperature); Volcani's background unconfirmed | Recorded; any outcome statement found later is logged |
| This session (AI, 2026-12-08) | Read the report, the inventory note and the Ailsa Craig documents; Crossref author lists only | Everything above; no figures or values | — |

**Cluster rules the protocol must write before any value is viewed** (decided on these definitions, never on what
they do to the counts):

- **Shared PI:** define "PI" operationally (for example, last or corresponding author). Su et al. 2015 (Toulouse,
  doi:10.1186/s12870-015-0495-4) has one USP author, E. Purgatto, a senior author of the USP papers. If merged,
  development has 2 clusters (USP+Toulouse, Tsukuba) and leave-one-lab-out has one training lab per fold (see 6d); the
  go/no-go counts still hold on the starting inventory (4 qualifying clusters).
- **Shared germplasm:** define as the same seed lot, plants or growth chamber, not the same stock centre (many labs
  use TGRC or NBRP Micro-Tom seed).
- **Cross-cultivar labs:** Mitalo 2023 co-author Y. Kubo (Okayama) also appears on an Okayama lead in the Momotaro
  inventory; recorded, as the brief requires.

## 8. Evidence grades used in every later file

**D** descriptive; **E** exploratory (chosen after seeing development results); **P** pre-specified, hash-frozen,
once-only external test (private-repository timestamp); **PH** post hoc (logged before running, never re-scores the
verdict).
