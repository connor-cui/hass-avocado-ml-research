# Keep the fit settings and diagnostic results with the saved tables.
manifest_path = PROJECT_ROOT / "data/metadata/verified_ethylene_dataset.json"
run_info = dict(
    reference="https://doi.org/10.1098/rsta.2011.0550",
    method="joint latent Gaussian draws averaged over a discrete time-scale posterior",
    response_link="fit on square root of emission, square each latent draw",
    latent_mean="constant, centered and scaled using training readings for each fit",
    kernel=KERNEL, comparison_kernel=COMPARISON_KERNEL,
    kernel_choice="Matérn 5/2 for smooth curves without the RBF's stronger smoothness assumption",
    scale_prior="equal weight on five multiples of each training series' median day gap",
    scale_multipliers=LENGTH_MULTIPLIERS.tolist(), assumed_scaled_root_noise_sd=ASSUMED_NOISE_SD,
    noise_status="assumed working noise; verified series have SE labels but no numerical SD",
    units="µL/kg/h", time_units="days", interval="observed window only",
    uncertainty="conditional on kernel, noise and scaling; pointwise model spread",
    evaluation="leave out interior original readings; each fold refits its own scale posterior",
    split_rule="Keep each original study and all its synthetic descendants together.",
    source_manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    base_seed=SEED, curves_per_series=CURVES_PER_SERIES, source_series=series_context,
    versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, pandas=pd.__version__),
)

# Save the fitted mean at each day, separate from the individual curves,
# so a mean value has just one row per experiment and day.
mean_tables = []
for number, (days, curves, mean) in plot_data.items():
    mean_tables.append(pd.DataFrame({
        "synthetic_dataset_id": series_context[number]["synthetic_dataset_id"],
        "time_days": days,
        "posterior_mean_ethylene_uL_kg_h": mean,
    }))
tables = {
    "trajectories.csv": synthetic_data,
    "source_observations.csv": original_observations,
    "series_review.csv": series_review.reset_index(),
    "posterior_mean.csv": pd.concat(mean_tables, ignore_index=True),
}
# Save the checks with the settings so they can be reviewed later without rerunning the fit.
run_info["diagnostics"] = {
    "fit_summary": fit_summary.to_dict("records"),
    "heldout_predictions": heldout_predictions.to_dict("records"),
    "heldout_rmse": heldout_rmse.reset_index().to_dict("records"),
    "noise_sensitivity": noise_sensitivity.to_dict("records"),
}
assert not synthetic_data[["trajectory_id", "time_days"]].duplicated().any()

export_name = "gaussian_process_exact" if MATCH_ORIGINAL_EXACTLY else "gaussian_process"
export_folder = PROJECT_ROOT / "WT_synthetic_data_simplified" / "exports" / export_name
export_folder.mkdir(parents=True, exist_ok=True)

# Save each table, then read it back and check that the rows, columns and numbers survived exactly.
run_info["files"] = {}
for filename, table in tables.items():
    path = export_folder / filename
    table.to_csv(path, index=False)
    saved = pd.read_csv(path, float_precision="round_trip")
    assert len(saved) == len(table) and list(saved.columns) == list(table.columns), filename
    number_columns = table.select_dtypes("number").columns
    np.testing.assert_array_equal(saved[number_columns].to_numpy(float), table[number_columns].to_numpy(float))
    run_info["files"][filename] = {"rows": len(table), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

# Write the run record last, after every table has passed its check.
(export_folder / "run_info.json").write_text(json.dumps(run_info, indent=2, ensure_ascii=False, allow_nan=False),
                                             encoding="utf-8")
print("Saved:", export_folder / "trajectories.csv")
