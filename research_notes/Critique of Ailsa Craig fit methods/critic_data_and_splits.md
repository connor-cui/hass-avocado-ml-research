# Critique of the Ailsa Craig data and split decisions (independent skeptical review, 2026-12-02)

Scope: the data-selection, verification and train/test-split decisions behind the Gwanpua (2018) ethylene-module fit to Ailsa Craig (AC). Files read: `docs/ailsa_craig_fit_plan.md`, `data/experimental/ailsa_craig/EXTRACTION_SPEC.md`, `results/ailsa_craig_fit/stage1_audit.md`, `results/ailsa_craig_fit/stage3_audit.md` (for context only), `verification/pass1_vs_pass2.csv`, `verification/pass3_report.md`, `Ailsa_Craig_Integrated.csv` (all 64 series, checked with a script), reviews YOK09, SAL07, GAM20, MA16, CAN09, LI20, WU26 and ITO21, and the split and scoring code in `model/ailsa_craig/fit_ac.py` and `evaluate_ac.py`, to see how the decisions are actually carried out. No project file was changed.

Local sources are cited by path relative to `D:\Connor's_Drive\Codex_Editing\`. Severity scale: **Critical** (could invalidate a headline conclusion), **Major** (biases estimates or test results, or makes them uninterpretable), **Minor** (hygiene or documentation, or a small bias).

---

## Q1. Are the development-set inclusion rules sound and applied consistently?

### Takeaway
The rule as written is "detached fruit, stated constant temperature". In practice the set is "control arms of treatment experiments": every one of the 8 development labs carries at least one handling flag. In 4 of the 8 labs the "air" control sat in a closed container for hours or days, which breaks the model's `C2H4_out = 0` assumption. The rule is also applied unevenly: ITO21 stays in although its temperature is inferred, CAN09's wounded arms are excluded while MA16's infiltrated and pedicel-cut fruit are kept, and 9 of the 13 development series are labelled "Support", not "Core", by the project's own reviews.

### Cited Findings
- The development set is 13 series from 8 labs: YOK09, SAL07, GAM20 (MG/BR/EO), MA16 (MG1/MG2/MG3), ITO21, LI20-AIR, WU26-F2B and CAN09 (MGH/RRH). Together they give 106 data points, 8 of them below 0.5 uL/kg/h (my count from the CSV). — [plan](docs/ailsa_craig_fit_plan.md); `model/ailsa_craig/fit_ac.py` (`DEV_SERIES`)
- The spec defines Core as "detached, constant temperature, >= 4 points". The CSV Applicability column marks only 4 development series Core: YOK09, GAM20-MG, MA16-MG1 and ITO21. SAL07, GAM20-BR/EO, MA16-MG2/MG3, LI20-AIR, WU26-F2B and CAN09-MGH/RRH are "Support". CAN09 has 3 points per series, so it fails the Core definition outright. — `data/experimental/ailsa_craig/EXTRACTION_SPEC.md`; `Ailsa_Craig_Integrated.csv`
- **LI20 air control:** "kept in an air-tight 1-l plastic container", atmosphere replenished every 24 h (Methods) or every 12 h (legend). The reviewer estimated that 2-10 uL/L of the fruit's own ethylene and 1-2% CO2 could build up, and rated this "**Severe** (for use as normal ripening)". The verdict was "Support only ... The self-enclosure and the 72 h span rule out Core use". — `reviews/LI20.md` §3, §7, §8
- **WU26 control:** "MG stage fruits were placed in sealed containers ... The gas environments were replenished every 24 h for 3 cycles. CON = air." Rated Moderate; "WT reached breaker after only 2 d". — `reviews/WU26.md` §3, §7
- **YOK09 control:** stored "in an airtight chamber with soda lime at 24 C. Fruit were removed from the chamber daily for ventilation". There was no ethylene scrubber, so the fruit's own ethylene could build up for up to 24 h. Rated Moderate. — `reviews/YOK09.md` §3
- **GAM20 controls:** sealed for 20 h in a 30 L airtight barrel (mock 1-MCP) with unknown fruit load. Day 0-3 are unobserved; the first point is day 4. — `reviews/GAM20.md` §3, §7
- **MA16 controls:** pedicel removed "just before treatment" (a fresh stem-end wound), then vacuum infiltration (-0.02 MPa) with heat-inactivated enzyme buffer. "A wound/infiltration response is visible": the controls show a transient peaking at 5 h. MG1/MG2/MG3 were classified **by their ethylene rate** at harvest (0-0.1 / 0.1-0.4 / 0.4-0.7 nL/g/h). — `reviews/MA16.md` §2, §3
- **CAN09:** the wounded arms (7 punctures plus 10 uL water) are excluded because "wounding raises ethylene vs healthy". The healthy fruit were dipped in 10% bleach, held "in high humidity" (ventilation not stated), and measured as 3-5 fruit pooled in one 500 mL jar. — `reviews/CAN09.md`; `Ailsa_Craig_Integrated.csv`
- **ITO21:** Pass 3 says "the Fig 3C storage temperature is not stated. 25 C is inferred". The legend says "just before breaker" and the text says "mature green". Pass 3 recommended that the plan list ITO21 as "25 C (inferred)" and test whether leaving it out changes the fit. — `verification/pass3_report.md` §1, §3.3
- The fitted Km_clim is 3.8e-4 mol m-3, which the audit converts to about 9 uL/L (95% profile CI 5.1e-5 to 1.7e-3). — `results/ailsa_craig_fit/stage3_audit.md`
- The plan fixes `C2H4_out = 0 (air)`, justified as "detached fruit in air". — [plan](docs/ailsa_craig_fit_plan.md) model table
- In tomato, attached fruit of a low-ethylene line had "significantly more internal ethylene" than detached fruit. Klee concluded "The higher ethylene content can fully account for the observed faster on-the-vine ripening", which shows that ripening rate is sensitive to small changes in ambient or internal ethylene. — [Klee 1993, Plant Physiol 102:911](https://pmc.ncbi.nlm.nih.gov/articles/PMC158863)

### Inferences (issues, severity, fixes)

**1.1 Closed-container "air" controls break the `C_out = 0` boundary condition. Critical.**
- *What is wrong.* LI20, WU26, YOK09 and GAM20 (4 of 8 labs, 6 of 13 series) stored their controls in closed volumes. The ethylene that builds up (estimated in the low uL/L range for LI20) is the same order as the fitted Km_clim (about 9 uL/L) and above the 0.1-1 uL/L tomato threshold the plan itself cites.
- *Why it matters.* In Eq. 1 the exchange term is kdiff·(C - C_out). A non-zero C_out raises internal ethylene and speeds up autocatalysis. Neither the lab scale (which only rescales measured output) nor the shared parameters can represent this, so it is absorbed by:
  - f_clim,0, which stops meaning "ripeness at harvest" and contaminates the cold-start median f0 per stage;
  - the shared kclim and Km_clim, which become biased toward faster autocatalysis.
- The LI20 reviewer rated this Severe and recommended against Core use. The plan put LI20 into the development set anyway, with no recorded reason.
- *Fix.*
  1. Preferred: model the headspace explicitly for the enclosed series, using a C_out(t) ODE with container volume, an assumed fruit load (range-bounded where unstated) and the refresh interval.
  2. At minimum, add a pre-registered sensitivity fit without LI20 and WU26, the two worst cases (multi-day sealing, no scrubbing), plus a fit restricted to the free-air labs (SAL07, MA16, ITO21, CAN09). Report whether Vmax, kclim and Km_clim move by more than their profile CIs.
  3. Add an "enclosed" flag as a covariate on f0 in Stage 4.

**1.2 The inclusion rule is applied inconsistently. Major.**
- *ITO21.* By the stated rule ("stated constant temperature"), ITO21 belongs in test set A, not the development set. Keeping it means the rule was relaxed after the data were seen.
  - *Fix:* either (a) move ITO21 to test A, or (b) restate the rule as "stated or reliably inferable from the same paper" *before scoring*, fit ITO21 with T as a nuisance parameter (prior 25 ± 1.5 C), and run the leave-ITO21-out sensitivity that Pass 3 already asked for.
  - Note that under (b), WAN14 or GAR24 might also qualify if "room temperature" could be pinned down from other papers by the same groups. Decide that question explicitly rather than leaving it implicit.
- *Wounding.* CAN09's wounded arms are excluded for wounding, yet MA16 (pedicel excision plus vacuum infiltration, with a documented wound/infiltration ethylene transient) is kept.
  - *Fix:* treat both the same way. Either flag MA16 as "wounded/infiltrated" and run a leave-MA16-out sensitivity (MA16 carries 23% of the fitting weight, see 5.2), or justify in writing why a stem-end wound plus infiltration differs from punctures. Note that infiltration fills intercellular gas spaces, which acts directly on kdiff, the parameter the audit already finds non-identifiable with Km_clim.
- *Support series used as calibration.* 9 of 13 development series are "Support" by the reviews.
  - *Fix:* write down why the development rule overrides the Applicability labels. Report a Core-only fit (4 series, 4 labs) as a robustness check, even though it is underpowered.

**1.3 MA16 stages are defined by the outcome. Minor-Major.**
- MG1/MG2/MG3 were assigned by their day-0 ethylene rate, so their day-0 values are fixed by the selection rule.
- The cold-start map (`STAGE` in `evaluate_ac.py`) puts MA16-MG1 in the same "MG" group as colour-defined MG fruit (YOK09, SAL07, LI20 and others), which mixes two different maturity scales.
- *Fix:* label MA16 stages "ethylene-defined" and keep them out of the colour-based stage medians, or use them only for the within-lab f0 ordering check.

**1.4 CAN09 adds little and carries hidden pooling. Minor.**
- CAN09 gives 3 points per series with no error bars. Each value is the mean of 3 jars, each holding 3-5 fruit, which is a pooled-fruit measurement unlike the single-fruit jars elsewhere.
- In leave-one-lab-out (LOLO) warm-start scoring, only 1 point per CAN09 series is scored.
- Keeping it is defensible (it is the only red-ripe tail at 20 C), but give its LOLO fold a "low information" flag and do not let it count as one of the "6 of 8 labs" in the Stage 4 rule.

### Gaps
- Fruit load per container is unstated in LI20, WU26, YOK09 and GAM20, so the build-up can only be bounded, not calculated.
- Whether vacuum infiltration measurably changes the later climacteric timing in tomato was not established from the sources read.

---

## Q2. Is "one paper = one lab" a sound grouping, and are there duplicates, shared controls or leakage?

### Takeaway
Grouping by paper prefix is a reasonable first unit, but several papers are not independent. Institutions and collaborations cut across the development set and both test sets: Cornell/BTI spans development (SAL07) and 3 of the 4 test-A series; Zhejiang University has two development "labs"; China Agricultural University links MA16 to test-B series. Known duplicates were correctly excluded. A more subtle leak is that LOLO folds are started from the full-data optimum, and LOLO has already been used to choose between model variants.

### Cited Findings
- `lab_of()` defines the lab as the Dataset ID prefix, i.e. the paper. — `model/ailsa_craig/fit_ac.py`
- Lab-group strings in the CSV:
  - SAL07 is "Rose lab, Cornell".
  - Test A: BAR12 is "Barry lab, MSU (with Giovannoni, BTI)", CHY24 is "Giovannoni lab, BTI", GAR24 is "Kao-Kniffin lab, Cornell (with J. Giovannoni)", and WAN14 is Huazhong.
  - LI20 ("Chen/Grierson group, Zhejiang University") and WU26 ("Xian Li / Xiaoyong Zhao, Zhejiang University") are both in the development set.
  - MA16 is "Guiqin Qu lab, College of Food Science and Nutritional Engineering, China Agricultural University"; test-B GAO18/GAO20 are "Fu Da-Qi / Zhu Benzhong / Luo Yunbo lab, China Agricultural University".
  - YOK09 lists "Kubo/Inaba lab, Okayama University (with NARO Tsu)" and ITO21 is "Ito lab, NARO".
  - — `Ailsa_Craig_Integrated.csv` (Lab group column)
- MA16's AC seed was "kindly provided by Dr. Jim Giovannoni" (BTI). — `reviews/MA16.md` §1
- Test B includes 7 series from one lab ("Chen Guoping / Hu Zongli lab, Chongqing University": DON13, DON14, GUO17, XIE14, YIN18, ZHA18, ZHA18B) and about 10 Giovannoni-lab series (BAR05, CHY25 x4, MCQ20 x2, SHI18, VRE09, WAN19 x2). — `Ailsa_Craig_Integrated.csv`
- Duplicates excluded: DON14 (values 3.29/9.88/5.20 against DON13's 3.35/9.95/5.28), WAN19-F2C (duplicates F2B except one point), and CHH22, which is flagged as a duplicate of the user's workbook series CHE22. My pairwise value scan found no other near-identical development or test-A series. — [plan](docs/ailsa_craig_fit_plan.md); `Ailsa_Craig_Integrated.csv`; my script check
- In each LOLO fold, the candidate starts include `x_map`, the full-data optimum (fitted *with* the held-out lab), "plus fresh Latin-hypercube starts". — `model/ailsa_craig/evaluate_ac.py` `_lolo_fold`
- `results/ailsa_craig_fit/` already holds LOLO outputs for several variants (`qss_k15`, `qss_k15_ea`, `qss_k15_ripe`, `qss_k15_tail`) and fits at kdiff 10/15/25. The Stage 3 audit uses LOLO scores to choose between options. — `results/ailsa_craig_fit/` listing; `stage3_audit.md`
- Ecological meta-analysis guidance: nonindependence (shared studies, groups or designs) should be modelled or tested by sensitivity analysis, and its sources reported. — [Noble et al. 2017, Mol Ecol 26:2410](https://researchportalplus.anu.edu.au/en/publications/nonindependence-and-sensitivity-analyses-in-ecological-and-evolut/)
- A search-result summary of Song et al. (2020, *Ecology*) says a random effect for paper is often not enough, and that structures such as "studies from the same lab group" also create nonindependence. I could not open the full text to verify the reported figures. — [Song et al. 2020 (PDF)](https://osenberglab.ecology.uga.edu/wp-content/uploads/Publications/2020Song-Ecology.pdf) (unverified)
- Cochrane: counting a shared control group in two comparisons double-counts it and creates a unit-of-analysis error. MECIR requires avoiding "double-counting of participants". — [Cochrane MECIR C61-C73](https://www.cochrane.org/authors/handbooks-and-manuals/mecir-manual/standards-conduct-new-cochrane-intervention-reviews-c1-c75/performing-review-c24-c75/synthesizing-results-included-studies-c61-c73); [Cochrane training: other outcomes and designs](https://resources.cochrane.org/sites/resources.cochrane.org/files/uploads/Trainers/ATM%20Other%20outcomes%20and%20study%20designs%20Jan2021_0.pdf)

### Inferences (issues, severity, fixes)

**2.1 Test set A is not 4 independent labs, and it is linked to the development set. Major.**
- Three of the four test-A series come from the Giovannoni/BTI network, which also supplied MA16's seed. SAL07 (development) is in the same Ithaca greenhouse/assay community.
- Cold-start predictions for test A therefore borrow from a related cluster, and test-A results behave like about 2 clusters, not 4.
- *Fix:* report test A per series and per institution cluster (BTI-network vs Huazhong). Do not describe it as "4 independent labs".

**2.2 Development labs that share an institution are split across folds. Minor-Major.**
- LI20 and WU26 (both Zhejiang) sit in separate folds, so each fold's "new lab" has a sibling in training.
- *Fix:* add a leave-one-*institution*-out sensitivity (merge LI20 + WU26; optionally YOK09 + ITO21, which share the NARO link) and report it beside the 8-fold LOLO. Roberts et al. 2017 warn that blocks must contain the whole dependence structure (see Q6).

**2.3 Test B is dominated by two labs. Major (if test B is scored as a pool).**
- Chongqing (7 series) and BTI (about 10) would decide any pooled test-B statistic.
- *Fix:* aggregate test B to one score per lab (median over that lab's series) before averaging, as Cochrane advises for shared controls. Treat the Chongqing series as possibly reusing WT control material across papers, which is common practice and cannot be ruled out because their values differ only slightly.

**2.4 LOLO starts from the full-data optimum. Minor.**
- This is a mild information leak, and it can make "fold estimates are stable" look more convincing than it is: only 12 of 55 full-data starts reached the best cost, so the objective is multimodal.
- *Fix:* rerun the folds with Latin-hypercube starts only. Report whether the best fold solution ever came from `x_map`.

**2.5 LOLO is now a model-selection tool, not an unbiased error estimate. Major.**
- Several structural variants and kdiff settings have been compared on LOLO. Choosing the best by LOLO and then reporting its LOLO score is optimistic.
- Test A is the only untouched check, which makes Q3's problems with test A more important.
- *Fix:* report LOLO for *all* variants tried, not just the chosen one. Freeze the choice and score test A once.

**2.6 Cross-file duplicate risk. Minor.**
- CHH22 duplicates the workbook's CHE22, and the LI20 stage series also exists in the workbook as `OTHER-PDF-b97d861b1e`.
- *Fix:* add a `duplicate_of` column, and add a merge guard to any script that combines the AC CSV with `Ethylene_Integrated_536_With_Hue.xlsx`.

### Gaps
- Whether the Chongqing and BTI series reuse the same WT control fruit across papers cannot be settled from the figures.
- Seed source is unstated for most papers, so "lab" mixes environment, protocol and possibly seed lot.

---

## Q3. Are the locked test sets valid tests?

### Takeaway
Test A is a fair but weak test, for four reasons: one of its four series has a time-origin/stage bug in the scoring code; only BAR12 contains a full rise; ±3 C of unknown temperature means about ±28% uncertainty in the rate; and absolute levels will mostly measure the unknown lab scale. Test B (on-vine stage series) is not a valid test of a postharvest model's predictive accuracy. Its "anchor at breaker" is undefined, because the AC fit has no colour module. It should be reported as a descriptive plausibility check, not as validation.

### Cited Findings
- Test A is "detached labs without a stated temperature, predicted with T = 22 +/- 3 C: BAR12, CHY24 (30H only), GAR24, WAN14". Test B is "all on-vine series. Model anchored at breaker; compare log-ratios (B+3/B, B+7/B, peak day after breaker). No scale or shift fitted." — [plan](docs/ailsa_craig_fit_plan.md)
- The colour modules are out of scope for AC: "No AC paper gives colour over time on the same fruit." — [plan](docs/ailsa_craig_fit_plan.md) §Goal 3
- **CHY24-F1F-30H:**
  - Time Origin: "Days after breaker, detached (harvested at 30 DPA ...)", t = 0, 5, 10, 15, with values 8.38 → 0.71 (declining).
  - Notes: "breaker ~4.0 d after harvest".
  - In `evaluate_ac.py`, `STAGE["CHY24-F1F-30H"] = "MG"`, so cold start would simulate an MG fruit from t = 0, while t = 0 is in fact breaker, about 4 days after harvest.
  - — `Ailsa_Craig_Integrated.csv`; `model/ailsa_craig/evaluate_ac.py`
- Test-A content:
  - BAR12: 10 daily points from MG, full rise (peak 18.5, the highest level in the set).
  - GAR24: 4 points from breaker, box-plot medians.
  - WAN14: 6 points from breaker, unit printed as "ml" and read as uL, daily 4 h sealing, error type unstated.
  - CHY24-30H: 4 post-breaker points.
  - — `Ailsa_Craig_Integrated.csv`
- The `STAGE` cold-start groups are MG, lateMG and "BR+". "BR+" combines GAM20-BR, GAM20-EO, ITO21 ("just before breaker") and CAN09-RRH (red ripe). — `model/ailsa_craig/evaluate_ac.py`
- Stage 3: cold-start mechanistic log-RMSE is 1.62, against 0.88 for the naive model, "because a new lab's harvest maturity (f_clim,0) is unknown and a small f0 error moves the peak by days". — `results/ailsa_craig_fit/stage3_audit.md`
- On-vine series characteristics (from the CSV notes):
  - Each point is a separate fruit picked at a stage (cross-sectional).
  - Many assays are long sealed incubations ("24 h sealed assay" in DON13, GUO17, ZHA18, YIN18, LIU16; "17 h sealed" in CIG22).
  - Greenhouse temperatures fluctuate.
  - Stage-to-day mapping is approximate or absent (ELS16, HU20).
  - — `Ailsa_Craig_Integrated.csv`
- Attached and detached tomato fruit can differ in internal ethylene and ripening speed (shown for a low-ethylene transgenic line). — [Klee 1993](https://pmc.ncbi.nlm.nih.gov/articles/PMC158863)

### Inferences (issues, severity, fixes)

**3.1 Test B cannot test the postharvest model as designed. Critical (if presented as validation).**
- *Breaker has no model definition.* With the colour module excluded, the model has no state that marks breaker. Choosing which f_clim or ethylene level counts as "breaker" is a free choice that, made after seeing test B, could be tuned to pass.
- *The series are not one fruit over time.* Each point is a different fruit, often assayed after harvest wounding in 17-24 h sealed jars (which accumulate ethylene and stimulate it further), on attached fruit (plant supply and attachment effects) at fluctuating greenhouse temperature.
- *Resolution is too coarse.* With points at B, B+4 and B+7, "peak day after breaker" can only be resolved to 3-4 days.
- A pass or fail therefore says little about the mechanism.
- *Fix:*
  1. Rename test B "on-vine plausibility check (descriptive)", and keep it out of any validation claim.
  2. Before scoring, define breaker from development data that have a known breaker time (ITO21 is "days after breaker"; WU26's text says breaker at day 2), e.g. "breaker = the time when predicted efflux first exceeds X% of peak", with X fixed now.
  3. Exclude or separately flag series with 17-24 h sealed assays.
  4. Score one value per lab (2.3).

**3.2 CHY24-30H is configured with the wrong time origin and stage. Major.**
- Its axis starts at breaker, but it is labelled "MG" and would be simulated from harvest-at-t = 0, so its cold-start score would be wrong by construction.
- *Fix (before test A is unlocked):* either shift its time to days after harvest (t + 4.0, with ±1 d uncertainty taken from the Fig 1d reading) and keep "MG", or keep the breaker origin and assign it to the breaker group. Pre-register which.
- Also audit every test-A and development series for the same mismatch. ITO21 ("days after breaker", detached "just before breaker") has the same kind of ambiguity inside the development set.

**3.3 Test A has limited power and its metric is dominated by nuisance parameters. Major.**
- With Ea_clim fixed at 59 kJ/mol, a ±3 C temperature uncertainty around 22 C changes the rate by exp[(59000/8.314)(1/292.15 - 1/295.15)] ≈ ×/÷ 1.28 (my calculation), i.e. a ±28% timing uncertainty, about ±2 d on an 8-day time to peak.
- Absolute levels in cold start depend on the lab scale (prior SD 0.6, roughly ×/÷ 1.8), and BAR12's peak of 18.5 sits well above the development peaks (5-12).
- Only BAR12 tests onset. The other three series are mostly decline phases from breaker.
- *Fix:* pre-register three test-A metrics: (i) a scale-free shape score (log-ratios, peak-day error) that integrates over the T prior; (ii) a warm-start score; (iii) absolute cold-start log-RMSE, reported but not used for decisions. Report BAR12 separately as the only full-rise test.

**3.4 The "BR+" cold-start group mixes very different stages. Major (shared with the cold-start note).**
- "BR+" pools breaker, early orange and red ripe fruit, and EO and RR are each represented by one series.
- When GAM20 or CAN09 is held out, the stage median is computed from a different stage.
- *Fix:* use an ordinal maturity score (MG = 0, BR = 1, EO/pink = 2, RR = 3) and regress logit f0 on it within the training folds, or exclude RR and EO from cold start and score them warm only.

### Gaps
- No AC source gives a measured attached-versus-detached comparison for wild-type AC, so the size of the on-vine bias cannot be quantified.
- Bench temperatures for BAR12, GAR24, WAN14 and CHY24 might be recoverable from other papers by the same labs. This was not checked.

---

## Q4. Is the data verification sufficient, and are the digitisation error floor and the SAL07 axis handled correctly?

### Takeaway
The verification is unusually careful for literature-digitised data: two passes, text cross-checks, vector extraction for MA16, and exact table values for CAN09. But it checks marker *position*, not the systematic errors that matter most here: axis labels, units, day placement, and values near zero. The error floor in the code is weaker than the one the audit recommends. On the log(y + 0.1) scale, the SAL07 baseline ambiguity alone is larger than the fitted residual SD.

### Cited Findings
- Pass 2 flagged a point only if its difference exceeded "max(2 x tolerance, 5% of peak, 0.15)". For SAL07 the threshold was 2.32 uL/kg/h, while SAL07's days 0-1 values are 0.83. — `verification/pass1_vs_pass2.csv`; `stage1_audit.md`
- `pass1_vs_pass2.csv` lists MA16-AF1-MG2 and MG3 as "CHECK" with 9 and 10 points over threshold, because they were compared against the MG1 series. The audit text says "all OK" and records that MG2/MG3 "could not be re-digitised blind". LI20-F2A-STAGE and WU26-F1F-WT have "NO MATCHING PASS 2 SERIES". — `verification/pass1_vs_pass2.csv`; `stage1_audit.md`
- SAL07 y-axis: labelled 0, 2, 6, 10, 14, 18 with equal 30 px gaps. The bottom "0" is at -2.06 on the linear scale, so days 0-1 read 0.83 (linear) or 1.43 (literal label). The same figure also prints CO2 in "mL/g/h", which is about 1000x too high for tomato. Day placement is uncertain by about ±0.5 d, and the tolerance "does not include the day-placement uncertainty ... or the y-label ambiguity". — `reviews/SAL07.md`
- Recommended floor: sd_dig = sqrt((0.03y)^2 + max(tol_i, 0.01·FS)^2), with both terms doubled for line-only, hidden, box-plot or low-resolution points, and 0 for table values. — `verification/pass3_report.md` §4
- Implemented floor: `sd_dig = sqrt((0.03*y)^2 + tol^2)/(y + 0.1)`, with no full-scale term, no doubling and no time-axis term. — `model/ailsa_craig/fit_ac.py`
- Fitted log-scale residual sigma is 0.45. — `stage3_audit.md`
- MA16-MG1 day 0 and day 1 are recorded as 0.002 with SD 0: the markers "lie on the x axis (written as 0.002, i.e. 0 within tolerance)". — `reviews/MA16.md`
- GAM20: MG drops 84 → 25 pmol (-70%) and BR drops 65 → 22 (-67%) on day 11, while "None of the 1-MCP curves dips on day 11". The reviewer concludes it "may be a real post-peak fall or a measurement-day artefact". — `reviews/GAM20.md` §7
- Literature on digitisation accuracy:
  - WebPlotDigitizer gave inter-rater ICC > 0.95, but percent differences from true values of 0.23-30.35% for a continuous outcome, depending on the figure. The authors recommend reporting the estimation and running sensitivity analyses on pooled results. — [Burda et al. 2017, Res Synth Methods 8:258](https://pubmed.ncbi.nlm.nih.gov/28268241)
  - Software extraction was faster with higher inter-rater agreement, and agreement with the original data was about 73-75% for software against 66-69% for manual reading. — [Jelicic Kadic et al. 2016, J Clin Epidemiol](https://pubmed.ncbi.nlm.nih.gov/26780258/)
  - Data-extraction error rates in systematic reviews reach up to 50% (8-42% in one study, depending on outcome), and errors often influenced effect estimates. — [Mathes, Klaßen & Pieper 2017, BMC Med Res Methodol 17:152](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704562)

### Inferences (issues, severity, fixes)

**4.1 The checks cannot see systematic errors. Major.**
- Two digitisers reading the same mislabelled axis agree perfectly, so passes 1 and 2 cannot detect the SAL07 label error, the WAN14 "ml" unit, or day-placement errors on line-only curves. Pass 3 caught some of these by reading the text, but it cannot resolve them.
- *Fix:* carry the alternative readings as explicit scenarios, and refit with each:
  - SAL07 days 0-1 at 0.83 or 1.43;
  - SAL07 time shifted by ±0.5 d;
  - WAN14 at ×1 (uL) or ×1000 (only to show that ×1000 is impossible).
- Report the changes in parameters and scores. This is the "sensitivity analysis on pooled results" that Burda et al. recommend.

**4.2 Low values drive the log-scale fit but are the least reliable. Major.**
- The SAL07 alternative baseline readings differ by ln(1.53/0.93) ≈ 0.50 log units, more than the fitted sigma of 0.45 (my calculation).
- YOK09 day 1 (0.14 ± 0.09) and BAR12 days 1-3 are hidden or overlapping markers.
- MA16's 0.002 values are non-detects treated as numbers.
- The +0.1 offset partly hides these differences, but it is arbitrary relative to each assay's detection limit.
- *Fix:*
  1. Treat values below a per-study detection limit as left-censored (a Tobit-type likelihood term). When the limit is unstated, use the lowest positive value plotted in that figure.
  2. Implement the audit's full error floor, including the full-scale term and the doubling rules.
  3. Add a time-axis term σ_t·|dy/dt| for line-only or ambiguous-day series (SAL07: σ_t = 0.5 d). At SAL07 day 2 the slope is about 3-4 uL/kg/h per day, so this adds about ±2 uL/kg/h on a value of 3.8.

**4.3 The documented floor and the implemented floor differ. Minor.**
- *Fix:* either implement the documented formula or amend the audit to describe what the code does. A reviewer re-running Stage 4 from the documents would otherwise get different weights.

**4.4 The pass-2 record is inconsistent. Minor.**
- *Fix:* annotate the two MA16 "CHECK" rows as "not re-digitised (vector source); mismatch is against MG1, not an error", and add a pass-2 status column (re-digitised / vector / table / not checked).
- Note that test-B series received no pass 2 or pass 3 at all. That asymmetry in data quality should be stated wherever test-B results appear.

**4.5 GAM20's day-11 dip is probably a shared measurement-day artefact. Minor (Major for GAM20-MG peak height).**
- A same-day drop of about 70% in two independent fruit sets, absent from the treated arms measured alongside them, points to a day effect, not biology.
- *Fix:* use a heavy-tailed (Student-t) residual, or a lab × day random effect for GAM20. At minimum, run a sensitivity fit with day 11 removed.

**4.6 Using the paper's SD/SE as weights. Agree with not doing it, but say so.**
- Reported SE (n = 3) and SD values are mixed, and many are missing (7 of 27 in GAM20, 6 of 12 in YOK09). Using a single estimated residual SD is the right default. State explicitly that published error bars are not used as weights, and why.

### Gaps
- No validation study specific to digitising line-only, smoothed curves (as in SAL07) was found.
- The typical detection limit of the GC-FID headspace assays in these papers is not reported.

---

## Q5. Are 8 labs / 13 series enough, and is the weighting appropriate?

### Takeaway
The data are enough to estimate 2-3 shared kinetic parameters at 20-25 C (Stage 3 finds Vmax and kclim identifiable). They are not enough for: between-lab variance (the prior SD of 0.6 is fixed, not learned); a stage-specific cold-start f0; temperature dependence (only 20, 24 and 25 C); lab-bootstrap intervals; or the Stage 4 rule "improves ≥ 6 of 8 labs". Weighting per series hands MA16 and GAM20 almost half the fit.

### Cited Findings
- Parameter count:
  - 3 free shared parameters (kdiff fixed in the main variant);
  - 13 logit f0 values with prior logit(0.24), SD 2.5;
  - 8 lab log-scales with prior SD 0.6 and a sum-to-zero penalty (SD 0.05);
  - 1 residual sigma.
  - That is 25 parameters for 106 points, with temperatures of only 20, 24 and 25 C.
  - — `model/ailsa_craig/fit_ac.py`; `stage3_audit.md`
- Residuals are weighted 1/sqrt(n_series), i.e. equal total weight per *series*. MA16 (3 series) and GAM20 (3 series) therefore carry 6/13 ≈ 46% of the data weight; CAN09 carries 15%; each single-series lab 7.7% (my calculation). — `model/ailsa_craig/fit_ac.py`
- Ea_clim free fit: 36,900 J/mol with CI 1,800-100,000, "not identifiable from 20-25 C data". — `stage3_audit.md`
- Stage 4 decision rule: "improve >= 6 of 8 labs ... with a lab-bootstrap interval excluding zero". — [plan](docs/ailsa_craig_fit_plan.md)
- With few clusters (5-30), standard cluster-robust tests over-reject (about 10% against a nominal 5%). Cluster bootstrap-t, especially the *wild* cluster bootstrap, restores the correct size. — [Cameron, Gelbach & Miller 2008, Rev Econ Stat 90:414](https://www.nber.org/papers/t0344)
- Repeated-measures versus destructive sampling is not stated for MA16, GAM20, LI20, WU26 or CAN09, which is relevant to the within-series correlation. — `reviews/MA16.md` §4; `reviews/GAM20.md` §4; `reviews/LI20.md` §4; `reviews/WU26.md` §4; `reviews/CAN09.md`
- A curve fitted to averaged data cannot be assumed to describe individuals; averaging individual curves can change their functional form (e.g., averaging exponentials yields a power-like curve). — [Estes 1956, Psychol Bull 53:134 (via secondary summary)](https://link.springer.com/article/10.3758/BF03211315); [scilit record](https://www.scilit.net/publications/3a71c5d556a8a631ca31ec66c584373b)
- MA16-MG1 SD (n = 12 fruit) is larger than the mean during onset (d2: 0.16 ± 0.29; d3: 0.72 ± 1.02), indicating asynchronous fruit. The SAL07 review rates "averaging fruit with different onset times" Moderate for peak-rate parameters. — `Ailsa_Craig_Integrated.csv`; `reviews/SAL07.md` §7

### Inferences (issues, severity, fixes)

**5.1 Too few clusters for the inference planned. Major.**
- An 8-cluster percentile bootstrap is unreliable, and "6 of 8 labs" has a large chance component: if an addition truly does nothing, the probability that it improves 6 or more of 8 labs by chance is 37/256 ≈ 14% (binomial, my calculation).
- *Fix:* use a wild cluster bootstrap or a permutation test over labs. Report exact sign-test p-values. Treat "8 labs" as enough for estimation, not for confirming improvements.

**5.2 Per-series weighting favours multi-series labs. Major.**
- MA16 and GAM20 are also the two most-manipulated labs (infiltration; barrel sealing plus a day-11 artefact).
- *Fix:* two-level weights, equal per lab and then equal per series within lab, to match the per-lab LOLO metric. Keep per-series weighting as a sensitivity.

**5.3 Mean curves are not single-fruit curves. Major (for interpretation).**
- Gwanpua's model describes one fruit. Fitting it to means of asynchronous fruit lowers the apparent kclim and broadens the peak.
- A right-skewed spread of onset times would also produce part of the slow post-peak tail the Stage 3 audit attributes to structure (rise SD 1.5 d against decline SD 7.2 d).
- *Fix:* state in the limitations that the parameters are "population-mean-curve" parameters. If any paper gives individual-fruit data, use it to estimate how much fruit-to-fruit asynchrony there is. Before attributing the asymmetric tail to a missing mechanism (Stage 3, Option 2), test whether averaging over plausible onset spreads (e.g., SD of 1-2 d) reproduces it.

**5.4 Coverage is thin for what the cold-start and temperature claims need. Major.**
- Development temperatures are only 20, 24 and 25 C.
- Five stage strata exist: MG (7 series), lateMG (2), BR (2), EO (1) and RR (1).
- *Fix:* report temperature effects as "transferred, not estimated". Do not claim cold-start generalisation for stages with fewer than 3 labs. Prioritise finding more detached constant-temperature AC series (e.g., MA16 Additional file 5's extra control, YOK09 Supplementary Fig S1's second WT run) over adding model terms.

### Gaps
- No formal power analysis exists for LOLO with 8 clusters in a nonlinear ODE setting. The 14% chance figure is a simple binomial bound, not a simulation.

---

## Q6. What does the meta-analysis and data-extraction literature say about pooling digitised curves from heterogeneous studies?

### Takeaway
Pooling is acceptable if (a) between-study heterogeneity is modelled rather than assumed away, (b) dependence above the study level (same lab, shared controls) is modelled or tested by sensitivity analysis, (c) validation holds out whole groups, (d) digitisation is reported and tested by sensitivity analysis, and (e) extraction is checked by more than one person. The project does (c) and much of (e) well. It is weaker on (b) and on running the sensitivity analyses in (a) and (d).

### Cited Findings
- **Group-held-out validation.** Random cross-validation on structured data underestimates prediction error. Block cross-validation by group should be used "wherever dependence structures exist", but blocking can force extrapolation. — [Roberts et al. 2017, Ecography 40:913](https://findanexpert.unimelb.edu.au/scholarlywork/1186691-cross-validation-strategies-for-data-with-temporal--spatial--hierarchical--or-phylogenetic-structure)
- **Nonindependence.** Meta-analysts should test how data-quality inclusion choices and assumptions about dependence change the results, and should report the sources of nonindependence. — [Noble et al. 2017](https://researchportalplus.anu.edu.au/en/publications/nonindependence-and-sensitivity-analyses-in-ecological-and-evolut/)
- **Shared controls.** Counting one control in several comparisons is a unit-of-analysis error. Fixes are to split the control, combine the arms, or model the correlation. — [Cochrane MECIR](https://www.cochrane.org/authors/handbooks-and-manuals/mecir-manual/standards-conduct-new-cochrane-intervention-reviews-c1-c75/performing-review-c24-c75/synthesizing-results-included-studies-c61-c73); [Cochrane training](https://resources.cochrane.org/sites/resources.cochrane.org/files/uploads/Trainers/ATM%20Other%20outcomes%20and%20study%20designs%20Jan2021_0.pdf)
- **Digitised data.** Report that values were estimated from figures, and run sensitivity analyses on pooled results. Error depends on the figure (0.2-30% for continuous outcomes). — [Burda et al. 2017](https://pubmed.ncbi.nlm.nih.gov/28268241)
- **Software over manual reading.** Software extraction gives better agreement with source data than manual reading. — [Jelicic Kadic et al. 2016](https://pubmed.ncbi.nlm.nih.gov/26780258/)
- **Extraction errors are common.** Rates reach up to 50%, which supports checks by a second extractor. — [Mathes et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704562)
- **Averaged curves.** Inference from group-averaged curves to individual-level processes is hazardous when individuals differ. — [Estes 1956 (secondary)](https://link.springer.com/article/10.3758/BF03211315)
- **Few clusters.** Inference with few clusters needs small-sample corrections such as the wild cluster bootstrap. — [Cameron et al. 2008](https://www.nber.org/papers/t0344)

### Inferences
- The project's hierarchical structure (shared parameters, a per-series f0, a per-lab scale) is a sensible random-effects analogue for pooling curves.
- Missing pieces, all of which the literature asks for:
  1. a dependence level above "paper" (institution or collaboration);
  2. sensitivity analyses on inclusion choices (enclosed controls, infiltrated fruit, inferred temperature, Support-labelled series);
  3. sensitivity analyses on digitisation scenarios (SAL07 axis, day placement);
  4. small-cluster-correct inference.
- None of the four needs new data. They are reanalyses of what already exists.

### Gaps
- I found no published guidance specific to pooling digitised *time-course* curves (as opposed to effect sizes) for mechanistic ODE calibration. The guidance above is transferred from effect-size meta-analysis, ecology and econometrics.
- I could not verify the Song et al. (2020) figures on extra random effects (PDF not readable through the fetch tool).

---

## Q7. Which decisions are sound, and why?

### Takeaway
The core design is good:
- splits fixed before fitting;
- grouping by lab;
- careful per-paper reviews with severity ratings;
- duplicate exclusion;
- verification in two to three passes;
- honest exclusion of the colour module.

Most of the problems above are about applying these good principles consistently, not about the principles themselves.

### Cited Findings
- **Splits and test-locking.** Splits were "fixed now, before fitting", locked tests are "scored once, after the development choices are frozen", and Stage 3 confirms that test sets A and B "have NOT been scored". — [plan](docs/ailsa_craig_fit_plan.md); `stage3_audit.md`
- **Group held-out validation.** LOLO refits everything within each fold. This matches the group-blocked cross-validation recommended by Roberts et al. 2017. — `evaluate_ac.py`; [Roberts et al. 2017](https://findanexpert.unimelb.edu.au/scholarlywork/1186691-cross-validation-strategies-for-data-with-temporal--spatial--hierarchical--or-phylogenetic-structure)
- **Baseline fitted inside folds.** The empirical template baseline is refitted on training labs only in every fold (`tp = fit_template(train)`), so the baseline does not leak. — `model/ailsa_craig/evaluate_ac.py`
- **Exclusions.** CAN09 wounded arms, LUE10 (chilled 28 d with no unchilled control), DON14 and WAN19-F2C (duplicates) are all excluded, and CHY24 15H/20H (abnormal-maturity arms) are reported separately. — [plan](docs/ailsa_craig_fit_plan.md); `Ailsa_Craig_Integrated.csv`
- **Extraction quality.** MA16 values were taken from PDF vector paths (tolerance 0.01) and cross-checked against the raster. CAN09 values are table numbers. GAM20 and YOK09 used two automated passes plus manual decisions, and recorded hidden or ambiguous error bars as blank instead of guessing. — `reviews/MA16.md`; `reviews/GAM20.md`; `reviews/YOK09.md`
- **Text cross-checks.** Pass 3 checked values against the text (GAM20 1-MCP peak delays reproduced exactly; WAN14 6.21 against the text's 6; ITO21 peak ratios within about 1 point) and corrected 6 metadata errors (e.g., WU26 assay). — `verification/pass3_report.md`
- **Colour module.** Excluding it for AC is justified because no AC paper gives colour over time on the same fruit as the ethylene. — `verification/pass3_report.md` §2
- **Fit scale and weighting.** A log scale with equal weight per series stops long series dominating, and the lab scale factor has a penalty (unpenalised scales would destroy identifiability). — [plan](docs/ailsa_craig_fit_plan.md)

### Inferences
- **Agree: lab-level hold-out.** It is the right unit for the question asked ("predict labs it was not fitted on"). Only the definition of "lab" needs widening (2.2).
- **Agree: excluding the CAN09 wounded arms, LUE10 and the duplicates.** Each is a clear, pre-specified departure from "untreated AC". The only problem is inconsistency with MA16 (1.2).
- **Agree, with conditions: locking test A.** The idea is right, but fix CHY24's time origin and pre-register the metrics (3.2, 3.3) *before* unlocking. Once scored, test A cannot be repaired.
- **Agree: reporting CHY24 15H/20H separately.** Harvest at 15-20 DPA is far outside normal MG.
- **Agree: a single estimated residual SD rather than published SE/SD weights.** Published error bars are too sparse and mixed (SE vs SD, n = 3).
- **Partly agree: equal weight per series.** It is better than per point, but it should be per lab, then per series (5.2).
- **Partly agree: treating mock-treated controls as "untreated".** This is acceptable as a pragmatic necessity, since almost every AC time course comes from a treatment study. But it should be treated as a modelled or sensitivity-tested factor, not left as a note (1.1).

### Gaps
- None for this section.

---

## Priority fix list (in order)

1. **Before test A is unlocked:** fix CHY24-30H's time origin and stage (3.2). Pre-register test-A metrics, including scale-free ones (3.3). Define "breaker" for test B from development data, or demote test B to descriptive (3.1).
2. **Sensitivity analyses that need no new data:**
   - without LI20 + WU26 (enclosure);
   - without MA16 (infiltration/wound);
   - without ITO21 (inferred temperature);
   - Core-only;
   - SAL07 baseline and ±0.5 d scenarios;
   - GAM20 without day 11;
   - leave-one-institution-out.
   - Report the shift in shared parameters against their profile CIs (1.1, 1.2, 4.1, 4.5, 2.2).
3. **Error and weighting model:**
   - left-censor non-detects;
   - implement the documented error floor, plus a time-axis term;
   - weight per lab, then per series (4.2, 4.3, 5.2).
4. **Inference:** use a wild cluster bootstrap or lab permutation in place of the 8-lab percentile bootstrap. Report LOLO for every variant tried. Rerun folds without starting from the full-data optimum (5.1, 2.5, 2.4).
5. **Headspace model for the enclosed controls,** as the principled fix for the `C_out = 0` violation (1.1).
6. **Documentation:**
   - annotate the pass-2 CHECK rows;
   - record why the development rule overrides the "Support" labels;
   - group test results by institution cluster;
   - add a `duplicate_of` guard for the workbook (4.4, 1.2, 2.1, 2.6).
