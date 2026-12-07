# Internal audit: is the Ailsa Craig tomato work research grade? (read-only, 2026-12-07)

Scope: the Ailsa Craig (AC) part of `D:\Connor's_Drive\Codex_Editing`, branch `ailsa-craig-tomato`, HEAD e5cea15.
All sources are local project files (paths relative to the project root, `file:line`) or commits. Nothing was run
except `git show`/`git log`, `sha256sum` on `git show` output, `grep`, and read-only pandas summaries of CSVs.
No web standard was fetched; the item list reuses the structure of `reports/Research-standard checklist (2026-12-01).md`
(REFORMS / TRIPOD+AI-style items, lines 3, 11-37) plus TRIPOD-Cluster as cited in the gaps report
(`reports/Ailsa Craig gaps after test A.md:117`). Status codes: MET / PARTLY / NOT MET.

## Q1. Scorecard: which research-grade items are met, with evidence, gap and smallest closing step

### Takeaway
The AC work is strong on pre-registration mechanics, data provenance, deviation logging and honest wording, and
weak on everything a referee sees last: there is no manuscript, no current figures (none for the 4-lab primary
set or for test A), no parameter-interval table in the transfer table, no licence/archived release, no human
expert review, and the only external test has 2 clusters (direction only, by the project's own admission).

### Cited Findings

#### A. Question and claim
| # | Item | Status | Evidence | Gap | Smallest step to close |
|---|---|---|---|---|---|
| A1 | Primary question stated | MET | `docs/ailsa_craig_fit_plan.md:9-16` (calibrate Eqs 1, 2, 4, 11 on AC; predict unseen labs; ML secondary; colour/firmness out of scope) | Plan question ("how well it predicts labs") was never turned into a one-sentence claim in a single place | Put the registered headline in one abstract-style paragraph (see A2) |
| A2 | One primary claim with evidence grade | PARTLY | Registered headline `docs/ailsa_craig_testA_RESULT_20261206.md:107-110` ("a direction, not a demonstrated effect"); dev headline "not shown to help" `docs/ailsa_craig_STATUS.md:62`; deviations log labels test A "Confirmatory (pre-registered)" `docs/ailsa_craig_deviations_log.md:59` | Two headlines (dev negative, test A positive-direction) live in different files; the test-A row is labelled "Confirmatory" while the protocol itself forbids confirmation language (`docs/ailsa_craig_testA_protocol_FROZEN_20261206.md:110-113`) | Single claim box: "Pre-registered, 2-cluster external check: cold-start shape better than all frozen baselines in both clusters (direction only, smallest attainable p = 0.25); development: not shown to help. Evidence grade: exploratory/hypothesis-generating." Relabel log row 59 "pre-registered (2 clusters; direction only)" |
| A3 | No overclaiming | PARTLY | Hedging is consistent: RESULT:51-56, 94-96, 109-110; posthoc README:5-6; parameter table:36-37. Overclaim-leaning wording found (quoted below) | Headlines lean ahead of the evidence | Edit the four phrases listed under "Overclaims" (title, "won", "Confirmatory") |

Overclaims and near-overclaims (exact quotes, under 15 words each):
- `reports/Ailsa Craig gaps after test A.md:1`: "Two clusters favour the mechanism; test B must decide" (title; "favour" is defensible, but the body says it "settles little", line 7).
- `reports/Ailsa Craig gaps after test A.md:7`: "Test A won on shape in both clusters, but it settles little".
- `results/ailsa_craig_testA/posthoc/README.md:1`: "POST HOC: why Gwanpua won test-A cold start" (BAR12, the only full rise, goes the other way: RESULT:68, 75-77).
- `docs/ailsa_craig_STATUS.md:26`: "POST HOC decomposition of the test-A cold win".
- `docs/ailsa_craig_deviations_log.md:59`: label "Confirmatory (pre-registered)" for a 2-cluster, no-test result.
- `docs/ailsa_craig_testA_RESULT_20261206.md:107-108`: the headline says Gwanpua forecast shape "better than every baseline in both independent clusters" — true at cluster level, but BAR12 (one of 4 headline series) is worse than the hand-set template (RESULT:68); the qualifier is in line 75, not in the headline sentence.
- Project entry point `reports/SUMMARY.md:3`: "Every analysis below was planned in advance, validated on groups kept apart from training, and independently reviewed" — the AC work is not mentioned in SUMMARY.md at all (grep "ailsa": 0 hits), so this is not an AC overclaim, but a reader has no AC entry point. (SUMMARY.md has uncommitted Hass edits; not touched.)
- No instance of "validated", "significant" or "proves" applied to AC results was found in `docs/ailsa_craig_*.md`, the test-A READMEs or the gaps report (grep).

#### B. Pre-registration integrity
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| B1 | Test set defined before fitting | MET | `docs/ailsa_craig_fit_plan.md:3, 47-49` (written 2026-12-02 "before any fitting"; test A = BAR12, CHY24-30H, GAR24, WAN14) | Test A series had already been digitised and QA'd, and the template baseline was built from fits including test-A curves (`docs/ailsa_craig_deviations_log.md:25`) | Already disclosed; keep the "partly exposed" caveat beside every template result |
| B2 | Frozen protocol, hashed, timestamped | MET | `docs/ailsa_craig_protocol_hashes.md:11-27`; re-verified in this audit: `git show 04cc251:docs/ailsa_craig_testA_protocol_FROZEN_20261206.md \| sha256sum` = b1d10027...14d2f9, identical at HEAD; all five hashed code/fit files identical at 04cc251 and HEAD; all 5 drafts kept (`docs/protocol_versions/testA/`) | Timestamp rests on a push to a private GitHub repo, not an independent registry | Deposit the frozen protocol + hashes file on OSF (or Zenodo) with a timestamped DOI before test B |
| B3 | Scoring script written after freeze, hashed before running | MET | hashes file:40-56; `git show 5e806a8:model/ailsa_craig/score_testA.py \| sha256sum` = c82747fb...38ede5 (matches HEAD); script commit 13:45:20 precedes lock 14:31:06 (`git log`) | — | — |
| B4 | Scored once | MET | `results/ailsa_craig_testA/scored/SCORED.lock` (started 14:31:06, head 1fd0935, script hash matches); lock commit 4e9362d, outputs a2c8d00; deviations log:58 (second run refused by script) | Once-only is enforced by the project's own script, not by a third party | Same as B2 (external registry) |
| B5 | Primary metric fixed before seeing development results | NOT MET | Cold shape score proposed 12-04 "after the development shape scores had been seen" (`docs/ailsa_craig_deviations_log.md:44`) | The test-A primary cold metric is itself a post hoc choice relative to development | For test B, freeze the metric from the start; state this in limitations |
| B6 | Verdict rule internally coherent | PARTLY | Metric mismatch disclosed after scoring (`docs/ailsa_craig_deviations_log.md:60`): direction from absolute log-RMSE, test on shape score | The registered label "not consistent with development" compares two quantities | Already disclosed in a structured row; test-B rule must compute direction on the same score (gaps report:139) |
| B7 | Deviations log complete | PARTLY | 41 dated rows with labels (`docs/ailsa_craig_deviations_log.md:21-63`); every-variant table (`:113-131`, `results/ailsa_craig_fit/variants_all.csv`) | Missing rows: (i) simulator restates the equations instead of reusing `ethylene_model_core` as planned (`docs/ailsa_craig_fit_plan.md:22` vs `model/ailsa_craig/simulate_ac.py:7-9`); (ii) test A scored although the Stage 3 predictive gate failed (`fit_plan.md:94-96` vs `results/ailsa_craig_fit/stage3_audit.md:3`), only implicitly superseded by the amendment at `fit_plan.md:155-156`; (iii) Stage 1 plan said freeze `Ailsa_Craig_Integrated.csv` with a recorded hash (`fit_plan.md:73`) — no data-file hash appears in the hashes file (it records fit JSONs and code, not the CSV; the script checks the data folder against 04cc251 per deviations log:58); (iv) header line 15 still says no locked test has been scored | Add three deviation rows and fix the stale header |
| B8 | Post hoc analyses labelled and logged before running | MET | deviations log:61-62 (logged before running), posthoc README:1-6, `model/ailsa_craig/posthoc_testA_decompose.py` docstring, aligned baseline "must never be scored on test A" (STATUS:27) | — | — |
| B9 | Blinding of test-A values | PARTLY | Claims: protocol:12 ("Nobody has looked at test-A ethylene values while writing this protocol"); hashes:13 ("had not been opened by the AI at freezing"). Counter-evidence: AI auditor agents re-measured every extracted point incl. test A on 12-05 (`docs/ailsa_craig_protocol_screen.md:58-61, 78` "values match"); pass-2 blind re-digitisation covered the test-A papers (`data/experimental/ailsa_craig/verification/verification_scope_note.md:3`) | "The AI" did open test-A values (as digitiser/auditor sub-agents) before the freeze; the claim is true only for the protocol-writing session | Reword to "test-A values were digitised and audited by AI sub-agents before the freeze; the protocol-writing session did not open them" |

#### C. Data
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| C1 | Provenance per series (DOI, figure, units, temperature, stage, error type, extraction method, tolerance) | MET | `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv` columns `Source URL, Figure, Original units, Conversion, Error type, Extraction method, Extraction tolerance, Lab group, Applicability, Time Origin`; 350 rows / 64 dataset IDs. Used series: BAR12 10.1104/pp.112.197483 Fig 4B; CAN09 10.1104/pp.109.138701 Table I (20 C); CHY24 10.1093/hr/uhae199 Fig 1f; GAM20 10.3390/agronomy10111669 Fig 2A-C (20 C); GAR24 10.1038/s41598-024-71792-7 Fig 4B; ITO21 10.1371/journal.pone.0249575 Fig 3C; MA16 10.1186/s12870-015-0634-y Fig 1 + Additional file 1 (25 C); SAL07 10.1104/pp.107.097477 Fig 2A (20 C); WAN14 10.1093/jxb/eru137 Fig 5B. Per-paper review notes in `data/experimental/ailsa_craig/reviews/*.md` | Mixed summary statistics: means (most), box-plot medians (GAR24), bar tops (CHY24); WAN14 printed "ml kg-1 hr-1 [sic]" read as uL (pass3_report:37) | One provenance table in the write-up listing statistic type and unit assumption per series |
| C2 | Digitisation verification and error handling | MET | Pass 2 blind re-digitisation: 19 OK, 2 vector-exact (MA16 MG2/MG3), 2 no matching series (LI20-F2A-STAGE, WU26-F1F-WT) (`verification/pass1_vs_pass2.csv`); pass 3 text cross-check (`verification/pass3_report.md`); 96 cell corrections logged (`protocol_screen.md:61-65`, `verification/stage1_corrections_log.csv`); per-point sd_dig floor from digitisation literature (`pass3_report.md:82-105`); recovery v3 includes sd_dig (STATUS:73) | Test B / on-vine series single-pass only (`verification_scope_note.md:4`) | None for test A/dev |
| C3 | Exclusions with reasons | MET | Rules X1-X7, flags F1-F5 (`docs/ailsa_craig_protocol_screen.md:23-43`); per-series verdicts with quoted Methods text (`:67-81`); ITO21 X4 decision (`deviations_log.md:49, 51`); duplicates (`deviations_log.md:67-69`) | Screen is post hoc (written after dev results; `protocol_screen.md:7-11`) — disclosed | — |
| C4 | Temperature known | PARTLY | Dev 20/25 C; test A none stated, prior 22 +/- 3 C (`protocol FROZEN:40-41, 62-64`) | Temperature confounded with lab (MA16 only 25 C lab in 4-lab set; STATUS:52-53) | Own two-temperature jar experiment (gaps report:177) |
| C5 | Data releasable | PARTLY | Digitised CSVs, overlays and integrated CSV are git-tracked (`git ls-files`); PDFs gitignored (`.gitignore:34, 39, 55, 58`; `source_papers` has 1 untracked PDF); 80 `source_figures` files ARE tracked (copies of journal figures, e.g. `source_figures/BAR12/PP_197483_gs_f4.jpg`) | No per-source licence column in the integrated CSV; figure copies and overlays of non-open-access figures may not be redistributable | Add a licence column per source; exclude `source_figures/` and overlay PNGs from any public release unless the source is CC BY |
| C6 | Synthetic data kept separate from real | MET | gitignored, regenerable with fixed seed (STATUS:18; `.gitignore:20`); never used as refit data (fit_plan:116; deviations log:47) | — | — |

#### D. Model
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| D1 | Equations traceable to Gwanpua 2018 | MET | `model/ailsa_craig/simulate_ac.py:1-30` (Eqs 1, 2, 4, 11; Table 2 constants T_ref 283 K, Ea_diff 19, Ea_clim 59 kJ/mol, phi0 2.2e-5); parity tests vs frozen core `tests/test_ailsa_craig_simulator.py:16, 25` | Restated rather than imported (see B7) | Log the deviation; parity test already covers it |
| D2 | Parameter table (kept / refitted / per batch) | PARTLY | `docs/ailsa_craig_parameter_transfer_table.md:10-26` | Point values only, no intervals, although x4 profile and bootstrap CIs exist (`results/ailsa_craig_fit/profile_qss_k15_lw_x4_summary.csv`: Vmax 0.065-1.20, kclim_ref 0.118-0.498, Km_clim no lower limit; `bootstrap_qss_k15_lw_x4_summary.csv`: Vmax 0.091-0.160, kclim_ref 0.181-0.464 from a crude 4-lab bootstrap); Vmax units inconsistent (see contradictions) | Add two CI columns (profile, bootstrap) and fix the Vmax unit |
| D3 | Identifiability | PARTLY | Collinearity, profile likelihood, bootstrap and decision text (`deviations_log.md:84-101`, scr set); x4 files exist (`identifiability_qss_k15_lw_x4_*.csv`, `profile_..._x4_summary.csv`); Km_clim declared not identifiable | Decision text covers the 5-lab set and cites v1 recovery (12 replicates); reparameterisation still open (STATUS:30, 120) | Write the x4 identifiability paragraph; do the planned reparameterisation (r, H, f*, time to peak) |
| D4 | Sensitivity analysis | PARTLY | kdiff 10/15/25 (deviations_log:24); sets x4 / scr / 20C (STATUS:74, 108-111); prior SD x0.5/x2 (deviations_log:39); 5/10 % noise (STATUS:59-60) | No global/local parameter sensitivity (e.g. Gwanpua Eq. 13-style) for the AC fit; Ea_clim never varied as a sensitivity (only "Ea free" variant hit its bound, deviations_log:109) | One local sensitivity table: prediction change for Ea_clim, Ea_diff, rho, phi0 at +/-20 % |
| D5 | Uncertainty on predictions | PARTLY | CRPS and 50/90 % coverage added (deviations_log:40); test-A CRPS reported only (RESULT:89) | Synthetic +/-10 % box is "much narrower than measured uncertainty" (gaps report:122); no prediction intervals in any results table or figure | Hierarchical predictive generator (gaps report task 7); report coverage beside each headline |
| D6 | Synthetic recovery | MET | v1-v3, 24 replicates x 24 starts plus truth start (STATUS:57-61, 73; `synthetic_recovery_x4_v3_summary.csv`: Km_clim x1.36, 24/24 above truth; kclim_ref x1.14, 21/24; Vmax x1.10, 21/24) | Bias is reported, not corrected | Report as "biased upward ~10-36 %" in the parameter table |

#### E. Baselines and methods
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| E1 | Library vs home-made | (info) | Library: `scipy.integrate.odeint` (simulate_ac), `scipy.optimize.least_squares`, `scipy.stats.qmc.LatinHypercube` (fit_ac), `scipy.stats` (effect_report, stage4_ml). Home-made: penalised likelihood and multistart (fit_ac), profile likelihood/bootstrap/LOLO (evaluate_ac), template, kernel mean, functional mean and aligned mean baselines, KRR, stacking, Bayesian three-way verdict, Tibshirani-Tibshirani and nested re-pick adjustment, CRPS, shape score, scoring script. No sklearn/statsmodels/PyMC imported (grep of imports; STATUS:29 "statsmodels not installed") | Home-made statistics are unit-tested only in parts (tests list below) | Cross-check one home-made statistic (e.g. sign-flip p, CRPS) against a library implementation in a test |
| E2 | Hardest reasonable baseline | PARTLY | Warm: template with CV prior (STATUS:41, 94-96); cold: better of kernel and functional mean (deviations_log:54); effect report names hardest baseline per task (`effect_report_x4.csv` column "Hardest baseline") | The time-aligned mean curve beat Gwanpua on dev shape (0.496 vs 0.581, posthoc README:41-45) but was not in test A; no published competitor mechanistic model, and no standard growth-curve/GAM/SITAR baseline beyond the stretch variant (stage5_stretch.py) | Freeze the aligned mean curve as test-B cold baseline (already planned) |
| E3 | Standard metrics | PARTLY | log(y+0.1) RMSE (offset 0.1 arbitrary, fit_plan:30), centred shape score (home-made, post hoc, deviations_log:44), CRPS, peak-day error, peak-height ratio (standard) | Primary cold metric non-standard and post hoc | Report a standard metric (absolute log-RMSE, CRPS) beside the shape score in every headline table (RESULT already says it points the same way, :89-90) |

#### F. Statistics
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| F1 | Inference for test A | MET (by design, minimal) | Directions per cluster only; "No p-values" (protocol:119); chance rate 1/4 stated (RESULT:94-96) | No interval on any test-A difference (impossible with 2 clusters) | Add the planned per-cluster dot plot and "smallest attainable p = 0.25" line (gaps report task 1) |
| F2 | Inference for dev LOLO | MET | t 95 % CI, drop-one-lab range, ROPE, three-way Bayesian verdict, P(better on a new lab), between-lab SD (`results/ailsa_craig_fit/effect_report_x4.csv` columns); all "undetermined", P(better on new lab) <= 0.33 (STATUS:54) | 4 labs: smallest exact sign-flip p 0.125 (deviations_log:51) | — |
| F3 | Multiple comparisons / selection | PARTLY | Holm within additions (fit_plan:145-146); selection adjustment TT2009/nested re-pick (STATUS:46); ~40 variants counted (deviations_log:120-131) | Test A has 6 comparisons x 2 sets with no multiplicity statement; the "best development baseline" bars were selected, so they are optimistic (STATUS:95-96) | One sentence in the result: number of comparisons and that none is a test |
| F4 | Effect sizes with intervals | PARTLY | Dev: yes (effect_report). Test A: point differences only (RESULT:40-47) | — | As F1 |

#### G. Reproducibility
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| G1 | One-command rerun | NOT MET | Many dated bash scripts (`scripts/ailsa_craig/rerun_*.sh`, `run_*_20261206.sh`); README (0 mentions of Ailsa Craig) and AGENTS.md (0 mentions) give no AC entry point | No single "make all" for AC | One `scripts/ailsa_craig/run_all.sh` that calls the current steps in order, documented in an AC README |
| G2 | Pinned environment | MET | `requirements.txt` pins numpy 2.2.6, pandas 2.2.3, scipy 1.15.3; test-A run used exactly these on Python 3.12.10 (`results/ailsa_craig_testA/scored/run_info.json`); `.venv` rebuilt 12-06 (STATUS:29) | Most dev runs predate the rebuild and used a system Python borrowing `.venv` packages (`fit_plan.md:119`) | Record versions in every run's metadata (already done for test A) |
| G3 | Seeds | MET | `fit_ac.py:345-350` seed 2026 (LHS + rng); synthetic "seed fixed" (STATUS:18) | — | — |
| G4 | Tests passing | PARTLY | 39 AC tests (21 in `tests/test_ailsa_craig_eval.py`, 18 in `tests/test_ailsa_craig_simulator.py`); commit 6382f9d (12-06 12:44) "39 tests pass"; no AC module changed after that (`git log` on simulate/evaluate/fit/stage4/effect_report: last 6c6ec05 12:34). Whole suite after rebuild: 10 failures + 4 errors, "all pre-existing" except `test_environments_retained_at_original_paths` (STATUS:29). No other test file imports AC code (grep) | Failing test names are not recorded anywhere; no test of `score_testA.py`, `fit_ac` likelihood, or the baselines' predictions | Record the failing test names in STATUS; add a smoke test for score_testA guards |
| G5 | Code labelled AI-written | PARTLY | Docstrings say "AI-written code (Claude)" in most modules; commits say "(AI-written, Claude)" | No label in `fit_ac.py`, `evaluate_ac.py`, `stage4_ml.py`, `__init__.py` (grep count 0) | Add one header line to those four files (needs care: fit_ac/evaluate_ac are hashed frozen files; editing changes their hash, so log it or label in a README instead) |
| G6 | Licence | NOT MET | No LICENSE or CITATION file at root (`ls`) | — | Add a code licence (e.g. MIT) and a data statement separating own digitised values from publisher figures |
| G7 | Archived release / DOI | NOT MET | `git tag` empty; repo is a private GitHub remote | — | Tag the test-A commit (a2c8d00) and archive to Zenodo when ready |

#### H. Writing and figures
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| H1 | Single manuscript-style write-up | NOT MET | Content scattered across STATUS, fit plan, deviations log, protocol, RESULT, posthoc README, parameter table and four reports; fit plan Stage 5 "write-up with figures" not done (`fit_plan.md:110-113`); no manuscript file (`find`) | — | Draft one paper (intro, data, model, validation design, results, limitations) reusing RESULT and the parameter table |
| H2 | Figures: measured vs predicted | PARTLY | Only figures are in-sample fits on the older 13-series set (`results/ailsa_craig_fit/fit_qss_k15_lw_series.png`, 12-04; includes now-excluded YOK09, LI20, WU26); it does distinguish "Measured (digitised)" dots from "Fitted model" lines | No figure for the 4-lab primary fit, LOLO predictions or test A; no error bars or prediction bands | Add a test-A figure (observed points + frozen cold/warm predictions per series) and a x4 LOLO figure |

#### I. Independent review
| # | Item | Status | Evidence | Gap | Smallest step |
|---|---|---|---|---|---|
| I1 | AI critiques | MET | Six-note method critique + ranked fix list (`results/ailsa_craig_fit/method_critique.md`, `reports/Critique of Ailsa Craig fit methods.md`); double independent critique 12-05 (STATUS:22); second double critique 12-06 (STATUS:15; deviations_log:55); fair-prior critiques A/B (STATUS:101-107); scoring-script review, 12 findings (deviations_log:58); post-test-A research review (gaps report) | All reviewers are AI agents from the same system | — |
| I2 | Human expert review | NOT MET | No mention of a human expert, supervisor or postharvest specialist review in AC docs (grep "expert review/supervisor/mentor/peer review": none); author emails remain drafts (gaps report:156) | Main gap for a referee | Send the RESULT + parameter table to one postharvest modeller (with the student's approval) |

### Inferences
- The pre-registration machinery (hash, lock, once-only script, append-only hashes, preserved drafts) is the strongest part and verifies cleanly; its weak links are the post hoc choice of the primary cold metric (B5), the verdict-rule metric mismatch (B6, disclosed) and the private, self-administered timestamp (B2).
- The evidence grade is exploratory: development is negative, and the one external check is 2 clusters with 4 headline series, 3 of them breaker-start with 4-6 points, and the only full rise going the other way.
- The fastest gains toward research grade are writing tasks, not new analysis: one manuscript, a test-A figure, CIs in the parameter table, a licence and a tagged archive.

### Gaps
- I did not run the unit tests (instruction: read-only), so I cannot name the 10 failures + 4 errors; the inference that none is an AC test rests on commit 6382f9d ("39 tests pass") plus no AC code change afterwards.
- I did not open the Gwanpua 2018 PDF, so equation fidelity is judged from the code docstrings and parity tests, not a line-by-line source check.
- Copyright/licence status of each source figure was not checked online.

## Q2. Contradictions between documents

### Takeaway
The numbers agree across RESULT, verdicts.csv, posthoc README, STATUS and the gaps report (I recomputed the diffs
and skill scores), but there are stale statements, a unit inconsistency and one blinding claim that overstates.

### Cited Findings
1. Stale header: `docs/ailsa_craig_deviations_log.md:15` "No locked test set (A or B) has been scored" vs the same file `:59` (test A scored 12-06) and `results/ailsa_craig_testA/scored/SCORED.lock`.
2. Vmax units: `docs/ailsa_craig_fit_plan.md:34` (treat Vmax as yield, mol m-3) and `results/ailsa_craig_fit/stage3_audit.md` table ("Vmax (mol m-3)") vs `model/ailsa_craig/simulate_ac.py:12` ("Vmax mol m-3 d-1") and `docs/ailsa_craig_parameter_transfer_table.md:20` ("0.115 mol m-3 d-1").
3. Blinding: `docs/ailsa_craig_protocol_hashes.md:13` "not been opened by the AI at freezing" vs `docs/ailsa_craig_protocol_screen.md:58-61, 78` (AI auditors re-measured test-A points, "values match") and `verification_scope_note.md:3`.
4. Plan vs code: `docs/ailsa_craig_fit_plan.md:22` "reuse `fruit_model`, `arrhenius_rate` ... through a new adapter" vs `model/ailsa_craig/simulate_ac.py:7-9` "restates ONLY the ethylene part" (no import of the core; parity tested). Not in the deviations log.
5. Gate: `docs/ailsa_craig_fit_plan.md:94-96` (score tests only after the Stage 3 audit passes) vs `results/ailsa_craig_fit/stage3_audit.md:3` ("predictive gate FAILS"); test A was scored anyway (deviations_log:59) without a row naming this departure.
6. Test counts: `docs/ailsa_craig_STATUS.md:13` "32 tests pass" vs commit 6382f9d "39 tests pass" vs 39 `def test_` in the two AC test files (STATUS:13 is an older snapshot, not updated).
7. Recovery figures in the identifiability decision (`deviations_log.md:90-98`: v1, 12 replicates, Km_clim median x1.52, 2/12 within 25 %) vs current v2/v3 (`STATUS.md:57-58, 73`; `synthetic_recovery_x4_v3_summary.csv`: x1.36, 6/24 within 25 %). Different versions/sets, but the decision text was not updated.
8. Gaps report items now resolved but still stated as open: `reports/Ailsa Craig gaps after test A.md:18` ("none exists yet in the log") vs `deviations_log.md:60`; `:26` (.venv broken) vs `STATUS.md:29` (rebuilt). Report is dated 12-06, so this is staleness, not error.
9. Evidence label: `deviations_log.md:59` "Confirmatory (pre-registered)" vs protocol `:110-113` ("never as confirmation") and RESULT `:109-110` ("a direction, not a demonstrated effect").
10. STATUS structure: `docs/ailsa_craig_STATUS.md:4` "Last update: 2026-12-06 (evening)" while section `:67` is titled "In progress (2026-12-06, afternoon)" and holds completed items (test A scored, v3 done).
11. Verified consistent (no contradiction): cold diffs -0.466/-0.577 (RESULT:42) = 0.494-0.960 / 0.287-0.864; dev shape scores 0.581/0.534/0.604/0.669 (RESULT:59) match verdicts.csv diffs 0.0465/-0.0232/-0.0887; posthoc skills 0.47/0.66 (README:17-18) = 1-0.494/0.932 and 1-0.287/0.854; 5-lab 0.32/0.44 (README:38) = 1-0.634/0.932, 1-0.481/0.854; "0.24-0.58" and "0.34-0.58" ranges (RESULT:52-53) match the table; dev bars 0.464/0.840/1.127/0.829 agree between STATUS:41-47 and protocol:107-108; hashed files unchanged between 04cc251 and HEAD.

### Inferences
- None of the contradictions changes a reported number or the registered verdict; items 3, 5 and 9 matter most to a referee because they bear on blinding and on the evidence grade.

### Gaps
- I did not compare every CSV in `results/ailsa_craig_fit/` (511 files) against the docs; checks were limited to the headline numbers above.
