# Task 3 — complete code verification and scientific method audit

**Complete: 98/98 tests passed, all eight current notebooks executed, and the fresh five-fit/60-recovery evaluation completed.** No experimental predictive-validation claim is made.

## A. File-by-file audit

All first-party source was read and assigned an appropriate execution method. Inventory: 24 source/configuration files plus one source registry; eight supplemental metadata/documentation entries. Virtual environments, generated caches and scratch dependency trees are excluded, not treated as project source. The complete machine-readable [manifest](file_audit.csv) includes absolute paths, dependencies, source references, before/after hashes, findings and execution evidence. No Git repository was initialized; [source-only changes](source_changes.diff) compare saved initial sources with current code/Markdown, excluding embedded PNG/output noise.

| File | Purpose | Initially working? | Scientific method verified? | Fixes | Tests | Status |
|---|---|---|---|---|---|---|---|
| .codex/config.toml | Project execution policy | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No changes | tomllib parsing; compare retained source hash | PASS WITH LIMITATIONS |
| image_detection/Image_Detection_Final.ipynb | Tomato pixel selection, circular hue and mild image augmentation | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Added typed input and undefined/wrap checks; optional masks; retained segmentation/tuning thresholds | Fresh-kernel full notebook; controlled-color tests; actual five-image mask review; old/new detector replay | PASS WITH LIMITATIONS |
| model/__init__.py | Model package marker | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No changes | Import through generator and model tests | PASS WITH LIMITATIONS |
| model/baseline/Model_Final.ipynb | Eight-state avocado reference and supplied one-condition illustration | No: raw indentation then invalid subplot call reproduced | Mathematical/published-component checks; empirical applicability limited (see traceability) | Dedent cell; correct subplot(3,1,2); print converged positive fit/status; document example vs published calibration without changing equations/data | Fresh-kernel full execution; independent Table2 derivatives, analytic limits and state checks | PASS WITH LIMITATIONS |
| model/baseline/Synthetic_Data_Tomato.ipynb | Authoritative five-state cherry-tomato model/calibration | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Add time/shape and observation/metric validation; clarify eight-to-five-state transfer, units and output roles; preserve equations and targets | Full fresh-kernel calibration, LSODA/BDF agreement, 27391-row exact regression, strict interface tests | PASS WITH LIMITATIONS |
| model/ethylene_model_core.py | Side-effect-free five-state simulation and existing fitted vector | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Reject incomplete returned times/state shape; preserve RHS, constants and fitted vector | Library tests, independent derivatives and closed-form cases, saved-trajectory parity | PASS WITH LIMITATIONS |
| model/source_provenance.json | Reviewed current scientific-source fingerprint registry | New reviewed scientific source registry | Mathematical/published-component checks; empirical applicability limited (see traceability) | Add explicit reviewed scientific identities; equations still require review on change | Both adapters and deliberate equation/output mutations | PASS WITH LIMITATIONS |
| model/validation/Chat_Tomato_Validation.ipynb | Separate anchored/forward evaluation and synthetic recovery | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Preserve numerical failure records and stable columns; explicit reasons; fresh source-matching study; fix path documentation | Fresh full study pending; deliberate all-failure tests; cache/source/metric checks | PASS WITH LIMITATIONS |
| model/validation/review/original_supplied_code.py | Archived supplied five-state source | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Guard normal execution/import; retain original body and measurements; point to current notebook | Guarded real CLI from two directories; isolated derivative test | PASS WITH LIMITATIONS |
| model/validation/review/synthetic_tomato.py | Archived four-state algebraic reduction | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Guard obsolete execution/import; retain original body; historical labeling remains explicitly superseded | Guarded real CLI; isolated tight-tolerance reduction vs five-state trajectories | PASS WITH LIMITATIONS |
| requirements.txt | Pinned direct dependencies | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No package installation or environment change | Dependency metadata / setup.ps1 -CheckOnly | PASS WITH LIMITATIONS |
| scripts/run_notebooks.py | Fresh-kernel execution with project-local runtime/cache paths | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No changes | Actual CLI executions of all eight notebooks; outside-project rejection test | PASS WITH LIMITATIONS |
| scripts/setup.ps1 | Set up or check the project environment | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | Added CheckOnly mode; preserve process environment variables; disable bytecode during checks | Actual -CheckOnly CLI; PowerShell parser; pip check/import/version checks | PASS WITH LIMITATIONS |
| synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb | Printed article example and labeled tomato-noise teaching example | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | No generation-code changes; executed with corrected library | Fresh-kernel complete execution; unchanged inputs, days and source labels | PASS WITH LIMITATIONS |
| synthetic_data/Gwanpua_MechanisticInterpolation_SyntheticData.ipynb | Fixed-fit predictions at missing times | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Executed and saved real outputs; no fabricated counters or new fitting | Fresh-kernel complete execution and bookkeeping/saved-output tests | PASS WITH LIMITATIONS |
| synthetic_data/SyntheticData_Methods_Overview.ipynb | Explain the three distinct synthetic roles | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Clarified targeted Task 3 edge-case repairs; neural methods remain unimplemented | Fresh-kernel table execution; source-claim/document review | PASS WITH LIMITATIONS |
| synthetic_data/Wendering_ParameterSampling_SyntheticData.ipynb | 300 local parameter/trajectory demonstrations | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | No generation algorithm change; executed updated adapter with reviewed source registry | Fresh-kernel full execution; source/bounds/output checks | PASS WITH LIMITATIONS |
| synthetic_data/__init__.py | Synthetic-data package marker | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No changes | Package imports through all generator tests | PASS WITH LIMITATIONS |
| synthetic_data/gaussian_observation_noise.py | Independent additive observation perturbations | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Generation formula unchanged; benefits from corrected shared IO | Exact seeded SD draws, boundary-bias analytic checks, grouping/missingness/export tests | PASS WITH LIMITATIONS |
| synthetic_data/gwanpua2018_ode_parameter_sampling.py | Bounded parameter proposals integrated through five/eight-state models | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Scientific-source registry checks; 100-percent pool guard; explicit state/parameter/time/emission units and source caveat | Both adapters, multiple temperatures/solvers, seeded distribution/bounds tests, mutation tests, fresh method notebook | PASS WITH LIMITATIONS |
| synthetic_data/synthetic_data_io.py | Eight-column IO, physical units, metadata and safe exports | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | Mathematical/published-component checks; empirical applicability limited (see traceability) | Preserve string identifier columns; block runtime/venv output paths; reject complex rates and nonfinite converted SD | CSV and actual bundled-runtime XLSX roundtrips; unit/SE/group/export edge tests | PASS WITH LIMITATIONS |
| tests/check_model.py | Compile and execute authoritative notebook with invariants | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | No changes | Actual syntax-only and full CLI smoke execution; source hashes checked | PASS WITH LIMITATIONS |
| tests/test_project_layout.py | Relocation/data/source regression tests | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | Keep immutable historical ledger; pin current reviewed science; preserve all other functions/configuration and inputs; numerical replay for refreshed detector results; allow exactly the refreshed evaluation CSV with added failure fields, retaining independent numerical checks | Entire test module in baseline/final suite | PASS WITH LIMITATIONS |
| tests/test_scientific_audit.py | Independent mathematical/behavioral regressions and actual-mask diagnostic | New independent audit tests; reproduced defects before repairs | N/A: software/configuration, not a biological method | Added analytic/derivative/units/distribution/interface/provenance/failure/archive tests | 33 independent numerical/interface/failure/source tests; actual-image diagnostic CLI | PASS WITH LIMITATIONS |
| tests/test_synthetic_data.py | Original 48 scientific data/generator contract tests | Nominal baseline passed; malformed-input/source-refresh cases exposed defects where listed | N/A: software/configuration, not a biological method | Check scientific source registry; retain original functional/statistical/unit tests | All original tests executed, with updated source-check contract | PASS WITH LIMITATIONS |
| data/metadata/external_sources.json | External input paths/hashes and measurement-source caveats | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Added SE-versus-SD/time-origin/image-pairing warning; no input values changed | JSON parse; all referenced originals and project copies hash-checked; Wang Figure2 traced | PASS WITH LIMITATIONS |
| data/metadata/artifact_catalog.json | Current versus historical output provenance | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Added current daily/envelope/sensitivity entries; historical records retained | JSON parse; current CSV paths, hashes, columns, row counts | PASS WITH LIMITATIONS |
| results/image_detection/detector_parameters.json | Saved detector settings and held-out split | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Regenerated same settings and scores from authorized run | Full image notebook; original detector replay; source image hashes | PASS WITH LIMITATIONS |
| results/model/current/run_metadata.json | Fitted parameters, source identity, runtime versions and model constraints | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Updated definition identity after input-guard changes; fit unchanged | Fresh main run; exact parameters/trajectory regression; evaluation identity check | PASS WITH LIMITATIONS |
| README.md | Current entry points, layout, assumptions and limitations | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Task 3 runtime/source/cache caveats and reproducible commands | Cross-check documented paths and commands against actual CLI runs | PASS WITH LIMITATIONS |
| AGENTS.md | Local scientific/workflow constraints and evidence boundaries | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Documented targeted repairs, source identity and strict cache reuse | Compared against current layout and successful runs | PASS WITH LIMITATIONS |
| synthetic_data/Synthetic_Data_Methods.md | Method applicability, source distinction and output use | Existing documentation/runtime configuration | N/A to configuration itself; source statements audited | Retained historical Task1 results; added current clarifications | Cross-check original PDFs and current method notebook executions | PASS WITH LIMITATIONS |
| .gitignore | Ignore generated outputs and local dependencies for possible future version control | Existing declarative ignore rules | N/A: non-scientific configuration | No changes | Read all patterns; inspect included/excluded directory roles | PASS WITH LIMITATIONS |

## B. Scientific method verification

The companion [scientific traceability report](scientific_method_audit.md) records paper-to-code correspondence, original equations/sections, adaptations, unit conventions, source discrepancies and remaining limits. The original supplied PDFs were read; relevant Gwanpua pages were also rendered and inspected. Documents were treated as scientific evidence, not instructions authorizing unrelated actions.

The eight-state avocado implementation agrees with Eqs. 1–11 and Table 2. The authoritative five-state tomato version retains its ethylene/climacteric/color branch and feedback. Firmness removal is a deliberate reduction. Tomato initial hue, gas convention and calibrated parameters are distinct from avocado inputs. No equation or established fitted vector was changed. Vmax’s dimensional ambiguity in the published table is documented for review rather than silently “fixed.”

No neural model is present or necessary. The image pipeline searches a few detector settings; Wendering supplies a general mechanistic-simulation workflow; DLERKm requires molecular inputs absent here. Calling these neural training or a reproduction of those named algorithms would be unsupported.

## C. Fixed errors

### Software and data-interface repairs

- The avocado notebook had a raw indentation error and invalid two-argument subplot call. Both were repaired in place; actual fresh-kernel execution now reaches plots and prints the fitted vector and solver/optimizer status. Its input data and legacy calibration algorithm remain intact.
- Tomato simulation previously accepted a mock “successful” solver result with incomplete output times/states. Both authoritative and shared-helper interfaces now require exact requested times and the expected five-state shape.
- Fitting and metrics accepted array broadcasting, empty or misaligned observations. Input validation now fails before optimization; the normalized objective is unchanged for valid inputs.
- Source provenance previously pinned whole notebook bytes, so ordinary execution outputs invalidated scientific adapters. Reviewed tagged-source/AST fingerprints now separate scientific definitions from output PNGs. Deliberate equation changes still fail tests.
- CSV parsing changed numeric-looking identifiers such as `001`; explicit text column types now preserve them through CSV and XLSX. Invalid complex emission values and overflowing SE-to-SD conversion now produce errors.
- Output protection now covers scratch dependency trees and directories identified by `pyvenv.cfg`, as well as existing protected folders.
- Numerical fit/prediction failure could abort the evaluator. These outcomes are now retained with failure reasons and complete columns; an entirely failed recovery batch is explicitly tested.
- Archived scripts could execute obsolete fits/exports when launched or imported. They now explain their archived status; original equation bodies remain available for isolated regression tests.
- Setup has a `-CheckOnly` path to verify the existing environment without installation. Historical tests were scoped to current authorized changes without rewriting earlier audit ledgers.

### Mathematical/scientific interface corrections

- A circular hue mean is undefined when directions cancel; empty/nonfinite means and ambiguous float BGR inputs were accepted. The detector now rejects these inputs, normalizes wraparound to zero and optionally exposes masks. Original threshold/tuning parameters and valid-image measurements remain unchanged.
- Eight-state sampling could accept enzyme fractions with coefficients defined for percentages, causing a 100-fold scale inconsistency. Active+precursor pools must now total 100 percent each, consistent with Table 2.
- Source provenance now states parameter/state units and the Vmax caveat. The original cherry-tomato figure was traced to Wang et al. (2017): it reports SE of three repeats, unlike the compilation SD header. Metadata warns about this; measured arrays and weights were not changed.

These are targeted implementation, boundary and reporting repairs. No new pathway, inferred biological noise distribution, fruit-level molecular Km or synthetic-as-real refitting was added.

## D. Test results and reproducibility

Baseline: **65 tests passed**, but targeted red tests exposed cases the baseline did not cover. The audit records failing-before/passing-after evidence rather than equating the baseline pass with scientific correctness.

Commands were run from the actual project root with project Python 3.12.14, bytecode disabled and project-local plotting/runtime directories:

```powershell
.\scripts\setup.ps1 -CheckOnly
.\.venv\Scripts\python.exe tests/check_model.py --syntax-only
.\.venv\Scripts\python.exe tests/check_model.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
.\.venv\Scripts\python.exe scripts/run_notebooks.py model/baseline/Synthetic_Data_Tomato.ipynb model/validation/Chat_Tomato_Validation.ipynb
.\.venv\Scripts\python.exe scripts/run_notebooks.py model/baseline/Model_Final.ipynb
.\.venv\Scripts\python.exe scripts/run_notebooks.py synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb synthetic_data/Gwanpua_MechanisticInterpolation_SyntheticData.ipynb synthetic_data/Wendering_ParameterSampling_SyntheticData.ipynb synthetic_data/SyntheticData_Methods_Overview.ipynb image_detection/Image_Detection_Final.ipynb
.\.venv\Scripts\python.exe tests/test_scientific_audit.py --write-image-diagnostic
```

The full model smoke script executes actual calibration and checks measurements, finite/physical states, rates, enzyme conservation, labels and four figures. All eight current notebooks completed actual fresh-kernel execution. The final validation study completed five training fits and all 60 recovery runs under the current exact source/metadata identity. No Jupyter server is needed. Actual commands and detailed outputs are in this directory’s logs; not every historical command is repeated after a cosmetic edit.

An additional all-failure fixture executes the actual validation summary and all four plotting cells with mocked numerical failures and disabled file writes. It finishes with 0/60 successful runs and leaves current results intact. The fixture uses the headless Agg backend; optional desktop Tk is not required.

Independent checks include five/eight-state derivatives, multiple-temperature Arrhenius rates, analytic no-production/constant-gas limits, integrated ethylene balance and climacteric logit identity, degradation/endpoints, ideal-gas and efflux units, LSODA/BDF comparison, controlled color/background/glare cases, exact seeded Gaussian draws, near-zero clipping/rejection bias, parameter boundaries, source tampering, data round trips, failure handling and source/path resolution. Saved validation objectives and recovery errors are recomputed without refitting when the full current checkpoint is available.

The main rerun preserved **all 27,391 scenario rows and nine numeric columns exactly**, maximum absolute difference **0** from the saved pre-audit regression baseline. The final five fitted tomato parameters are unchanged:

```text
Vmax_C2H4 = 0.17244130091368196
kdiff_ref = 0.986480123350099
kclim_ref = 0.4559654873803424
kEHue_ref = 0.029369647942660185
fclim_0 = 0.2544463696574489
```

Independent replay of the pre-audit detector on the five originals, 300 augmented copies and search grid reproduces the current numerical behavior. Settings remain square divisor 3.5, down shift 0.1, glare percentile 96. Held-out supplied-reference RMSE remains 0.026436 degrees; that number measures agreement with image-derived labels, not external fruit prediction.

Four saved image-result artifacts refreshed during the authorized rerun differed from older bytes. The refreshed evaluation CSV also changed its schema to retain failure reasons; its successful numeric results remain identical. The audit therefore does not claim all generated outputs stayed byte-identical: valid-input old/new algorithm parity is checked independently, while originals, 300 saved image copies and protected historical data have separate hash tests.

CSV/JSON round trips and the optional missing-openpyxl error path were checked in the project environment. Actual XLSX round trips were also run using the already bundled interpreter with openpyxl, without installing anything outside the project. Six labeled fictional rows retained three missing values and string identifiers including `001` and `NA`. These fixtures are tests, not observations.

The initial attempt to reuse a guard-only source migration was rejected by the audit’s third critique: the project requires identical source and metadata for cache reuse. The old five-fit/60-recovery checkpoint is now preserved separately as historical evidence. The final current evaluation completed using a **fresh** source-matching checkpoint; none of its recovered trajectories becomes new experimental evidence.

Fresh evaluation accounting: 5 training fits and 60/60 successful recovery runs. Five saved training parameter/residual vectors and all 1,140 comparable numeric recovery fields exactly match the historical study, maximum difference 0; the computations were rerun under the current source identity. There were 325 passing protected-file hash checks and all eight dependency pins matched. Final regression: **98 passed, 0 failed, 0 blocked, 0 skipped**, in 42.700 seconds; see [final regression log](final_regression_verified.log). The last intermediate run had one stale export-preservation assertion; it was corrected only for the newly added failure-reason fields, with independent successful numerical parity retained. Source inspection and final discovery found no missing first-party file.

Real-data anchored ethylene RMSE is **21.016**, versus **20.968** for the straight-line baseline; the mechanism does not improve that four-day comparison. Forward RMSE is **23.884**, versus **26.768**, but the earlier forward fit is underconstrained. Calibration after day zero is much smaller (about 0.260 ethylene and 0.610 hue RMSE). Thus a strong calibration curve does not establish reliable omitted-day prediction. In synthetic recovery, 39/60 runs recover outputs within 5% normalized RMSE while missing at least one parameter by over 20%.

Additional local identifiability check: central differences in the existing log/logit parameter coordinates at steps 0.001, 0.0003 and 0.0001 give normalized-residual Jacobian condition numbers about **21,539–21,541**. The smallest singular value is about 0.000334 versus largest 7.1925. Day-zero rows contribute effectively zero derivative information. A designed perturbation along the weak direction changes a parameter by 22% while changing dense predicted outputs by only 1.6% normalized RMSE. This supports the warning that stable near-best starts do not prove unique parameters. These diagnostics are local, scale-dependent and neither confidence intervals nor new measurements; no fit selection uses them. See [local diagnostic](local_identifiability_check.json).

## E. Protected components

| Component | Result |
|---|---|
| Gwanpua-derived tomato model | Five states, measured arrays, biological equations, coefficients and fitted vector preserved; guards repaired and numeric trajectory parity verified. |
| Eight-state avocado reference | Equations preserved; notebook runtime repaired; not claimed as complete original-paper calibration. |
| Tomato image detector | Existing segmentation/tuning settings and actual-image outputs preserved numerically; invalid-input math repaired; mask diagnostic reviewed. |
| Gaussian generator | Original mathematical implementation unchanged; exact seed/distribution/SD and near-zero boundary policies independently checked. |
| Mechanistic parameter sampling | Same designs/ODEs retained; scientific-source fingerprints, enzyme units and provenance strengthened. |
| Other synthetic methods | Interpolation, parameter-start search, local scenarios and observation-noise stress tests retain their explicitly separate roles. |
| Shared IO/conversion | Eight-column primary contract, µL/kg/h and missingness preserved; identifier and invalid-value handling repaired. |

## F. Scientific fidelity classification

| Method | Classification | Scope |
|---|---|---|
| Eight-state avocado equations | Faithful to cited mathematical structure | Independent equation/unit tests; full original calibration remains unverified. |
| Five-state tomato transfer | Correctly adapted structurally; biological transfer partially supported | Real tomato calibration, fixed avocado assumptions and HSV endpoint remain limitations. |
| Gaussian observation noise | Faithful to the stated mathematical example | Two-percent noise is assumed; it is not an estimated tomato error model. |
| Bounded parameter sampling | Partially supported workflow adaptation | Independent uniform/log-uniform exploration is project design, not a reproduced review algorithm or confidence distribution. |
| Model interpolation/local envelopes | Correctly labeled project methods | Model-derived within-window scenarios; not new measurements or confidence intervals. |
| Circular hue/input boundaries | Incorrect edge behavior corrected | Conventional circular math verified; segmentation accuracy on unseen fruit is unverified. |
| Image perturbation/tuning | Partially supported augmentation | Robustness on copies of five pictures; not a validated camera model or neural training. |
| DLERKm/PINN/REKINDLE/RENAISSANCE | Not implemented; applicability assessed | No architecture was invented from a review or without its required inputs. |
| Density and original avocado calibration data | Partial/unverified source evidence | Density is a cultivar proxy; full original forcing/data unavailable. |

## G. Timing and three critical reviews

UTC start: **2026-10-17T01:00:48.312868+00:00**. UTC end: **2026-10-17T02:08:54.207335+00:00**. Measured monotonic duration: **68.10 minutes**. The requested 60-minute audit/testing session was reached. This duration includes required numerical optimizer execution as well as inspection, source comparison, regression construction, repairs, figure review and reporting; no artificial delay was used.

**Iteration 1 — Software correctness.** Finding: Baseline 65 tests pass but overlook actual raw notebook indentation, output-sensitive source hashes, numeric-looking CSV identifiers and incomplete successful solver output. Action: Reproduce each defect independently; add regression tests before fixes; preserve full initial source snapshots and historical Task 2 evidence.

**Iteration 2 — Scientific correctness.** Finding: Avocado eight-state equations agree with the paper; tomato five-state reduction is intentional. Circular means can be undefined; volume conditions and arbitrary sampling distributions must remain explicit. Vmax unit labeling in the source is dimensionally inconsistent. Action: Do not alter biological equations or calibrated values. Repair circular-mean degeneracy and solver alignment guards, independently check derivatives/units, and document source inconsistencies and limited biological evidence.

**Iteration 3 — Integration and regression correctness.** Finding: Historical byte-freeze tests conflict with newly authorized output refreshes; cache identities must not hide source changes; failure handling must survive zero successful fits. Action: Keep Task 2 ledgers immutable, verify old/new valid-input detector numerics independently, retain old scientific checkpoints as history, run a fresh current evaluation under the exact-identity rule, and test complete failure paths and per-file inventory coverage.

## H. Remaining work and evidence limits

Independent fruit replicates and an external biological validation cohort are missing. Five day-level pairs at one temperature cannot establish uniquely identified biological parameters or temperature transfer. Hue/ethylene measurements are not verified as paired same-fruit observations. Instrumental/color-chart references and segmentation ground-truth masks are unavailable. The final spreadsheet/digitization precision and uncertainty provenance still require confirmation.

The paper’s complete avocado calibration data/time-varying external-gas forcing are unavailable; the reference notebook’s illustrative fit is not a published-results reproduction. Full density-source verification is incomplete. Fixed avocado terms, positive initial gas seed and zero HSV endpoint remain explicit assumptions. Only direct dependencies are pinned; transitive versions are resolved by pip and an exact transitive lock was not created. Fresh environment creation/package-index installation was not repeated; the existing environment and exact installed pins were verified locally. Python 3.12 was tested; Python 3.11 compatibility is documented but was not executed on this machine.

Optional XLSX support is absent from the project environment unless openpyxl is deliberately installed there; CSV workflows are fully available.

No original PDF, source picture, measured array, external environment, global setting, Git configuration or directory hierarchy was intentionally modified. Writes were restricted to the resolved project directory. Original papers/images were read only; runtime paths were redirected inside the project. Final hash checks cover the protected inputs and retained environments listed in the manifests.
