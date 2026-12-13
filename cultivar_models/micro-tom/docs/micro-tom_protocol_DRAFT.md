# Micro-Tom arm: analysis protocol (v1.0, FROZEN 2026-12-13 by delegation)

AI-drafted (Claude), 2026-12-11. v0.9 is the text after the Phase 1 counts were filled (2026-12-12), the
unverified-design rule was added, the section 14 rewording rounds 1-2 were made, and the fixes from four review
rounds were applied (2026-12-13). v1.0 changes only this header and section 17.

**Frozen by delegation, 2026-12-13, 02:2x EST.** The student wrote, in this session: "do what's most likely to get
that research result ... answer absolutely every single question yourself and DON'T ASK FOR PERMISSION". This
follows the precedent of the Phase 0 claim page, which was approved by delegation after independent AI reviews.
- Here, the protocol passed an independent inclusion check (two rounds) and four AI review rounds; the last found
  one blocking item, which was fixed.
- **This is AI review, not a human review.**
- The test list is `docs/micro-tom_test_clusters.md`. The frozen copy is `docs/micro-tom_protocol_FROZEN_20261213.md`;
  SHA-256 values are in `docs/micro-tom_protocol_hashes.md`. Written before any Micro-Tom ethylene value is digitised in this arm. Some
development series were seen or partly exposed in earlier project work (section 4); no test series was. It follows the brief (`docs/cultivar_session_brief.md` v3, Phase 2) and the approved claim page
(`docs/micro-tom_context_and_claims.md` v2.1). Where they conflict, the claim page governs and the conflict is logged.

Choices marked **(C)** were made by Claude under the student's 2026-12-11 instruction "don't ask me for choices, just
do the best one", each with its reason. They are listed in section 15 so the student can review them before the
freeze. (The [P1] markers were filled at the Phase 1 close.)

## 1. Cultivar definition

- **Primary:** the paper names the wild-type or control fruit "Micro-Tom" (any spelling or hyphenation), the dwarf
  cultivar released by the University of Florida (Scott, J.W. & Harbaugh, B.K. 1989, *Micro-Tom: a miniature dwarf
  tomato*, Florida Agricultural Experiment Station Circular S-370, 5 p.; no DOI). The AGRIS record
  (https://agris.fao.org/search/en/records/65de0a9e6eef00c2ce9f8bab) confirms the authors, title, year and series.
  The circular number and pages rest on a WorldCat summary (OCLC 21500682) and on the UF/IFAS EDIS citation HS986. Any
  seed source counts.
- **Wild-type control of a transgenic study (C):** where Methods states that the transgenic or mutant lines were made
  in a Micro-Tom background and names no other wild type, the wild-type control is taken to be Micro-Tom. This is
  the field's convention: the control is the transformation background. The stricter definition below drops such
  rows unless the wild type is named explicitly.
- **Stricter sensitivity:** in addition, the seed source is stated as a stock-centre accession (TGRC LA3911,
  NBRP-Tomato TOMJPF00001) or as a named lab line traced to one. Series with no stated seed source drop out.
  - "TGRC" with no accession number is read as LA3911 (C). TGRC distributes Micro-Tom under LA3911, and the paper
    names the line Micro-Tom.
  - Consequence at Phase 1 close: most series state no seed source. Under this definition only UC Davis (P13,
    TGRC) is left in the test, and only Tsukuba (P09, NBRP) among the development scoring folds. That fails the
    go/no-go of section 5, so this sensitivity is reported as counts only, with no estimate. The main verdict
    states that most series rest on the paper's own naming of Micro-Tom.
- Lines that carry an introgression, a transgene, a mutation or a gene edit, including Micro-Tom near-isogenic lines
  (for example MT-Rg1), are not wild type and are excluded.
- **Unverified cultivar:** a record whose cultivar could not be confirmed (`data/micro-tom_cultivar_unverified.csv`)
  counts nowhere. It can enter later only through a dated addendum written before any of its values are viewed.

## 2. Series eligibility

A series is one ethylene production time course on one fruit lot under one condition.

**Inclusion (all needed):**
1. Micro-Tom under section 1.
2. Detached fruit.
3. Wild type and untreated, or an eligible control: an untreated air control, the 21 % O2 arm of a
   controlled-atmosphere experiment, or the untreated arm of a 1-MCP experiment. Mock controls are eligible but
   quality-labelled (section 6): fruit or plants injected, sprayed, dipped or infiltrated with water, buffer or
   solvent only.
4. A measured ethylene production rate (not internal concentration, not cumulative release) on one time axis in days
   or hours after harvest or treatment.
5. At least 2 points. Series with 2-3 points are kept and labelled `sparse` (the project rule: sparse series are kept
   and labelled, not dropped). A **qualifying** series needs at least 4 points.

**Exclusions (design facts only; never triggered by fit, residuals or unit plausibility):**
- X1 transgenic or treated fruit (other than the eligible controls above).
- X2 on-vine stage series (each point a different fruit at a different stage).
- X3 fruit kept sealed for the whole storage period without ethylene scrubbing, so the reading is accumulation, not
  production (the Ailsa Craig screen rule). Sealing fruit in a jar only for the measurement incubation (minutes to a
  few hours), then opening it, is **not** X3. That is the normal static-headspace method (for example C132a and
  C117, which are labelled "closed container").
- X4 chilling or step-temperature arms (for example 5 C, 2.5 C, 5 then 20 C).
- X5 the same measurements published twice: the first full publication is kept and the duplicate follows it
  (for example, the thesis C390 follows C035; the preprint C267 follows C114).

**Unverified design (C).** A series is "unverified design" if its eligibility facts (items 2-4 and X1-X4) were not
read from the paper's own Methods or captions. In the inventory, that means domain "unverified design" (19 rows at
Phase 1 close) or `fulltext_seen` not "yes", which adds C442: its design comes from an abstract only. Usually the
full text was closed.
- They count nowhere: not in development, not in test, not in G, and they do not make a cluster qualifying.
- One can enter later only if a metadata-only screener (Methods and captions, never values) confirms its design,
  and a dated, hashed addendum records the result before any of its values are viewed. Its role then follows the
  split rule of section 5. A test entry also needs section 11.8.
- **Conflicting sources within a paper (C).** Where Methods and a figure legend disagree on a design fact, Methods
  governs, and the conflict is logged (for example C022: 25 +- 1 C in Methods, "room temperature" in a legend).
  Reason: Methods is where a paper specifies its conditions; legends abbreviate.
- **Design facts checked in Phase 4 (C).** Item 4, X3, the stage, the time axis and the storage temperature of a
  series are decided from the paper's Methods and caption text only, by a metadata-only subagent that never sees
  values. Never by a digitiser, who sees values.
  - If the text shows the series fails a rule, it is excluded as a design fact, as for the 4-point rule of section
    5. It is logged, and G shrinks if a test cluster stops qualifying.
  - If the text is ambiguous, the series is kept, with a label naming the doubt, and a "without labelled series"
    set is reported.
  - Results with an excluded series included are also reported (claim page section 5).
  - Unresolved units or basis only add the `units-unresolved` label (section 6).
- **Order of the rules.** X5 (duplicates) is applied first: a duplicate record follows its paper whatever its own
  full-text status (C390 follows C035; C267 follows C114). The unverified-design test is then applied to the rest.
- Reason for the unverified-design rule: as for unverified cultivars (section 1). A row whose design is unknown cannot be classed by rule, and
  classing it by guess would let a later look at the paper decide its role.

## 3. Domain classes of series (claim page section 3)

| Class | Definition | Use |
|---|---|---|
| **Primary** | eligible, MG start (the paper's own stage label decides: "mature green", "MG", "early MG", "late MG", or the paper's own definition of MG in days after anthesis; days after anthesis with no stage label do not make a series MG), days or hours axis, constant stated storage temperature 20-26 C | development fit and scoring; test primary |
| **Primary, unstated temperature** | as primary, but temperature unstated or "room temperature" | development fit at the grid's centre (22 C), and scored in its development fold by the section 11.3 grid rule, as in the test; test primary **under the temperature-grid rule** (section 11.3) |
| **Breaker or immature-green start (C)** | as primary but the start stage is breaker, or immature green by the paper's own label (for example C138, "immature green", 32 DPA) | development fit only, with its own f0, never scored; in test, secondary and descriptive |
| **Stage axis (C)** | the x-axis is ripening stages, not time | never fit and never scored; secondary and descriptive only, unless the axis-type check (below) finds a time axis |
| **12.5 C arm (UC Davis C132b)** | partly exposed (claim page section 7) | secondary extrapolation check (section 11.7) |
| **Other constant temperature outside 20-26 C** | eligible but a constant storage temperature outside 20-26 C, other than 12.5 C (none at the freeze); X4 still excludes chilling and step arms | secondary and descriptive only |

**Axis-type check (done 2026-12-11, metadata-only subagent, label text only).**
- C035 (Fig. 3A): the x-axis is labelled "Ripening stages".
- C301a and C301b (Fig. 1): the x-axes show colour scores of the control fruit; Methods section 2.2 says so.
- All three are **stage axis**, so they stay secondary.

**Reasons for the two (C) rules.**
- *Breaker and immature-green starts.* The cold-start forecast takes f0 from the development series of the same
  start stage. Under the Ailsa Craig rule (`evaluate_ac.gap_groups`), a stage group is used only with at least 3
  training series from at least 2 labs. Development has one breaker series (C114, Valencia) and one immature-green
  series (C138, Toulouse cluster); a second breaker series, C442, is unverified design (section 2). So a breaker-start test series would be forecast with the all-series f0, which is
  mis-specified by construction for both the model and the comparator. Scoring it would test the fallback, not the
  model.
- *Stage axes.* The model forecasts rate against time. Mapping stages to days needs a stage-duration model, which
  would itself become part of what is tested.
- Neither rule depends on any value. The claim page's primary domain is MG start, so both rules keep the primary
  test inside it.

## 4. Prior exposure and screener contact

- **Exposure reading (C): the series rule is primary.** A cluster is exposed for a test role if a series that would
  fill that role was seen or partly exposed. For the primary test, those are its own primary-class series. For the
  secondary test list, they are its own secondary-class series. "Seen" includes "figure viewed".
  - UC Davis, as fixed in the approved claim page (section 7): the 12.5 C arm (C132b) is partly exposed and
    secondary. The 20 C arm (C132a) is **not exposed**: only the fact that a peak occurred is known, and both
    compared models forecast a peak for MG fruit at 20 C; its timing, height and shape are unknown. Reason: the approved claim page (section 7) already applies this
  logic to UC Davis. Knowledge that cannot tell the compared models apart, such as "a peak occurred at 20 C", is not
  a known test outcome, while the partly exposed 12.5 C arm is a different series in a different class.
- **Any-series rule: a named sensitivity of the test list.** A cluster is exposed if any Micro-Tom series of it was
  seen or partly exposed. The result is reported under both lists. A cluster this rule removes from the test is
  dropped from the test only. It is not added to development, so the development fit, the folds and the
  "fewer than 4 folds, no tuning" rule are the same under both readings. The verdict wording follows the claim page row
  for the G each list gives, and both rows are shown.
- **Screener contact (C).** Exposure is defined by what the session that makes model choices (the main session) knows,
  or what any file it can read holds.
  - A subagent that met Results text of another series, recorded nothing and passed nothing on does not expose a
    cluster. This covers the batch 7 screener's contact with C316 (Northwest A&F, on-vine, out of domain; exposure
    audit addendum 2026-12-11).
  - Reason: the main session's knowledge is what could steer model choices. The subagent text was not seen by the
    main session, and C316 is not a test series.
  - Named sensitivity **screener-strict:** every cluster with any recorded screener contact is treated as exposed.
    A contact counts if the exposure audit (`data/micro-tom_exposure_audit.md`) ties it to a named series or a
    named key range:
    - C316, batch 7 screener: Northwest A&F;
    - C301, pre-freeze checks: Meijo;
    - batches 9-12, keys C371-C499 (web-search summaries; C479's abstract): no eligible series of any test or
      secondary cluster lies in that range.
    The audit's general note that Phase 1 design screeners "met some result sentences" names no series. It cannot
    be attributed, so it is reported as a limitation, not applied. Applied on top of the series rule, it removes
    Northwest A&F from the test and Meijo from the secondary list. Like the any-series rule, it removes clusters
    from the test only. It is reported beside the primary result.
- **Earlier full-text reads of test papers (all design-only; none is exposure).** The claim page (section 7) and the
  exposure audit record:
  - C300 (Akdeniz): Methods and abstract quoted; Fig. 2 not inspected; the control outcome is not stated;
  - C153 (Volcani): full text read for design facts; no outcome recorded;
  - C017 (Northwest A&F): full text downloaded and hashed for an image queue; no note on its content; not digitised;
  - C132 (UC Davis): Results text read, which gives the C132a/C132b ruling above.
  None records a value, timing, height or shape of a test series. The any-series rule (C132) and screener-strict
  (C316) are the named sensitivities for the contacts that do bear on a cluster.
- **Combined reading:** screener-strict together with the any-series rule leaves P17 and P27, so G = 2. This is
  reported with the claim page 6a rows for G = 2 (descriptive).
- Seen series (by the four-source check: the main session's notes, the claim page, earlier digitisation files and
  earlier result files) may be used for development, never as primary tests. Earlier digitisations
  may serve as one of the two digitisation passes, labelled as such, never alone.

## 5. Clusters, go/no-go and the split rule

- **Clusters:** the primary structure of the search protocol, section 4: shared PI (last or corresponding author),
  same institute of measurement, at least 2 shared authors, or a shared seed lot or chamber. The strict structure
  is a sensitivity. Built by `micro_tom/inventory_build.py` and hashed at Phase 1 close.
- **Qualifying cluster:** at least one primary or primary-unstated series with at least 4 points whose cultivar is
  Micro-Tom under section 1 (including the transformation-background rule). A cluster whose only such series have
  unstated temperatures is scored by the grid rule of section 11.3. The point count of a test series is confirmed in Phase 4 by the sealed digitisers, who report the row count
  only.
- **Split rule:**
  - A qualifying cluster goes to **test** if it is not exposed under section 4.
  - Every other cluster with an eligible series goes to **development**.
  - An unexposed cluster with only secondary-class series (breaker start, stage axis), or whose primary series all
    have fewer than 4 points, goes to the **secondary test list** (descriptive, never in G). It does not go to development, so a possible future test lab is not spent.
- **Scoring folds (C):** a development cluster is a leave-one-lab-out scoring fold, and counts towards "fewer than 4
  development clusters" and the 75 % rule, only if it has a scored series: a primary or primary-unstated series
  with at least 4 points (a sparse series is fit only, section 6). If Phase 4 finds that a fold's scored series all
  have fewer than 4 points, the cluster becomes development fit-only, and the fold count is updated and logged
  before any development score is computed. A development cluster with only
  secondary-class series is not a fold: its breaker or immature-green series enter the fit, and its stage-axis
  series are descriptive only (section 3). Reason: its held-out forecast would use the
  all-series f0 fallback (section 3).
- **Expected split under this rule (Phase 1 inventory v4, 29 primary clusters; the final list comes in Phase 3):**
  - Development scoring folds: Toulouse cluster P04 (C020 mock at 26 C; C018a, C117 and C111 (water-spray mock)
    unstated temperature, scored by the grid rule; C138 fit only; C442 unverified design), USP P05 (C064a, C064b mock at 22 C; C035 stage axis, secondary), Tsukuba P09 (C106a,
    20 C).
  - Pisa (C111) is linked into P04 by cluster rule (c), at least 2 shared authors, so it is development. The claim
    page 6e row for Pisa "if not admitted to the test" therefore does not arise.
  - Development, fit only: Valencia P10 (C114, breaker start, unstated temperature). C114 was partly exposed, so P10
    is exposed for the secondary list (section 4) and goes to development by the split rule.
  - Test, primary: Northwest A&F P03, UC Davis P13 (20 C arm), Akdeniz P27, and Volcani P17. Volcani's temperature
    is unstated, so it enters under the grid rule of section 11.3. Its wild type is Micro-Tom under the background rule of section 1:
    Methods says the RNAi lines were "generated in a Micro-Tom background", and no seed source is stated, so it drops
    out under the strict definition. The only temperature in its Methods (22 C) is for the hue fruit after 1-MCP. The
    ethylene fruit stay "unstated" (the Ailsa Craig rule X4: a stated temperature must be for the ethylene fruit).
  - Expected G: 4 under the series rule and 3 under the any-series rule, if every test series passes the
    4-point check in Phase 4. Both are in the estimation tier (G 3-5).
  - Secondary test list: Meijo P28 (C301a, C301b, stage axes).
  - UC Davis C132b (12.5 C, partly exposed): secondary extrapolation check (section 11.7).
- **Go/no-go, assessed once, at the Phase 3 freeze.**
  - **Go** if there are at least 3 qualifying clusters, at least 2 development scoring folds and at least 2 test
    clusters.
  - Otherwise the arm stops at the freeze, before any lock-away or digitisation (claim page 6c, "no-go at Phase 2").
  - The claim page (6c) says "2 development clusters". Counting scoring folds is stricter, because every fold is a
    cluster; the difference is logged.
  - Under the strict structure, Toulouse and USP merge (S02), so there are 2 folds. That still passes, but
    leave-one-lab-out then has a single training lab per fold (claim page 6d).
- **After the freeze** (no new go/no-go):
  - if Phase 4 leaves fewer than 2 folds, claim page 6d applies: development is reported as incomplete and the test
    still runs;
  - if it leaves fewer than 3 test clusters, the claim page row for the realised G applies.
- **If a test series has fewer than 4 points in Phase 4:** the cluster stops qualifying. This is a design fact. It is
  logged and G shrinks; the series is reported descriptively.

## 6. Quality labels and weights

| Label | Meaning | Primary weight | Sensitivity |
|---|---|---|---|
| `mock` | mock control (section 2, item 3) | 0.5 | set without mock series |
| `sparse` | 2-3 points | 0.5 in development fits; never scored and never a qualifying series | set without sparse series |
| `T-unstated` | temperature unstated | 1 (grid rule) | set without them |
| `dig-disagree` | the two digitisation passes still disagree beyond tolerance after the re-digitisation pass | 0.5 | set without them |
| `units-unresolved` | rate units or basis could not be resolved to a rate per mass | 1 (scale-free score) | set without them |

- The weights apply in development fits, in development scoring and in the test lab score (section 11.1). Sparse
  series are never scored.
- Within a lab, series weights are equal before the labels are applied. Labs are equally weighted: point j of
  series i in lab l has weight w_i / (L n_l n_i), as in the Ailsa Craig code.
- Reason for 0.5 rather than 0: the only stated-temperature primary series of two of the three development
  scoring folds are mock-injected (C020 in P04; C064a and C064b in P05). Dropping them would leave Tsukuba as the
  only stated-temperature development lab. The weight is fixed now, before any value is seen.

## 7. Units, offset and error model

- **Units:** each series is converted to its own basis's per-mass rate. nmol g^-1 h^-1 becomes uL kg^-1 h^-1 by the
  ideal-gas volume at 25 C and 1 atm (24.47 L/mol, logged), and nL g^-1 h^-1 equals uL kg^-1 h^-1. Fresh- and
  dry-weight series are never converted into each other. Each lab x basis has its own scale factor (below).
- **Log offset c:** 0.1 uL kg^-1 h^-1 for fresh-weight series in those units (the Ailsa Craig convention). For any
  other basis, or unresolved units, c_i = 1 % of the series' maximum. A sensitivity applies the 1 % rule to every
  series.
- **Error model:** Gaussian on z = log(y + c). Total SD = sqrt(sigma^2 + sd_dig^2), where sd_dig is the per-point
  digitisation floor of `model/ailsa_craig/fit_ac.py` (its numbered fix 11): 3 % of the value plus max(point tolerance, 1 %
  of the series' full scale) in quadrature, carried to the log scale. "Point tolerance" is the value uncertainty the
  digitisers report for a point. sd_dig is doubled for line-only, hidden-marker or low-resolution figures. Where
  day placement is uncertain, a time-axis term sigma_t |dy/dt| is added, where sigma_t is the digitisers' reported
  day uncertainty (default: half the smallest labelled tick interval).
  Sensitivities: 0, 1 and 2 x sd_dig; a Student-t likelihood with nu = 4.
- **Lab scale:** a log scale factor per lab x basis, prior N(0, 0.6^2), soft sum-to-zero over the training labs.
  Cold start uses scale 1, which the primary shape score does not see.

## 8. Model and transfer table

- **Equations:** Gwanpua, Qian & East (2018) Eqs. 1, 2 and 4 with Arrhenius Eq. 11, imported from
  `model/ailsa_craig/simulate_ac.py` at tag `cultivar-pipeline-v1` (unchanged). The initial internal ethylene is at
  its quasi-steady state (QSS) and outside C2H4 = 0 (air), as in the Ailsa Craig fit (`c0_mode = qss`).
- **Identifiable parameterisation:**
  - The fitted shared parameters are Vmax, kclim_ref and Km_clim, on the log scale, with kdiff fixed (below), as in
    `model/ailsa_craig/fit_ac.py` at the tag.
  - Reported as the identifiable combinations theta = kdiff Km_clim / Vmax at 25 C, kclim at 25 C, and the take-off
    threshold f*. f* is not a separate parameter: it is computed from the shared values
    (`simulate_ac.take_off_threshold`).
  - f0 per series, fitted as logit f0 in [-8, 6] (`Problem.bounds()`). Its distance above the threshold, the gap
    logit f0 - logit f*(T), is what the cold start pools (`evaluate_ac`).

| Term | Treatment | Parent source | Reason |
|---|---|---|---|
| Ea_clim 59 kJ/mol, Ea_diff 19 kJ/mol, Ea_Vmax 0 | keep (borrowed) | avocado (Gwanpua 2018 Table 2) | 20-26 C is too narrow to estimate them; same as Ailsa Craig |
| kdiff | fixed at 15 d^-1 at 25 C; 10 and 25 as sensitivities | Ailsa Craig registered spec | not identifiable together with Km_clim (Ailsa Craig Stage 2) |
| rho | 1000 kg m^-3 | Ailsa Craig | approximate fruit density, as in the Ailsa Craig fit |
| kclim at 25 C, theta | **refit** on Micro-Tom development data, with a fixed prior N(parent, 1.0^2) on the log scale | **Ailsa Craig refit primary** (`results/ailsa_craig_fit/fit_qss_k15_lw_x4.json` at tag `cultivar-pipeline-v1`, SHA-256 of the committed bytes `979964844a52b9caa6b7aaaaa96a926ab7e03cfc2046f8066d97da60459b495c`); avocado values as a sensitivity | brief: Micro-Tom's dwarf (d) mutation means the climacteric-trigger terms are refitted, not transferred; Ailsa Craig is the same species and used the same parameterisation |
| f* (take-off threshold) | not a separate parameter: derived from the refitted shared values (`simulate_ac.take_off_threshold`) | — | f* is a function of Vmax, kdiff, kclim and Km_clim |
| f0 | per series (logit f0 in [-8, 6]), weak prior as Ailsa Craig; cold start: pooled gap of the start-stage group (`evaluate_ac.gap_groups` rule) | — | batch-specific ripeness at harvest (Gwanpua section 4.4) |
| lab scale, sigma | refit | — | section 7 |

- **Avocado sensitivity values:** computed from Gwanpua (2018) Table 2 into theta, kclim at 25 C and f* by the same
  transform the parent file uses. They are computed by code before any Micro-Tom fit and committed with their hash.
- **Parent overlap (disclosed).** The Ailsa Craig parent contains no Micro-Tom series. One of its four labs, CAN09
  (Ailsa Craig, 20 C), is at UC Davis, the institute of test cluster P13. The parent's shared values therefore carry
  some UC Davis data of another cultivar. The avocado-parent verdict set (section 12) has no such overlap. If the two
  disagree, the wording is "depends on parent source".
- **No tuning:** with fewer than 4 development scoring folds (3 at the freeze; section 5), there is no inner
  cross-validation and no tuned prior strength. The prior SD of 1.0 is fixed now.
- **Bounds (fixed now):** the log-scale bounds LOG_LO / LOG_HI of `model/ailsa_craig/fit_ac.py` at tag
  `cultivar-pipeline-v1`: Vmax 1e-3 to 2.0; kclim_ref 0.01 to 20 (at T_REF = 283 K, Gwanpua Eq. 11; kclim at 25 C
  is reported through the Arrhenius term); Km_clim 1e-7 to 0.05. Also logit f0 in [-8, 6] and log lab scale in
  [-3, 3]. "At a bound" means within 1 % of the parameter's log-scale range (log HI - log LO) of either end.
- **Fit acceptance (pass/fail), for the full-development fit.** These operationalise the claim page's "fit without
  a parameter at a bound" and "identifiable fit" (6c); the operationalisation is logged.
  - **Convergence:** at least 100 Latin-hypercube starts, with at least 5 ending within 0.1 of the best negative
    log-likelihood. If fewer do, rerun once with 300 starts and keep the best; it passes if at least 5 of the 400
    reach the tolerance.
  - **Bounds:** no fitted shared parameter at a bound.
  - **Threshold:** every development series has logit f0 > logit f*(T) at its own storage temperature (22 C if
    unstated). A fruit at or below the threshold never ripens.
  - **Identifiability:** the 95 % profile-likelihood intervals of theta and kclim at 25 C close inside the ranges the
    parameter bounds imply; that of f* closes inside (0, 1).
  - If any of these still fails, it is a transfer failure: section 11.5 and claim page 6c.
- **Reported only (never pass/fail):**
  - synthetic recovery, with bias reported beside every estimate (generated data are never refitted as if
    measured);
  - the scale-symmetry check.
- **Fold fits** (leave-one-lab-out) use the same rules. A fold that fails is reported as failed with its reason, and
  development results are given over the remaining folds, labelled incomplete (claim page 6d).
- **Fallback package (named now):** the Ailsa Craig parent shared parameters held fixed, with only f0 groups, lab
  scales and sigma refitted on Micro-Tom development data. It is scored as a labelled secondary result.

## 9. Baselines (same information as the model)

1. **Primary comparator: SITAR-type curve.** Copied from `model/ailsa_craig/baseline_sitar.py` (spline df 5; 4 and
   6 as sensitivities).
   - Time axis: 25 C-equivalent days using the **same borrowed Arrhenius term** (Ea_clim 59 kJ/mol) as the
     mechanistic model, as the claim page requires. Q10 = 2 is a sensitivity.
   - Cold forecast: shift from the mean conditional-mode shift of the training series in the test series'
     start-stage group, with level 0.
   - Non-convergence: if fewer than 2 of 4 starts reach the best objective, rerun once with 12 starts and keep the
     best; report the agreement count.
   - Named fallback if it cannot be fitted: the peak-aligned mean curve.
2. **Peak-aligned mean curve** (`baseline_aligned.py` copy), same time axis. Reported only.
3. **Naive:** a flat curve, so its shape score is the SD of the centred observations. Reported only.

Copies go to `model/micro_tom/` with headers naming source file, commit and SHA-256, each logged as a
"pre-planned adaptation". Only data and path bindings change.

## 10. Scores, variants and the development decision rule

- **Primary score (development and test):** the shape score. For each series, z = log(y + c) is centred on its mean
  over the observed times, and so is the forecast. The score is the RMSE between the two. It is averaged per series,
  then per lab (cluster).
- **Reported only:** absolute log-RMSE, peak-day error (signed), log peak-height ratio, 50 % and 90 % interval
  coverage (parameter bootstrap), and the PIT histogram.
- **Tasks:** cold start (primary), and warm start (secondary; descriptive unless H1 passes, claim page 6b).
  - **Warm start (as `evaluate_ac.mech_warm`):** the first k = 2 points of the series are known.
    - The model refits only that series' f0 and lab scale to those 2 points, with their priors; the shared values
      stay at the fold's (or the full development) fit.
    - The comparator fits the SITAR shift and size to the same 2 points, with the priors of `evaluate_ac.templ_warm`
      (SD 5 on the shift and 1 on the log size, around the training medians).
    - Both are scored by the shape score on the remaining points only. Every scored series has at least 4 points,
      so at least 2 remain.
- **Named candidate variants (cold task):**
  - V1: kdiff estimated freely instead of fixed;
  - V2: f0 group by start stage plus a linear storage-temperature covariate;
  - V3: a post-peak first-order loss of climacteric capacity (one extra rate). Evaluated only if the Phase 7
    diagnostics show a systematic post-peak residual: the mean residual (observed minus forecast z) after the
    observed peak has the same sign in every development fold, and its pooled mean over series exceeds 2 standard
    errors. The project rules forbid added pathways without a demonstrated need.
  - V4: lab-scale prior SD 0.3 instead of 0.6.
  - The Student-t likelihood is a verdict set (section 12), not a variant.
  - Warm task: V1 only.
  - Anything else is exploratory and never tested.
- **Development decision rule** (the Ailsa Craig rule on this cultivar's metric), for the model package vs the
  SITAR-type comparator, and for each variant vs the model package:
  - the mean leave-one-lab-out lab-score gain is at least m_dev = 10 % of the reference's mean development lab score.
    The reference is the SITAR-type comparator for the package, and the model package for a variant. Lab scores of
    folds with unstated temperatures are the grid-weighted scores of section 11.3;
  - at least 75 % of development folds improved, rounded up, so with 3 or fewer folds every fold must improve. A
    fold is improved if it is a win under the categories of section 11.2, with the grid rule of section 11.3 for
    unstated temperatures. The margin is m (comparator-based) for the package vs the comparator, and m_dev for a
    variant vs the package;
  - no fold worse by more than 3 m_dev;
  - the exact sign-flip p is reported (smallest 0.125 at 3 folds) and never decides.
  - With fewer than 2 folds the rule is not applied; claim page 6d.
  - A verdict counts only if it is the same in the primary set and in every verdict set (section 12).
  - Selection adjustment: all variants are shown. The best variant's sign-flip p is also reported multiplied by 4,
    the fixed number of named variants (V1-V4), and labelled.
- **Which package goes to the test (fixed now):** always the primary model package as specified in this protocol.
  - The development result changes only the development wording (claim page 6d).
  - A variant that passes the development rule is scored on the test as a labelled secondary, never as the verdict.
    If several pass, each is reported.
  - If the package loses to the comparator in development, the test still runs with this page's wording (brief,
    Phase 7).

## 11. External test

1. **Scores per test lab (restating claim page section 5).**
   - Scored series in a test cluster: every primary or primary-unstated series with at least 4 points. Sparse,
     secondary-class, excluded and unverified series are not scored. They are reported descriptively.
   - Series score: the shape score of section 10 (natural log; z = ln(y + c), centred), for the model and the
     comparator alike.
   - Lab score S: the weighted mean of its scored series' scores, with the section 6 weights (mock and dig-disagree
     0.5, others 1).
   - **d_j = S_model,j - S_comparator,j.** Lower scores are better, so d_j < 0 favours the model.
2. **Margin and categories.**
   - m = 10 % of the comparator's mean development leave-one-lab-out lab score, using grid-weighted lab scores
     (section 11.3) for folds with unstated temperatures (P04). The formula is fixed now; the number is computed
     after Phase 7 and committed before scoring.
   - Win if d_j < -m; loss if d_j > +m; tie otherwise. s_j = +1 for a win, -1 for a loss, 0 for a tie.
   - E = product over test labs of (1 + 0.5 s_j), reported every time and never a claim on its own (its largest
     value is 1.5^G).
3. **Unstated temperatures: the grid (both models).**
   - Model and comparator are both evaluated at every grid temperature T = 19.0, 19.5, ..., 25.0 C. A series with a
     stated temperature uses that temperature at every T; a series with an unstated temperature uses T.
   - This gives d_j(T) at each T, and **d_j = sum over T of w_T d_j(T)**, with w_T proportional to the N(22, 1.5^2)
     density (normalised).
   - Category: a win only if d_j(T) < -m at every T, a loss only if d_j(T) > +m at every T, otherwise a tie. This
     covers mixed labs (stated and unstated series) and development folds alike ("labs improved" in section 10
     uses the same rule).
   - Sensitivity grid: uniform weights on T = 18.0, 18.5, ..., 26.0 C.
4. **Analysis by G.** G is the number of evaluable test clusters, committed before the scoring run.
   - **G < 3:** descriptive only (claim page 6a rows for G = 1 and 2; 6c for G = 0).
   - **G 3-5: estimation, no hypothesis test.**
     - The 90 % two-sided t interval for the mean of d_j (df G - 1).
     - The claim page 6a row is chosen by where the interval lies: entirely below 0, including 0, or entirely
       above 0. An interval below 0 is **not** reported as H1 passing.
     - Bayesian summary, reported in every row with the claim page's fixed wording; it never changes the row:
       - d_j ~ N(mu, tau^2), so within-lab error is absorbed in tau;
       - prior mu ~ N(0, 0.5^2), in the natural-log shape-score units of d;
       - tau ~ half-normal with scale k s_dev, for k = 0.5, 1 (primary, gives the single P) and 2;
       - s_dev = the sample SD of the development leave-one-lab-out d_j (model package vs comparator, grid-weighted
         where needed), floored at 0.05. If fewer than 2 folds give a d_j, s_dev = 0.25 (C): the order of the
         between-series spread of the parent fit's log-RMSE (0.17-0.70 in `fit_qss_k15_lw_x4.json`);
       - P(mu < 0 | data) by numerical integration on a fixed grid (mu from -3 to 3 in steps of 0.001; tau over
         200 quantiles of its prior).
       - The code is written, reviewed and hashed with the scorer (item 9).
     - Detectable effect: the smallest mean effect with 80 % power for a one-sided 0.05 one-sample t test at the
       realised G and SD s_dev (noncentral t). It fills the "[detectable effect]" of the claim page row.
   - **G >= 6: H1 is tested.** An exact one-sided sign-flip test of H0: mean d >= 0, with no margin.
     - p = the share of the 2^G sign patterns (each d_j kept or negated) whose mean is at or below the observed mean.
     - H1 passes if p <= 0.05.
     - The 90 % t interval and the Bayesian summary are also reported, as the claim page's G >= 6 rows require.
   - **H2 (warm non-inferiority), only if H1 passes:**
     - d_j^w = S_model,warm - S_comparator,warm;
     - D = 10 % of the comparator's mean development warm leave-one-lab-out score;
     - an exact one-sided sign-flip test on d_j^w - D, with H0: mean(d^w - D) >= 0; it passes if p <= 0.05.
     - Otherwise the warm task is descriptive (claim page 6b).
   - Power at G = 6 and 8 (0.64 and 0.79 for an effect of 1 between-lab SD) is from claim page section 4. It is
     scale-free, so it is quoted, not recomputed. The realised-G detectable effect above is the number that uses
     s_dev.
5. **Failures.**
   - **Transfer failure** (the full-development fit fails the acceptance rules of section 8): the primary result is
     a loss in every test lab (claim page 6c). The fallback package of section 8 is scored by this section as a
     labelled secondary.
   - **Model failure in a test lab:** the solver fails or returns a non-finite forecast for any scored series of
     the lab, at any grid temperature. The lab is a loss whatever its value. Its substitute d_j =
     max(S_naive, S_comparator) - S_comparator, used only in the mean, the interval and the tests. Results are
     reported with and without the lab.
   - **Comparator failure:** the named fallback comparator of section 9 is used and reported.
   - **Not evaluable:** only for design or eligibility facts (section 2), never for fit, residuals, unit
     plausibility or digitisation disagreement. Where values exist for an excluded cluster, results with it
     included are also reported.
6. **Author-supplied data (C):** the digitised published figure is primary. Author data, if any arrive, are a
   sensitivity. Reason: everyone can check a published figure, and replies to requests are selective. Any request
   stays a draft until the student approves it.
7. **UC Davis 12.5 C (secondary):** "peak-free" means the forecast over 0-14 d has no interior local maximum higher
   than 1.5 x its day-0 value. Reported with the claim page 6e wording.
   - Chilling source (the claim page, section 3, asked for one in Phase 2): 12.5 C is the lower edge of the
     recommended storage range for mature-green tomato. UC Davis Postharvest Center, "Tomato: Recommendations for
     Maintaining Postharvest Quality", gives 12.5-15 C, with chilling injury after several days below it. USDA
     Agriculture Handbook 66 (tomato chapter) says storage below 13 C retards ripening and can cause chilling
     injury, especially at mature green. So "near the chilling range" is supported; 12.5 C is at its edge.
   - Both were read from search excerpts on 2026-12-13. The archived HB-66 PDF returned an empty page, and the full
     pages were not opened. These sources are general-tomato, not Micro-Tom-specific.
8. **Scoring date (C): 2027-06-01**, fixed, with no early stop.
   - Scoring needs four conditions:
     - Phase 7 is complete;
     - the pooling protocol (the project's cross-cultivar analysis plan) is frozen;
     - the other arm's freeze is confirmed (claim page 6c);
     - the student has approved scoring.
   - If any is missing on that date, scoring happens on the first day all four hold.
   - It happens no later than 2027-11-30. If the conditions still do not hold then, the arm is "stopped before
     scoring" (claim page 6c).
   - **Late test clusters (not discretionary).** On 2027-05-01 the frozen search (`micro_tom/inventory_*.py`, the
     same queries) is rerun once. New records are screened by metadata-only subagents. Every new cluster that
     qualifies and is unexposed under sections 4-5 joins the test automatically, by a dated, hashed addendum
     written before any of its values are viewed. No other route adds a test cluster.
   - The same search adds new eligible series of an existing **test** cluster to that cluster's scored series, if
     they are unexposed, by the same addendum.
   - New series of development clusters, and new clusters that are exposed, are not used. Development is closed by
     then. They are listed in the addendum.
   - G is committed before the scoring run.
9. **Scoring:** a scorer written from the frozen protocol alone, reviewed independently, hashed, dry-run on
   development data, and run once under a lock, as `model/ailsa_craig/score_testA.py` is.

## 12. Sensitivity families (seed 20261211 for every random draw)

| Family | Settings | Verdict set? |
|---|---|---|
| Temperature grid | N(22, 1.5^2) on 19-25 C (primary); uniform 18-26 C | yes |
| Digitisation floor | 0, 1 (primary), 2 x sd_dig | yes (0 and 2) |
| kdiff | 10, 15 (primary), 25 d^-1 | yes |
| Parent source | Ailsa Craig (primary), avocado | yes |
| Likelihood | Gaussian (primary), Student-t nu = 4 | yes |
| Exposure reading | series rule (primary), any-series rule, screener-strict | no: reported under each list |
| Cluster structure | primary, strict | no: reported |
| Quality sets | without mock, without sparse, without T-unstated, without dig-disagree | no: reported |
| Offset rule | 0.1 / 1 % (primary), 1 % for all | no: reported |
| Cultivar | primary, strict (section 1) | no: reported |
| Comparator settings | spline df 4 and 6; Q10 = 2 axis | no: reported |

"Agree" means the same claim-page row and the same per-lab categories. If a verdict set disagrees, the wording is
"depends on [choice]", with both results shown.

## 13. Phase 7 diagnostics and repair research (queued by the student, 2026-12-11)

Run on development data only, after the Phase 7 leave-one-lab-out and its double critique, and before any Phase 8
step.

1. **Metrics,** by series, lab, start stage and temperature:
   - shape score and absolute log-RMSE;
   - signed peak-day error and log peak-height ratio;
   - rise-slope and post-peak-slope errors;
   - lag-1 residual autocorrelation;
   - residuals against time, time from peak, temperature, stage and lab;
   - 50 % and 90 % interval coverage and the PIT histogram;
   - a decomposition of the shape score into a timing part (score after optimal time shift) and a form part;
   - f0 gaps by stage;
   - profile likelihoods and parameter correlations;
   - synthetic-recovery bias;
   - the scale-symmetry check;
   - take-off failures;
   - each baseline's metrics alongside.
2. **Repair research:** the deep-research skill is given only the development diagnostics summary (no test-cluster
   names, values or outcomes). It is asked which known causes and published fixes match the failure pattern.
3. **What can follow:**
   - a fix that is one of V1-V4 is evaluated by the section 10 rule, and if it passes it is a labelled secondary on
     the test (section 10);
   - a fix outside V1-V4 is exploratory, reported, and never replaces the primary package, unless the student
     approves a dated protocol change before Phase 8 (brief: a fix that changes the frozen protocol needs approval);
   - such a change is labelled E (claim page section 8).

## 14. Independent inclusion check

Before the freeze, a fresh subagent receives only this protocol and the inventory files. It lists the series it
would include, with their class and development, test or secondary role. Its list must match the main session's
list. Every difference is resolved by rewording the rule, never by changing a series' role by hand, and is logged.

## 15. Choices made by Claude under "decide, don't ask" (for review before the freeze)

| # | Choice | Alternative not taken | Reason |
|---|---|---|---|
| 1 | Series rule primary; any-series and screener-strict as sensitivities | any-series rule primary | the claim page section 7 logic; every list reported |
| 2 | Breaker and immature-green starts secondary in test, fit-only in development | admit them | the stage group cannot be built from development; a forecast would test the fallback |
| 3 | Stage-axis series secondary unless the axis check finds time | map stages to days | the mapping would be part of the tested model |
| 4 | Volcani admitted to the primary test under the grid rule (wild type by the background rule, choice 11) | secondary only | the brief provides the grid rule; the tie rule is conservative |
| 5 | Unexposed secondary-only clusters kept out of development | use them for development | keeps possible future test labs unspent |
| 6 | Mock series weighted 0.5; sparse series 0.5 in fits and never scored | weight 0 or 1 | the only stated-temperature primary series of P04 and P05 are mock; dropping them leaves one such lab |
| 7 | Ailsa Craig parent primary, avocado sensitivity | the reverse | same species, same parameterisation; the UC Davis overlap is disclosed (section 8) |
| 8 | Published figure primary over author data | author data primary | checkable; avoids selective replies |
| 9 | Scoring date 2027-06-01 (fallback to 2027-11-30); one fixed late search on 2027-05-01 | a later date; ad hoc additions | leaves time for Phases 4-7; additions are mechanical, not chosen |
| 10 | 1 % offset for non-fresh-weight or unresolved units | a dry-matter conversion | no verified Micro-Tom dry-matter fraction; the score is scale-free |
| 11 | Wild type of a transgenic study taken as its stated Micro-Tom background | require the wild type to be named | the field's convention; the strict cultivar set drops such rows |
| 12 | Development clusters with only secondary-class series are fit-only, not scoring folds | score them with the fallback f0 | the held-out forecast would test the fallback |
| 13 | Unverified-design rows count nowhere until a dated addendum confirms the design | class them from abstracts | design facts must be checked, not guessed |
| 14 | Exposure judged per role (primary or secondary series) | per cluster, primary series only | an exposed series cannot be a clean test of any kind |
| 15 | Sensitivity readings remove clusters from the test only, never add them to development | move them to development | the development fit stays fixed across readings |
| 16 | Methods governs over a legend; "TGRC" read as LA3911 | treat conflicts as unstated | Methods specifies conditions; TGRC's Micro-Tom accession |
| 17 | Unstated-temperature development series scored by the grid rule | fit only | development then mirrors the test |
| 18 | Screener-strict counts only contacts tied to a named series or key range | count the unattributed general note | an unattributed note would expose every cluster equally and test nothing |
| 19 | A fold needs a scored series with at least 4 points | any primary-class series | a sparse series is never scored |
| 20 | A screener that met Results text, recorded nothing and passed nothing on does not expose a cluster | treat any contact as exposure | exposure is what can steer the main session's choices; screener-strict is the sensitivity |
| 21 | The primary package always goes to the test; passing variants are labelled secondaries | test the best development variant | removes a choice made after development results |
| 22 | H1 tested only at G >= 6; G 3-5 is estimation | test H1 by the interval at G 3-5 | the claim page's claim ceiling |
| 23 | Phase 4 design facts decided from Methods text by a metadata-only subagent; ambiguity kept with a label | digitisers decide | the people who decide never see values |
| 24 | Bayesian summary: d_j ~ N(mu, tau^2), tau scale from development with a floor of 0.05 | model within-lab SE | within-lab SE is not estimable from 1-2 series per lab |

**Terms.**
- **Phases** (`docs/cultivar_session_brief.md`): 3 test lock-away (with the freeze); 4 digitisation; 5 model transfer;
  6 baselines; 7 development evaluation and diagnostics; 8 external test; 9 post hoc and sensitivity; 10 end product.
- **Pooling protocol:** the project's separate cross-cultivar analysis plan, which must be frozen before any arm is
  scored.
- **Partly exposed:** something about a series' outcome is known, but not enough to fix its shape score (claim page
  section 7).
- **Tolerance:** for fits, 0.1 in negative log-likelihood (section 8); for digitisation, the digitisers' reported
  point and day uncertainty (section 7).

## 16. Known limitations (stated now, not fixed)

- At G = 3-4 the t interval assumes normally distributed d_j, which cannot be checked, and it is wide.
- The C017 full text was downloaded in earlier project work. Nothing about its content was noted, and it was not
  digitised (section 4).
- The parent fit holds one UC Davis Ailsa Craig lab (CAN09), and UC Davis is a test cluster (section 8).
- Test point counts are unverified until Phase 4. G could drop to 3 or 2.
- The chilling sources for the 12.5 C arm were read from search excerpts only (section 11.7).
- Most series state no seed source, so the strict cultivar reading is counts only (section 1).
- Departures from the claim page, logged:
  - lab scores are weighted by the quality labels, where the claim page says "the mean over the lab's series";
  - the lab weights in fits are renormalised (section 6);
  - go/no-go counts folds rather than clusters.

## 17. Items settled at the freeze
- Done 2026-12-13: two independent pre-freeze reviews (cold read; methods and statistics). Their findings were fixed
  by rewording in v0.7 (`results/protocol/prefreeze_review_*.md`).
- **Hypothesis sentence (claim page section 1).** The student writes it, and Claude does not (the student's
  school-work rule). It is added later by a dated, hashed addendum that may only add the sentence and changes no
  rule. It must exist before Phase 8 scoring.

- Done 2026-12-13: Phase 1 closed (fourth check; inventory hashed at 691a967).
- Done 2026-12-11: the Volcani cultivar check (section 5), the axis-type check (section 3) and the Scott & Harbaugh record (section 1).
- Done 2026-12-13: the independent inclusion check (section 14), two rounds. Round 2 matches the main list row for
  row (`results/protocol/inclusion_check_differences.md`).
- Done 2026-12-13: the chilling source the claim page asked for (section 11.7).
