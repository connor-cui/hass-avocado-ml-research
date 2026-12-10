# Momotaro arm: analysis protocol (DRAFT, not frozen)

AI-drafted (Claude), 2026-12-08. Written after the Phase 0 claim page was approved (SHA-256 f1eea4d5...dedf789) and
after the Phase 1 metadata-only inventory, and **before any Momotaro ethylene value was digitised or viewed by this
session**. It binds nothing until it is frozen (Phase 3, with the student's approval), except that at a no-go it is
hashed and committed as it stands (brief `<data_rules>`). Choices marked (R) are recommendations the student may
change before any freeze.

**Revision 2 (2026-12-10), after the no-go.** The no-go of section 12 (revision 1, hashed 2026-12-08) stands as the
pre-specified outcome N1. The student delegated the choice of path in chat ("do what's best and more aligned with
reaching the ultimate research goal"). Chosen: option (a), outcome N2, a **single-lab calibration study** whose main
product is a tomato activation energy for the climacteric switch (the arm's special value: the only
multi-temperature Momotaro series), **plus an exploratory, descriptive external check** on the two labs the Phase 1
search found (Gifu, Mie). The external check is a logged deviation from claim page section 4 (which stops the arm
when condition (3) fails); it never counts toward any verdict or toward G, and is reported as "post-no-go,
exploratory". Revision 2 changes sections 3, 4, 7, 8, 9, 10, 12 (approval note) and adds 13 (revision 3 after review 1 of 2026-12-10); nothing in it depends on any ethylene value (none has
been digitised or viewed by this session).

What the author knew when writing it: the claim page's section 7 (prior exposure), and Phase 1 metadata only
(bibliographic and design fields: cultivar names, institutions, temperatures, start stages, point counts, units,
access). Decisions below that depend on metadata (for example the breaker-start rule) are disclosed as such; none
depends on any ethylene value, curve shape or result.

## 1. Cultivar definition

From `docs/momotaro_cultivar_group.md` (adopted before any test-paper metadata; SHA-256 in the hashes file):

- **Primary:** the declared 'Momotaro'-series F1 cultivar group: Takii F1s sold under a 桃太郎 / Momotaro name and
  placed in the series by Takii (rules R1 + R2, 28 names).
- **Seed source (R1 needs Takii as breeder).** No paper in the inventory states a seed company. Rule: a paper from a
  Japanese institution that names the cultivar 'Momotaro' (or a series member) satisfies R1, because in Japan the
  name is Takii's series name; a paper from outside Japan needs a stated Takii source. A stated non-Takii source
  fails R1. *Disclosure: this rule was written after Phase 1 showed that no paper names a seed source (a metadata
  fact). Without it, no paper, including the development cluster, could qualify.*
- **Sensitivities:** strict 'Momotaro' (original only); "unverified Momotaro-named" (adds Super Momotaro /
  Supermomotaro and the Korean Dotaerang names, which have no breeder record); "pink Momotaro" (without Gold).

## 2. Clusters and qualification

- **Cluster rule:** shared PI or institute, or at least 2 shared authors across papers, or shared germplasm or growth
  chamber. Cluster table: `data/inventory/momotaro_clusters.csv`.
- **Qualifying cluster:** at least one series that is detached, untreated (control arm allowed), wild type, of a
  cultivar accepted under section 1, with at least 4 ethylene points on one storage-time axis. A stated constant
  temperature counts fully; a cluster without one counts for the test only under the temperature-grid robustness
  rule (section 10).
- **Point counts** are counts of plotted or tabulated sampling times, taken by metadata subagents
  (`data/inventory/pointcounts.csv`), or "by design" counts from the methods where the figure was not counted.
- **Partly exposed (claim page section 4):** a cluster is partly exposed if any statement known before the freeze
  describes the direction, timing, size or shape of its untreated air-control ethylene series. Korea (Choi & Bae)
  is partly exposed. Partly exposed clusters never count toward G; they may enter a labelled secondary test (P1) if
  they qualify.

## 3. Inclusion, exclusion and flags

Exclusion rules (adapted from Ailsa Craig X1-X7; decided on design facts quoted against Methods text, never on
values, fit or residuals; when a series is excluded, results with it included are also reported where possible):

| Code | Rule |
|---|---|
| X1 | Not detached during the ethylene time course (on-vine stage series) |
| X2 | Ethylene-active treatment with no untreated control arm (1-MCP, ethylene/propylene, modified or controlled atmosphere, hot water or hot air, UV, wounding, pathogen, chilling, sound, active packaging); only the untreated control arm of such a study is used |
| X3 | Storage that keeps fruit enclosed without ethylene scrubbing for at least 12 h in every 24 h, outside short assay incubations |
| X4 | No stated constant storage temperature (development only; test clusters use the temperature-grid rule) |
| X5 | Not convertible to an ethylene production rate or to cumulative production per fruit mass, or no definable time origin |
| X6 | Duplicate of another series (same fruit or same figure; `data/inventory/momotaro_duplicates.csv`) |
| X7 | Digitised values cannot meet the tolerance rule after the fourth pass (section 5) |
| X9 | Inventory-only codes (not series rules): N-POINTS no plotted or tabulated ethylene time series; ACCESS full text not accessible; UNCONFIRMED series existence not shown |
| X8 | Storage below 12 C or above 25 C, or chilling then rewarming: outside the claim domain; used only in the 5 C stress test (C1-C3) or reported descriptively |

X3 is applied to how the fruit are stored between measurements: a static assay that seals the fruit only for the
measurement (A1: 2 h; A3: a fixed assay time, duration unstated, quality weakness "enclosure unstated"; GIF: 1 h)
is not storage enclosure.

Flags (kept, labelled, dropped in a sensitivity set): F1 enclosed 4-12 h per day; F2 handling stress (infiltration,
injection) in the control; F3 accumulation assay of at least 12 h; F4 start stage defined from the fruit's own
ethylene; F5 fewer than 4 points (kept under the inclusive-data rule, never counted for qualification).

## 4. Quality labels and weights (fixed now)

- **A:** at least 6 points, stated constant temperature, stated start stage, double digitisation within tolerance.
- **B:** 4-5 points, or one of: start stage inferred, unit prefix uncertain, enclosure unstated.
- **C:** 2-3 points, or two or more B weaknesses.
- **Weights:** equal per lab, then equal per experiment (paper) within a lab, then equal per series within an
  experiment, multiplied by a quality weight A = 1, B = 1, C = 0.5. So A1's individual-fruit traces together weigh
  as much as A3's three temperature series together. Labels never exclude. Sensitivity: all quality weights 1.
  Published SE/SD are not used as weights.

## 4a. Which series and which figure (fixed now)

- **Rate before cumulative:** when a paper shows both an ethylene rate and a cumulative ethylene figure for the same
  fruit, only the rate figure is used; a cumulative figure is used only when no rate figure exists. For A1 and A3
  this means the rate figures (A1 Fig. 2; A3 Fig. 2, rate against storage days).
- **A1 individual-fruit traces:** every trace in A1 Fig. 2 is a series. A trace is used if at least 4 of its points
  are digitised within tolerance by both passes; this is decided by the digitisation agreement statistics only.
- **A3:** the three temperature series (15, 20, 25 C) of Fig. 2.
- **Duplicates (X6):** if the same fruit appear in two figures or papers, the copy with more points is kept; on a tie,
  the earlier publication.
- **Cumulative differencing (only if a cumulative figure is ever used):** interval increments at or below zero are
  set to zero rate; sd_dig of an interval rate is propagated from the two cumulative points (independent passes,
  delta method on the log scale).

## 5. Error model and digitisation

- Observation scale: log(y + 0.1), y in µL C2H4 kg-1 h-1 (= nL g-1 h-1), fresh weight.
- Residual SD per point: sd = sqrt(sigma^2 + sd_dig^2), sigma shared and fitted, sd_dig the per-point
  digitisation SD on the log scale from the two independent passes.
- Primary likelihood Gaussian; sensitivity Student-t with nu = 4 (fixed).
- Digitisation: two independent passes per figure with stored axis calibration; agreement per series as % of the
  log y-range. Tolerance: per-point difference at most 5 % of the series' log y-range, or 0.05 log units, whichever is
  larger. Points outside tolerance go to a third pass (development) or to a fourth subagent (test, sealed); a point
  still outside after that is flagged and kept with sd_dig = half the pass difference; a series with more than half
  its points outside after the extra pass meets X7.

## 6. Units

- One scale per lab and unit basis (a log lab-scale term, section 7). Conversions logged in
  `data/experimental/units_log.csv` (to be created): nmol to µL by the ideal gas law at the stated storage
  temperature; µg to µL by molar mass 28.05 g mol-1 and the ideal gas law; per-fruit rates to per-kg only with a
  stated fruit mass; dry-weight rates kept on their own lab scale (never converted).
- Unit prefixes that cannot be read from the text (A1, A3) are checked visually at digitisation and recorded before
  any value is used.

## 7. Model, parameterisation and transfer table

- **Structure:** Gwanpua 2018 Eqs. 1, 2, 4 and 11 (climacteric fraction f, internal ethylene C), as restated in
  `model/ailsa_craig/simulate_ac.py` (imported unchanged, parity-tested).
- **Identifiable parameterisation:** fitted shared terms log theta (theta = kdiff Km_clim / Vmax at 25 C), log
  kclim at 25 C, and the take-off threshold f* reported as a derived constrained quantity; kdiff fixed at 15 d-1 at
  25 C (sensitivities 10 and 25); lab log-scales sum to zero; temperature terms anchored at 25 C. **f0:** A3's three series come
  from one harvest lot selected at one colour criterion, so they share **one** f0 (primary); per-series f0 is a
  sensitivity. Each A1 trace has its own f0 (individual fruit). f0 is parameterised on the logit gap scale above
  f*(T), as in the Ailsa Craig repaired pooling.
- **Parent source (R):** primary = the frozen Ailsa Craig refit (`results/ailsa_craig_fit/fit_qss_k15_lw_x4.json`,
  hash recorded at freeze) as the prior centre (log-normal priors, SD 1 on the log scale) and starting values;
  sensitivity = avocado Table 2 values as the prior centre. Reason: tomato is biologically closer; the Ailsa Craig
  values carry a known upward recovery bias (x1.10-1.36), which the sensitivity brackets.
- **Activation energy rule (decides E1/E2 and the primary model):** Ea_clim is fitted jointly with the other shared
  terms on A1 and A3, with a normal prior centred at 59 kJ/mol (SD 20 kJ/mol) and bounds 20-150 kJ/mol. **E1** needs
  all of:
  1. the **data-only** 95 % profile interval (likelihood without the Ea prior term) lies strictly inside 20-150 kJ/mol;
  2. the posterior SD of Ea_clim (Laplace approximation at the optimum) is at most 0.5 x the prior SD (10 kJ/mol);
  3. the estimate is not at a bound;
  4. **synthetic recovery** passes: true Ea_clim 35, 59 and 90 kJ/mol (other shared terms at the fitted values);
     50 replicates per truth at the real design (A1 and A3 time points, weights and sd_dig), residual noise at the
     fitted sigma plus the digitisation SD, seed 20261208; bias = median(estimate / truth) within 0.80-1.25 at
     every truth, and coverage of the 95 % profile interval at least 0.85 at every truth (coverage computed on the
     first 20 replicates per truth, to bound run time).
  Otherwise **E2**: the primary model uses 59 kJ/mol fixed. Either way the fitted value and all four checks are
  reported. Ea_diff 19 kJ/mol and Ea for Vmax 0 stay fixed (transferred assumptions). The range 15-25 C in one lab
  is narrow for an Arrhenius term; any E1 value is "a single-lab estimate".
- **E3 (external check of Ea):** not tested externally: neither external cluster has 2 or more temperatures.
- **5 C stress test (C1-C3):** outcome C3, not evaluable: no accessible 5 C Momotaro series (A5 is paywalled; the
  Mie 5 C series in A2-004 is low-O2 storage, X2).
- **Kept / refitted / per batch:** kept: model form, Ea_diff, Ea_Vmax, gas seed (quasi-steady-state start), density
  1000 kg m-3; refitted once (shared): theta, kclim at 25 C, and Ea_clim under the rule above; per batch: f0 per
  series, lab scale per lab and unit basis.
- **Observation model for cumulative ethylene (primary):** cumulative values are differenced into interval-mean
  rates and fitted against the model's integrated efflux over each interval divided by the interval length.
  **Sensitivity:** the cumulative curve fitted directly with AR(1) residuals.
- **Calibration acceptance (D1-D3):** no parameter at a bound; finite profile intervals for theta and kclim at
  25 C; recovery bias reported beside every estimate. **Fallback:** Ea_clim fixed at 59 kJ/mol and theta fixed at
  the Ailsa Craig value, fitting kclim at 25 C and f0 only.

## 8. Cold-start information rule (all models)

- **Mature-green start:** f0 = the development cluster's pooled mature-green gap above f*(T).
- **Breaker or turning start (used in the external check; pre-specified here without Momotaro test data):** f0 = expit(logit f*(T) + 0.05), the minimum gap used in the Ailsa Craig `cold_f0` rule,
  i.e. ripening just taking off. *Disclosure: written after Phase 1 showed that some candidate clusters start at
  turning or breaker (metadata only).*
- Lab scale 1 in cold start. Temperature: stated, or the grid in section 10.
- The comparators receive the same information. Mature-green start: the comparator starts at the development
  curve's day 0. Breaker or turning start: the comparator starts at the day on which the development SITAR mean
  curve first reaches 10 % of its rise on the log scale (from its day-0 value to its maximum), the comparator's own
  "ripening just taking off". Temperature enters through the same Arrhenius factor (the primary model's
  Ea_clim) on a 25 C-equivalent time axis.

## 9. Scores, comparators and decision rule

- **Primary score (development and test):** cold-start shape score: centred log(y + 0.1) RMSE per series (each
  series' observed and predicted log values centred on their own means over the observed times), mean per lab.
- **Warm score (secondary):** log(y + 0.1) RMSE on points 3 onward after fitting each model's two warm parameters
  on the first 2 points.
- **Primary cold comparator:** SITAR-type size-and-shift curve (`model/ailsa_craig/baseline_sitar.py` copied as a
  pre-planned adaptation; natural spline df 5, with 4 and 6 as sensitivities), fitted on the development series,
  with the information rule of section 8.
- **Also reported (no test):** naive (development mean of log(y + 0.1) in cold start; mean of the first 2 points
  in warm start); registered (peak-aligned) mean curve as `model/ailsa_craig/baseline_aligned.py`.
- **Warm comparator:** the SITAR-type curve with its shift and size fitted to the first 2 points under priors
  centred on the development values with SDs 5 d and 1 log unit (fixed; no cross-validation, because development is
  one cluster).
- **Margins (source: Ailsa Craig frozen margins):** cold: 10 % of the comparator's per-lab shape score; warm D:
  10 % of the warm comparator's per-lab warm score. Per cluster, "better" = d < -margin, "worse" = d > +margin.
- **[Not applicable after the no-go; kept for the record only.]** **Decision rule (external clusters only, G of 6 or more):** a win needs a lab-mean gain of at least 10 % over the
  comparator, at least 75 % of test clusters better, no cluster worse by more than 30 %, and the exact one-sided
  sign-flip test passing at 0.05; the sign-flip p is always reported. With G under 6, the claim page's descriptive
  and estimation rows apply.
- **Development:** calibration only (no leave-one-lab-out, no tuning, no development decision rule; one model, no
  candidate variants). Within-cluster experiment folds (A1 vs A3) are reported as within-lab fit checks.
- **Calibration outputs (primary product of the N2 study):** Ea_clim with its 95 % profile interval and synthetic
  recovery bias (E1/E2 rule, section 7); kclim at 25 C and f*(T) at 15, 20 and 25 C; theta with its interval; the
  per-temperature fit (log RMSE and shape score per series); and a leave-one-temperature-out check inside A3
  (fit two temperatures, predict the third in cold start), reported as a within-lab temperature check, never as
  external validation. Wording: "single-lab estimate".
- **Leave-one-temperature-out (all three folds, all reported):** in each fold, hold out one A3 temperature; refit
  theta, kclim at 25 C and (under E1) Ea_clim on the remaining A3 series plus A1 (A1 is left out of the 25 C fold,
  since it is at 25 C); the held-out series is predicted in cold start with the shared A3 f0 fitted on the training
  series (same harvest lot) and lab scale 1; the SITAR-type comparator is fitted on the same training series and its
  time axis is scaled with the same fold's Ea. Under E1, each fold has only two training temperatures, so Ea is
  determined by those two alone (with its prior); under E2 the check tests kclim and theta only, with Ea
  fixed. Score: the primary shape score per fold; reported, no verdict.

## 10. Split, external test and scoring

- **Split rule:** development = NARO NFRI / Chiba / Iwate (the only cluster with multi-temperature series; named in
  the brief); test = every other qualifying cluster that is not partly exposed. Whole clusters only.
- **External check after the no-go (revision 2; revision 3 after the blind series-list check):** one test cluster,
  GIF (A2-005 untreated control, 20 C, turning start, breaker rule of section 8). MIE (A2-003) meets X3: its fruit
  stayed in the closed desiccator, ventilated only every 24 h (design fact from the methods). As section 3 says, the
  excluded MIE series is still digitised (sealed) and its result is reported beside GIF as "excluded by X3, shown
  for completeness", never counted. Listed in `docs/momotaro_test_clusters.md`. The analysis is **descriptive
  only**: per cluster, the cold-start
  shape-score difference (model minus SITAR-type curve) and its class against the margin (better, worse, no clear
  difference); the warm-start difference is reported for both clusters, also descriptively. No test, no interval, no e-value decision. Sealed digitisation as the brief's
  Phase 4. Partly exposed KOR and the sensitivity-only Dotaerang series (B1-01, A1-002) are not scored.
- **[Not applicable after the no-go; kept for the record only.]** **Temperature-grid robustness rule** (both external clusters state their temperature): a test cluster without a stated constant temperature is predicted on the
  grid 19.0-25.0 C (step 0.5, weights N(22, 1.5)); it counts as better or worse only if its sign holds at every grid
  temperature.
- **[Not applicable after the no-go; kept for the record only.]** **Fixed sequence:** (1) cold superiority vs the SITAR-type curve; (2) only if (1) passes, warm non-inferiority at
  margin D. Analysis by G as on the claim page (descriptive at G = 1-2; estimation at 3-5 with a 90 % t interval,
  df = G - 1; exact sign-flip at 6 or more).
- **[Not applicable after the no-go; kept for the record only.]** **Power (exact sign-flip, one-sided 0.05, effect in between-lab SD units; from the Ailsa Craig test-B draft):**
  G = 6: 0.64 at 1 SD, 0.92 at 1.5 SD; G = 8: 0.79 / 0.98.
- **[Not applicable after the no-go; kept for the record only.]** **Betting e-value:** E = product over clusters of (1 + 0.5 s_j), s_j = +1 better, -1 worse, 0 no clear difference.
- **Scoring date:** scored once on 2027-01-31 (aligned with the project's data cutoff), or earlier the same day the
  frozen model is fitted if the scorer is ready, never twice; no early stop.
- **Scorer:** written from the frozen protocol alone, independently reviewed, hashed, dry-run on development only,
  run once under a lock (as `model/ailsa_craig/score_testA.py`).

## 11. Sensitivity families (pre-specified; seed 20261208)

Per-series A3 f0; Ea_clim prior SD 40 kJ/mol and flat (bounds only); Ea_diff 10 and 30 kJ/mol; digitisation at 0, 1 and 2 x sd_dig; kdiff 10 / 15 / 25 d-1; parent source (Ailsa
Craig vs avocado); Student-t nu = 4; cumulative AR(1) observation model; SITAR df 4 / 6; quality weights all 1;
cultivar sets strict 'Momotaro', "unverified Momotaro-named" and "pink Momotaro"; flags F1-F5 dropped.

## 12. Series list and go/no-go (metadata only, 2026-12-08)

Sources: `data/inventory/momotaro_screening.csv`, `momotaro_clusters.csv`, `design_D1-D3.csv`,
`verify_hokkaido_korea.csv`, `pointcounts.csv`. Point counts are counts of plotted or tabulated sampling times; no
value was reported or viewed by this session.

**Development (cluster DEV), qualifying series:** A1 (25 C, mature green, individual-fruit traces of about 21-22
points; two traces uncounted), A3 (15, 20 and 25 C, mature green, 15-19 points each). A2, A7 and B2-C17 do not
supply series; A4-A6 and the other NFRI records were not accessible.

**Possible test clusters:**

| Cluster | Best series (design only) | Points | Cultivar | Status |
|---|---|---|---|---|
| HOK Hokkaido | air control at 15 and 20 C (B1) | 0 plotted or tabulated (ethylene in text only; two independent checks) | Momotaro | fails qualification; dissertation (print only) unchecked |
| KOR Korea (partly exposed) | C1 untreated control, 20 C, mature green | unclear (full text not found by any route); 2003 abstract: 0 | Supermomotaro | not shown; never a primary test |
| SNT Seoul Tech | E1 untreated control, 20 C, breaker | unclear (paywalled) | Dotaerang (outside the primary group) | not confirmed |
| OKA Okayama | none readable | unclear (paywalled or scanned) | unclear | not confirmed |
| GIF Gifu | A2-005 untreated control, 20 C, turning start (breaker rule) | 12 (low-confidence count) | Momotaro (Japanese institution) | qualifies by metadata |
| MIE Mie | A2-003 normal atmosphere, 25 C, mature green | 14 | 桃太郎 | qualified by point count on 12-08; **X3 on 12-10** (closed desiccator, ventilated every 24 h): excluded, shown only |

Sensitivity-only series (cultivars outside the primary group): KOR B1-01 (Dotaerang, breaker, 4 then 20 C and 20 C,
7 and 6 points); NAS A1-002 (Dotaerang, mature green, 23 C, 4 points).

**Go/no-go (claim page section 4, applied literally):**

| Condition | Result |
|---|---|
| (0) development cluster has a qualifying mature-green series | **met** (A1, A3) |
| (1) cultivar definition accepts the Momotaro-series rows | **met** on breeding grounds plus the Japanese-institution seed-source rule (section 1, disclosed as written after Phase 1 metadata) |
| (2) Hokkaido has an air-control series of at least 4 points | **not met**: 0 plotted or tabulated points in every accessible record |
| (3) Choi & Bae have at least 4 points from mature green | **not shown**: full text unavailable; the 2003 version has no ethylene figure or table |
| (4) a further cluster counts toward G | **met**: Gifu and Mie, both found by the documented Phase 1 search |

**Decision: NO-GO (outcome N1).** Conditions (2) and (3) fail, and the claim page keeps (3) even when (4) gives two
primary clusters. Under the general rule (development plus at least 2 test clusters) the count would be met (DEV,
GIF, MIE; G = 2, descriptive only), but the Momotaro block requires conditions (2) and (3) explicitly. The no-go needs
the student's approval. This draft and the inventory are hashed and committed as they stand, so any restart cannot be
re-planned around data seen since.

**Approval (2026-12-10):** the student delegated the decision in chat ("do what's best and more aligned with reaching
the ultimate research goal"). The AI accepted the no-go as recorded and chose option (a) plus the exploratory
external check of section 10 (revision 2). Reason: the arm's unique value for the project goal is a tomato
temperature factor (multi-temperature series in one lab), which the single-lab calibration delivers; the two labs
found by the search give an honest, labelled first look at transfer without any claim.

## 13. After the no-go: what each result may say (revision 2)

| Result | Allowed wording |
|---|---|
| Calibration fits A1 and A3 | "Single-lab calibration: the model can be fitted to one lab's Momotaro data at 15-25 C. Calibration is not validation." |
| Ea_clim meets E1 | "A single-lab estimate of the climacteric activation energy for Momotaro: X kJ/mol (95 % profile interval ...), replacing the avocado value for this lab." |
| Ea_clim fails E1 | "The data do not identify Ea_clim; the avocado value (59 kJ/mol) is kept." |
| Leave-one-temperature-out in A3 | "Within one lab, the model fitted at two temperatures predicted the third with shape score ...; this is a within-lab check." |
| External check (GIF) | "Exploratory, after a failed go/no-go, one external lab: the model's cold-start shape score was better than / worse than / not clearly different from the comparator's." MIE beside it as "excluded by X3, shown for completeness". Never "validated", "generalises", "significant" or "confirms". |
