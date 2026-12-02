from pathlib import Path
import hashlib
import json
import os
import platform
import sys

# Use the same single-threaded math as the project runner for repeatable curve draws.
# Set this before NumPy or SciPy loads its numerical libraries.
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from IPython.display import display
from scipy.linalg import cholesky, solve_triangular

# Two ways to do the same Gaussian-process math:
#   False -> "readable": textbook formulas with np.linalg.solve. Easiest to follow.
#            Results can differ from the original notebook in the last few digits (rounding only).
#            Saved to exports/gaussian_process.
#   True  -> "exact": the original Cholesky steps. Reproduces the original notebook's numbers exactly.
#            Saved to exports/gaussian_process_exact.
MATCH_ORIGINAL_EXACTLY = False


def find_project_root():
    # Walk up from the current folder until we find the project's data folder.
    for folder in [Path.cwd(), *Path.cwd().parents]:
        if (folder / "data/metadata/verified_ethylene_dataset.json").is_file():
            return folder
    raise FileNotFoundError("Could not find the project folder.")


# Find the project so the loader can use the reviewed source files.
PROJECT_ROOT = find_project_root()
sys.path.insert(0, str(PROJECT_ROOT))
sys.dont_write_bytecode = True
from scripts.ethylene_dataset import FEATURES, TARGET, load_master, validate_task

# Load the verified readings. load_master also checks the source file fingerprints.
_, metadata = load_master()
tomato = metadata[metadata["species"] == "tomato"]
# Use readings from the selected untreated experiments that passed numerical review.
is_primary = tomato["eligibility"] == "Primary"
is_accepted = tomato["verification_status"] == "Accepted numerical observation"
original_observations = tomato[is_primary & is_accepted].sort_values(["synthetic_dataset_id", "time_days"]).copy()
# Check that the data and their source labels agree before any curve is fitted.
validate_task(original_observations[FEATURES + [TARGET]], original_observations)
if original_observations[["observation_id", "synthetic_dataset_id", "series_id", "study_id"]].isna().any().any():
    raise ValueError("Each source reading needs its verified IDs.")
if original_observations["reported_sd"].notna().any():
    raise ValueError("The source now has reported SD values. Review the noise model before running.")

# Keep a record of which series enter the fit and why the rest were left out.
series_review = tomato.groupby("series_id", sort=True).agg(
    synthetic_dataset_id=("synthetic_dataset_id", "first"), fruit=("fruit_label", "first"),
    cultivar=("cultivar", "first"), eligibility=("eligibility", "first"),
    source_reason=("eligibility_reason", "first"), observations=("observation_id", "size"))
series_review["gp_status"] = "outside verified untreated WT scope"

SEED = 20261108
CURVES_PER_SERIES = 256
# Start with this many evenly spaced days. The fit below also keeps the exact days that were measured.
GRID_POINTS = 101
# The kernel sets how strongly values on different days are linked before we fit to the readings.
# The Matérn kernel allows rougher curves than the squared exponential (RBF) kernel.
KERNEL = "Matérn 5/2"
COMPARISON_KERNEL = "RBF"
# Assumed noise standard deviation on the scaled square-root readings (numeric SDs are missing).
ASSUMED_NOISE_SD = 0.10
# Try five time scales based on the median gap between measurement days.
LENGTH_MULTIPLIERS = np.array([0.65, 0.9, 1.25, 1.75, 2.5])
# Each fit uses one experiment. These fields must agree across its readings so the curve has one clear source.
CONTEXT_FIELDS = ["series_id", "study_id", "synthetic_dataset_id", "fruit_label", "cultivar",
                  "temperature_C", "clock_anchor", "original_time_origin", "harvest_stage",
                  "experimental_group", "primary_publication_url", "source_figure", "reported_uncertainty"]
