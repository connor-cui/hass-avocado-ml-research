# WT tomato synthetic data (Claude's copy)

This is Claude's working copy of the wild-type (WT) tomato synthetic-data notebooks. The original folder, `WT_synthetic_data`, is untouched. This copy was called `WT_synthetic_data_simplified` until 22 November 2026.

## Folders

| Folder | What's in it |
|---|---|
| [code/](code/) | The four notebooks and two helper modules. This is where you open and run things. |
| [outputs/](outputs/) | Everything the notebooks save. Each method writes to its own subfolder. |
| [text/](text/) | Written documentation: the change log and the files copied unchanged from the original folder. |
| [agents/](agents/) | Work done by Claude's helper agents: deep-research reports and verification scripts. |
| [inputs/](inputs/) | Extra readings added to the verified data, with the evidence behind them. |
| [archive/](archive/) | Old results kept for reference. Nothing uses them. |

## code/

| File | What it does | Saves to |
|---|---|---|
| [Gaussian_Noise_WT.ipynb](code/Gaussian_Noise_WT.ipynb) | Makes 2,000 noisy copies of each reading (5% multiplicative noise). | `outputs/gaussian_noise/` |
| [Gaussian_Process_WT.ipynb](code/Gaussian_Process_WT.ipynb) | Draws 256 smooth curves per experiment that pass close to the readings. | `outputs/gaussian_process/` |
| [Mechanistic_Fits_WT.ipynb](code/Mechanistic_Fits_WT.ipynb) | Fits the ripening model to each experiment. Run it before the next notebook. | `outputs/mechanistic_fits/` |
| [Mechanistic_Monte_Carlo_WT.ipynb](code/Mechanistic_Monte_Carlo_WT.ipynb) | Varies the model's three ethylene rates around each fit and keeps curves that rise and fall. | `outputs/mechanistic/` |
| [mechanistic_wt_model.py](code/mechanistic_wt_model.py) | Runs the project's ripening equations at any temperature and time span. Used by the two mechanistic notebooks. | — |
| [ustun_supplement.py](code/ustun_supplement.py) | Adds the five Üstün et al. (2022) cultivars to the verified readings. Used by all four notebooks. | — |

Run order: the noise and Gaussian process notebooks can run in either order. `Mechanistic_Fits_WT` must run before `Mechanistic_Monte_Carlo_WT`. Use the project's `.venv` kernel. Every notebook finds the project folder by itself, so it doesn't matter where VS Code starts it.

## outputs/

| Subfolder | Main file | Other files |
|---|---|---|
| `gaussian_noise/` | `synthetic_data_18.csv`, `_42`, `_53`, `_54` (one per experiment) | `dataset_manifest.json` (settings and file fingerprints), `series_review.csv`, `source_observations.csv` |
| `gaussian_process/` | `trajectories.csv` | `posterior_mean.csv`, `run_info.json`, `series_review.csv`, `source_observations.csv` |
| `mechanistic_fits/` | `wt_fits.json` | `fit_runs.csv` (every optimizer run) |
| `mechanistic/` | `trajectories.csv` | `attempts.csv` (every sampled parameter set and why it passed or failed), `run_info.json`, `series_scope.csv`, `source_observations.csv` |

Experiment numbers: 18 = Rojito, 42 = Micro-Tom, 53 = Ailsa Craig, 54 = cherry control, and from Üstün et al. (2022) 10 = Olmeca, 49 = Torry, 64 = Yükselköy, 79 = Gülpembe, 83 = Alberty. In every table, keep each experiment and all its synthetic curves together when splitting data, and test any model on real readings. The five Üstün cultivars come from one paper, so keep them together too.

**Assumed temperature.** The Üstün paper's ripening temperature isn't available, so those five use an assumed 20 °C. Every output has a `temperature_status` column ("reported" or "assumed"). Leave the assumed rows out of any model that uses temperature as an input. Gülpembe is in the noise, GP and fit outputs but not in `outputs/mechanistic/`, because its Monte Carlo curves overshot its readings.

To load from the project root:

```python
import pandas as pd
noise = pd.read_csv("WT_synthetic_data_Claude/outputs/gaussian_noise/synthetic_data_54.csv", float_precision="round_trip")
gp = pd.read_csv("WT_synthetic_data_Claude/outputs/gaussian_process/trajectories.csv", float_precision="round_trip")
mechanistic = pd.read_csv("WT_synthetic_data_Claude/outputs/mechanistic/trajectories.csv", float_precision="round_trip")
```

## text/

- [SIMPLIFICATION_CHANGES.md](text/SIMPLIFICATION_CHANGES.md): everything changed from the original notebooks, and why.
- [from_original_folder/](text/from_original_folder/): `AUDIT.md`, `README.md` and `verification.json`, copied unchanged from `WT_synthetic_data`. They describe the original folder, so their file paths point there.

## agents/

- [deep_research/](agents/deep_research/): the research report on the three methods and their papers, with the supporting notes. The notebook text was checked against it.
- [verification/](agents/verification/): the scripts and results used to check that the simplified code gives the same outputs as the original. These are a record. Their paths point to the folder's old name and layout, so they won't run as they are.

## inputs/

- `ustun_2022_readings.csv`: the 55 Üstün readings, each with the master-table value and the value used (three corrected from the figure).
- `ustun_2022_evidence/`: the owner's dataset audit, corrections ledger and candidate list (copied from Downloads on 23 November 2026), and the research report on the paper's ripening temperature.

## archive/

- `gaussian_process_exact/`: GP results from an intermediate version (12–16 November). They duplicate the current `outputs/gaussian_process/`.
