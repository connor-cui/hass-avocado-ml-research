# Wild-type tomato synthetic data

The saved tables can be opened in a spreadsheet or read from Python. Run a notebook when you want to regenerate its results.

| Method | Curve or reading table | Related files |
| --- | --- | --- |
| Gaussian noise | One table per experiment, such as [synthetic_data_54.csv](synthetic_data_54.csv) for the cherry control | [Dataset manifest](dataset_manifest.json) lists the four experiments, source records and settings. |
| Mechanistic sampling | [trajectories.csv](exports/mechanistic/trajectories.csv) | [attempts.csv](exports/mechanistic/attempts.csv) contains sampled parameters, initial states and screening results. The curve table’s trajectory_id matches attempt_id. |
| Gaussian process | [trajectories.csv](exports/gaussian_process/trajectories.csv) | [posterior_mean.csv](exports/gaussian_process/posterior_mean.csv) gives the fitted mean at each day. Run settings and model checks are in [run_info.json](exports/gaussian_process/run_info.json). |

To load the data from the CODEX_EDITING project root:

    import pandas as pd
    noise = pd.read_csv('WT_synthetic_data/synthetic_data_54.csv', float_precision='round_trip')
    mechanistic = pd.read_csv('WT_synthetic_data/exports/mechanistic/trajectories.csv', float_precision='round_trip')
    gaussian_process = pd.read_csv('WT_synthetic_data/exports/gaussian_process/trajectories.csv', float_precision='round_trip')

The trajectory tables contain one row per curve and day. Use trajectory_id to select the whole curve, and study_id to trace it to the original experiment. Each export folder also keeps the source readings and the run settings. When evaluating a model, keep a source study and its synthetic descendants together.

The table layout follows [Wickham’s tidy-data principles](https://www.jstatsoft.org/article/view/v059i10/). Linking each simulated curve to its sampled parameters follows the data structure used by [Wendering et al.](https://doi.org/10.1111/nph.71280). Plain tables are a project choice so these results can be reopened without running a generator or decoding a notebook.
