# How this project is organized

The everyday entry points are the eight notebook links in the [root README](../README.md). Code is grouped by the research task it performs; inputs, generated data, results and references have separate homes.

```text
CODEX_EDITING/
  README.md                  working notebooks and common commands
  CODEX_EDITING.code-workspace  open this exact project in VS Code
  model/
    baseline/                authoritative tomato model and Hass reference
    validation/              evaluation; review/ holds guarded historical source
    ethylene_model_core.py   frozen simulation helper
  image_detection/           original, traditional and AI notebooks
  synthetic_data/            two self-contained generators and support libraries
  data/
    experimental/            supplied experimental compilation
    synthetic/               current model exports and retained method exports
      review/                older schemas and standalone export bundles
    images/augmented/        existing augmented photographs
    models/u2netp/           cached weights, license and provenance
    metadata/                source hashes, artifact catalog and workflow registry
  results/
    model/                   model plots, calibration and evaluation
    image_detection/         detector settings, comparisons and development logs
    synthetic_data/          generator checks and earlier refinement evidence
    verification/current/    latest complete project verification
    organization/20261024/   before inventory, move map and organization audit
  papers/                    supplied PDFs grouped by subject
  scripts/                   setup, execution and verification commands
  tests/                     regression and comparison checks
  docs/                      organization guide and earlier project guide
  archive/                   superseded root notebooks and root exports
  .vscode/                   project interpreter, debug profiles and run tasks
  .venv/                     existing environment; hidden in Explorer
  tmp/                       runtime caches and recoveries; hidden in Explorer
```

## Why this layout

No single template is optimal for every research project. [UC Davis DataLab](https://ucdavisdatalab.github.io/guide_reproducible_research/chapters/02_planning-for-success.html) recommends adapting the structure to the work and documenting it. Here, task-oriented notebook folders are already used by imports, tests and scientific source registries. Moving them into a generic `src/` or `notebooks/` tree would add risk without improving access.

[Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/) separates data, code and generated products. Its [workflow guidance](https://cookiecutter-data-science.drivendata.org/opinions/) keeps raw inputs immutable and derivation steps traceable. We use those principles with this project's established names rather than installing a template or pipeline framework.

[The Turing Way](https://book.the-turing-way.org/reproducible-research/rdm/rdm-storage/) recommends clear, non-overlapping folders and consistent names. Obsolete root notebooks now live in `archive/notebooks/`, old root CSVs in `archive/exports/root/`, and earlier standalone exports in `data/synthetic/review/standalone_exports/`. A byte-checked [move ledger](../results/organization/20261024/moves.csv) records every change. Matching filenames are preserved separately when their origins differ.

[Wilson and colleagues](https://doi.org/10.1371/journal.pcbi.1005510) emphasize discoverable organization, documentation and an audit trail. The contents page and folder guides support navigation; the workflow registry and verification logs identify current execution coverage. Older audit records stay where their historical references expect them.

[NBClient](https://nbclient.readthedocs.io/en/latest/client.html) supports fresh-kernel notebook runs with an explicit working directory. Verification uses the existing project interpreter and preserves source notebook files. This follows the reproducibility focus of [Rule and colleagues' notebook guidance](https://arxiv.org/abs/1810.08055). The [VS Code reference](https://code.visualstudio.com/docs/configure/settings) distinguishes workspace from global settings; only project-local navigation and run-task settings were adjusted.

## Where new work belongs

The alternatives considered were:

| Layout | Decision for this project |
| --- | --- |
| Everything at the root | Retired notebook copies and exports obscure the current entry points. |
| Move all code into a new template's `src/` and `notebooks/` | This would change established imports and source-registry paths without making the eight main notebooks easier to reach. |
| Keep task folders, add a linked contents page, separate historical copies | Chosen: active notebooks stay within one or two folder levels, and only obsolete copies, old exports and development logs move. |
| Merge workflows into one large notebook | This would make independent Gaussian/image/model runs harder; the existing separate workflows are retained. |

This is a project-specific choice informed by the sources above, rather than a claim that one folder tree is universally optimal.

Keep existing notebook filenames: tests, source registries and earlier discussions refer to them. Put a genuinely new method beside related notebooks, then register it in `data/metadata/project_workflows.json` and the root contents table. Do not make another root copy.

Store measurements with their experimental context under `data/experimental/` and provenance under `data/metadata/`. Generated numerical exports belong under `data/synthetic/`, with method, units and source identified. Put figures and summaries under the matching results category; keep dated audits together.

The current synthetic generators need no disk export: their `synthetic_data` array is the primary output. Earlier CSV/NPZ bundles are retained records, not runtime inputs. Files in `review/`, `archive/`, audit snapshots and unsaved-editor recoveries are historical; verifying their integrity does not make them current workflows.

Python support modules are libraries, not duplicate notebook versions. Tests exercise their APIs. The original image detector and Hass reference remain in place, with their processing code and equations unchanged.
