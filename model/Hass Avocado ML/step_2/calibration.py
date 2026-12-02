
"""Fit positive Table 2 rates and check how much the available data constrain them."""

import numpy as np
from scipy.optimize import least_squares, minimize_scalar

from mechanism import PUBLISHED, simulate

FAMILIES = {"two_rate": (0, 2), "capacity_only": (0,), "ripening_only": (2,)}
FLOOR = .001  # Native unit at which the audited Figure 3 rates were reported.
HUBER_K = 1.345


def design(barrels, *, loss="huber", weighting="barrel"):
    """Build a loss using training barrels only."""
    sizes = [len(b.days) for b in barrels]
    weights = np.repeat(1 / np.array(sizes, dtype=float) / len(sizes), sizes)
    if weighting == "row":
        weights = np.full(sum(sizes), 1 / sum(sizes))
    reference_errors = []
    for barrel in barrels:
        _, prediction = simulate(barrel.days, barrel.temperature, barrel.chamber)
        reference_errors.append(np.median(np.abs(prediction - barrel.observed)))
    scale = max(FLOOR, float(np.median(reference_errors)))
    cutoff = HUBER_K if loss == "huber" else float("inf")

    def residual(parameters):
        differences = []
        for barrel in barrels:
            _, predicted = simulate(barrel.days, barrel.temperature, barrel.chamber, parameters)
            differences.extend((predicted - barrel.observed) / scale)
        return np.array(differences)

    def loss_terms(z):
        # Apply equal barrel weights after the Huber rule. Every point uses the same cutoff.
        tail = z > cutoff**2
        rho = np.empty((3, len(z)))
        rho[:, ~tail] = (z[~tail], np.ones(np.sum(~tail)), np.zeros(np.sum(~tail)))
        if np.any(tail):
            root = np.sqrt(z[tail])
            rho[:, tail] = (2 * cutoff * root - cutoff**2, cutoff / root, -.5 * cutoff / (root * z[tail]))
        return rho * weights

    return residual, loss_terms, scale, weights


def parameter_vector(log_rates, indices, base=PUBLISHED):
    parameters = list(base)
    for index, rate in zip(indices, np.exp(log_rates)):
        parameters[index] = float(rate)
    return tuple(parameters)


def fit(barrels, family, *, loss="huber", weighting="barrel", factor=2, more_starts=False):
    indices = FAMILIES[family]
    center = np.log(np.array(PUBLISHED)[list(indices)])
    half_width = np.log(factor)
    lower, upper = center - half_width, center + half_width
    residual, loss_terms, scale, _ = design(barrels, loss=loss, weighting=weighting)

    def objective(log_rates):
        return residual(parameter_vector(log_rates, indices))

    def jacobian(log_rates):
        # A centered step avoids taking derivatives on the solver's error scale.
        steps = np.eye(len(indices)) * .001
        return np.column_stack([(objective(log_rates + d) - objective(log_rates - d)) / .002 for d in steps])

    offsets = [np.zeros(len(indices)), np.full(len(indices), -.65), np.full(len(indices), .65)]
    if len(indices) == 2 and more_starts:
        offsets += [np.array([-.65, .65]), np.array([.65, -.65])]
    attempts = []
    best = None
    for offset in offsets:
        start = center + offset * half_width
        attempt = {"start": list(parameter_vector(start, indices))}
        try:
            result = least_squares(objective, start, bounds=(lower, upper), jac=jacobian, loss=loss_terms,
                                   max_nfev=65, ftol=2e-7, gtol=1e-6, xtol=1e-6)
            attempt.update(success=bool(result.success), cost=float(result.cost), nfev=int(result.nfev),
                           optimality=float(result.optimality), message=str(result.message),
                           parameters=list(parameter_vector(result.x, indices)))
            if result.success and np.isfinite(result.cost) and (best is None or result.cost < best.cost):
                best = result
        except (ValueError, RuntimeError) as error:
            attempt.update(success=False, message=str(error))
        attempts.append(attempt)
    if best is None:
        raise RuntimeError(f"All {family} fits failed for {[b.name for b in barrels]}: {attempts}")
    return {"family": family, "parameters": list(parameter_vector(best.x, indices)), "loss": loss,
            "weighting": weighting, "scale": scale, "cost": float(best.cost), "bounds_factor": factor,
            "near_bound": bool(np.min(np.r_[best.x - lower, upper - best.x]) < .01),
            "train_barrels": [b.name for b in barrels], "attempts": attempts}


def sensitivity_and_profiles(barrels, fitted):
    """Describe the joint rate tradeoff. Profile bands are descriptive, not confidence intervals."""
    residual, loss_terms, _, weights = design(barrels)
    log_best = np.log(np.array(fitted["parameters"])[[0, 2]])
    steps = np.eye(2) * .001
    columns = [(residual(parameter_vector(log_best + d, (0, 2)))
                - residual(parameter_vector(log_best - d, (0, 2)))) / .002 for d in steps]
    sensitivity = np.column_stack(columns) * np.sqrt(weights[:, None])
    singular = np.linalg.svd(sensitivity, compute_uv=False)
    condition = float(singular[0] / singular[1]) if singular[1] else None
    center = np.log(np.array(PUBLISHED)[[0, 2]])
    width = np.log(fitted["bounds_factor"])
    profiles = []
    for fixed in (0, 1):
        other = 1 - fixed
        grid = np.sort(np.r_[np.linspace(center[fixed] - width, center[fixed] + width, 17), log_best[fixed]])
        for level in grid:
            def cost(other_rate):
                trial = log_best.copy()
                trial[fixed], trial[other] = level, other_rate
                errors = residual(parameter_vector(trial, (0, 2)))
                return float(.5 * np.sum(loss_terms(errors**2)[0]))
            lo, hi = center[other] - width, center[other] + width
            result = minimize_scalar(cost, bounds=(lo, hi), method="bounded", options={"xatol": .001})
            if not result.success:
                raise RuntimeError(f"Profile fit failed: {result.message}")
            best_value, best_cost = min(((result.x, result.fun), (lo, cost(lo)), (hi, cost(hi))), key=lambda x: x[1])
            profiles.append({"parameter": ("Vmax_C2H4", "kclim_ref")[fixed], "fixed_value": float(np.exp(level)),
                             "optimized_other_rate": float(np.exp(best_value)), "loss": best_cost})
    min_cost = min(row["loss"] for row in profiles)
    # The threshold asks how far the rate can move while the training loss is within 5% of its minimum.
    near_optimum = {}
    for fixed, name in enumerate(("Vmax_C2H4", "kclim_ref")):
        near = [r["fixed_value"] for r in profiles if r["parameter"] == name and r["loss"] <= min_cost * 1.05]
        at_edge = bool(near and (min(near) <= np.exp(center[fixed] - width) * 1.001
                                 or max(near) >= np.exp(center[fixed] + width) * .999))
        near_optimum[name] = {"grid_min": min(near) if near else None, "grid_max": max(near) if near else None,
                              "touches_bound": at_edge}
    return {"singular_values": singular.tolist(), "condition": condition,
            "near_optimum_5_percent_loss_grid": near_optimum}, profiles

