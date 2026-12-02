def time_covariance(first_days, second_days, length_days, kernel_name):
    # Compare every pair of days. A longer time scale lets readings farther apart influence one another.
    day_gaps = np.abs(first_days[:, None] - second_days)
    # Measure the gap in units of the chosen time scale. A gap of one is one time scale apart.
    distance = day_gaps / length_days
    # The squared exponential assumes a smoother curve than the Matérn choice.
    if kernel_name == "RBF":
        return np.exp(-0.5 * distance**2)
    if kernel_name == "Matérn 5/2":
        scaled_distance = np.sqrt(5) * distance
        return (1 + scaled_distance + scaled_distance**2 / 3) * np.exp(-scaled_distance)
    raise ValueError(f"Unknown kernel {kernel_name}")


def fit_posterior(measured_days, measured_emission, prediction_days, kernel_name, noise_sd):
    # Work with square roots so the model can use the recorded zero without an offset.
    roots = np.sqrt(measured_emission)
    center, spread = roots.mean(), roots.std()
    if not np.isfinite(spread) or spread <= 0:
        raise ValueError("The measured values need a nonzero spread on the square-root scale.")
    # Subtract the mean of the square roots and divide by their standard deviation.
    y = (roots - center) / spread
    # Use the typical gap in the available readings as a starting point for the five time scales.
    lengths = np.median(np.diff(measured_days)) * LENGTH_MULTIPLIERS

    means, covariances, log_scores, conditions = [], [], [], []
    for length in lengths:
        # K: links between the measured days, plus the assumed noise on each reading.
        K = time_covariance(measured_days, measured_days, length, kernel_name)
        K = K + noise_sd**2 * np.eye(len(measured_days))
        # K_cross: links between measured days and prediction days.
        K_cross = time_covariance(measured_days, prediction_days, length, kernel_name)
        # K_pred: links between the prediction days themselves.
        K_pred = time_covariance(prediction_days, prediction_days, length, kernel_name)

        # Textbook Gaussian-process update:
        #   mean       = K_crossᵀ K⁻¹ y
        #   covariance = K_pred − K_crossᵀ K⁻¹ K_cross
        # Score each time scale by how well it explains the readings (log marginal likelihood):
        #   score = −½ yᵀ K⁻¹ y − ½ log|K|
        # The first part rewards a good fit; the second penalizes models that allow too much spread.
        if MATCH_ORIGINAL_EXACTLY:
            # Exact version: split K into a triangle times its mirror image (K = L Lᵀ, the Cholesky factor).
            # Solving with L twice is the same as solving with K once, so the formulas above still hold.
            L = cholesky(K, lower=True)
            L_inv_y = solve_triangular(L, y, lower=True)
            L_inv_cross = solve_triangular(L, K_cross, lower=True)
            scaled_mean = L_inv_cross.T @ L_inv_y
            scaled_cov = K_pred - L_inv_cross.T @ L_inv_cross
            # log|K| = 2 × the sum of the logs of L's diagonal, so ½ log|K| = sum of log(diagonal).
            score = -0.5 * (L_inv_y @ L_inv_y) - np.log(L.diagonal()).sum()
        else:
            # Readable version: np.linalg.solve(K, b) computes K⁻¹ b without forming the inverse.
            K_inv_y = np.linalg.solve(K, y)
            K_inv_cross = np.linalg.solve(K, K_cross)
            scaled_mean = K_cross.T @ K_inv_y
            scaled_cov = K_pred - K_cross.T @ K_inv_cross
            # Rounding can make the matrix very slightly lopsided; average it with its mirror image.
            scaled_cov = (scaled_cov + scaled_cov.T) / 2
            _, log_determinant = np.linalg.slogdet(K)
            score = -0.5 * (y @ K_inv_y) - 0.5 * log_determinant

        # Undo the scaling so we can draw curves in square-root emission units.
        means.append(center + spread * scaled_mean)
        covariances.append(spread**2 * scaled_cov)
        log_scores.append(score)
        conditions.append(np.linalg.cond(K))

    # Start with equal weight on each time scale and turn the scores into probabilities.
    # Subtracting the largest score first keeps exp() from overflowing; it does not change the result.
    log_scores = np.array(log_scores)
    weights = np.exp(log_scores - log_scores.max())
    weights = weights / weights.sum()
    return lengths, weights, np.stack(means), np.stack(covariances), max(conditions)


def emission_mean(weights, latent_means, latent_covariances):
    # Mean emission = average over time scales of (mean² + variance).
    # Squaring just the fitted mean would leave out the extra emission that comes from variation.
    latent_variances = np.diagonal(latent_covariances, axis1=1, axis2=2)
    return weights @ (latent_means**2 + latent_variances)
