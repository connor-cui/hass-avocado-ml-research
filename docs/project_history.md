# Earlier project guide (before the 24 October organization)

This is a retained record of earlier layouts and audits. Use the [current project guide](../README.md) for entry points and commands. Paths mentioned below describe their respective earlier stages.

# Cherry-tomato ethylene and hue modeling

The project adapts the Gwanpua Hass-avocado mechanism to cherry tomato. The
authoritative tomato notebook retains its five-state ethylene/hue model; the
separate avocado reference retains eight states. Calibration uses the supplied
five measured days at 25°C. Calibration and synthetic scenarios do not establish
independent biological validation. Standard emission unit: **µL/kg/h**.

## Current structure and entry points

Use the notebooks in the subfolders below. Older notebooks with similar names
also remain at the project root; they are retained review copies and can contain
obsolete imports or saved errors. They are not the current entry points.

```text
model/
  baseline/Synthetic_Data_Tomato.ipynb       authoritative tomato model
  baseline/Model_Final.ipynb                avocado reference; runtime fixes only
  ethylene_model_core.py                    side-effect-free simulation helper
  source_provenance.json                    reviewed scientific-source fingerprints
  validation/Chat_Tomato_Validation.ipynb    separate evaluation notebook
  validation/review/                        retained historical source/review
image_detection/
  Image_Detection_Final.ipynb               final segmentation/circular-hue pipeline
synthetic_data/
  gwanpua2018_ode_parameter_sampling.py
  synthetic_data_io.py
  Synthetic_Data_Methods.md                 source attribution and API examples
  AugGuide_GaussianNoise_SyntheticData.ipynb  self-contained Gaussian method
  Gwanpua2018_HassEthylene_MonteCarlo.ipynb   self-contained ODE generation
  notebook_workflow.py                      earlier export compatibility utilities
data/
  experimental/Ethylene_Data_Image_Data_Compilation.pdf
  synthetic/cherry_tomato_synthetic.csv     current fitted curve/scenarios
  synthetic/cherry_tomato_daily_synthetic.csv  current labeled daily values
  synthetic/review/                         preserved older daily/envelope exports
  images/augmented/                        300 existing augmented images
  metadata/                               external sources and artifact catalog
papers/
  ethylene_modeling/                       Gwanpua
  synthetic_data_methods/                  Wendering/Nikoloski and augmentation guide
  other_references/                        Pleiss and Li/Wang
results/
  model/                                  retained figures and restructuring audit
    code_audit/                           Task 3 evidence, manifest and report
    current/                              calibration metadata/diagnostics
    validation/                           evaluation, figures and cached fits
    review/                               older result schemas/parameterizations
  image_detection/                        settings, scores and image manifest
  synthetic_data/                         preserved Task 1 audit/test evidence
tests/                                    generator and relocation regressions
scripts/                                  setup and notebook execution utilities
```

`requirements.txt`, `AGENTS.md`, `.gitignore`, `.codex/` and `.venv/` remain at
the root. The existing `tmp/tomato_runtime/` environment was left untouched
because environment modifications were prohibited; current commands use `.venv`.
Other reviewed scratch files were removed. No empty paper-category folders were
created where no corresponding paper was supplied.

## Data and provenance

The original measured arrays remain embedded in the authoritative notebook.
The final experimental spreadsheet is still pending. Its required schema is:

`Fruit | Time (days) | Ethylene (ppm) | Ethylene (µL/kg/h) | Temp (°C) | Std Dev | Reference | Image`

Original photographs remain read-only at
`C:\Users\cslha\OneDrive\Cherry_Tomato_Images\Cherry_Tomato_{0,3,5,7,9}.png`.
Paths and hashes are recorded in `data/metadata/external_sources.json`.
External photo collections were not copied or moved. Local reference-PDF copies
match their external originals byte-for-byte.

Task 2 preserved existing exports. Task 3 executes the current workflows and refreshes their outputs; original measurements and source images are preserved.
`data/metadata/artifact_catalog.json` distinguishes current data from older
exports. In particular, the legacy daily CSV combines labeled measured and
predicted rows and uses `hue_degrees`; the current notebook produces a different
daily schema. It remains in `data/synthetic/review/`. Older sensitivity and
scenario-summary exports likewise remain under `results/model/review/`.
Do not pool review-folder artifacts with current outputs.

## Run and verify

Use the existing Python 3.11/3.12 environment with the pinned dependencies in
`requirements.txt`: NumPy, pandas, SciPy, Matplotlib, OpenCV, nbformat, nbclient
and ipykernel. XLSX input additionally requires openpyxl; CSV is supported in
the project environment. No environment or package installation was changed
during restructuring.

From this directory in PowerShell:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MPLCONFIGDIR=Join-Path (Get-Location).Path 'tmp\matplotlib'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_*.py'
.\.venv\Scripts\python.exe tests/check_model.py --syntax-only
```

Tests use existing saved research artifacts and small in-memory fixtures. They
do not regenerate research datasets or retune the image detector.

For a deliberate future full run (refits/regenerates outputs):

```powershell
.\.venv\Scripts\python.exe scripts/run_notebooks.py
# Or run a method notebook independently:
.\.venv\Scripts\python.exe scripts/run_notebooks.py synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb
# Full image augmentation/tuning workflow:
.\.venv\Scripts\python.exe scripts/run_notebooks.py image_detection/Image_Detection_Final.ipynb
```

The runner starts fresh kernels from the project root and keeps runtime caches
inside the project. Notebook path resolution also supports opening notebooks
from their own subfolders. The avocado reference's scientific functions are
verified through the sampler; its legacy standalone calibration/plot cell is
not the current tomato entry point.

The current synthetic-data entry points are the two self-contained notebooks in
`synthetic_data/`. They store results in `synthetic_data` in memory and do not
use the older support-module interfaces or external datasets. See
`synthetic_data/Synthetic_Data_Methods.md` for the method descriptions and access examples.

## Restructuring evidence

`results/model/restructure_inventory.csv` classifies the original files;
`restructure_moves.csv` records original/final paths and byte hashes;
`restructure_deletions.csv` records reviewed removals and reasons; and
`restructure_audit.json` records timing, source comparisons and verification.
Historical Task 1 paths/hashes describe its earlier layout. The restructuring
map and current protected hashes describe this layout.

## Current scientific/code audit (Task 3)

At Task 3 completion, the avocado reference and the then-current four method
notebooks ran in fresh kernels. The current two generator notebooks supersede
those demonstrations; see the refinement section below.
Its cell indentation and subplot argument were repaired. Both mechanistic
architectures, published kinetic equations, supplied measurements and finalized
calibration values are preserved. The reference's single-condition example is
not a reproduction of the full published avocado calibration.

Source checks use `model/source_provenance.json`: notebook outputs/counters do
not define an ODE. A scientific definition change still requires explicit
review, helper parity and a reviewed fingerprint update. Historical Task 1/2
hashes remain historical evidence; do not rewrite them after an authorized fix.

New checks cover closed-form ODE cases, derivatives, gas units, circular hue,
solver output alignment, missing/error metadata, identifier-preserving CSV/XLSX
and validation failures. Fit/metric interfaces now reject misaligned arrays
instead of broadcasting them. Archived review scripts report their historical
role and cannot accidentally refit or write obsolete outputs.

```powershell
.\scripts\setup.ps1 -CheckOnly
.\.venv\Scripts\python.exe tests/test_scientific_audit.py
.\.venv\Scripts\python.exe tests/test_scientific_audit.py --write-image-diagnostic
```

`-CheckOnly` checks the existing environment without installing packages. XLSX
requires optional `openpyxl`; the bundled interpreter's actual XLSX roundtrip
is recorded in the audit, while `.venv` has a clear missing-dependency error.
CSV preserves identifiers such as `001` and `NA`. Both environments remain
unchanged. The image API accepts nonempty **uint8 BGR** arrays; hue output is
physical HSV degrees, with undefined circular means rejected.

`results/image_detection/audit_masks.png` shows the detected fruit and actual
pixels averaged for all five photos. Pixel counts are not biological replicate
counts. The five supplied image-derived hue values remain the kinetic targets.
The detector was not retuned after viewing held-out references.

The experimental compilation's cherry-tomato link was traced to
[Wang et al. (2017), Figure 2](https://www.nature.com/articles/s41598-017-16851-y).
Its caption identifies **SE from three repeats**, although the compilation
column says Std Dev. Keep uncertainty type, sample size and conversion rationale
explicit; the supplied measurements and fitting weights were not changed.
The source context and limitations are in `data/metadata/external_sources.json`.

The eight-column schema applies to primary production-generator tables.
Trajectory/state tables, sensitivity and evaluation tables are diagnostic
exports with their own documented columns. Never pool real evaluation metrics
with the separately labeled synthetic recovery study.

Calibration, mathematical correctness, published-method fidelity and prediction
on independent fruit are different claims. The audit verifies the first three
within the documented scope; independent biological predictive validity remains
unestablished. Read the [Task 3 audit report](../results/model/code_audit/audit_report.md),
[file-by-file manifest](../results/model/code_audit/file_audit.csv), and
[paper-to-code verification](../results/model/code_audit/scientific_method_audit.md).
The local sensitivity diagnostic also shows weak parameter identification;
stable optimizer starts alone do not establish unique biological values.


## Running in VS Code

Open **this Codex_Editing folder** using File > Open Folder. Opening its parent
Connor's_Drive does not load this project's `.vscode` settings. The project
selects `.venv/Scripts/python.exe` (Python 3.12 here); do not select the unrelated
system Python 3.14 interpreter for this pinned environment. The self-contained
synthetic notebooks have also been tested with the installed Python 3.14.5 and
its own packages; this does not replace the pinned environment for the full project.

The retained sampler `.py` file is a reusable library. Direct execution checks
imports and points to the runnable notebook; it does not generate a dataset.
The other support modules provide IO and compatibility functions. Open the corresponding method notebook and use
**Run All** with the project `.venv` kernel for the worked examples.

Run and Debug provides **Project Python: current file** and **Project: all regression
tests**. These launch configurations pin the project interpreter and working
directory and display output in the Debug Console. For notebooks, use Run All
or pass their explicit paths to `scripts/run_notebooks.py`. Its no-argument
default runs the baseline and validation notebooks, not the synthetic methods.
Notebook execution reuses the existing 60-run evaluation only
when its model, source and metadata identity match exactly. Archived review
scripts remain intentionally guarded.

The regression debug profile leaves fixture subprocesses outside the debugger,
and project launch/terminal settings limit BLAS threads. Current editor-launch
verification and any remaining editor-only blocker are recorded in
[VS Code setup verification](../results/model/vscode_setup/verification.md).

### Current synthetic-data notebooks

Open `synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb` or `synthetic_data/Gwanpua2018_HassEthylene_MonteCarlo.ipynb` and select **Run All**. Each keeps 10,000 rows in the variable `synthetic_data`, with columns day, emission (µL/kg/h) and hue (degrees). The Gaussian notebook has two code cells; the Monte Carlo notebook has one complete code cell. Inputs and calculations are embedded; no project helper or external dataset is loaded. Both methods display their explanatory plots. Monte Carlo prints one final SUCCESS/size line; Gaussian reports its size and noise settings; no data rows are printed or exported automatically. The matching `.py` generator copies were deleted. See `synthetic_data/Synthetic_Data_Methods.md` for access examples and method details.


For a fresh-kernel check of just the synthetic methods, without model calibration:

```powershell
.\.venv\Scripts\python.exe tests/verify_synthetic_runtimes.py
```

This checks Gaussian, tomato and Hass modes from an empty working directory.
Add `--save-default-outputs` to refresh the two default notebook outputs.
The [final synthetic-data refinement report](../results/synthetic_data/final_refinement_20261021/report.md)
records the four review cycles, numerical checks and per-file verification.
