# Ailsa Craig tomato: code map and how to re-run

AI-written (Claude), 2026-12-07. The project root `README.md` and `AGENTS.md` describe the older cherry-tomato
model; this file is the entry point for the Ailsa Craig work (branch `ailsa-craig-tomato`). Status and resume point:
`docs/ailsa_craig_STATUS.md`. Every departure from the plan: `docs/ailsa_craig_deviations_log.md`.

All code in this folder is AI-written (Claude) unless a file says otherwise.

## What the study is

The Gwanpua, Qian & East (2018) avocado ethylene model (doi:10.1016/j.postharvbio.2017.10.002; Eqs. 1, 2, 4, 11:
climacteric fraction f and internal ethylene C) is transferred to Ailsa Craig tomato. It is fitted to ethylene
curves digitised from published papers. Development uses leave-one-lab-out (LOLO) cross-validation on 4 labs
(primary set `_x4`, 9 series) and 5 labs (sensitivity set `_scr`, adds ITO21 at an assumed 25 C). A pre-specified,
external test (test A, 2 independent clusters) was scored once on 2026-12-06:
`docs/ailsa_craig_testA_RESULT_20261206.md`. Evidence grade: development results are exploratory; test A is a
hash-frozen, once-only test with 2 clusters, so it gives a direction, not a significance test.

## Claim box (AI draft, 2026-12-07; awaiting the student's approval)

> **Claim.** In a pre-specified, hash-frozen, once-only external test on 2 independent lab clusters, the transferred Gwanpua
> model had a lower cold-start curve-shape error than every pre-specified baseline in both clusters (4-lab primary
> fit; 5-lab sensitivity fit the same direction).
>
> **Evidence grade.** Hypothesis-generating: one pre-specified first test (frozen by hash in a private repository; no
> independent registry yet), direction only. With 2 clusters the
> smallest attainable exact sign-flip p is 0.25, so no significance claim is possible. Prior exposure is disclosed:
> AI data checkers re-measured the test-A points before the protocol was frozen.
>
> **Qualifiers.** The advantage was largest in the 3 breaker-start series; on BAR12 (the only full rise from mature
> green) Gwanpua still beat every registered baseline but lost to the hand-set template (exposed to test A), and every
> cold forecast missed BAR12's peak height; and on the 2 secondary early-harvest series (reported beside, not in the verdict) the kernel
> mean curve had the lower cold shape score (4-lab: 0.240 vs Gwanpua 0.547). Warm start (first 2 points known) was mixed against the best warm baseline. On development
> (leave-one-lab-out), the model was not shown to help: on the development shape score it was worse than the
> functional mean curve and the exploratory aligned mean curve, and a standard SITAR-type curve with no stage
> information was better in 3 of 4 (4 of 5) labs (0.441 vs 0.581; exploratory). Test temperatures were not reported and were
> assumed (19-25 C). Km_clim is not identifiable; parameter values are conditional on the transferred avocado
> terms.
>
> **Not claimed.** That the model generalises to new labs, is significantly better, or gives tomato parameter
> estimates.

## Context of use (AI draft, 2026-12-07)

Question: can the structure of an avocado ethylene model, refitted once for tomato, forecast the *shape* of an
Ailsa Craig tomato's postharvest climacteric ethylene curve from a known start stage (cold start) or from its
first two measurements (warm start)? Domain: detached Ailsa Craig fruit, mature green to breaker+ at the time
origin, constant 20-25 C storage (development data; the model's temperature terms are avocado values and are
untested for tomato outside this range). Use capacity: a research comparison of model structures, not a decision
tool for storage or trade. Influence on any decision: none; the result informs which baselines and data test B
needs. Consequence of being wrong: a misleading research claim, which is why the evidence grade above is stated
with every result.

## Data

- `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv`: every digitised point with source DOI, figure, units,
  temperature, extraction method and tolerance (SHA-256 at the test-A freeze and at scoring:
  `3b281c28...c5703`, see `docs/ailsa_craig_protocol_hashes.md`).
- Digitisation scripts: `scripts/ailsa_craig/*_digitise.py`; re-measurement and corrections:
  `data/experimental/ailsa_craig/verification/`. Exclusion rules X1-X7: `docs/ailsa_craig_protocol_screen.md`.
- Source PDFs are not committed (copyright).

## Code, in pipeline order

| Step | File | What it does |
|---|---|---|
| Simulator | `simulate_ac.py` | Ethylene part of Gwanpua Eqs. 1, 2, 4, 11 with constants as arguments (parity-tested against the frozen `model/ethylene_model_core.py`) |
| Fit | `fit_ac.py` | Shared kinetics + per-series f0 + per-lab scale, multi-start; `AC_DEV_SET` picks the development set |
| Evaluate | `evaluate_ac.py` | Identifiability (`ident`), profile likelihood (`profile`), LOLO (`lolo`) |
| Baselines | `baseline_meancurve.py`, `baseline_funcmean.py`, `stage5_*.py`, `stage4_ml.py` | Mean curves, template, ML and synthetic-trained controls |
| Exploratory baseline | `baseline_aligned.py` | Peak-aligned mean curve (development only; never scored on test A) |
| Exploratory baseline | `baseline_sitar.py` | SITAR-type shape-invariant curve, size and shift only (Cole et al. 2010 structure, SciPy Laplace fit; development only). `--stage-rule gwanpua|nostage` = repaired variants |
| Comparison | `compare_shape_baselines.py` | Decision rule for every shape-aware baseline against Gwanpua (saved outputs only) |
| Sensitivity | `gsa_sobol.py` (`--v2` = repaired) | Sobol global sensitivity of the fixed 4-lab fit to the transferred terms and temperature |
| Post hoc | `posthoc_testA_sensitivity.py` (`--combos`), `posthoc_testA_dotplot.py`, `figure_lolo_dev.py` | Test-A temperature/digitisation sensitivity, dot plot, development LOLO figure |
| Comparisons | `stage5_compare.py`, `effect_report.py`, `bounds_report.py`, `combine_sets.py`, `variants_table.py` | Decision tables, effect sizes with intervals, both-set summary |
| Synthetic | `synthetic_ac.py`, `synthetic_recovery.py` | Fold-honest synthetic series and parameter recovery |
| Test A | `score_testA.py` | Guarded, once-only scorer (lock file exists; a second run is refused) |
| Post hoc | `posthoc_testA_decompose.py`, `posthoc_testA_figure.py` | Read saved test-A outputs only; logged before running |

## Re-running

Environment: `.\scripts\setup.ps1 -Python <python3.12>` then `.\scripts\setup.ps1 -CheckOnly`. The scripts add
`.venv\Lib\site-packages` to `sys.path` and are run with the base Python 3.12 interpreter in isolated mode, as in the
wrappers:

    PY=C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe
    bash scripts/ailsa_craig/rerun_x4_20261205.sh      # 4-lab primary set: fit, ident, profile, LOLO, baselines, stage 4/5, synthetic
    bash scripts/ailsa_craig/rerun_scr_tolfix_20261205.sh   # 5-lab sensitivity set, same steps
    bash scripts/ailsa_craig/rerun_fixes_20261206.sh    # 12-06 fixes rerun for both sets + combine_sets
    bash scripts/ailsa_craig/rerun_critique2_20261206.sh

Each wrapper writes a dated log in `results/ailsa_craig_fit/` and commits its outputs. A full rerun takes hours.
Tests: `python -I -m unittest tests.test_ailsa_craig_eval tests.test_ailsa_craig_simulator` (39 tests).
Never run `score_testA.py --score-test-a` again; test A is used up.

## Outputs

- Development: `results/ailsa_craig_fit/` (`stage4_*`, `stage5_*`, `effect_report_*`, `dev_sets_combined_*`).
- Test A: `results/ailsa_craig_testA/scored/` (frozen outputs), `results/ailsa_craig_testA/posthoc/` (post hoc).
- Parameter table with intervals: `docs/ailsa_craig_parameter_transfer_table.md`.
