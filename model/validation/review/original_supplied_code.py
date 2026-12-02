# Task 3: retain this historical source for provenance, not current execution.
# The original body below is unchanged. It contains old output paths/assumptions.
if __name__ == "__main__":
    print("Archived historical source. Run model/baseline/Synthetic_Data_Tomato.ipynb with scripts/run_notebooks.py. No historical outputs were generated.")
    raise SystemExit(0)
else:
    raise ImportError("Historical review source is not a library. Import model.ethylene_model_core for the current model.")

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
import matplotlib.pyplot as plt


# ============================================================
# 1. CONSTANTS AND FIXED MODEL TERMS
# ============================================================

R = 8.314
Tref = 283.0
P_atm = 101325.0

# Cherry-tomato density proxy from Polat et al. (2007), cv. Forme.
# Replace this if density for the exact cultivar becomes available.
rho = 1194.1

# These remain from the Hass-avocado model.
# One 25 C tomato experiment cannot identify new activation energies
# and Michaelis constants reliably.
Eadiff = 19000.0
Eaclim = 59000.0
EaEHue = 275000.0

Km_clim = 0.016
Km_EHue = 0.00047

kHue_ref = 0.0021
kEHue_deg = 0.0


# ============================================================
# 2. CHERRY-TOMATO EXPERIMENT
# ============================================================

T = 298.15          # 25 C
C2H4out = 0.0       # untreated control fruit in air

# Gwanpua assumes residual endogenous ethylene because Eq. 1
# cannot initiate if internal ethylene is exactly zero.
phi_eff_0 = 2.2e-5  # nmol kg^-1 s^-1

EHue_0 = 1.4
EHue_pre_0 = 98.6

# Starting hue from the image analysis.
Hue_0 = 65.38

# HSV red is approximately 0 degrees.
# Fixing this avoids trying to estimate an asymptote from only 5 points.
Huefix = 0.0


# ============================================================
# 3. MEASURED DATA
# ============================================================

t_obs = np.array(
    [0, 3, 5, 7, 9],
    dtype=float
)

ethylene_obs_ul_kg_h = np.array(
    [0, 1, 11, 29, 10],
    dtype=float
)

hue_obs = np.array(
    [65.38, 51.56, 33.72, 23.38, 14.12],
    dtype=float
)


# ============================================================
# 4. UNIT CONVERSIONS AND ARRHENIUS SCALING
# ============================================================

def arrhenius_rate(kref, Ea, temperature):

    return kref * np.exp(
        -(Ea / R)
        * (1.0 / temperature - 1.0 / Tref)
    )


def ul_kg_h_to_nmol_kg_s(rate, temperature):

    nmol_per_uL = P_atm / (R * temperature)

    return (
        np.asarray(rate, dtype=float)
        * nmol_per_uL
        / 3600.0
    )


def nmol_kg_s_to_ul_kg_h(rate, temperature):

    nmol_per_uL = P_atm / (R * temperature)

    return (
        np.asarray(rate, dtype=float)
        * 3600.0
        / nmol_per_uL
    )


def ethylene_efflux(C2H4, kdiff):

    # Gwanpua Eq. 4
    return (
        kdiff
        * C2H4
        * 1e9
        / (86400.0 * rho)
    )


def initial_C2H4_from_efflux(phi0, kdiff):

    # Gwanpua Eq. 4 rearranged
    return (
        phi0
        * 86400.0
        * rho
        / (kdiff * 1e9)
    )


# ============================================================
# 5. GWANPUA ETHYLENE + HUE MODEL
# ============================================================

# This retains the original biological order:
#
# climacteric state
#       ↓
# endogenous ethylene
#       ↓
# hue-modifying enzyme
#       ↓
# hue change


def fruit_model(
    t,
    y,
    temperature,
    C2H4out,
    Vmax_C2H4,
    kdiff_ref,
    kclim_ref,
    kEHue_ref
):

    C2H4, fclim, EHue, EHue_pre, Hue = y


    kdiff = arrhenius_rate(
        kdiff_ref,
        Eadiff,
        temperature
    )

    kclim = arrhenius_rate(
        kclim_ref,
        Eaclim,
        temperature
    )

    kEHue = arrhenius_rate(
        kEHue_ref,
        EaEHue,
        temperature
    )


    # Gwanpua Eq. 1
    dfclim_dt = (
        kclim
        * (C2H4 / (Km_clim + C2H4))
        * fclim
        * (1.0 - fclim)
    )


    # Gwanpua Eq. 2
    dC2H4_dt = (
        Vmax_C2H4
        * dfclim_dt
        -
        kdiff
        * (C2H4 - C2H4out)
    )


    # Gwanpua Eq. 9
    dEHue_dt = (
        kEHue
        * EHue_pre
        * (C2H4 / (Km_EHue + C2H4))
        -
        kEHue_deg
        * EHue
    )


    # Gwanpua Eq. 10
    dEHue_pre_dt = (
        -kEHue
        * EHue_pre
        * (C2H4 / (Km_EHue + C2H4))
    )


    # Gwanpua Eq. 8
    dHue_dt = (
        -kHue_ref
        * EHue
        * (Hue - Huefix)
    )


    return [
        dC2H4_dt,
        dfclim_dt,
        dEHue_dt,
        dEHue_pre_dt,
        dHue_dt
    ]


# ============================================================
# 6. PARAMETERS TO FIT
# ============================================================

# Only these five parameters are fitted.
#
# Keeping the others fixed limits over-parameterization,
# which is important because there are only 5 measured time points.

FIT_PARAMETER_NAMES = [
    "Vmax_C2H4",
    "kdiff_ref",
    "kclim_ref",
    "kEHue_ref",
    "fclim_0"
]


def unpack_parameters(q):

    return {

        "Vmax_C2H4":
            np.exp(q[0]),

        "kdiff_ref":
            np.exp(q[1]),

        "kclim_ref":
            np.exp(q[2]),

        "kEHue_ref":
            np.exp(q[3]),

        # Logistic transform keeps fclim between 0 and 1.
        "fclim_0":
            1.0 / (1.0 + np.exp(-q[4]))
    }


def pack_parameters(p):

    f = np.clip(
        p["fclim_0"],
        1e-8,
        1.0 - 1e-8
    )

    return np.array([

        np.log(
            p["Vmax_C2H4"]
        ),

        np.log(
            p["kdiff_ref"]
        ),

        np.log(
            p["kclim_ref"]
        ),

        np.log(
            p["kEHue_ref"]
        ),

        np.log(
            f / (1.0 - f)
        )
    ])


# ============================================================
# 7. MODEL SIMULATION
# ============================================================

def simulate(q, t_eval):

    p = unpack_parameters(q)


    kdiff = arrhenius_rate(
        p["kdiff_ref"],
        Eadiff,
        T
    )


    C2H4_0 = initial_C2H4_from_efflux(
        phi_eff_0,
        kdiff
    )


    y0 = [

        C2H4_0,

        p["fclim_0"],

        EHue_0,

        EHue_pre_0,

        Hue_0
    ]


    solve = solve_ivp(

        fruit_model,

        (0.0, 9.0),

        y0,

        t_eval=np.asarray(
            t_eval,
            dtype=float
        ),

        args=(

            T,

            C2H4out,

            p["Vmax_C2H4"],

            p["kdiff_ref"],

            p["kclim_ref"],

            p["kEHue_ref"]
        ),

        method="LSODA",

        rtol=1e-8,

        atol=1e-10
    )


    if not solve.success:

        raise RuntimeError(
            solve.message
        )


    phi_nmol = ethylene_efflux(
        solve.y[0],
        kdiff
    )


    phi_ul = nmol_kg_s_to_ul_kg_h(
        phi_nmol,
        T
    )


    return (
        solve,
        phi_ul
    )


# ============================================================
# 8. FIT ONLY THE REAL MEASURED DATA
# ============================================================

# Gwanpua calibrated normalized outputs.
# We do the same so ethylene and hue both contribute to the fit.


def residuals(q):

    solve, ethylene_sim = simulate(
        q,
        t_obs
    )


    r_ethylene = (

        ethylene_sim
        -
        ethylene_obs_ul_kg_h

    ) / np.max(
        ethylene_obs_ul_kg_h
    )


    r_hue = (

        solve.y[4]
        -
        hue_obs

    ) / np.max(
        hue_obs
    )


    return np.concatenate([
        r_ethylene,
        r_hue
    ])


# Avocado values are used as starting guesses only.
q0 = np.array([

    np.log(0.49),

    np.log(1.36),

    np.log(0.35),

    np.log(0.10),

    np.log(
        0.05 / 0.95
    )
])


lower = np.array([

    np.log(1e-6),

    np.log(1e-4),

    np.log(1e-4),

    np.log(1e-4),

    -10.0
])


upper = np.array([

    np.log(20.0),

    np.log(20.0),

    np.log(20.0),

    np.log(20.0),

    4.0
])


fit = least_squares(

    residuals,

    q0,

    bounds=(
        lower,
        upper
    ),

    loss="linear",

    x_scale="jac",

    max_nfev=20000
)


q_fit = fit.x

p_fit = unpack_parameters(
    q_fit
)


# ============================================================
# 9. BEST-FIT TRAJECTORY
# ============================================================

t_dense = np.linspace(
    0.0,
    9.0,
    361
)


solve_best, ethylene_best = simulate(
    q_fit,
    t_dense
)


hue_best = solve_best.y[4]


# Predictions exactly at the measured times
solve_obs, ethylene_fit_at_obs = simulate(
    q_fit,
    t_obs
)


hue_fit_at_obs = solve_obs.y[4]


# Fit statistics
ethylene_rmse = np.sqrt(

    np.mean(

        (
            ethylene_fit_at_obs
            -
            ethylene_obs_ul_kg_h
        ) ** 2
    )
)


hue_rmse = np.sqrt(

    np.mean(

        (
            hue_fit_at_obs
            -
            hue_obs
        ) ** 2
    )
)


# Model-predicted ethylene maximum
peak_index = np.argmax(
    ethylene_best
)


peak_day = t_dense[
    peak_index
]


peak_ethylene = ethylene_best[
    peak_index
]


# ============================================================
# 10. SYNTHETIC DATA METHOD 1:
#     MECHANISTIC INTERPOLATION
# ============================================================

# The model was already fitted above using REAL DATA ONLY.
#
# Now the fitted ODE is evaluated on days that were not measured.
#
# These values are MODEL-GENERATED SYNTHETIC DATA.
#
# Measured:
#     day 0, 3, 5, 7, 9
#
# Synthetic:
#     day 1, 2, 4, 6, 8


daily_days = np.arange(
    0,
    10,
    dtype=float
)


solve_daily, ethylene_daily_model = simulate(
    q_fit,
    daily_days
)


hue_daily_model = solve_daily.y[4]


complete_ethylene = (
    ethylene_daily_model.copy()
)

complete_hue = (
    hue_daily_model.copy()
)


source = []


measured_days = set(
    t_obs.astype(int)
)


for i, day in enumerate(
    daily_days.astype(int)
):


    if day in measured_days:

        j = np.where(
            t_obs == day
        )[0][0]


        # Replace model value with actual measurement
        complete_ethylene[i] = (
            ethylene_obs_ul_kg_h[j]
        )


        complete_hue[i] = (
            hue_obs[j]
        )


        source.append(
            "MEASURED"
        )


    else:

        source.append(
            "SYNTHETIC_MECHANISTIC"
        )


daily_complete = pd.DataFrame({

    "day":
        daily_days.astype(int),

    "ethylene_ul_kg_h":
        complete_ethylene,

    "hue_degrees":
        complete_hue,

    "source":
        source
})


daily_complete.to_csv(
    "cherry_tomato_daily_synthetic.csv",
    index=False
)


# ============================================================
# 11. SYNTHETIC DATA METHOD 2:
#     PARAMETER-SAMPLED MECHANISTIC SCENARIOS
# ============================================================

# Wendering & Nikoloski describe synthetic datasets produced by:
#
#       parameter sampling
#              ↓
#       mechanistic simulation
#
# Gwanpua uses +/-10% parameter perturbations for sensitivity.
#
# We therefore generate many nearby parameter combinations
# inside a +/-10% range and simulate the SAME ODE.
#
# IMPORTANT:
# The resulting envelope is NOT a statistical confidence interval.
# It shows model scenarios under modest parameter variation.


N_SCENARIOS = 300

PERTURBATION = 0.10

RANDOM_SEED = 2026


rng = np.random.default_rng(
    RANDOM_SEED
)


ethylene_ensemble = []

hue_ensemble = []


for _ in range(
    N_SCENARIOS
):


    sampled = p_fit.copy()


    for name in FIT_PARAMETER_NAMES:


        multiplier = rng.uniform(

            1.0 - PERTURBATION,

            1.0 + PERTURBATION
        )


        sampled[name] = (

            p_fit[name]
            *
            multiplier
        )


    # Keep the climacteric fraction physically valid.
    sampled["fclim_0"] = np.clip(

        sampled["fclim_0"],

        1e-6,

        0.999999
    )


    q_sampled = pack_parameters(
        sampled
    )


    solve_sampled, ethylene_sampled = simulate(

        q_sampled,

        t_dense
    )


    ethylene_ensemble.append(
        ethylene_sampled
    )


    hue_ensemble.append(
        solve_sampled.y[4]
    )


ethylene_ensemble = np.asarray(
    ethylene_ensemble
)


hue_ensemble = np.asarray(
    hue_ensemble
)


# Scenario envelope
ethylene_q05 = np.quantile(
    ethylene_ensemble,
    0.05,
    axis=0
)


ethylene_q50 = np.quantile(
    ethylene_ensemble,
    0.50,
    axis=0
)


ethylene_q95 = np.quantile(
    ethylene_ensemble,
    0.95,
    axis=0
)


hue_q05 = np.quantile(
    hue_ensemble,
    0.05,
    axis=0
)


hue_q50 = np.quantile(
    hue_ensemble,
    0.50,
    axis=0
)


hue_q95 = np.quantile(
    hue_ensemble,
    0.95,
    axis=0
)


scenario_summary = pd.DataFrame({

    "time_day":
        t_dense,

    "ethylene_q05":
        ethylene_q05,

    "ethylene_median":
        ethylene_q50,

    "ethylene_q95":
        ethylene_q95,

    "hue_q05":
        hue_q05,

    "hue_median":
        hue_q50,

    "hue_q95":
        hue_q95
})


scenario_summary.to_csv(

    "cherry_tomato_synthetic_scenario_envelope.csv",

    index=False
)


# ============================================================
# 12. +/-10% ONE-PARAMETER SENSITIVITY
# ============================================================

# This is NOT an additional synthetic-data source.
#
# It is a diagnostic based on the sensitivity method in Gwanpua:
# move one parameter by +/-10%, hold all others constant,
# and observe how much the model output changes.


sensitivity_rows = []


for name in FIT_PARAMETER_NAMES:


    low_parameters = p_fit.copy()

    high_parameters = p_fit.copy()


    low_parameters[name] = (
        p_fit[name]
        * 0.90
    )


    high_parameters[name] = (
        p_fit[name]
        * 1.10
    )


    if name == "fclim_0":

        low_parameters[name] = np.clip(
            low_parameters[name],
            1e-6,
            0.999999
        )

        high_parameters[name] = np.clip(
            high_parameters[name],
            1e-6,
            0.999999
        )


    solve_low, ethylene_low = simulate(

        pack_parameters(
            low_parameters
        ),

        t_dense
    )


    solve_high, ethylene_high = simulate(

        pack_parameters(
            high_parameters
        ),

        t_dense
    )


    low_peak = np.max(
        ethylene_low
    )


    high_peak = np.max(
        ethylene_high
    )


    low_hue_day9 = (
        solve_low.y[4][-1]
    )


    high_hue_day9 = (
        solve_high.y[4][-1]
    )


    # Easy-to-read summary:
    # average absolute percentage change from the baseline result.

    peak_change_percent = 0.5 * (

        abs(
            100
            * (low_peak - peak_ethylene)
            / peak_ethylene
        )

        +

        abs(
            100
            * (high_peak - peak_ethylene)
            / peak_ethylene
        )
    )


    hue_change_percent = 0.5 * (

        abs(
            100
            * (low_hue_day9 - hue_best[-1])
            / hue_best[-1]
        )

        +

        abs(
            100
            * (high_hue_day9 - hue_best[-1])
            / hue_best[-1]
        )
    )


    sensitivity_rows.append({

        "parameter":
            name,

        "avg_abs_change_peak_ethylene_percent":
            peak_change_percent,

        "avg_abs_change_day9_hue_percent":
            hue_change_percent
    })


sensitivity_table = pd.DataFrame(
    sensitivity_rows
)


sensitivity_table.to_csv(
    "cherry_tomato_sensitivity_summary.csv",
    index=False
)


# ============================================================
# 13. PRINT RESULTS
# ============================================================

print(
    "\n===== FITTED CHERRY-TOMATO PARAMETERS ====="
)


for name in FIT_PARAMETER_NAMES:

    print(
        f"{name:12s} = "
        f"{p_fit[name]:.6f}"
    )


print(
    "\n===== MODEL FIT ====="
)


print(
    f"Ethylene RMSE = "
    f"{ethylene_rmse:.4f} uL/kg/h"
)


print(
    f"Hue RMSE      = "
    f"{hue_rmse:.4f} degrees"
)


print(
    f"Predicted ethylene peak = "
    f"{peak_ethylene:.2f} uL/kg/h "
    f"at day {peak_day:.2f}"
)


print(
    "\n===== DAILY MEASURED + SYNTHETIC DATA ====="
)


print(
    daily_complete.to_string(
        index=False
    )
)


print(
    "\n===== SENSITIVITY SUMMARY ====="
)


print(
    sensitivity_table.to_string(
        index=False
    )
)


# ============================================================
# 14. GRAPH 1:
#     ETHYLENE FIT + SYNTHETIC MISSING DAYS
# ============================================================

synthetic_mask = (

    daily_complete["source"]
    ==
    "SYNTHETIC_MECHANISTIC"
)


plt.figure(
    figsize=(9, 5)
)


plt.plot(
    t_dense,
    ethylene_best,
    label="Best-fit Gwanpua trajectory"
)


plt.scatter(
    t_obs,
    ethylene_obs_ul_kg_h,
    s=65,
    label="Measured"
)


plt.scatter(

    daily_complete.loc[
        synthetic_mask,
        "day"
    ],

    daily_complete.loc[
        synthetic_mask,
        "ethylene_ul_kg_h"
    ],

    marker="x",

    s=85,

    label="Synthetic missing days"
)


plt.xlabel(
    "Time (days)"
)


plt.ylabel(
    "Ethylene emission (uL kg$^{-1}$ h$^{-1}$)"
)


plt.title(
    "Cherry Tomato Ethylene"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 15. GRAPH 2:
#     HUE FIT + SYNTHETIC MISSING DAYS
# ============================================================

plt.figure(
    figsize=(9, 5)
)


plt.plot(
    t_dense,
    hue_best,
    label="Best-fit Gwanpua trajectory"
)


plt.scatter(
    t_obs,
    hue_obs,
    s=65,
    label="Measured"
)


plt.scatter(

    daily_complete.loc[
        synthetic_mask,
        "day"
    ],

    daily_complete.loc[
        synthetic_mask,
        "hue_degrees"
    ],

    marker="x",

    s=85,

    label="Synthetic missing days"
)


plt.xlabel(
    "Time (days)"
)


plt.ylabel(
    "Hue angle (degrees)"
)


plt.title(
    "Cherry Tomato Hue"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 16. GRAPH 3:
#     PARAMETER-SAMPLED ETHYLENE SCENARIOS
# ============================================================

plt.figure(
    figsize=(9, 5)
)


plt.fill_between(

    t_dense,

    ethylene_q05,

    ethylene_q95,

    alpha=0.25,

    label="5th-95th percentile scenario envelope"
)


plt.plot(
    t_dense,
    ethylene_best,
    label="Best-fit trajectory"
)


plt.scatter(
    t_obs,
    ethylene_obs_ul_kg_h,
    s=65,
    label="Measured"
)


plt.xlabel(
    "Time (days)"
)


plt.ylabel(
    "Ethylene emission (uL kg$^{-1}$ h$^{-1}$)"
)


plt.title(
    "Ethylene Scenario Spread from +/-10% Parameter Sampling"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 17. GRAPH 4:
#     PARAMETER-SAMPLED HUE SCENARIOS
# ============================================================

plt.figure(
    figsize=(9, 5)
)


plt.fill_between(

    t_dense,

    hue_q05,

    hue_q95,

    alpha=0.25,

    label="5th-95th percentile scenario envelope"
)


plt.plot(
    t_dense,
    hue_best,
    label="Best-fit trajectory"
)


plt.scatter(
    t_obs,
    hue_obs,
    s=65,
    label="Measured"
)


plt.xlabel(
    "Time (days)"
)


plt.ylabel(
    "Hue angle (degrees)"
)


plt.title(
    "Hue Scenario Spread from +/-10% Parameter Sampling"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 18. GRAPH 5:
#     PARAMETER SENSITIVITY
# ============================================================

x = np.arange(
    len(sensitivity_table)
)


width = 0.36


plt.figure(
    figsize=(10, 5)
)


plt.bar(

    x - width / 2,

    sensitivity_table[
        "avg_abs_change_peak_ethylene_percent"
    ],

    width,

    label="Peak ethylene"
)


plt.bar(

    x + width / 2,

    sensitivity_table[
        "avg_abs_change_day9_hue_percent"
    ],

    width,

    label="Day-9 hue"
)


plt.xticks(

    x,

    sensitivity_table[
        "parameter"
    ],

    rotation=30,

    ha="right"
)


plt.ylabel(
    "Average absolute output change (%)"
)


plt.title(
    "Effect of +/-10% Parameter Perturbation"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 19. GRAPH 6:
#     ETHYLENE-HUE COUPLING
# ============================================================

plt.figure(
    figsize=(8, 5)
)


plt.plot(

    ethylene_best,

    hue_best,

    label="Mechanistic trajectory"
)


plt.scatter(

    ethylene_obs_ul_kg_h,

    hue_obs,

    s=65,

    label="Measured paired observations"
)


plt.scatter(

    daily_complete.loc[
        synthetic_mask,
        "ethylene_ul_kg_h"
    ],

    daily_complete.loc[
        synthetic_mask,
        "hue_degrees"
    ],

    marker="x",

    s=85,

    label="Synthetic missing days"
)


plt.xlabel(
    "Ethylene emission (uL kg$^{-1}$ h$^{-1}$)"
)


plt.ylabel(
    "Hue angle (degrees)"
)


plt.title(
    "Coupled Ethylene-Hue Ripening Path"
)


plt.legend()

plt.tight_layout()

plt.show()


# ============================================================
# 20. ANALYSIS NOTES FOR THIS RUN
# ============================================================

# The fitted Gwanpua structure reproduces the measured cherry-tomato
# ethylene and hue trajectories closely.
#
# Ethylene RMSE:
#     about 0.23 uL/kg/h
#
# Hue RMSE:
#     about 0.55 degrees
#
# The model predicts the climacteric ethylene maximum at about
# day 6.75, with a peak of approximately 29.5 uL/kg/h.
# This agrees closely with the measured day-7 value of 29 uL/kg/h.
#
# The largest ethylene mismatch is at day 3:
#     observed = 1.0 uL/kg/h
#     model    = about 0.48 uL/kg/h
#
# After day 3, the model reproduces the rise, peak, and decline
# of the measured ethylene curve very closely.
#
# The hue trajectory is also close to the measured image data.
# The largest difference occurs near day 7:
#     observed = 23.38 degrees
#     model    = about 22.33 degrees
#
# The model-generated values at days 1, 2, 4, 6, and 8 are
# mechanistic synthetic data. They were generated only AFTER
# parameter fitting and therefore do not artificially improve the fit.
#
# Parameter sampling creates a family of possible mechanistic
# trajectories. The ethylene envelope is much wider than the hue
# envelope, showing that the timing and magnitude of the ethylene
# climacteric peak are especially sensitive to parameter changes.
#
# The +/-10% sensitivity test shows that Vmax_C2H4 and kclim_ref
# have the largest effect on peak ethylene. This makes mechanistic
# sense because they directly control ethylene generation and the
# speed of the climacteric transition.
#
# kEHue_ref has essentially no effect on ethylene itself because
# the hue enzyme lies downstream of ethylene in the model.
# It does affect hue.
#
# The ethylene-versus-hue graph forms a curved loop rather than
# a single straight relationship. The same ethylene emission level
# can occur once while ethylene is rising and again while it is
# falling, but the fruit hue is different because ripening has
# continued. Therefore hue depends on the ripening history, not
# only on the instantaneous ethylene value.
#
# Because the experimental dataset contains only five time points,
# the synthetic points should be treated as model-generated
# hypotheses rather than additional experimental observations.
# Measurements around days 4-7 would be especially valuable for
# checking the predicted shape and exact timing of the peak.