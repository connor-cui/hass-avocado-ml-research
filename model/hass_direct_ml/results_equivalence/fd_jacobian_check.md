# Finite-difference Jacobian check (8 Dec 2026, AI-written, Claude)

Raised by research note `research_notes/Hass small ML addons and fixes/computational_speedups.md`.
Concern: `least_squares` uses a default 2-point step (about 1.5e-8) on residuals from LSODA at rtol 1e-7, which can
give noisy derivatives (Raue et al. 2013). Measured on synthetic data (diag3c design 0, truth a, sigma 0.3),
at theta = published + [0.3, -0.2, 0.1, 0.2]:

| FD step | Jacobian column norms (log Vmax, log kdiff, log kclim, logit fclim0) |
|---|---|
| 1.5e-8 (default) | 4.844, 0.348, 7.375, 3.044 |
| 1e-6 | 4.843, 0.346, 7.377, 3.044 |
| 1e-5 | 4.843, 0.346, 7.378, 3.044 |
| 1e-4 | 4.843, 0.346, 7.378, 3.044 |
| 1e-3 | 4.838, 0.347, 7.377, 3.043 |

A fit from the same start with the default step versus diff_step = 1e-4 reaches the same cost (0.093309 vs 0.093310),
with thetas within 0.005.

**Conclusion.** The suspected finite-difference bug does not affect this model; earlier least-squares fits (Study 3m
refits, 3c-D profiles) stand.

**Side observation.** The log kdiff_ref column is about 20x smaller than the others, an early sign that it is weakly
identified from one barrel. The 3c-D diagnostic will test this formally.
