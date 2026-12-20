# Avocado and tomato ripening: machine learning inside a mechanistic ethylene model

By Connor Cui, high-school researcher in Dr. Zhaohui (Julene) Tong's computational biology lab at Georgia Tech.
**Start at the project home page, [connor-cui/ethylene-modeling](https://github.com/connor-cui/ethylene-modeling),**
which explains every part and links each branch of this repository.

## Highlights

- **An oral talk and a poster accepted at ISHS Model-IT 2027** (Stellenbosch, South Africa), both sole-authored.
- **A 100,000-fold speed-up:** a neural network inside the Gwanpua (2018) avocado model returns a batch's ripening
  parameters in about 8 ms, against 14 to 17 minutes for exact Bayesian fitting, and 27 of 32 real-batch estimates
  closely matched the slow method.
- **Blind temperature tests:** with its temperature factor frozen before testing, the model beat temperature-blind
  forecasts on 3 of 4 external 'Hass' data sets.
- **A cold-chain threshold near 4 °C** found in the model's ethylene feedback loop.

## Where things are

| Branch | What it holds |
|---|---|
| `main` (this one) | The 'Hass' avocado work. Results summary: [`reports/SUMMARY.md`](reports/SUMMARY.md) |
| [`ailsa-craig-tomato`](https://github.com/connor-cui/hass-avocado-ml-research/tree/ailsa-craig-tomato) | The avocado model transferred to 'Ailsa Craig' tomato |
| [`claude/momotaro-054e9b`](https://github.com/connor-cui/hass-avocado-ml-research/tree/claude/momotaro-054e9b) | 'Momotaro' tomato and the activation-energy threshold |
| [`claude/micro-tom-f6191f`](https://github.com/connor-cui/hass-avocado-ml-research/tree/claude/micro-tom-f6191f) | 'Micro-Tom' tomato with a sealed test set |

## The original cherry-tomato notebooks

The notebooks below are the first cherry-tomato version of the model, kept at their original paths.
Open [CODEX_EDITING.code-workspace](CODEX_EDITING.code-workspace) from File Explorer, or open this exact folder in a separate VS Code window, then choose a notebook below. Current notebooks stay at their established paths. Select the existing **.venv / Python 3.12** kernel, then **Run All**.

## Open a working notebook

| I want to… | Open | What I get |
| --- | --- | --- |
| Fit the tomato ethylene/hue model | [Tomato model](model/baseline/Synthetic_Data_Tomato.ipynb) | Final parameters, fitted curves, scenarios and four summary plots |
| Inspect the Hass-avocado reference | [Avocado reference](model/baseline/Model_Final.ipynb) | Original eight-state mechanism and supplied example |
| Check model evaluation | [Validation](model/validation/Chat_Tomato_Validation.ipynb) | Real-data evaluation and checkpointed synthetic recovery |
| Generate Gaussian-noise data | [Gaussian notebook](synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb) | 10,000 rows in the variable `synthetic_data` |
| Generate ODE scenarios | [Monte Carlo notebook](synthetic_data/Gwanpua2018_HassEthylene_MonteCarlo.ipynb) | 10,000 rows in `synthetic_data`; tomato default, optional Hass mode |
| Use the original image detector | [Original detector](image_detection/Image_Detection_Final.ipynb) | Reference colour extraction and augmentation tuning |
| Try conventional segmentation | [Traditional detector](image_detection/Image_Detection_Traditional_Improved.ipynb) | Background colour, edges and GrabCut |
| Try pretrained segmentation | [AI detector](image_detection/Image_Detection_AI_Improved.ipynb) | Cached U2NETP running locally on CPU |

The two synthetic generators contain their inputs and keep data in memory. After Run All, evaluate `synthetic_data.shape` or `synthetic_data[:5]`. Neither needs an external CSV. The image alternatives retain their results in `measurement`.

## Find data, figures and papers

| Location | Contents |
| --- | --- |
| [Data guide](data/README.md) | Current exports, experimental compilation, image copies and model weights |
| [Results guide](results/README.md) | Model plots, evaluation, image comparisons and verification |
| [Paper index](papers/README.md) | Five supplied reference PDFs grouped by subject |
| [Synthetic methods](synthetic_data/Synthetic_Data_Methods.md) | Methods, assumptions and array access |
| [Organization guide](docs/organization.md) | Folder map, research sources and what moved |
| [Archive index](archive/README.md) | Superseded root notebooks and exports |

Measured arrays remain embedded in the authoritative tomato notebook: days `[0, 3, 5, 7, 9]`, emission `[0, 1, 11, 29, 10]` µL/kg/h and hue `[65.38, 51.56, 33.72, 23.38, 14.12]` degrees at 25°C. Original photographs remain in `C:\Users\cslha\OneDrive\Cherry_Tomato_Images`.

## Run the checks

In VS Code, choose **Terminal → Run Task → Project: quick verification** or **Project: full verification**. From this folder in PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts/verify_project.py
.\.venv\Scripts\python.exe scripts/verify_project.py --full
```

Quick verification checks syntax, imports and regressions. Full verification also runs all eight current notebooks in separate fresh kernels, plus image comparisons and synthetic runtime checks. It preserves source notebooks byte-for-byte while regenerating their normal result files. Logs and the summary go to [results/verification/current](results/verification/current). Evaluation reuses its checkpoint only when model, code and run metadata match.

To run one notebook and save its displayed outputs:

```powershell
.\.venv\Scripts\python.exe scripts/run_notebooks.py synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb
```

Add `--no-save` to execute without changing the notebook file. Check installed dependencies with `.\.venv\Scripts\python.exe -m pip check`; it installs nothing and does not depend on PowerShell script permissions. Dependencies remain in [requirements.txt](requirements.txt).

When this project is the workspace root, VS Code hides `.venv`, `tmp`, Python caches and notebook checkpoints from Explorer; they remain on disk. Opening its parent `Connor's_Drive` does not activate the project settings. Ordinary text search excludes `archive` so obsolete copies do not crowd current matches. Clear that exclusion to search history. **Ctrl+P** opens a current file by name.

The previous detailed guide is retained in [docs/project_history.md](docs/project_history.md). Scientific constraints remain in [AGENTS.md](AGENTS.md).

The authoritative 536-observation research master is [Integrated Data in Google Sheets](https://docs.google.com/spreadsheets/d/1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA/edit#gid=19060001). The [current dataset audit](results/dataset_audit/20261029_final/REPORT.md) explains its stable IDs, eligibility, hue scales and derived WT/Hass modeling views. Load those views with [the dataset interface](scripts/ethylene_dataset.py). The local [Excel source edition](data/experimental/Ethylene_Integrated_536_With_Hue.xlsx) and [WT photograph audit](results/image_detection/wt_research/README.md) remain preserved evidence; the Excel edition does not override later source corrections in the live master.
