"""Cherry-tomato calibration and conditional mechanistic synthetic data.

Run this file or the self-contained Synthetic_Data_Tomato.ipynb.
Outputs: output/tomato/. See Tomato_Model_Review.md for assumptions and sources.
"""

# Task 3: retain this historical source for provenance, not current execution.
# The original body below is unchanged. It contains old output paths/assumptions.
if __name__ == "__main__":
    print("Archived historical source. Run model/baseline/Synthetic_Data_Tomato.ipynb with scripts/run_notebooks.py. No historical outputs were generated.")
    raise SystemExit(0)
else:
    raise ImportError("Historical review source is not a library. Import model.ethylene_model_core for the current model.")

# %% Imports and configuration
from pathlib import Path
import json
import platform
import warnings

import numpy as np
import pandas as pd
import scipy
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.special import expit, logit
import matplotlib.pyplot as plt

OUT = Path("output/tomato")
OUT.mkdir(parents=True, exist_ok=True)
SEED, N_STARTS, N_SCENARIOS = 2026, 8, 300
PERTURBATION = 0.10  # Chosen scenario range, NOT an estimated population distribution.
T_K, P_PA, R = 298.15, 101325.0, 8.314
FIXED = dict(rho=1194.1, Km_clim=0.016, Km_hue=0.00047,
             k_hue=0.21, e0=0.014, hue_floor=0.0, phi0_nmol=2.2e-5)
# e = EHue / 100: k_hue = 100 * 0.0021, so the reduction is exact.
# Km, k_hue, e0, and phi0 are inherited assumptions, NOT tomato measurements.
HUE_SCALE = "opencv_0_179"  # Inferred from Image_Detection_Final.ipynb.
if HUE_SCALE not in {"opencv_0_179", "degrees"}:
    raise ValueError("Set HUE_SCALE to 'opencv_0_179' or 'degrees'.")
HUE_LABEL = "Hue (OpenCV units)" if HUE_SCALE == "opencv_0_179" else "Hue (degrees)"
GROUP_ID = "cherry_control_25C_single_source"
t_obs = np.array([0., 3., 5., 7., 9.])
ethylene_obs = np.array([0., 1., 11., 29., 10.])
hue_obs = np.array([65.38, 51.56, 33.72, 23.38, 14.12])
observed = np.column_stack([ethylene_obs, hue_obs])
t_dense = np.linspace(t_obs[0], t_obs[-1], 361)
NAMES = ["V_eth", "k_diff_25C", "k_clim_25C", "k_enzyme_25C", "f0"]
UNITS = ["mol/m^3", "1/day", "1/day", "1/day", "fraction"]
# Bounds re-express the supplied bounds at 25 C, preserving its feasible set.
# Arrhenius values are used ONLY to translate old bounds and starting guesses.
# The actual model has no temperature extrapolation or fitted activation energy.
old_factors = np.exp(-np.array([19000., 59000., 275000.]) / R
                     * (1 / T_K - 1 / 283.0))
LOWER = np.r_[np.log(np.r_[1e-6, 1e-4 * old_factors]), -10.]
UPPER = np.r_[np.log(np.r_[20., 20. * old_factors]), 4.]
Q0 = np.r_[np.log(np.r_[0.49, np.array([1.36, 0.35, 0.10]) * old_factors]), logit(0.05)]


def pack(p):
    p = np.asarray(p, dtype=float)
    if p.shape != (5,) or not np.all(np.isfinite(p)) or np.any(p[:4] <= 0) or not 0 < p[4] < 1:
        raise ValueError("Four positive parameters and 0 < f0 < 1 are required.")
    return np.r_[np.log(p[:4]), logit(p[4])]


def unpack(q):
    return np.r_[np.exp(q[:4]), expit(q[4])]


def nmol_to_ul(rate):
    # At specified gas T and P, 1 uL contains P/(R*T) nmol.
    return np.asarray(rate) * 3600. * R * T_K / P_PA


def emission(C, kdiff, fixed=FIXED):
    # Eq. 4: negligible ethylene in the measurement jar; C is per fruit volume.
    return nmol_to_ul(kdiff * C * 1e9 / (86400. * fixed["rho"]))


def rhs(t, y, p, fixed):
    C, f, e, H = y
    V, kd, kc, ke, _ = p
    df = kc * C / (fixed["Km_clim"] + C) * f * (1 - f)
    return [V * df - kd * C, df,
            ke * (1 - e) * C / (fixed["Km_hue"] + C),
            -fixed["k_hue"] * e * (H - fixed["hue_floor"])]


def simulate(q, times, fixed=FIXED, rtol=1e-9, atol=1e-11):
    times = np.asarray(times, dtype=float)
    if (times.ndim != 1 or len(times) == 0 or not np.all(np.isfinite(times))
            or np.any(np.diff(times) <= 0) or times[0] < 0 or times[-1] > t_obs[-1]):
        raise ValueError("Times must increase strictly within the calibrated 0-9 day domain.")
    p = unpack(q)
    C0 = fixed["phi0_nmol"] * 86400. * fixed["rho"] / (p[1] * 1e9)
    y0 = [C0, p[4], fixed["e0"], hue_obs[0]]
    if times[-1] == 0:
        states = np.asarray(y0)[:, None]
    else:
        sol = solve_ivp(rhs, (0., times[-1]), y0, t_eval=times,
                        args=(p, fixed), method="LSODA", rtol=rtol, atol=atol)
        if not sol.success or sol.y.shape != (4, len(times)):
            raise RuntimeError(sol.message)
        states = sol.y
    if not np.all(np.isfinite(states)):
        raise RuntimeError("Non-finite model output.")
    C, f, e, H = states
    if (np.min(C) < -1e-9 or np.min(f) < -1e-7 or np.max(f) > 1+1e-7
            or np.min(e) < -1e-7 or np.max(e) > 1+1e-7
            or np.min(H) < fixed["hue_floor"]-1e-6
            or np.any(np.diff(H) > 1e-5)):
        raise RuntimeError("Simulation violates physical state constraints.")
    return states, np.column_stack([emission(C, p[1], fixed), H])


# %% Fit real observations only
def calibrate(indices, fixed=FIXED, starts=N_STARTS):
    indices = np.asarray(indices, dtype=int)
    scale = observed[indices].max(axis=0)  # Recomputed within every held-out fold.

    def residual(q):
        try:
            pred = simulate(q, t_obs[indices], fixed)[1]
            return ((pred - observed[indices]) / scale).ravel()
        except (RuntimeError, ValueError, FloatingPointError):
            return np.full(2 * len(indices), 1e6)

    rng = np.random.default_rng(SEED)
    initial = [Q0] + [np.clip(Q0 + rng.normal(0, 1.5, 5), LOWER+1e-6, UPPER-1e-6)
                      for _ in range(starts-1)]
    results = [least_squares(residual, q, bounds=(LOWER, UPPER), x_scale="jac",
                             diff_step=1e-4, max_nfev=1800,
                             ftol=1e-9, xtol=1e-9, gtol=1e-9) for q in initial]
    valid = [r for r in results if r.success and np.isfinite(r.cost) and r.cost < 1e10]
    if not valid:
        raise RuntimeError("No starting point produced a converged fit.")
    best = min(valid, key=lambda r: r.cost)
    rows = [{"start": i, "success": bool(r.success), "normalized_SSE": float(2*r.cost),
             "nfev": r.nfev, **dict(zip(NAMES, unpack(r.x)))} for i, r in enumerate(results)]
    return best, pd.DataFrame(rows)


fit, fit_runs = calibrate(np.arange(len(t_obs)))
q_fit, p_fit = fit.x, unpack(fit.x)
states, prediction = simulate(q_fit, t_dense)
pred_obs = simulate(q_fit, t_obs)[1]
residual_raw = pred_obs - observed
rmse = np.sqrt(np.mean(residual_raw**2, axis=0))
post_initial_rmse = np.sqrt(np.mean(residual_raw[1:]**2, axis=0))
peak_i = np.argmax(prediction[:, 0])
peak_day, peak_value = t_dense[peak_i], prediction[peak_i, 0]
singular_values = np.linalg.svd(fit.jac, compute_uv=False)
jac_condition = singular_values[0] / singular_values[-1]
near_bound = np.minimum(q_fit-LOWER, UPPER-q_fit) / (UPPER-LOWER) < 1e-3
parameters = pd.DataFrame({"parameter": NAMES, "value": p_fit, "units": UNITS,
                          "near_search_bound": near_bound})
print("Full-data fit complete. Checking held-out real time points...", flush=True)


# %% Paired leave-one-time-out diagnostics (conditional on measured starting hue)
cv_rows = []
for held in range(1, len(t_obs)):
    train = np.delete(np.arange(len(t_obs)), held)
    # Fixed starting guesses: never warm-start a fold from the all-data optimum.
    try:
        fold, _ = calibrate(train)
        pred = simulate(fold.x, t_obs[[held]])[1][0]
        cv_rows.append(dict(day=t_obs[held], success=True,
                            ethylene_pred=pred[0], hue_pred=pred[1],
                            ethylene_error=pred[0]-ethylene_obs[held],
                            hue_error=pred[1]-hue_obs[held],
                            train_SSE=float(2*fold.cost), message=fold.message))
    except RuntimeError as exc:
        cv_rows.append(dict(day=t_obs[held], success=False, message=str(exc)))
cv = pd.DataFrame(cv_rows)
cv_rmse = np.sqrt(np.mean(cv.loc[cv.success, ["ethylene_error", "hue_error"]]**2, axis=0))
cv_fragile = bool(cv_rmse.iloc[0] > 5*max(post_initial_rmse[0], 1e-12))
# The ratio is a descriptive warning rule, not a statistical hypothesis test.
# Day 9 is an extrapolation check relative to its training subset (0-7 days).
# Four folds of one trajectory are not independent-batch validation.


# %% Synthetic interpolation: keep model predictions and observations distinguishable
daily_days = np.arange(10, dtype=float)
daily_pred = simulate(q_fit, daily_days)[1]
daily = pd.DataFrame(dict(day=daily_days, ethylene_model_ul_kg_h=daily_pred[:, 0],
                          hue_model=daily_pred[:, 1]))
real = pd.DataFrame(dict(day=t_obs, ethylene_observed_ul_kg_h=ethylene_obs,
                         hue_observed=hue_obs))
daily = daily.merge(real, on="day", how="left", validate="one_to_one")
daily["source"] = np.where(daily.day.isin(t_obs), "MEASURED", "SYNTHETIC_MECHANISTIC")
daily["ethylene_ul_kg_h"] = daily.ethylene_observed_ul_kg_h.fillna(daily.ethylene_model_ul_kg_h)
daily["hue"] = daily.hue_observed.fillna(daily.hue_model)
daily["hue_scale"], daily["calibration_group"] = HUE_SCALE, GROUP_ID
daily["use_status"] = np.where(daily.source.eq("MEASURED"), "SUPPLIED_OBSERVATION",
                                "EXPLORATORY_NOT_INDEPENDENTLY_VALIDATED")
missing = daily.source.eq("SYNTHETIC_MECHANISTIC")


# %% Whole-trajectory parameter scenarios and signed relative sensitivity
rng = np.random.default_rng(SEED + 1)
ensemble, scenario_parameters, failures = [], [], []
for attempt in range(5*N_SCENARIOS):
    if len(ensemble) == N_SCENARIOS:
        break
    p = p_fit * rng.uniform(1-PERTURBATION, 1+PERTURBATION, len(p_fit))
    # Rejection preserves the chosen bounded proposal; no clipping at boundaries.
    try:
        q = pack(p)
        if np.any(q < LOWER) or np.any(q > UPPER):
            failures.append(dict(attempt=attempt, reason="outside parameter bounds"))
            continue
        _, values = simulate(q, t_dense)
        error = simulate(q, t_obs)[1] - observed
        sid = len(ensemble)
        ensemble.append(values)
        scenario_parameters.append(dict(scenario_id=sid, **dict(zip(NAMES, p)),
                                        ethylene_calibration_rmse=float(np.sqrt(np.mean(error[:, 0]**2))),
                                        hue_calibration_rmse=float(np.sqrt(np.mean(error[:, 1]**2)))))
    except (ValueError, RuntimeError) as exc:
        failures.append(dict(attempt=attempt, reason=str(exc)))
if len(ensemble) != N_SCENARIOS:
    raise RuntimeError("Insufficient valid scenarios; inspect parameters and constraints.")
ensemble = np.asarray(ensemble)
quantiles = np.quantile(ensemble, [0.05, 0.5, 0.95], axis=0)
scenario_long = pd.DataFrame(dict(
    scenario_id=np.repeat(np.arange(N_SCENARIOS), len(t_dense)),
    day=np.tile(t_dense, N_SCENARIOS),
    ethylene_ul_kg_h=ensemble[:, :, 0].ravel(), hue=ensemble[:, :, 1].ravel(),
    source="SYNTHETIC_PARAMETER_SCENARIO", hue_scale=HUE_SCALE,
    use_status="EXPLORATORY_NOT_INDEPENDENTLY_VALIDATED",
    calibration_group=GROUP_ID))
scenario_summary = pd.DataFrame({"day": t_dense})
for j, name in enumerate(["ethylene_ul_kg_h", "hue"]):
    for k, suffix in enumerate(["q05", "median", "q95"]):
        scenario_summary[f"{name}_{suffix}"] = quantiles[k, :, j]
sensitivity_rows = []
for j, name in enumerate(NAMES):
    lo, hi = p_fit.copy(), p_fit.copy()
    lo[j], hi[j] = 0.9*p_fit[j], 1.1*p_fit[j]
    if name == "f0":
        hi[j] = min(hi[j], 1-1e-8)
    low, high = simulate(pack(lo), t_dense)[1], simulate(pack(hi), t_dense)[1]
    baseline = np.array([peak_value, prediction[-1, 1]])
    change = np.array([high[:, 0].max()-low[:, 0].max(), high[-1, 1]-low[-1, 1]])
    # Gwanpua Eq. 13: signed finite-difference elasticity, not mean absolute change.
    elasticity = change / (hi[j]-lo[j]) * p_fit[j] / baseline
    sensitivity_rows.append(dict(parameter=name, peak_ethylene_elasticity=elasticity[0],
                                 final_hue_elasticity=elasticity[1]))
sensitivity = pd.DataFrame(sensitivity_rows)

# Borrowed constants also matter. These are one-at-a-time stress tests without
# refitting, not estimates of their uncertainty or substitutes for tomato assays.
fixed_rows = []
for name in ["rho", "Km_clim", "Km_hue", "k_hue", "e0", "phi0_nmol"]:
    for factor in [0.9, 1.1]:
        altered = {**FIXED, name: FIXED[name]*factor}
        values = simulate(q_fit, t_dense, altered)[1]
        fixed_rows.append(dict(assumption=name, multiplier=factor,
                               peak_ethylene_ul_kg_h=values[:, 0].max(),
                               peak_day=t_dense[np.argmax(values[:, 0])],
                               final_hue=values[-1, 1]))
fixed_sensitivity = pd.DataFrame(fixed_rows)


# %% Numerical verification and exports
# Check solver convergence and equivalence with the supplied five-state system.
strict = simulate(q_fit, t_dense, rtol=1e-11, atol=1e-13)[1]
np.testing.assert_allclose(prediction, strict, rtol=2e-5, atol=2e-5)


def original_five_state(t, y):
    C, f, E, precursor, H = y
    dC, df, _, dH = rhs(t, [C, f, E/100, H], p_fit, FIXED)
    activation = p_fit[3]*precursor*C/(FIXED["Km_hue"]+C)
    return [dC, df, activation, -activation, dH]


original_check = solve_ivp(original_five_state, (0, 9),
    [states[0, 0], p_fit[4], 1.4, 98.6, hue_obs[0]], t_eval=t_dense,
    method="LSODA", rtol=1e-10, atol=1e-12)
assert original_check.success
np.testing.assert_allclose(original_check.y[[0, 1, 4]], states[[0, 1, 3]], rtol=2e-5, atol=2e-5)
np.testing.assert_allclose(original_check.y[2]+original_check.y[3], 100, atol=1e-8)
np.testing.assert_array_equal(daily.loc[~missing, "ethylene_ul_kg_h"], ethylene_obs)
np.testing.assert_array_equal(daily.loc[~missing, "hue"], hue_obs)
np.testing.assert_allclose(nmol_to_ul(ethylene_obs*P_PA/(R*T_K)/3600), ethylene_obs)
assert len(daily.loc[missing]) == 5 and np.all(np.diff(states[1]) >= -1e-7)
assert scenario_long.groupby("scenario_id").size().eq(len(t_dense)).all()

for name, frame in {"daily_measured_and_synthetic": daily,
                    "synthetic_missing_days": daily.loc[missing],
                    "scenario_trajectories": scenario_long,
                    "scenario_parameters": pd.DataFrame(scenario_parameters),
                    "scenario_envelope": scenario_summary, "parameters": parameters,
                    "multistart_fits": fit_runs, "held_out_time_diagnostics": cv,
                    "fixed_assumption_sensitivity": fixed_sensitivity,
                    "sensitivity": sensitivity}.items():
    frame.to_csv(OUT / f"{name}.csv", index=False)
metadata = dict(temperature_K=T_K, pressure_Pa=P_PA, time_domain_days=[0, 9],
                fitted=dict(zip(NAMES, map(float, p_fit))), fixed=FIXED,
                hue_scale=HUE_SCALE, calibration_group=GROUP_ID,
                observed=dict(day=t_obs.tolist(), ethylene_ul_kg_h=ethylene_obs.tolist(), hue=hue_obs.tolist()),
                normalized_SSE=float(2*fit.cost), calibration_rmse=rmse.tolist(),
                post_initial_rmse=post_initial_rmse.tolist(), held_out_rmse=cv_rmse.tolist(),
                held_out_successful_folds=int(cv.success.sum()), jacobian_condition=float(jac_condition),
                ethylene_held_out_fragility_flag=cv_fragile,
                peak_day_grid=float(peak_day), peak_ethylene_ul_kg_h=float(peak_value),
                optimizer_message=fit.message, near_bounds=parameters.loc[near_bound, "parameter"].tolist(),
                scenario_seed=SEED+1, scenario_count=N_SCENARIOS, scenario_variation=PERTURBATION,
                rejected_scenarios=failures, scenario_interpretation="Conditional stress scenarios; not confidence intervals or independent fruit",
                versions=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, scipy=scipy.__version__),
                validation="Paired held-out times from one trajectory, conditional on day-0 hue; no independent validation")
(OUT / "model.json").write_text(json.dumps(metadata, indent=2, allow_nan=False), encoding="utf-8")


# %% Final model, parameters and interpretation (computed, never hard-coded results)
print("\nFINAL MODEL: cherry-tomato control at 25 C; 0-9 days")
print("df/dt = k_clim * C/(Km_clim+C) * f*(1-f)")
print("dC/dt = V_eth * df/dt - k_diff*C; external ethylene assumed negligible")
print("de/dt = k_enzyme * (1-e) * C/(Km_hue+C)")
print("dH/dt = -k_hue * e * (H-hue_floor); precursor fraction = 1-e")
print("Emission = k_diff*C*1e9/(86400*rho) * 3600*R*T/P  [uL/kg/h]")
print("\nFitted parameters at 25 C:\n", parameters.to_string(index=False))
print("\nFixed assumptions:\n", json.dumps(FIXED, indent=2))
print("Initial state [C, f, e, H]:", states[:, 0])
print(f"\nCalibration RMSE: ethylene {rmse[0]:.4f} uL/kg/h; hue {rmse[1]:.4f} supplied units")
print(f"Post-initial calibration RMSE: {post_initial_rmse[0]:.4f}, {post_initial_rmse[1]:.4f}")
print(f"Held-out-time RMSE ({cv.success.sum()}/4 folds): {cv_rmse.iloc[0]:.4f}, {cv_rmse.iloc[1]:.4f}")
print(f"Grid-estimated peak: {peak_value:.3f} uL/kg/h at day {peak_day:.3f}")
print(f"Scaled-residual Jacobian condition number: {jac_condition:.3g} (local diagnostic only)")
print(f"Converged starts: {fit_runs.success.sum()}/{N_STARTS}; solver: {fit.message}")
print("\nDaily values:\n", daily[["day", "ethylene_ul_kg_h", "hue", "source"]].to_string(index=False))
print("\nHeld-out-time checks:\n", cv.to_string(index=False))
print("\nSigned relative sensitivity:\n", sensitivity.to_string(index=False))
print("\nSynthetic rows are dependent model outputs. All share one calibration group.")
print("Split independent REAL fruit/batches before fitting or generating training data.")
print("Scenario percentiles reflect the chosen +/-10% sampling only, not measured uncertainty.")
print("Avocado-derived fixed constants remain assumptions; no temperature/cultivar validation.")
if cv_fragile:
    print("ETHYLENE PREDICTIONS ARE FRAGILE: held-out-time error greatly exceeds calibration error.")
    print("Treat missing-day ethylene values as hypotheses, not reliable additional training labels.")
if np.any(near_bound) or jac_condition > 1e6:
    warnings.warn("Boundary or conditioning diagnostic indicates weak parameter determination.")
print("Numerical/state/unit/provenance checks passed. Outputs:", OUT.resolve())


# %% Final graphs
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.2, "font.size": 10})
colors = ["#168478", "#cf6b2f"]
labels = ["Ethylene emission (uL kg$^{-1}$ h$^{-1}$)", HUE_LABEL]


def finish(fig, filename):
    fig.savefig(OUT / filename, dpi=160, bbox_inches="tight")
    plt.show()
    plt.close(fig)


fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
for j in range(2):
    ax = axes[0, j]
    ax.fill_between(t_dense, quantiles[0, :, j], quantiles[2, :, j], color=colors[j],
                    alpha=.18, label="5-95% scenario range (not CI)")
    ax.plot(t_dense, prediction[:, j], color=colors[j], label="Fitted ODE")
    ax.scatter(t_obs, observed[:, j], color="black", label="Supplied observations", zorder=4)
    ax.scatter(daily_days[missing], daily_pred[missing, j], marker="x", s=60,
               color=colors[j], label="Synthetic missing days", zorder=5)
    ax.set(xlabel="Time (days)", ylabel=labels[j], title=["Ethylene trajectory", "Hue trajectory"][j])
    ax.legend(fontsize=8)
    ax = axes[1, j]
    ax.axhline(0, color="black", linewidth=.8)
    ax.plot(t_obs, residual_raw[:, j], "o-", color=colors[j], label="Calibration residual")
    col = ["ethylene_error", "hue_error"][j]
    ax.scatter(cv.day, cv[col], marker="D", facecolors="none", edgecolors="black", label="Held-out error")
    ax.set(xlabel="Time (days)", ylabel="Prediction - observation", title="Calibration vs held-out-time errors")
    ax.legend(fontsize=8)
finish(fig, "fit_and_validation.png")

fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), layout="constrained")
axes[0].plot(t_dense, states[1], label="Climacteric fraction f")
axes[0].plot(t_dense, states[2], label="Active enzyme fraction e")
axes[0].plot(t_dense, 1-states[2], "--", label="Precursor fraction")
axes[0].set(xlabel="Time (days)", ylabel="Latent fraction", title="Unmeasured model states", ylim=(0, 1.05))
axes[0].legend(fontsize=8)
axes[1].plot(prediction[:, 0], prediction[:, 1], color="0.5")
points = axes[1].scatter(prediction[::15, 0], prediction[::15, 1], c=t_dense[::15], cmap="viridis", s=20)
axes[1].scatter(ethylene_obs, hue_obs, color="black", marker="x", label="Observed pairs")
axes[1].set(xlabel=labels[0], ylabel=HUE_LABEL, title="Ripening path depends on history")
fig.colorbar(points, ax=axes[1], label="Day")
axes[1].legend(fontsize=8)
x = np.arange(len(NAMES))
axes[2].bar(x-.18, sensitivity.peak_ethylene_elasticity, .36, label="Peak ethylene")
axes[2].bar(x+.18, sensitivity.final_hue_elasticity, .36, label="Day-9 hue")
axes[2].axhline(0, color="black", linewidth=.8)
axes[2].set(xticks=x, xticklabels=NAMES, ylabel="Signed relative sensitivity", title="One parameter at a time (+/-10%)")
axes[2].tick_params(axis="x", rotation=35)
axes[2].legend(fontsize=8)
finish(fig, "mechanism_and_sensitivity.png")

fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
relative_sse = fit_runs.normalized_SSE / fit_runs.normalized_SSE.min()
axes[0].plot(fit_runs.start, relative_sse, "o")
axes[0].set(xlabel="Optimization starting point", ylabel="SSE / best SSE",
            title="Multiple starts check local minima", ylim=(0.95, max(1.05, relative_sse.max()*1.01)))
axes[1].semilogy(np.arange(1, 6), singular_values, "o-")
axes[1].set(xlabel="Singular-value index", ylabel="Singular value", title="Local parameter-conditioning diagnostic", xticks=np.arange(1, 6))
finish(fig, "fit_diagnostics.png")
