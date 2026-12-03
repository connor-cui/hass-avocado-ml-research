# Hass/tomato transfer ISEF scope: project state, gap analysis and Dec 2026 - May 2027 plan

Planning notes only. ISEF 2026-27 rules forbid generative AI writing the research plan, abstract or poster and require an AI prompt log ([grand_award_patterns.md](D:/Connor's_Drive/squallnet-live/docs/research/grand_award_patterns.md), citing ISEF Rules Book 2026-27). Any headline wording below is a target structure for Connor to rephrase in his own words, not text to submit.

All paths are under `D:/Connor's_Drive/Codex_Editing/` unless stated. Files read: `reports/SUMMARY.md`, `reports/ML research results (2026-11-30).md`, `reports/Research-standard checklist (2026-12-01).md`, `reports/Critique of Ailsa Craig fit methods.md`, `reports/Tomato cultivar ethylene datasets.md` (opening only), `model/hass_thermal_time/README.md`, `docs/ailsa_craig_fit_plan.md`, `results/ailsa_craig_fit/stage3_audit.md` (opening), `AGENTS.md`, and `D:/Connor's_Drive/squallnet-live/docs/research/grand_award_patterns.md`. Not read in full (time limit): `reports/Fitting Gwanpua model to Ailsa Craig.md` (opening only), the other `model/hass_*/README.md` files (taken from SUMMARY.md), `results/dataset_audit/`, `results/ailsa_craig_fit/stage4_audit.md`.

## Q1. What results exist, and which are confirmatory, exploratory or withdrawn?

### Takeaway
The methods are research-grade (preregistration with hashes, grouped validation, adversarial review, errata), but no external result is confirmatory yet; SUMMARY.md says so directly. The candidate ISEF headline (a Gwanpua temperature factor rescues cross-temperature shelf-life forecasts) has one decisive preregistered cell (S1 T5: blind ML 11.79 d MAE vs 2.89 d, about 4x) and otherwise rests on an exploratory post-review re-analysis. The tomato (Ailsa Craig) fit currently fails its own predictive gate, and a critique traced the worst failure to an evaluation bug, not to the model.

### Cited Findings

Project-level status
- "Evidence: exploratory beyond one harvest per question. No external Hass result is confirmatory yet." — [reports/SUMMARY.md](reports/SUMMARY.md)
- SUMMARY.md opens with "Every analysis below was planned in advance", yet labels items 4, 5 and 7 exploratory and item 1's 70-90% claim comes from the exploratory scale-factor analysis. Treat "planned in advance" as protocol-written-first, not as confirmatory. — [reports/SUMMARY.md](reports/SUMMARY.md); [model/hass_thermal_time/README.md](model/hass_thermal_time/README.md)
- Checklist verdict: "Neither study has a confirmatory external result yet"; preregistration is "partly met" because timing is hash-verifiable only for the tomato amendment-4 run and the Hass freeze. Tomato external validation: not met. Independent replication: not met for either. — [reports/Research-standard checklist (2026-12-01).md](<reports/Research-standard checklist (2026-12-01).md>)

Hass cross-temperature (the core of the proposed headline) — data: Xavier et al. 2024, 478 fruit (T10 192, T20 143, Tamb 143, room mean 18.7 C), one Portuguese harvest, one visual stage (1-5) per fruit-day; integrity check passed (slopes -4.390, -2.116, -1.929 reproduced) — [model/hass_thermal_time/README.md](model/hass_thermal_time/README.md)
- Protocol hash-stamped before download, but "The exact hashed text was not archived", so deviations-only-afterwards cannot be verified independently. — same file
- Preregistered C1 (thermal minus blind MAE, days, 95% bootstrap): S1 (train 20 C, test 10 C) T5 **-8.9 [-9.7, -8.1]** decisive; S1 T3 +0.57 [0.17, 0.97]; S2 T3 -0.59 [-0.82, -0.34]; S2 T5 +0.98 [0.24, 1.67]; only S1 T5 is beyond the 0.5-day margin. — same file
- Design flaws found by review: with one training temperature "thermal-time ML" equals blind ML times a constant (2.63 or 1/2.63); ML is close to a population mean (S1 predictions vary by only 0.03-0.30 days); unequal eligibility window biases the T3 cells. — same file
- Preregistered MAE table (days): S1 T5 population median 11.68, blind ML 11.79, ML x 2.63 **2.89**, ML x 3.35 (hue) 9.09, median x 2.79 4.48. S2 T5: blind ML 3.38, ML x 2.63 4.36 (worse), median x 2.79 1.36. S3 T5: ML with temperature input 1.12 best; learned warp 1.61. — same file
- C2 (S3): learned warp worse than temperature-as-input by +0.49 days [0.45, 0.52]; learned Ea (35 / 55 kJ/mol) not clean temperature sensitivities. — same file
- Exploratory (post-review) scale-factor analysis, all fruit with an observed event: factor 1 gives S1 T5 11.68, S2 T5 12.17; Gwanpua firmness factor 2.63-2.79 gives S1 T5 3.14-4.48, S2 T5 0.93-1.36, S1 T3 1.33-1.77, S2 T3 0.62-0.72; hue factor 3.35 gives S1 T5 9.49; paper's own summary slopes (2.07) give S1 T5 2.85. Claim: firmness factor "removes 70-90% of the cross-temperature error"; hue pathway (Ea 275 kJ/mol) overshoots. — same file
- Frozen hypotheses: H2 (secondary) not falsified, observed 10/20 ratio of median T3 = 2.5, inside frozen 2.13-4.60 (pre-known summary 2.07 was outside, so not foregone; interval spans a factor 2.2). H3 failed (room temperature not slower than 20 C, ratio 1.0). — same file
- Per-fruit skill is near chance: C-index about 0.5-0.69 (S1/S2), below 0.5 for thermal variants in S3; C-index computed only after review (deviation 2). 80% conformal intervals cover 0-44% in S1/S2. — same file

Other Hass results (from the summary)
- H1 colour on 9,899 unseen photos: observed 10/20 colour-change ratio 2.94 [2.73, 3.10] inside frozen 2.71-6.65 — not falsified but fragile: a one-day origin shift gives 2.55 (falsified) and the dataset paper does not define day 0. — [reports/SUMMARY.md](reports/SUMMARY.md)
- Multistate: end-of-shelf-life CV 6-13% between fruit; per-temperature medians and a stage-by-day lookup beat a hidden-Markov Arrhenius model and "match or beat the published image CNN". — same file
- Semi-Markov (exploratory): 20 -> 10 C MAE 1.94 vs 4.34 days for scaled median; gain is a temperature-independent lag, not per-fruit forecasting. — same file
- Cranfield firmness (360 fruit): published Gwanpua firmness model does not fit cold-chained fruit (softening from day 0); cross-harvest comparison mixed and exploratory. — same file
- Activation energy meta (exploratory): Xavier harvest 58-63 kJ/mol vs about 67 implied by Gwanpua firmness timing; pooling effectively 2 harvests. — same file
- Direct ML (each preregistered and hashed): Study 2b met (MDN posterior estimator 8 ms vs 14-17 min MCMC, calibrated on 1,000 held-out simulations; a follow-up after Study 2 failed); Study 1 met as non-inferiority (neural softening term 80.4 Hz CV error vs GP 78.8, mechanism 93.9; fails unseen ethylene treatment at 226.7; law not identifiable); Study 3 not met (0.138 vs 0.132 nmol/kg/s). — same file

Withdrawn after review — [reports/SUMMARY.md](reports/SUMMARY.md)
- "The mechanism transfers better than ML" (Cranfield v1 counted 300 fruit as 900).
- "Labels alone lose to photos, so deep learning is needed" (lookup table beats the image CNN at 20 C and room temperature).
- "Matches Gwanpua's climacteric 59 kJ/mol" (circular comparison).
- "First per-fruit model that beats the strongest baseline" (semi-Markov; only 20 -> 10 C passes and it is a population lag).
- "The UDE recovers a readable softening law".
- Tomato pooling "~2x" gain overstated; about 1.5x with converged fits; diagnostics double-counted. — [reports/ML research results (2026-11-30).md](<reports/ML research results (2026-11-30).md>)

Tomato work, current state
- Wild-type pooling study (`model/ml_calibration/`): partial pooling beat single-series calibration in 3 of 4 publications at k = 2 (Rojito, harvested at turning, got worse; adding five cultivars hurt cherry). 4 publications confound temperature, maturity, lab; all digitised; Ustun temperature assumed 20 C; no external validation. — [reports/ML research results (2026-11-30).md](<reports/ML research results (2026-11-30).md>); [reports/Research-standard checklist (2026-12-01).md](<reports/Research-standard checklist (2026-12-01).md>)
- Ailsa Craig dataset: 31 AC datasets from 27 papers, about 14 lab groups; all figure-only (digitised) except one Dryad stage table; AC lacks HSV hue (only three papers report instrumental colour). — [reports/Tomato cultivar ethylene datasets.md](<reports/Tomato cultivar ethylene datasets.md>)
- AC plan (written 2026-12-02 before fitting): ethylene module only (Eqs. 1, 2, 4, 11); colour and firmness out of scope; 8 development labs (YOK09 24 C, SAL07 20 C, GAM20 20 C, MA16 25 C, ITO21 25 C, LI20 25 C, WU26 25 C, CAN09 20 C) with leave-one-lab-out; locked test A = BAR12, CHY24-30H, GAR24, WAN14 (temperature unstated, assumed 22 +/- 3 C); test B = on-vine shape only; Ea_clim 59 and Ea_diff 19 kJ/mol transferred from avocado and fixed; ML decision rule >= 10% LOLO log-RMSE gain, bootstrap CI excluding zero, >= 6/8 labs, permutation control, same direction on test A. — [docs/ailsa_craig_fit_plan.md](docs/ailsa_craig_fit_plan.md)
- Stage 3 verdict: "fit PASSES; predictive gate FAILS against the empirical baseline"; test sets A and B not scored. LOLO log(y+0.1) RMSE, cold / warm: mechanistic Ea fixed 1.62 / 0.76; Ea free 1.37 / 0.79; naive 0.88 / 1.32; empirical asymmetric template 0.95 / **0.56**. Vmax 0.100 (CI 0.061-0.165), kclim_ref 0.174, Km_clim about 9 uL/L weakly identifiable (factor about 30), kdiff fixed 15 d-1 (collinear with Km, 29.7), **Ea_clim free fit 36,900 J/mol, CI 1,800-100,000: not identifiable from 20-25 C data**. Fitted f0 orders correctly with harvest maturity. Structural limit: model gives a time-symmetric peak; data rise SD 1.5 d vs decline SD 7.2 d. — [results/ailsa_craig_fit/stage3_audit.md](results/ailsa_craig_fit/stage3_audit.md)
- Critique: the cold-start failure is an evaluation bug. The cold rule pools median f0 per stage ignoring temperature; pooled MG median 0.1375 sits just below take-off threshold f*(20 C) = 0.1396 (f* 0.1079 at 24 C, 0.1015 at 25 C), so all three 20 C MG series were predicted never to ripen (cold peaks 0.0001-0.002 vs observed 2.4-12.2 uL/kg/h). Approximate gap-pooled rerun: cold mechanistic about 1.6 -> about 0.88, level with naive; needs a full per-fold refit. — [reports/Critique of Ailsa Craig fit methods.md](<reports/Critique of Ailsa Craig fit methods.md>)
- Critique: a lab-weighted population mean curve on 25 C-equivalent days scores cold 0.746 / 0.781 / 0.841 (bandwidths 1/2/4 d; chosen after seeing results), beating naive 0.883, template 0.953, KRR 0.905 and the mechanism. On cold peak-day error the mechanism (1.92 d) already beats the template (2.38 d). — same file
- Critique: both Stage 4 "WORKS" verdicts fail exact tests: after Holm correction stacking (p 0.156) and KRR (0.094) fail; "Gwanpua + stacking" is 65-75% template and gains only +0.027 over the template (sign-flip p = 0.33); KRR matched by a two-parameter linear recalibration and loses to the best baseline. Shuffled control permutes globally, not across labs; `decide()` omits the control and the test-A criterion. "≥6 of 8 labs" is reached by a null addition 14.5% of the time. — same file
- Critique, data: 4 of 8 dev labs (LI20, WU26, YOK09, GAM20; 6 of 13 series) kept "air" controls in closed containers (LI20 estimated 2-10 uL/L self-ethylene); ITO21 temperature inferred, so belongs in test A by the written rule; MA16 manipulated yet about 23% of weight; MA16 + GAM20 carry 46% of the fit; 3 of 4 test-A series from the Giovannoni/BTI network (about 2 clusters, not 4); **CHY24-30H time axis starts at breaker, about 4.0 d after harvest, but is labelled MG**; only BAR12 has a full rise; +/-3 C unknown temperature means about x/÷1.28 in rate (+/-2 d on an 8-day peak); test B cannot validate a postharvest model; template form and Q10 = 2 were chosen in exploratory fits that included test-A series, so template/stacking test-A results are partly exposed. — same file
- Critique: the "ripe" extension was fitted from a wrong initial condition; its cold gain (1.62 -> 0.94) probably comes from removing the threshold collapse. — same file

### Inferences
- The defensible preregistered number for a headline is S1 T5: temperature-blind ML MAE 11.79 d vs 2.89 d with the frozen firmness factor (about 4.1x; computed from the table), with the caveat that this "thermal ML" is blind ML times a constant. The reverse direction (S2 T5) went the wrong way in the preregistered table (3.38 -> 4.36) but the right way in the exploratory all-fruit analysis (12.17 -> 0.93-1.36); the difference comes from the eligibility window. A judge will ask why; Connor must be able to explain it.
- The "factor" is a physics prior (one Arrhenius ratio), not learned ML. The honest framing is "the temperature law, not the learner, carries the generalisation" (the README's own conclusion), which makes the ML component a strong negative/positioning result rather than a new learner.
- The tomato half cannot currently test transfer *across temperature*: the AC development data span only 20-25 C and Ea is unidentifiable there. What tomato can test is transfer of the *model structure across species* (and cross-lab), plus a weak 20 vs 25 C check.

### Gaps
- Did not read the other `model/hass_*/README.md` files or `results/dataset_audit/` directly; their numbers above are as stated in SUMMARY.md.
- Did not verify whether `stage4_audit.md` or any post-critique refit already applied the gap-pooling fix (critique says "still needs a full per-fold refit").
- The cherry emission discrepancy ([0,1,11,28,8] audited vs [0,1,11,29,10] protected) is still awaiting Connor's sign-off per the checklist.

## Q2. Score against the ISEF Grand Award levers (L1-L7)

### Takeaway
As it stands the project reaches L3 well and L1/L4/L5 partly, which by the patterns document maps to a 2nd-3rd profile. A 1st-tier profile needs a confirmatory factor-level L1 win on data frozen before scoring (ideally Connor's own new harvest, which also supplies L2 and L4) and a real second case (L5).

### Cited Findings
- Levers: L1 named incumbent beaten by a factor; L2 new artifact (new dataset, self-collected ground truth); L3 mechanism; L4 validation beyond test split (field trials, external cohorts); L5 general method shown on a second case; L6 deployable endpoint; L7 uncrowded question. — [grand_award_patterns.md](D:/Connor's_Drive/squallnet-live/docs/research/grand_award_patterns.md)
- "Strong, rigorous, physics-anchored projects that answered one question with a modest gain usually stopped at 2nd"; public-data ML on crowded topics clustered at 3rd-4th; P(1st or 2nd) about 7% of finalists; a project delivering L1-L7 is estimated (author judgment, unsourced) at roughly 15-25% conditional on reaching ISEF. — same file
- Rubric: creativity and impact 20, interview 25 of presentation 35; one judge per 15-minute interview; the interview tests limitations and "degree of independence". — same file
- Regional fair likely merges categories with less specialised judges; clarity matters more there. — same file

### Inferences (scores are my judgment, 0-3 scale: 0 absent, 3 strong)
| Lever | Now | Reachable by May 2027 | Basis |
|---|---|---|---|
| L1 incumbent by a factor | 1.5 | 2.5-3 | ~4x vs temperature-blind ML in one preregistered cell (S1 T5); incumbents available: temperature-blind ML, population median, published Gwanpua hue pathway (9.09-9.49 d, overshoots), published image CNN (already matched/beaten by a lookup). Needs a frozen, blind repeat. |
| L2 new artifact | 1 | 2.5 | The AC compilation (31 datasets, ~14 labs, digitised and reviewed) is a real artifact; a self-collected two-temperature Hass (or tomato) harvest with day 0 defined would be strong. |
| L3 mechanism | 2.5 | 3 | Gwanpua ODE; the threshold f*(T) insight (fitted f0 = distance to a temperature-dependent take-off threshold) is a genuine mechanistic finding if Connor can explain it. |
| L4 beyond test split | 1 | 2.5 | Only frozen H1/H2 on a public harvest (fragile). A new harvest with frozen forecasts, plus locked tomato test A by institution cluster, would reach it. |
| L5 second case | 0.5 | 2 | Tomato is the intended second case, but it currently fails its gate and cannot test temperature transfer (Ea unidentifiable at 20-25 C). Informative failure still counts if pre-registered. |
| L6 deployable endpoint | 0 | 1.5 | A simple shelf-life calculator (storage temperature + day-0 stage -> forecast with interval) is cheap; conformal coverage currently 0-44% cross-temperature, so intervals must be fixed first. |
| L7 uncrowded | 2 | 2 | Postharvest ripening kinetics + ML is not a crowded ISEF theme like coral or wildfire (no ISEF abstract search was run for this topic; see gaps). |

### Gaps
- No ISEF abstract database search was run for prior avocado/tomato ripening projects; the L7 score is unverified.
- The 15-25% conditional odds in the patterns doc are explicitly unsourced judgment.

## Q3. Strongest honest headline and incumbents

### Takeaway
The strongest honest claim is a temperature-transfer claim on Hass with a tomato structural-transfer test as the second case: one physics temperature factor, frozen in advance from the published mechanism, cuts cross-temperature shelf-life error by a factor of several against temperature-blind ML, while per-fruit ML adds little; and the same mechanism, transferred to tomato, predicts new labs at least as well as a population mean curve only once its temperature-dependent take-off threshold is respected (or fails to, reported as such).

### Cited Findings
- Candidate factor: S1 T5 blind ML 11.79 d vs ML x 2.63 2.89 d (preregistered); exploratory all-fruit 11.68 -> 3.14-4.48 (S1 T5) and 12.17 -> 0.93-1.36 (S2 T5); hue pathway factor fails (9.09-9.49). — [model/hass_thermal_time/README.md](model/hass_thermal_time/README.md)
- Strongest available per-fruit incumbents already win at known temperature: per-temperature medians match/beat the published image CNN. — [reports/SUMMARY.md](reports/SUMMARY.md)
- Tomato incumbents the mechanism must beat: population mean curve (cold 0.746-0.841), asymmetric template (warm 0.56), naive constant (cold 0.88). — [reports/Critique of Ailsa Craig fit methods.md](<reports/Critique of Ailsa Craig fit methods.md>); [results/ailsa_craig_fit/stage3_audit.md](results/ailsa_craig_fit/stage3_audit.md)

### Inferences
- Named incumbents, in order of judge appeal: (1) temperature-blind ML (the "standard ML" incumbent; the factor win is here); (2) Gwanpua 2018 as published, hue pathway (shows which published pathway transfers and which does not); (3) population median/mean curve (the honest hardest baseline; must be shown); (4) published image CNN (only for the known-temperature task; current result is a tie/lookup win, so do not headline it).
- Headline "factor-level" target for the confirmatory test: at least 3x lower T5 (end-of-shelf-life) MAE than temperature-blind ML when forecasting an unseen storage temperature, with a bootstrap interval excluding 2x, AND no worse than the scaled population median. The existing data suggest 2.6-4x is realistic; 10x is not, unless the comparison is against the unadjusted median in the reverse split (which is a weaker incumbent).
- The one figure a judge should see: a two-panel plot, MAE (days) at the unseen temperature for temperature-blind ML vs physics-factor vs per-fruit ML vs median, for Hass (frozen forecast on the new harvest) and the matching panel for tomato cross-lab (mean curve vs mechanism with and without threshold-aware pooling). Plus an inset of the f*(T) threshold explaining why naive pooling failed.
- Tomato success vs informative failure: success = threshold-aware mechanistic cold start beats the pre-registered mean-curve baseline on locked test A (reported by institution cluster, BAR12 as the only full-rise test). Informative failure = it ties or loses, which says the structure transfers across species for timing (peak-day error) but not for level/shape (symmetric peak, missing slow decline); this is publishable as a limitation if pre-registered.

### Gaps
- No tomato data at two or more distinct temperatures within the AC development set beyond 20 vs 24-25 C, so a true tomato "temperature transfer" result is not available from existing data.

## Q4. Fixes required before locked tomato test set A is scored

### Takeaway
Test A can be used once, and it is weak (about 2 independent clusters, one full rise), so every fix must be frozen and hashed before it is unlocked. The critique lists them explicitly.

### Cited Findings (all from [reports/Critique of Ailsa Craig fit methods.md](<reports/Critique of Ailsa Craig fit methods.md>))
- Threshold-aware cold start: pool logit(f0) - logit(f*(T)) or 25 C-equivalent time to peak; full LOLO refit per fold (approximate effect 1.6 -> 0.88).
- Warm start: empirical training-fold prior on gap-scale f0; reject below-threshold solutions.
- Score the mean prediction over f0 uncertainty; add CRPS / interval score and 50%/90% coverage; peak-day error and log peak-height ratio.
- Add the lab-weighted mean-curve baseline with one pre-registered bandwidth.
- Repair the decision rule: one primary comparison per task (warm: best addition vs template; cold: best addition vs mean curve), exact sign-flip test, Holm for the rest, lab-block permutation control, code the test-A-direction criterion; require 7/8 rather than 6/8 labs.
- Fix CHY24-30H time origin (starts at breaker, about 4.0 d after harvest); repair the "ripe" extension initial condition; repair the profiles; move ITO21 per the written rule or document why not.
- Sensitivity refits (robustness only, not selection): without enclosed-control labs (LI20, WU26), free-air only, MA16, ITO21, Core-only, SAL07 axis scenarios (0.83 vs 1.43), GAM20 without day 11, leave-one-institution-out, Ea 37/59/80 kJ/mol, lab SD 0.3/0.6/1.2; per-lab weighting.
- Demote test B to a descriptive plausibility check; report test A by institution cluster; disclose that template/stacking test-A results are partly exposed.
- Then two one-parameter mechanisms (basal System-1 production P1; decaying ethylene-forming capacity k_A), labelled exploratory, must beat the gap-pooled parent under the repaired rule. Keep UDE/neural terms excluded.

### Inferences
- These fixes are mostly evaluation-code and pre-registration work (days, not weeks), and they are exactly the kind of work Connor should do himself, because they are what an interview judge will probe.

### Gaps
- Not checked whether any of these fixes has been implemented after the critique was written.

## Q5. Ownership and records

### Takeaway
Almost every report in the repository was produced by AI agents (Codex/Claude) under Connor's direction; ISEF judges score "degree of independence" in the interview, and the 2026-27 rules require an AI prompt log and forbid AI-written plan, abstract and poster. Connor must personally own the confirmatory experiment, the final analysis code path for the headline, and all written materials.

### Cited Findings
- ISEF 2026-27 rules: no generative AI for research plan, abstract or poster; AI prompt log required; 2025 disqualifications for fabricated chatbot citations. — [grand_award_patterns.md](D:/Connor's_Drive/squallnet-live/docs/research/grand_award_patterns.md)
- The ML results page itself says "if this goes to a competition or class, the write-up should be in your own words. These reports are the evidence record." — [reports/ML research results (2026-11-30).md](<reports/ML research results (2026-11-30).md>)
- AGENTS.md is an agent instruction file (Codex), confirming the agentic workflow. — [AGENTS.md](AGENTS.md)

### Inferences
- Must redo or clearly own: (1) the new-harvest experiment (buying fruit, storing at two temperatures, day-0 definition, photographing, labelling) in a dated bench notebook; (2) re-deriving the f*(T) threshold by hand and re-implementing the gap-pooling cold start himself; (3) re-running the S1/S2 thermal-time analysis from his own script against frozen protocol; (4) the pre-registration document text, research plan, abstract, poster and figures; (5) every citation checked against the source paper.
- Records: bound or dated lab notebook (ISEF expects one); AI prompt log exported from agent sessions (Codex/Claude transcripts); a contribution statement separating Connor / mentors (the brief says Georgia Tech PhD group) / AI tools; git history or hashed snapshots of protocol files (`prerun_hashes.json` already exist).
- If the work was done in a university lab with GT mentors, ISEF forms (e.g. regulated research institution / qualified scientist forms) likely apply; check with the fair SRC early.

### Gaps
- No local file describes the Georgia Tech PhD group's role; mentor contributions cannot be audited from the repository.
- ISEF form requirements for this project (food/plant material, institutional setting) were not checked against the 2026-27 rules book.

## Q6. Work plan, Dec 2026 - May 2027

### Takeaway
Freeze tomato fixes and Hass forecasts in December, run Connor's own two-temperature Hass harvest in January to February, score everything once by late February, and spend March to April on regional fair and ownership. Kill criterion is set at the confirmatory Hass test.

### Cited Findings
- SUMMARY's stated next confirmatory step: "a new Hass harvest at two or more constant temperatures, with day 0 defined at storage start and forecasts frozen in advance" testing the lag-plus-Arrhenius law, stage compensation and the colour ratio. — [reports/SUMMARY.md](reports/SUMMARY.md)
- Checklist: tomato confirmatory needs a new two-temperature experiment with 3+ replicate groups and dense early sampling, forecasts frozen first; also fix `.venv`. — [reports/Research-standard checklist (2026-12-01).md](<reports/Research-standard checklist (2026-12-01).md>)
- ISEF 2027 dates (May 8-14) and spring regional fair are from the assignment brief; not independently verified here.

### Inferences (proposed milestones)
| Dates | Milestone | Deliverable / gate |
|---|---|---|
| Dec 3-14, 2026 | Connor reads and re-derives: thermal-time README, f*(T) threshold, critique. Starts bench notebook and prompt log. Fix `.venv`. | Hand-written derivation of f*(T); can explain S1 vs S2 discrepancy. |
| Dec 15-31 | Implement tomato fixes (Q4) as code changes; write and hash one pre-registration covering tomato primary comparisons and test-A metrics. Write and hash the Hass new-harvest protocol: temperatures (e.g. 10 and 20 C), day-0 definition, n per temperature, primary metric (T5 MAE), frozen forecasts from all models including temperature-blind ML. | Two hashed protocols; frozen forecast file. |
| Jan 4-10, 2027 | Score locked tomato test A once, by institution cluster. Record result whatever it is. | Tomato result (success or informative failure). |
| Jan 5 - Feb 20 | Own Hass harvest: same-batch fruit at two constant temperatures (fridge + room-temperature incubator with loggers), daily photos and stage labels, day 0 = storage start. Optionally a small tomato two-temperature arm (3+ replicate groups) to estimate tomato Ea. | Dataset with provenance, logger traces. |
| Feb 21-28 | Score frozen forecasts once. Apply kill criterion. | Confirmatory result. |
| Mar 1-20 | Connor writes plan/abstract/poster himself; builds a simple shelf-life calculator with re-calibrated intervals; mentor review. | Regional fair materials. |
| Late Mar - Apr | Regional fair; then interview drills on limitations, independence, why the hue pathway fails. | Qualification. |
| Apr - May 7 | ISEF forms, poster revision, optional second harvest replicate if time. | ISEF May 8-14. |

Kill criteria (pre-register them):
- Hass primary: if, on Connor's own harvest, the frozen physics-factor forecast does not beat temperature-blind ML on T5 MAE by at least 2x (bootstrap interval lower bound above 1.5x), drop the "factor-level" headline and reframe as a rigorous negative result (expect a 2nd-3rd profile at best).
- Tomato: if the threshold-aware mechanism does not at least tie the mean-curve baseline on test A, keep tomato as an informative-failure section (structure transfers for timing, not shape), do not expand it.
- Logistics: if fruit cannot be stored at two controlled temperatures by Jan 20, fall back to the public Xavier data with fully re-derived Connor-owned analysis, and accept that L2/L4 stay weak.

### Gaps
- Fruit sourcing (Hass from one batch with known harvest date), temperature-control equipment and fair-specific deadlines were not checked.
- Regional fair date is unknown; milestones assume late March.
