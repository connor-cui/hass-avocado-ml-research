# Phase 5: answers to the 27 required questions

Final run: `results/20261115T071459Z_grouped-development`. It passed all 13 stages under one code version and
reproduces Phase 4 exactly. Units: nmol/kg/s of jar-assay ethylene efflux. Evidence levels: **re-executed**
(computed by this project), **confirmed** (checked against saved artifacts), **blocked** (no data exists).

## Organization
1. **Sibling folder created correctly?** Yes. `model\Hass_Avocado_ML_End_to_End_2026_11_15`, beside `model\Hass Avocado ML`.
   A byte-identical, hash-checked copy of the 39 executed historical modules is in `reference_code\`. The
   pipeline runs the originals, which keeps the joblib module paths and audited hashes valid.
2. **Protected files preserved?** Yes, re-executed. 13,600+ files under `Hass Avocado ML`, `baseline`,
   `validation`, the WT folders and `papers` are hashed before and after every run. Any change, addition or
   removal during a run fails the run. Every writer refuses protected paths. The 14 OS-locked WT files are
   compared by size and modification time. No file anywhere was deleted. Superseded runs were moved to
   `results\_history_pre_final\`.
3. **VS Code configured?** Yes. `Hass_End_to_End.code-workspace` has the new project plus read-only references.
   `.vscode` has the interpreter, 11 tasks, 4 debug configurations and unittest discovery.
4. **One obvious launcher?** Yes: `run_pipeline.py`.

## Pipeline
5. **One command runs everything?** Yes. `run_pipeline.py run --profile grouped-development` runs 13 stages in about 4.5 minutes.
6. **Correct inputs per stage?** Yes. Each stage declares its prerequisite stages and refuses to run without
   them. Stages pass data through files that are hashed in the run state.
7. **Synthetic rows used in fitting?** Yes. Tracing `Ridge.fit` shows 106,380 estimator rows, real plus
   synthetic, with sample weights. A test shows mechanistic rows change the fitted model.
8. **Lineage and weights verified?** Yes. 92,880 synthetic rows were regenerated and matched the saved
   training matrix and weights exactly. Every parent's weight is conserved (error under 1e-10). There are 9,450
   inner manifests, and every calibration ancestor comes from the training partition.
9. **Safe resume and reproduction?** Yes. Resume reuses a stage only if the code matches and every file it wrote
   is unchanged (tampering is detected). Preflight and integrity always rerun. Interrupts are recorded.
   `LATEST_RUN.json` names only complete single-code-version runs.

## Scientific correctness
10. **Conditions checked before admission?** Yes. Explicit criteria re-derive all 140 Phase 4
    classifications (A 30, B 35, C 69, D 6) with no disagreements.
11. **Test data excluded from training and calibration?** Yes, re-executed:
    * pre-training target poisoning (121 refits);
    * 113 refits in fresh processes that never loaded the full dataset;
    * every data-loader binding and all file reads blocked during fitting;
    * protocol models invariant to all gas fields.
12. **Grouped and nested validation correct?** Yes. 5 whole-barrel and 3 whole-temperature outer folds;
    leave-one-barrel-out inner selection. Caveat: the 5 °C fold duplicates the T08 barrel fold, and the inner
    selection is barrel-wise even in the temperature scope.
13. **Metrics from untouched real held-out observations?** Yes, for M1–M4. **M0 is the exception:** its
    published parameters were estimated from these same barrels, so its scores are in-sample references.
14. **Agreement with Phase 4?** Exact. 438/438 metric rows and 9,080/9,080 predictions, max |difference| 0.0.
    The refreeze matches all 16 Phase 4 frozen models exactly.
15. **Remaining differences explained?** The handoff values differ only by rounding to 6 decimals.

## External evaluation
16. **Fixture executed?** Yes. The pending `check_external.py` logic ran through a redirected wrapper.
    24/24 model×task combinations passed on both the Phase 4 freeze and this run's freeze. Software evidence only.
17. **Predictions without opening targets?** Yes. File access to targets is blocked during prediction, and the
    receipts are hashed and made read-only.
18. **Scoring performed separately?** Yes, with `external-score` and hash-checked receipts.
19. **Invalid inputs rejected?** Yes. 31 cases, including wrong cultivar, target fields, clock, temperature,
    replay without history, future prefix, tampered receipts, unmatched IDs, synthetic targets, units,
    provenance, harvest overlap, previously viewed studies and pre-freeze target access.
20. **Untouched independent-harvest dataset available?** **No (blocked).**
21. **What is missing?** A new Hass harvest with all of the following:
    * constant 5–20 °C storage, with the assay at the same temperature;
    * continuous 1–10 µL/L ethylene, or a measured chamber gas history;
    * ethylene production in nmol/kg/s, or µL/kg/h with a stated volume reference;
    * a days-in-storage clock and harvest metadata;
    * outcomes never viewed before the freeze.

    The literature search screened 20 leads: 0 A, 0 B, 10 C, 6 D, 4 E. The closest are Vo 2020 (Massey, air
    only) and Hofman 1995 (continuous ethylene, but no production rate measured).

## Scientific findings
22. **Best model per task** (descriptive; barrel holdout):
    * **Protocol and replay:** the lowest MAE is M1 (0.1666 / 0.1580). M0 scores 0.1727 / 0.1657.
      M1's gain is within the 0.012 digitization tolerance, and its bias is worse (−0.103 vs −0.067).
    * **Initialized:** initialization never beat uninitialized M0.
    * No configuration passes the predeclared rule against M0.
23. **Does synthetic augmentation improve real held-out prediction?**
    * Copies: no change.
    * Gaussian noise: no; it is draw noise whose sign changes across 6 independent draws.
    * Mechanistic replay scenarios: they improve M2 relative to its own real-only fit (0.221 → 0.191 at 80%),
      but never reach M0. They worsen M4 on the barrel holdout.
24. **Does it survive temperature transfer?** Partly, and only relative to each learner's own real-only fit:
    4 of 6 temperature folds improve, and both learners get worse at 5 °C. M4 at 80% beats M0 only on the
    10 °C fold (an interpolation fold with 2 barrels). That is not transfer evidence.
25. **Does the published mechanism still outperform the ML alternatives?** On same-harvest development data,
    yes: no correction beat it under the predeclared rule. M0 is source-calibrated, though, and its accuracy on
    a new harvest is untested. Exploratory exception: on the paper's own Figure 8B validation series (2 groups,
    previously viewed, exposure extrapolated), M4 (0.128) and M2 (0.217) had lower error than M0 (0.259). The
    same models were worse than M0 on the Figure 3 B barrels.
26. **Which modelling changes remain justified?**
    * None adopted.
    * Justified next steps:
      * testing frozen M0, M1 and M4 on an independent harvest;
      * causal replay inputs (the replay task currently uses the gas reading taken on the assay day);
      * multi-seed reporting for any noise augmentation;
      * no larger ML models.
27. **Next experiment:**
    * **Design:** at least two new untouched Hass harvests across maturity levels, using the Gwanpua barrel
      design: constant 5, 10 and 20 °C; air, 1 and 10 µL/L ethylene; measured outlet gas; jar efflux with SE.
    * **Extra measurement:** internal ethylene or ACC oxidase, to separate efflux from biosynthesis.
    * **Analysis plan:** predeclare a minimum detectable difference; score the frozen models with
      `external-predict` / `external-score`.
    * **First step:** ask the Massey group (East/Gwanpua) about further barrel runs. Whether any exist is unconfirmed.

## Deliverable checklist
All items are done, except independent-harvest confirmation (**blocked**, no compatible untouched data):

| Area | Items |
|---|---|
| Project and tools | Sibling folder; protected-source audit; VS Code hierarchy, tasks and debug configurations; single launcher |
| Data and training | Reused mechanism; audited registry; compatibility checks; group-separated training; training-only synthetic generation; fitting verification; leakage tests |
| Evaluation | Reproducible baseline evaluation; model comparison; physical-unit metrics; 8 figures |
| External interface | Frozen-model interface; external fixture; target-blind prediction; separate scoring |
| Reports | Reproducibility and limitations reports; START_HERE; this recommendation |
| Review | Three quality cycles: integrity, pipeline/leakage and results, each executed. Two critique rounds by independent critic agents (round 1: ML, science, software; round 2: science+ML, software), with fixes applied and re-verified |

## Update 2026-11-16: harsh-condition audit, deep research and refinements

* **Stress test.** A hostile QA agent fuzzed the external interface (86 receipts), killed and concurrently
  resumed runs, truncated checkpoints, ran the tests in isolation and concurrently, and started colliding runs.
  It found these defects. All are fixed and covered by new tests:
  * the ODE hung on 1e300 inputs;
  * absurd inputs were sealed;
  * harvest-ID variants bypassed the overlap check;
  * concurrent resumes had no lock;
  * a truncated checkpoint blocked resume;
  * 13 malformed inputs gave raw tracebacks;
  * partial score folders blocked retries;
  * tests were order-dependent;
  * runs started in the same second collided.

  The fixes:
  * a new input gate (`src/hass_e2e/input_gate.py`): types, a 0–10 µL/L inlet, 0–50 µL/L gas, plausibility
    limits, normalised identity checks, time-zone checks and unit checks;
  * a per-run lock with stale-lock takeover;
  * atomic, self-healing checkpoints;
  * exit code 3 for every interface rejection;
  * failed outputs renamed, never deleted;
  * per-process test folders;
  * collision-safe run folders.
* **Integrity gate.** Five WT files (`WT_synthetic_data_simplified`) were changed at 02:47 on 16 Nov by other work,
  not by this pipeline, and that blocked every run. The gate now has two tiers: dependency folders are strict,
  watched folders give warnings. A `rebaseline --reason` command records deliberate changes as a new baseline
  version and never overwrites old ones.
* **Deep research** (`reports/Small data hybrid ethylene ML.md`) changed the analysis
  (`research/ml_principles_applied.md`):
  * **Fair baseline:** refitting the mechanism's Vmax, kdiff and kclim inside every fold raises its error from
    0.173 to 0.220 (protocol) and from 0.166 to 0.177 (replay). The Ridge learner's gap to the mechanism shrinks
    from +0.068 to +0.020 (protocol). Much of M0's apparent lead came from in-sample parameters. With 5 barrels no
    difference can be significant (smallest two-sided p = 0.0625).
  * **Mechanistic augmentation carries real information:** M2 at 80% share scores 0.191 with the calibrated
    simulator, 0.247 with a deliberately wrong one, and 0.221 with real data only.
  * **Gaussian augmentation** stays draw noise over 20 independent draws.
  * **Shrunk residual hybrid (H1):** within the equivalence margin of the fair mechanism (protocol), with no gain.
* **Validation data.** Replaying Gwanpua's own Fig. 8 validation barrels with their digitized measured chamber gas
  (13–45 µL/L) reproduces the paper's simulated curve: peak 0.862 nmol/kg/s on day 4.5, matching the paper's
  plotted ~0.86 on day 4.5. The earlier nominal-inlet comparison misrepresented that exposure. With the correct
  exposure, M4 has the lowest error (0.116 vs M0 0.160), but it extrapolates far outside its training gas range
  and the outcomes were already viewed, so this is a lead, not confirmation.
* **New data.** A second search found 5 more leads, none compatible
  (`data/external_candidates/candidate_leads_round2.csv`). Only Guenther et al. 2025 (paywalled) is worth reading
  in full. No data were added.
