# Hass direct-ML work: status and resume point

AI-maintained (Claude). Updated and committed with every change so any session or device can see where work
stopped. Branch: `main` (committed with `scripts/hass_commit.sh` while a tomato session holds the shared
working tree on `ailsa-craig-tomato`). Folder: `model/hass_direct_ml/`. Full write-up: its `README.md`.

## Latest (12 Dec): database test scored once; audits running
- `model/hass_database_test/` (protocol `df941e5`, then predictions `a440b70`, then lot labels `27d490f`, then scored once `07004f1`; README `c2a4ad6`).
- **Storage history** (13 sources, 38 blocks): the frozen mechanism shows NO DIFFERENCE from "no storage effect" and LOSES to a 2-parameter rule fitted on other papers. Its storage effect is too weak, which agrees with holdouts 3–4.
- **Ripening temperature:** only 1 eligible block, so this is untestable on the database.
- **Audits done (`8288c99`, `33a2b8b`):** both returned CONFIRMED WITH CORRECTIONS.
  - The storage-direction claim is withdrawn. The error depends on temperature: wrong sign at 0–2 °C, too weak at 4–7 °C, too strong at 8 °C and above.
  - H3 is inconclusive.
  - H4 is a narrow, fragile loss.
  - The ripening-temperature headline was not testable under the preregistered rules.
  - The combined table is in `reports/combined_results_table.md` (`a345d9d`). SUMMARY corrections are appended (the preregistered count vs temperature-blind is 2 of 4).
- **Reproduction package done (`399963f`):** `scripts/reproduce_hass_tests.py`, documented in `docs/hass_reproduction.md`. All preregistration hashes match, all frozen predictions match, and all 5 blind-test scorers reproduce exactly.
- **Resume point (12 Dec, ~05:00 UTC):** the AI-side submission-readiness work is done.
  - **Next (student):**
    1. Hand-check `data/hass_ripening_db/human_check.csv` (510 rows). After that, rerun `build_analysis_table.py` and a versioned scorer (guard the blank-storage-T bug first), and report the result as a sensitivity analysis.
    2. Write the paper draft and the AI disclosure in your own words.
  - **Then (AI):** run the claim check and the referee-style review on the student's draft. Both need a draft to review.
  - **Optional (AI, needs a new preregistered amendment):** apply the eligibility rules evenly so the ripening-temperature headline becomes testable on the database.
  - **Housekeeping:** `D:/hass_repro/` holds about 0.5 GB of scratch copies from the reproduction runs. The student may delete them; the AI never deletes files.
  1. append corrections to the README;
  2. build the combined results table across all blind tests;
  3. run the claim check and referee review;
  4. build the reproduction package.

## Latest (11 Dec, evening): blind holdout 4 scored; open ripening database wave 1 extracted
- **Blind holdout 4** (`model/hass_blind_holdout4/`): Hopkirk 1990 storage series, scored once.
  - On matched cells the model **loses** to "no storage effect" (0.28 vs 0.10 on duration, 0.35 vs 0.15 on temperature). The pre-registered "ADEQUATE" came from unequal cell sets.
  - Both audits are committed and the corrections are appended to the README (`2294455`).
- **Open Hass ripening database** (`data/hass_ripening_db/`): the steps so far, in order:
  1. Protocol `84a011e`.
  2. Screening: 352 distinct studies, 147 extraction groups.
  3. Seal: 3 groups sealed for future blind tests (`d9815bf`).
  4. Wave 1: all 61 A-grade sources double-read.
  5. Merge so far (`99d3612`): 382 agreed ripening-time rows from 31 sources; about 1,800 items queued for a third read, many of them format mismatches.
  6. Still to do: improve the merge, run the third reads, then wave 2 (107 B-grade rows).
- **Resume point (11 Dec, 19:55):** wave 1 + third reads are complete (`adjudicate.py` -> `merged/*_final.csv`: 640 primary ripening rows from 39 sources, 912 primary firmness points). Wave 2 (`extraction_batches/wave2_batch1-6.csv`) is in progress:
  - **Batches 1–3:** both readers were interrupted by a usage limit and then resumed. Their partial output is committed (`416c57d`).
  - **Batches 4–6:** not started.
  - **After wave 2:** rerun `merge_readers.py`, build third-read task lists for the wave 2 sources, run the third reads, then `adjudicate.py`. After that, produce the 15% student spot-check list (rng 20261212).
- **Database v0.1 done (11 Dec, late):** waves 1 and 2 are double-read, and all disagreements have had a third read and adjudication.
  - Counts: 1,051 primary ripening-time rows (78 sources) and 2,352 primary firmness points (72 sources), from 117 sources.
  - Read first: `data/hass_ripening_db/README.md`, which covers the limits (endpoints differ, firmness units cannot be compared, duplicates are flagged but not removed).
  - **Next (student):** hand-check the 510 rows in `human_check.csv` (rng 20261212), and the optional manual downloads (33 sources).
  - **Next (AI):** after the hand check, build a duplicate-resolved analysis table. Do not open the sealed groups until a model is frozen against them.
- **New branch `hass-ethylene-peak` (11 Dec, late; `3a57043`):** it holds only a scoping note (`docs/hass_ethylene_peak_scoping.md`). The idea is to retarget the methods to predicting when the climacteric ethylene peak happens. Nothing will run there until the student has discussed it.
- **Analysis tables built (11 Dec, late; `8d3a1d1`, provisional until hand check):** `merged/*_analysis.csv` add `experiment_group`, `independent` and `seen_status`.
  - Ripening times: 947 independent rows from 70 experiment groups; 288 of those rows are from unseen sources.
  - Firmness: 2,071 independent rows.
  - Rerun `build_analysis_table.py` after the hand check.
- **Resume point (11 Dec, ~21:30):** wave 2 is fully double-read (`207c105`). Interim merge: 948 primary ripening rows from 70 sources, 1,927 primary firmness points.
  - **Now running:** third reads for 35 wave-2 sources (`merged/third_read_tasks_w2/batchC5-8.txt`).
  - **Then:** run `adjudicate.py`, then the 15% student spot-check list (rng 20261212), then the database README.
- **Needs the student:** 33 sources (see `data/hass_ripening_db/MANUAL_DOWNLOADS.md`) are behind bot checks or failing servers and need a manual browser download (list in `data/hass_ripening_db/extraction/*/log.md`; "not obtained").

## Latest (11 Dec): temperature-model evaluation, refinements, blind holdout 3

Deep-research pass 5 is done. Notes are in `research_notes/Hass temperature model refinements/` and the report is `reports/Hass temperature model refinements.md`.
- **Evaluation.** `model/hass_temperature_eval/EVALUATION.md` gives many metrics, with corrections after audit A.
- **Refinement part A.** Exploratory leave-one-data-set-out test (`protocol_refine.json`, `e0ead98` before results `d993e49`): point error is indistinguishable from the frozen factor. Both audits are committed (`audit_refine_A.md`, `audit_refine_B.md`), and the hierarchical-interval claim was withdrawn after audit B.
- **Blind holdout 3.** The test used Hopkirk 1992 (`model/hass_blind_holdout3/`): protocol `d635dfd`, then predictions `055fb24`, then reads, then scored once at `c132210`; both audits are committed.
  - P1, temperature transfer: DOES NOT TRANSFER. A temperature-blind rule wins on a season with a flat response.
  - P2, storage history: INCONCLUSIVE. The direction was right, but the size was about 4× too strong.
- **Next justified step** (both holdout-3 auditors):
  - Add one plateau/deactivation parameter above about 20-22 °C. Fit it on data that exclude both Hopkirk seasons, preregister it, and test it on new blind data at 25 °C or above.
  - The cold-hold under-ripening needs a second storage × ripening data set first. Candidates are the Hopkirk 1990 storage series (unseen) and Cox 2004 (library access needed).
- **Student tasks:**
  - Read the Hopkirk discussion of 1992 (uneven ripening, season).
  - Review the audits and write the conclusions in your own words.

## Also in progress (6 Dec)

Literature review and method plan requested by the user (deep research). Part 1 (audit) done: `reports/Hass ML methods audit.md` (24-item action list). Brief written with instant-prompt (`docs/hass_method_search_brief.md`). Pass 2 done: `reports/Hass ML new method combinations.md` (20 merged candidates, top-10, protocols P0-P7; P1 must be hashed before `study2c_test.py` runs).

## Study 2c (design-conditioned NPE, out-of-study test): FINISHED 6 Dec, NOT MET

Done 6 Dec (student said do both):
- **P0 scorecard.** No difference between the mechanistic predictive and the conformal GP (IS90 −0.02, CI −0.60 to 0.41). After critique it is uninformative and is a measured-input replay; inlet-only forecasters score about 4.3 vs 3.3–3.6.
- **P1 Eaks 1978 detector test.** The preregistered pass (AUC 0.905) collapsed after critique. Network scores are at chance once the day-0 artefact is removed; only the published-parameter misfit works (0.86).

Done 6 Dec (student: 'do what's best'), both double-critiqued, post-hoc corrections committed:
- **Study 3i (leak-free forecasts).** F1 (mechanistic) vs F4 (conformal GP): no difference (+0.75 IS90, t95 −0.93 to 2.42). F1/F2/F5 are handicapped by a train-outlet / forecast-inlet mismatch. Laplace predictives are overconfident even when consistent. Study 3's MAEs are replays.
- **P1b (shared-parameter Eaks 1978).** Preregistered failure rule not met (30 C in scope; 35/40 C UNCLEAR at 1.46×B). The rule was too lax: 35/40 C forecasts show a day-1 peak 17×/53× too high (wrong direction). The earlier wording 'does not transfer 20->25 C' was wrong (single-temperature fits only).

**Study 3m** is done (6 Dec) and was double-critiqued. With Eq. 14, consistent mechanistic forecasters show no difference from the GP (refit 4.55 vs 4.36; t95 −1.10 to 1.59). This is INCONCLUSIVE, not parity: the TOST bound is ±31% (`results_equivalence/tost.json`). F1m is unchanged (4.96): its posterior is mismatched and unconverged. Next best step: retrain the Study 3 emulator on mass-balance designs and sample with NUTS, for a fully consistent and converged hierarchical forecaster (audit item Study 3b).

**Study 3b** STOPPED (7 Dec) under its preregistered kill rule.
- The protocol was hashed at `8a18f66`, and the bank is built (117,332 runs).
- Emulator v1 FAILED its simulation-only accuracy rule (0.063 > 0.05) at `7f4a8e1`. Amendment 1 (`06b09d0`) allowed one larger emulator; v2 PASSED (0.017, `3d4e8e7`).
- The sampler validation FAILED: 1 of 20 synthetic runs met R-hat < 1.01 and ESS >= 400 (>= 18 needed). Commit `04ea2bb`.
- The gate stopped LOBO, so no real barrel was sampled. Two independent reviews (`results_study3b/review_A.md`, `review_B.md`) found no bug; four non-verdict-changing deviations are logged in `deviations_study3b.json`. Written up in README and SUMMARY.
- Study 3c is DRAFTED, NOT HASHED (`study3c.py`, `protocol_study3c.json`): a hand-written Stan-style NUTS. The pre-hash smoke test (`results_study3c/smoke_pre_hash.txt`, one DEV set) showed the centred form at depth 6-7 after warm-up and the non-centred form stuck at depth 10. A divergence-counting bug was found by the review and fixed (`a52ab23`).

**Research-grade review (7 Dec)**, in `reports/Hass ML research grade review.md`, notes under `research_notes/Hass ML research grade review/`. Verdict: an honest exploratory project, not yet research-grade.
- **Process: partly.** Computation: NOT (every sampler, diagnostic and score is home-made). Evaluation: partly. Methods coverage: partly. Claims: partly.
- **Minimum path** (no new data). Done 7 Dec:
  - rank 1: the study3c bug fix (`a52ab23`);
  - rank 12 and wording: Study 1 relabelled, "AI adversarial audit", recalibrated intervals, inconclusive (`4cf746e`);
  - rank 7: post hoc TOST and MDE; every mechanistic-vs-GP comparison is inconclusive (`ec64232`);
  - ranks 5 and 6: programme ledger plus a retrospective prior-knowledge annex in `docs/hass_direct_ml_ledger.md`, with all results declared exploratory (`d962fee`);
  - rank 10: reproduction package, i.e. `requirements_direct_ml.txt`, `verify_hashes.py` (all stamps OK; `design_sim.py` was disclosed and re-stamped) and `REPRODUCE.md` with a compute log (`f47ec82`);
  - rank 9, record part: `docs/hass_direct_ml_AI_contributions.md`.
- **Left for the student/humans:**
  - write the Methods AI disclosure and conclusions;
  - a human re-run and methods review;
  - a blind hand-digitised Eaks subset;
  - a Zenodo/OSF archive (outward-facing: the student's call).
- **Left for AI (optional):** rank 8 (barrel-level jackknife+ intervals), ranks 13-17.
- **Study 3c is only worth running after:**
  - an established sampler (Pyro/NumPyro/Stan; needs the student's OK to install);
  - an identifiability check;
  - emulator error in the likelihood plus exact-ODE validation data;
  - the centred form first.

**8 Dec (student: more deep research, small ML add-ons, fix research grade; installs allowed on D:, no deleting):**
- **Pass-4 research.** `reports/Hass small ML addons and fixes.md`, brief `docs/hass_small_ml_addon_brief.md`. Top add-ons:
  1. a per-barrel fclim0 (batch age) hierarchy;
  2. a high-temperature switch-off term;
  3. emulator error in the likelihood;
  4. a 50/50 GP + mechanism blend;
  5. speed work.
- **Installed add-only** into `.venv_dl`, with the cache on `D:\pip_cache`: pyro-ppl 1.9.2 and arviz 1.3.0. Earlier pins are unchanged (`requirements_direct_ml_ppl.txt`).
- **ArviZ cross-check.** The home-made R-hat, ESS and PSIS agree with ArviZ.
- **Jacobian check.** The suspected finite-difference bug is not present.
- **Pyro.** NUTS runs on this laptop (1-11 s per iteration).
- **Add-on T** (`e9308f0` README): NOT MET.
  - The inactivation term is 8% better but is an overfitting trade-off; the GP-learned correction is worse.
  - Deviation: the code was not hashed before a smoke look.
- **Add-on Blend:** non-inferior to the GP (−0.28; upper bound +0.19 < 0.5), not superior; largely expected by convexity.
- **Both add-ons** were double AI-audited (`results_addon_audit/`).
- **3c-D identifiability diagnostic** (synthetic only): kdiff_ref is not identifiable per barrel; single-barrel fits have flat ridges in 7 of 10 designs; the pooled fits are well posed.
- **Study 3c v2** (batch-age hierarchy, Pyro NUTS, hashed `0f35017`): FAILED at phase 0.
  - The Pyro self-test failed on the banana target (R-hat 1.021, ESS 255) because of our iteration-budget design error.
  - The 3c-D rule model was infeasible (maximum tree depth every iteration).
  - The attempt limit is reached; audited.
- **Add-on E** (learn batch age from the first readings): NOT MET (6%, 6/10 barrels, p = 0.5); audited.
- **Speed check:** current solver settings are already near-optimal (no outcome data used).
- **Hierarchical line CLOSED (8 Dec, student's decision).** No further hierarchical study. It is not needed for the main project: kdiff_ref is unidentifiable per barrel, and 10 barrels cannot detect differences below about 20-50%. Studies 3, 3b and 3c v2 stay reported as failed, and pooling stays untested.
- **Overall picture of the small add-ons.** None improved forecasts beyond noise on these 10 barrels plus Eaks 1978. The only "met" rule is the blend's non-inferiority, which was expected by convexity.
- **New method findings:**
  - kdiff_ref is unidentifiable per barrel, which explains why hierarchies failed;
  - the model lacks high-temperature suppression, though the data cannot identify its form;
  - home-made diagnostics now match ArviZ.
- **Left for the student:**
  - write the Methods AI disclosure and conclusions;
  - a human re-run and review;
  - hand-digitise some Eaks points;
  - an untouched holdout (Castellanos 2016 or Eaks 1980), opened only after hashing;
  - archiving on Zenodo through an adult account.

**Blind holdout test of the headline temperature factor: DONE (8 Dec)**, in `model/hass_blind_holdout/README.md`.
- D1 (Erickson & Yamashita 1964) primary: HA PASS (marginal, 3/4) and HB PASS (beats temperature-blind; mean log error 0.077 vs 0.387; Q10 = 2 gives 0.141).
- D2 (Hopkirk 1994): falsified at 25 C, where the model over-predicts the speed-up above about 20 C.
- 30 C and above: declared limitation, confirmed.
- Two AI audits: the process is verified and the code correct. Reworded headline is in the README.
- **Hardest baseline: DONE (post hoc, audited).** The factor matched or modestly beat Arrhenius rules fitted on Xavier (0.077 vs 0.125), through its levelling-off shape. The edge is fragile (it ties if the 21 C reference is 9 d) and is confounded with calibration source.
- **Open:**
  - (closed: the matched-slope check, which uses the same Gwanpua calibration without the levelling-off, separates structure from calibration; see the README);
  - the student hand-checks a few digitised points;
  - the student writes the headline in their own words (audited wording is in `model/hass_blind_holdout/README.md`).

**Blind holdout 2 (Nthai 2017): DONE (8 Dec)**, in `model/hass_blind_holdout2/README.md`.
- The warm-side cap (T_cap 20.5 C, development-fitted) is REFUTED and retired.
- The cold replication did not pass (2/3).
- The factor ties Q10 / fitted Arrhenius on this data.
- Headline revised: better than temperature-blind, no better than simple rules, and the warm side unresolved.
- Source had copying errors: duplicated season table and a duplicated 16 C row.
- Open:
  - a holdout with daily sampling at 20-25 C and no long cold storage (no candidate in hand);
  - the student's hand check of the source tables.

Next candidates:
- **(a)** done as Study 3m.
- **(b)** Learned temperature-response correction (UDE-style), tested on fresh high-T data.
- **(c)** Longer run for the 2c control reference.
- **(d)** Olivares 2022 as fresh data.
- shared-parameter multi-temperature misfit test on Eaks 1978;
- retrain the Study 3 emulator for inlet-only forecasts;
- longer or tempered run for the 2c control reference;
- Olivares 2022 as fresh out-of-study data.

### Study 2c record

Protocol `protocol_2c.json`, hash in `prerun_hashes_2c.json`, pushed 2 Dec 22:06 (`75641d9`) before any
simulation or training. Test study: Eaks 1983 Hass (5 eligible series), never used in this folder.

| Step | State | Output |
|---|---|---|
| Protocol written, hashed, pushed | done | `protocol_2c.json` |
| Simulator + design features | done | `design_sim.py` |
| Simulation bank (250,000 runs) | done 6 Dec 04:14: 232,330 ok (7.1% failed, dropped as preregistered); solver work cap logged in `deviations_2c.json` | `artifacts/simbank_2c.npz` (chunk cache not committed) |
| Amendment 1 (secondary checks from the literature audit), hashed before training | done 6 Dec | `protocol_2c_amendment_1.json`, `study2c_secondary.py` |
| Amendment 2 (trust-radius rule), hashed before training | done 6 Dec | `protocol_2c_amendment_2.json` |
| Train network, SBC, hash and push weights (freeze) | done 6 Dec: SBC criterion A passed; weights sha256 3fa1934f... pushed before any test | `study2c_train.py` -> `results_study2c/` |
| P1 '2d-trust' protocol (detector positive controls) hashed before the test | done 6 Dec | `protocol_2d_trust_P1.json` |
| Apply frozen network + exact MCMC reference on Eaks 1983 | done 6 Dec 06:49. **Preregistered verdict: NOT MET.** A passed; B failed: only 2/5 references adequate (control, 2 wk 0 C; needed 3) and both disagree (log kdiff_ref median gap 1.33 and 1.24 > 0.3; all intervals overlap). Secondary: forecast-from-3 beats published 2/5; Gwanpua T02/T05 check fails; kdiff rank chi2 17.9 > 16.92 | `study2c_test.py` -> `results_study2c/test.json`, `mcmc_draws.npz` |
| Secondary checks (after test) | done 6 Dec. S6: 17,670 failed sims = 156 work cap + 17,514 negative/non-finite output. Bug: 6 wk series S4 residual SD = nan (flag silently false); fix pending critique | `results_study2c/secondary.json` |
| P1 case study (detector vs 2 chilling-injured series; 2 positives, min p 1/21, no claim) | done 6 Dec: AUC NPE residual SD 0.70 (p 0.29), kNN percentile 0.00, published-parameter residual SD 1.00 (p 0.048) | `study2d_trust_P1_case.py` -> `results_study2c/p1_case_study.json` |
| Double independent critique, fixes | done 6 Dec: verdict NOT MET confirmed by both reviewers. Post-hoc corrections (stuck walkers, NaN-safe S4/forecasts, leak-free C2ST with floor, trust radius, binomial z, sigma pile-up, failed NPE draws) in `study2c_posthoc.py` -> `results_study2c/posthoc_corrections.json`. With stuck walkers removed: still 2/5 adequate, both disagree (kdiff gap 1.34, 1.25); only the control is inside the trust radius | |
| README / SUMMARY update, final metrics | done 6 Dec |
| Reference recheck (post hoc, student asked 'check again'): PSIS importance sampling + multistart optimisation, protocol hashed first (`a04674b`) | done 6 Dec 12:59: MCMC confirmed on 2 wk 0 C (k-hat -0.19, ESS 6,138) and 4 wk 10 C; 3 inconclusive (ESS or k-hat); no missed mode on any series. The network still misses 2 wk 0 C by 1.26 on log kdiff_ref, so the verdict stands | `study2c_recheck.py` -> `results_study2c/recheck.json` | |

## How to resume

1. Look at the table: run the first step that is not done (commands: `cd model/hass_direct_ml` then
   `../../.venv_dl/Scripts/python.exe -u <script>`; heavy jobs one at a time, the machine has about 1 GB free).
2. Never run `study2c_test.py` before `results_study2c/mdn_2c.pt` and `train.json` are committed and pushed.
3. Commit after every change: `scripts/hass_commit.sh "message" <paths>`.

## Earlier studies (finished; details in the README)

1 UDE met (non-inferiority; fails unseen ethylene treatment) · 2 Gaussian NPE not met · 2b bounded mixture NPE met
(designed after 2 failed) · 3 emulator + hierarchical Bayes not met.

## 12 Dec 2026 (evening): refinement requests from the Model-IT abstract session

- Triage and reasons: `docs/hass_refinement_triage_20261212.md`.
- Running in background: 2b/2c MCMC reference repair (protocol pushed first, 25cd14b). Outputs go to
  `model/hass_direct_ml/results_reference_repair/`; logs are `repair_2b.log` and `repair_2c.log`.
- Done: post hoc warm-row check (c100310). Item 5 is reported as post hoc (Audit B V5′), not re-preregistered.
- In progress: literature pass (`research_notes/Hass chilling storage and UDE fixes/`), then a storage term built on
  seen data only, preregistered against the sealed groups Dixon 2008 / Vazquez-Lopez 2022 (+ Rodriguez Alarcon 2021
  for temperature) before any sealed value is extracted.
- RESUME HERE if interrupted: check whether `results_reference_repair/repair_2b.json` and `repair_2c.json` exist; if
  not and no python process is running, rerun `reference_repair_2b.py` / `reference_repair_2c.py` (same hashed code).
- 12 Dec (later): storage-term blind test DONE and scored once (b235a35): P1 E-AGE vs M0 NO DIFFERENCE, P2 vs BLIND
  BEATS -> fix not supported. Secondary T test (Rodriguez Alarcon): M0 loses to Q10-2. Post hoc: 40/40 stored Dixon
  lots ripened sooner than control. Audits A and B running -> `model/hass_storage_term/audit_storage_{A,B}.md`.
  Study 1 erratum committed (a7e9860). Interim results sent to the abstract session.
- 12 Dec (late): both storage-test audits in (671639b, 07327d0); corrections appended to
  `model/hass_storage_term/README.md`. Final reading: did not pass; too small and one coding choice decides P1.
  Final wording sent to the abstract session. 2b/2c MCMC repairs still running (PC slept ~4 h; keep-awake request
  was denied, student asked to keep PC awake). When `results_reference_repair/repair_2b.json` / `repair_2c.json`
  appear: write README sections (labelled reference repair), commit, and send numbers to the abstract session.
- 12 Dec (night): student asked for smaller goals first. Full repair runs killed (no results existed); Amendment 1
  (b2daf6b) ran batch B1 = T02 + T05 only. B1 result: both median-adequate, max gap 0.244 / 0.140, all intervals
  overlap, 2b rule met on both; k_diff R-hat still ~1.40 (not strict-adequate). README section appended. Next:
  push Amendment 2 (batch schedule B2-B5 then C1-C3, C batches need ~3 h long-session slots), then run B2 onward.
  RESUME HERE: read `model/hass_direct_ml/results_reference_repair/batch_log.md`; run the first batch with no
  `repair_<batch>.json` via `reference_repair_batch.py` (commands in Amendment 2); rerun from scratch if interrupted.
- 13 Dec (01:00): Amendment 2 (a365963) batch schedule in progress. Done and pushed: B1 (dfbc726), B2 (60529da),
  B3 (d3d1796), B4 (this commit). B5 (T10 + T11) not started: PC on battery. RESUME HERE on mains power:
  `cd model/hass_direct_ml` then `REPAIR_WORKERS=8 ../../.venv_dl/Scripts/python.exe -u reference_repair_batch.py 2b B5 GWA18-T10 GWA18-T11`
  (log the start in `results_reference_repair/batch_log.md`). After B5: `reference_repair_combine.py 2b`, then C1-C3
  (`reference_repair_batch.py 2c C1 SER-b4e9b067f4b1`, C2 SER-4d6a62b732af, C3 SER-e3ba0b7cae88; ~3 h each, PC awake).
- 13 Dec (overnight, student asleep; told to work until 09:00 without asking). Keep-awake granted for the session.
  (1) Reference repair continues per Amendment 2 (B5 running). (2) Full post hoc diagnosis of M0 on the database
  S blocks: `model/hass_eval_full/` (eval_full.py, diag_threshold.py, DIAGNOSIS.md). Main finding: M0's ethylene loop
  changes sign at T*=3.9 C, so stored fruit lose ethylene below it and explode above it; observed storage effects
  are flat 1-12 C. (3) Deep research running: `research_notes/Hass storage ethylene threshold fixes/` (4 notes).
  (4) Exploratory fix variants on dev data (`explore_fixes.py`): System-1 basal ethylene, lot speed scaling.
  RESUME HERE: read model/hass_eval_full/DIAGNOSIS.md, then the research notes, then explore_fixes.json.

## 13 Dec 2026 (daytime): abstract strengthening (AI-written, Claude)

**RESUME HERE (13 Dec, 15:20).**
- **Reference repair 2b:** done; pooled result is in `model/hass_direct_ml/README.md` (e6c11c7). 8 of 10 barrels are median-adequate, and 5 of those 8 meet the 2b rule; the misses are T01, T06 and T10, all on k_diff. The 2c batches C1-C3 started together at 14:43 (logs `repair_C*.log`). When they finish, run `reference_repair_combine.py 2c`.
- **End goal and deficits:** `docs/hass_abstract_end_goal.md`.
- **Deep research:** `reports/Hass abstract novelty and repairs.md`, with notes in `research_notes/Hass abstract novelty and repairs/`. Findings:
  - The T* threshold appears unpublished, but it is a property of the model, not of the fruit.
  - The 59 kJ/mol is the activation energy of k_clim.
  - Model-IT frame: a validity domain.
- **Threshold rigour:** `model/hass_eval_full/threshold_rigour.py` and `threshold_practical.py`, written up in DIAGNOSIS sections 10-11.
- **Declared repairs:** `model/hass_eval_full/repair_candidates_DECLARED.json` (d397a1b, committed before any run). The harness `repair_harness.py` is running and writes `results/repair_harness.log`. History matching (`history_match.py`, n = 2048) is running and writes `results/history_match.log`.
- **Drafts:** `docs/hass_abstracts_v6_DRAFT.md` holds H v6 (repair sentence still pending) and the changes for E v6.
- **Next:**
  - Fill the pending sentence from the harness and history-matching results.
  - Two independent critiques.
  - Hand v6 to the abstract session (local_66cb54f5).

## 2026-12-13 21:47: RESUME HERE (AI-written, Claude)
- **H v6.1:** final candidate, 300 words, both critiques applied: docs/hass_abstracts_v6_DRAFT.md (a378e49). It has been sent to the abstract session (local_66cb54f5), which will swap it in. The student still has to read and submit it.
- **History matching (n = 2048):** done. It is DIAGNOSIS section 13 (1b219f7) and is not used in the abstract.
- **Declared repairs:** no gain (section 12).
- **Eaks reference repair C1-C3:** stopped with no output (see batch_log). Rerun unchanged in one ~3-4 h mains-powered slot:
  `cd model/hass_direct_ml; REPAIR_WORKERS=4 python reference_repair_batch.py 2c C1 SER-b4e9b067f4b1`; C2 SER-4d6a62b732af; C3 SER-e3ba0b7cae88; then `python reference_repair_combine.py 2c`.
  Until then, E keeps "both series with an adequate reference".
- 2026-12-13 21:48: C1-C3 relaunched with the resumable runner (Amendment 3, 6df1211). To resume after any stop, rerun the same three commands with `reference_repair_batch_v3.py`; saved chains in `results_reference_repair/chunks_C*/` are skipped. Logs: `model/hass_direct_ml/repair_v3_C*.log`.
