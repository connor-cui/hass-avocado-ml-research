# Cherry-tomato model: working instructions

## Purpose and scientific constraints

Transfer Gwanpua, Qian & East (2018), *Modelling ethylene regulated changes in
'Hass' avocado quality*, to cherry tomato, changing only necessary inputs,
initial conditions and fruit-specific parameters. The authoritative file is
`model/baseline/Synthetic_Data_Tomato.ipynb`. The prototype in
`model/validation/review/synthetic_tomato.py` and older review sections
are historical, not a second current model.

Preserve the five-state Gwanpua architecture unless a source comparison proves
an implementation inconsistency: climacteric state -> endogenous ethylene ->
hue-enzyme activation -> hue change (including the existing feedback). Distinguish
confirmed errors, tomato-specific inputs, transferred assumptions, modeling
choices and data limitations. A difference from avocado is not itself an error.
Do not add biological pathways or neural models without a demonstrated need.

Real data: days `[0,3,5,7,9]`, emission `[0,1,11,29,10]` uL/kg/h, hue
`[65.38,51.56,33.72,23.38,14.12]` HSV degrees, at 25 C. Preserve these values;
they are already degrees, not raw OpenCV H. Fixed avocado terms, a positive gas
seed and HSV endpoint zero remain assumptions. Calibration is not validation.

Synthetic parameter starts may support optimization against real data. Post-fit
interpolation, local parameter scenarios and labeled observation-noise robustness
experiments are allowed. Never refit the same model treating its generated
trajectories as independent measurements. Final selection stays anchored to real
tomato measurements. Do not split shared-calibration scenarios as independent
biological train/test examples or label designed envelopes confidence intervals.

## Sources: check the relevant section before changing scientific logic

Priority and actual local locations (external originals; verified local copies are listed in README.md):
1. Mechanistic authority: `D:\Transfer_Stuff_To_Connor_Computer\ethylene model.pdf`.
   Check Eqs. 1-4, 8-11, Table 2, calibration section 3.2 and sensitivity Eq. 13.
2. Sampling / mechanistic simulation / identifiability:
   `C:\Users\cslha\Downloads\Synthetic Data Paper.pdf`.
3. General kinetic-modeling guidance:
   `C:\Users\cslha\Downloads\Modeling Enzyme Kinetics_Current challenges and future prespectives.pdf`.
4. Applicability only; do not invent fruit-level Km values from DLERKm:
   `C:\Users\cslha\Downloads\Deep_Learning Approach to Ethylene Kinetics.pdf`.
Additional augmentation guidance:
`C:\Users\cslha\Downloads\The Complete Guide to Data Augmentation for Machine Learning - Ethylene.pdf`.
Experimental compilation: `C:\Users\cslha\Downloads\Ethylene Data - Image Data (3).pdf`.
The generic 2% noise example is not a measured tomato error distribution.
If sources are unavailable on another machine, report that gap before making
source-dependent changes; do not move or silently replace the papers.

## Current layout

The 24 October organization keeps all current source notebook/module paths below.
Root-level superseded notebooks are now in `archive/notebooks/`; root CSVs are
in `archive/exports/root/`. Earlier standalone bundles are grouped under
`data/synthetic/review/standalone_exports/`. No scientific definitions changed.
Start with the short root README and `docs/organization.md`; the previous README
is retained as `docs/project_history.md`. `data/metadata/project_workflows.json`
lists all eight current notebooks. `scripts/verify_project.py --full` executes
them in fresh kernels without saving changes to source notebooks, then runs
image/runtime comparisons. Latest logs are under `results/verification/current/`.
The exact organization move map is `results/organization/20261024/moves.csv`.
The two image alternatives are alongside the original; the original itself
remains protected. Its earlier user-authorized Markdown-only change is recorded
in `data/metadata/approved_source_edits.json`; preserve older audit ledgers.

The explicit Task 2 restructuring request superseded the former flat layout.
Use the root `README.md` and `results/model/restructure_moves.csv` for locations.

- Measured arrays remain embedded in `model/baseline/Synthetic_Data_Tomato.ipynb`.
  The final experimental spreadsheet is pending; the provisional compilation
  is `data/experimental/Ethylene_Data_Image_Data_Compilation.pdf`.
- `model/baseline/Model_Final.ipynb` retains the avocado equations; Task 3 repairs its indentation/plotting and documents supplied-example limits.
- `image_detection/Image_Detection_Final.ipynb` is the final image pipeline.
- `model/validation/Chat_Tomato_Validation.ipynb` reuses the same tagged definitions.
- The frozen side-effect-free helper is `model/ethylene_model_core.py`.
- Task 1 generators, shared IO and four method notebooks are in `synthetic_data/`.
- Current curve/scenarios: `data/synthetic/cherry_tomato_synthetic.csv`.
  Older daily/envelope exports are preserved in `data/synthetic/review/`;
  older sensitivity/scenario summaries are in `results/model/review/`.
  Consult `data/metadata/artifact_catalog.json`; do not pool historical schemas.
- Model figures/results are in `results/model/`, calibration metadata in
  `results/model/current/`, and evaluation/checkpoints in `results/model/validation/`.
- Current unified evaluation export:
  `results/model/validation/model_evaluation_results.csv`.
  Filter `section` before aggregation; do not mix real metrics with synthetic recovery.
- Original images remain external at
  `C:\Users\cslha\OneDrive\Cherry_Tomato_Images\Cherry_Tomato_{0,3,5,7,9}.png`.
  `data/metadata/external_sources.json` records read-only origins and hashes.
- Existing augmented photographs are `data/images/augmented/`; detector settings,
  manifest and diagnostics are `results/image_detection/`.
- Historical source retained for review is under `model/validation/review/`.
  Do not execute it as the current model. Both Python environments were left
  untouched; use `.venv`, not `tmp/tomato_runtime`.
- Papers have verified local copies under `papers/`; external originals below
  remain read-only sources. No scientific equations changed during restructuring.

Keep main-code order: constants/assumptions, measured data, units/Arrhenius,
ODE skeleton, transforms, simulation/residuals, synthetic parameter starts,
real-data fits, best fit, post-fit generation, diagnostics/sensitivity, concise
tables, plots. Default plots: ethylene vs time, hue vs time, local-scenario
envelope, sensitivity bars. Use simple labels and captions; distinguish measured
points from predictions. Avoid duplicate model files or cosmetic reorganization.

## Environment and exact commands (PowerShell, from project root)

Python 3.11 is recommended; Python 3.12 is also supported. Install using the
root `requirements.txt`; a lightweight smoke script is used instead of pytest
because notebook execution performs calibration. No Jupyter server is required.
`nbclient` and `ipykernel` support fresh-kernel execution with tables and figures.

```powershell
.\scripts\setup.ps1 -Python python
.\.venv\Scripts\python.exe tests/check_model.py --syntax-only
.\.venv\Scripts\python.exe tests/check_model.py
.\.venv\Scripts\python.exe scripts/run_notebooks.py
```

If Python is not on PATH, pass its executable to `-Python`. In Codex Desktop,
use `load_workspace_dependencies` to locate the bundled interpreter; do not
rely on libraries in `tmp/tomato_runtime`. Setup reuses `.venv` on later runs.
First installation needs package-index access; model execution is local/offline.
The script temporarily clears inherited PYTHONPATH during installation; run
checks without unrelated PYTHONPATH overrides. Direct dependencies are pinned;
transitive versions are resolved by pip. The model writes actual run versions
to `results/model/current/run_metadata.json`.

`check_model.py --syntax-only` applies `py_compile` to a temporary extraction
of notebook code (never to .ipynb JSON). The full check executes current code in
order, checks solver/finite outputs, positive rates, 0<fclim_0<1, enzyme
conservation, unchanged measured values, labels and four output PNGs. It updates
generated files but never rewrites source notebooks. Inspect the four figures
after scientific/plot changes. Run end to end once after meaningful code edits;
do not multiply costly full runs unnecessarily.
`scripts/run_notebooks.py` executes and saves both relocated notebooks in separate fresh kernels.
The evaluation includes 60 synthetic recovery runs with four optimizer starts
each; do not repeat that study solely for cosmetic changes. The model screens
32 literature-centered parameter proposals and optimizes the best eight against
real data. Its tagged definitions are the single mechanistic implementation.
Evaluation checkpoints in `results/model/validation/tomato_evaluation_checkpoint.pkl` preserve each
completed training fit and recovery run. Reuse requires the identical model,
evaluation code and saved run metadata; these cached computations are not new
experimental data. The notebook runner also saves outputs after each code cell.

Inspect `git status`/`git diff` when available and preserve unrelated work. At
setup this folder had no `.git`; use a before/after source comparison if it still
is not a repository. Do not initialize Git or make commits implicitly.

Project `.codex/config.toml` requests workspace-write/on-request with network
disabled. Host policy may take precedence; do not change global trust/settings.
Official configuration reference: https://developers.openai.com/codex/config-reference/

For restructuring-only verification, use `python -m unittest discover -s tests
-p "test_*.py"` and syntax checks. Full model/image notebooks regenerate outputs;
do not run them merely to verify moves. The cache key was migrated once after
relocation-only edits, with identical function ASTs and cached scientific payloads;
the evidence is in `results/model/restructure_audit.json`.


Task 3 evidence is under `results/model/code_audit/`. The current reviewed
source registry is `model/source_provenance.json`; ordinary saved notebook
outputs must not be used as scientific fingerprints. Preserve the older audit
ledgers as historical evidence. Enzyme initial pools in the eight-state adapter
use percentages and must sum to 100. Test the environment without installation
with `scripts/setup.ps1 -CheckOnly`. Archived review scripts are intentionally
guarded against imports/obsolete execution. The primary cherry-tomato source
calls Figure 2 error bars SE from three repeats; do not infer SD from the
compilation's header. A final fresh evaluation is required when its code or
model definitions change; earlier cached studies remain provenance, not new data.
