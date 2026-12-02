def draw_curves(weights, latent_means, latent_covariances, rng, count):
    # Pick one time scale per curve, using the weights as probabilities.
    chosen_scales = rng.choice(len(weights), size=count, p=weights)
    # One row for each curve and one column for each prediction day.
    latent_curves = np.empty((count, latent_means.shape[1]))
    for index in np.unique(chosen_scales):
        members = chosen_scales == index
        # Draw whole curves at once from the fitted mean and covariance, so nearby days move together.
        # method="eigh" handles covariances whose smallest directions are zero up to rounding, and
        # check_valid="raise" stops if the covariance is genuinely invalid.
        latent_curves[members] = rng.multivariate_normal(
            latent_means[index], latent_covariances[index], size=members.sum(),
            method="eigh", check_valid="raise")
    # Squaring puts the curves back in emission units and keeps them nonnegative.
    return np.square(latent_curves), chosen_scales, latent_curves


curve_tables, fit_summaries, heldout_checks, noise_checks = [], [], [], []
plot_data, series_context = {}, {}
# Fit each experiment on its own days and keep its cultivar, study and temperature attached.
for dataset_id, observations in original_observations.groupby("synthetic_dataset_id", sort=True):
    observations = observations.sort_values("time_days")
    days = observations["time_days"].to_numpy(float)
    measured = observations[TARGET].to_numpy(float)
    source = observations.iloc[0]
    for column in CONTEXT_FIELDS:
        if observations[column].nunique(dropna=False) != 1:
            raise ValueError(f"{dataset_id} mixes source contexts.")
    # Require at least five readings and some change in emission to use this fit.
    # Flag series with fewer than eight readings as sparse.
    if len(days) < 5 or measured.max() == measured.min():
        series_review.loc[source.series_id, "gp_status"] = "too few distinct days or no emission variation"
        continue
    if len(days) < 8:
        series_review.loc[source.series_id, "gp_status"] = "sparse exploratory GP"
    else:
        series_review.loc[source.series_id, "gp_status"] = "GP interpolation"

    # Leave-one-out check: hide one reading between the first and last days, fit to the others,
    # and predict the hidden day. Endpoints stay in training so we only test inside the measured span.
    for day_index in range(1, len(days) - 1):
        training = np.arange(len(days)) != day_index
        check_day = np.array([days[day_index]])
        # Straight lines between the remaining readings give a simple comparison for the two kernels.
        check = dict(synthetic_dataset_id=dataset_id, observation_id=observations.observation_id.iloc[day_index],
                     time_days=days[day_index], observed_ethylene_uL_kg_h=measured[day_index],
                     linear_interpolation=float(np.interp(check_day, days[training], measured[training])[0]))
        for kernel_name in (KERNEL, COMPARISON_KERNEL):
            _, weights, means, covariances, _ = fit_posterior(
                days[training], measured[training], check_day, kernel_name, ASSUMED_NOISE_SD)
            check[kernel_name] = emission_mean(weights, means, covariances)[0]
        heldout_checks.append(check)

    # Prediction grid: evenly spaced days plus the exact measured days.
    even_grid = np.linspace(days[0], days[-1], GRID_POINTS)
    # Drop any even-grid day that is the same as a measured day (up to rounding) so no day appears twice.
    gap_to_nearest_measured_day = np.abs(even_grid[:, None] - days).min(axis=1)
    grid = np.sort(np.concatenate([days, even_grid[gap_to_nearest_measured_day > 1e-9]]))
    is_measured_day = np.isin(grid, days)
    assert is_measured_day.sum() == len(days) and (np.diff(grid) > 1e-9).all()

    # Use all readings for the final fit. Draw complete curves from that updated distribution.
    lengths, weights, means, covariances, condition = fit_posterior(
        days, measured, grid, KERNEL, ASSUMED_NOISE_SD)
    posterior_mean = emission_mean(weights, means, covariances)
    number = int(dataset_id.split("#")[1])
    # Give each experiment a repeatable random sequence based on its existing dataset number.
    series_seed = SEED + number
    draws, chosen_scales, latent_curves = draw_curves(
        weights, means, covariances, np.random.default_rng(series_seed), CURVES_PER_SERIES)
    # Check for invalid values and repeated curves before we build the output table.
    if not np.isfinite(draws).all() or (draws < 0).any() or len(np.unique(draws, axis=0)) != len(draws):
        raise ValueError(f"{dataset_id} generated invalid or duplicate curves.")

    # Check how the fitted curve moves when the assumed measurement noise changes.
    for noise_sd in (0.05, 0.20):
        _, check_weights, check_means, check_covariances, _ = fit_posterior(days, measured, grid, KERNEL, noise_sd)
        check_mean = emission_mean(check_weights, check_means, check_covariances)
        noise_checks.append(dict(synthetic_dataset_id=dataset_id, assumed_scaled_root_noise_sd=noise_sd,
                                 max_mean_change_uL_kg_h=float(np.max(np.abs(check_mean - posterior_mean)))))

    # Keep the source readings and fit settings with each experiment.
    context = {field: None if pd.isna(source[field]) else source[field] for field in CONTEXT_FIELDS}
    context.update(seed=series_seed, original_observation_ids=observations.observation_id.tolist(),
                   original_days=days.tolist(), length_days=lengths.tolist(), length_weights=weights.tolist())
    series_context[str(number)] = context
    ids = np.array([f"WT{number}-GP-{i:03d}" for i in range(1, CURVES_PER_SERIES + 1)])
    # Flatten each curve into day-by-day rows. Repeat its label and time scale for each row.
    curve_tables.append(pd.DataFrame({
        "trajectory_id": np.repeat(ids, len(grid)), "synthetic_dataset_id": dataset_id,
        "series_id": source.series_id, "study_id": source.study_id, "cultivar": source.cultivar,
        "temperature_C": source.temperature_C, "clock_anchor": source.clock_anchor,
        "time_days": np.tile(grid, len(ids)),
        "time_kind": np.tile(np.where(is_measured_day, "measured day", "between measured days"), len(ids)),
        "data_origin": "GP posterior draw", "sampled_length_days": np.repeat(lengths[chosen_scales], len(grid)),
        "predicted_ethylene_uL_kg_h": draws.ravel(),
    }))
    # Keep the curves and mean together for plotting. The table above is the day-by-day version for later use.
    plot_data[str(number)] = (grid, draws, posterior_mean)
    # Some draws fall below zero on the root scale. Check how much emission comes from squaring those draws.
    fit_summaries.append(dict(
        synthetic_dataset_id=dataset_id, n_observations=len(days), draws=len(ids), grid_points=len(grid),
        mean_length_days=weights @ lengths, weight_at_grid_edges=weights[0] + weights[-1],
        max_training_condition=condition, negative_root_fraction=(latent_curves < 0).mean(),
        emission_share_from_negative_roots=draws[latent_curves < 0].sum() / draws.sum(),
    ))

if not curve_tables:
    raise ValueError("No WT series had enough usable data.")
synthetic_data = pd.concat(curve_tables, ignore_index=True)
fit_summary = pd.DataFrame(fit_summaries)
heldout_predictions = pd.DataFrame(heldout_checks)
noise_sensitivity = pd.DataFrame(noise_checks)

# Root mean squared error (RMSE): square the prediction errors, average them, then take the square root.
# This gives one error score per method in the same units as the readings.
# Averaging separately for each experiment keeps dense series from dominating the comparison.
methods = [KERNEL, COMPARISON_KERNEL, "linear_interpolation"]
for method in methods:
    heldout_predictions[f"{method} squared error"] = (
        heldout_predictions[method] - heldout_predictions["observed_ethylene_uL_kg_h"])**2
squared_error_columns = [f"{method} squared error" for method in methods]
heldout_rmse = heldout_predictions.groupby("synthetic_dataset_id")[squared_error_columns].mean() ** 0.5
heldout_rmse.columns = [f"{method} RMSE" for method in methods]

display(fit_summary.round(5))
display(heldout_rmse.round(3))
display(noise_sensitivity.round(3))
display(series_review.gp_status.value_counts().rename("series"))
print(f"{synthetic_data.trajectory_id.nunique():,} curves and {len(synthetic_data):,} simulated rows.")
