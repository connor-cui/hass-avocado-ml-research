# Project evidence: design identifiability of the Momotaro development set (computed, no Momotaro y-values)

AI-written (Claude), 2026-12-10. Source files: `results/evaluation/design_identifiability.json`,
`fisher_eigen.json`, `reparam_reference_temperature.json`, figure `fig_design_identifiability.png`; scripts in
`evaluation/`. Everything here uses only the development design (time points, temperatures 15/20/25 C, weights,
digitisation SDs) with parameters at the prior centre (Ailsa Craig theta25, kclim25; f0 0.15-0.5; sigma 0.15/0.3).

1. Ea information is concentrated in ONE series: at Ea 59, f0 0.24, the A3 15 C series carries 99.3 % of the
   Fisher information on Ea, the 20 C series 0.7 %, the 25 C series and all five A1 25 C traces 0 % (25 C is the
   reference temperature, so Ea does not enter there).
2. Ea SD from the data alone (sigma 0.15): 2.5-5 kJ/mol when all three temperatures take off; 10-37 kJ/mol when
   15 C cannot take off (Ea above about 85 at f0 0.24); effectively unbounded (hundreds to thousands) when f0 is
   below the 15 C and 20 C thresholds. Doubling sigma to 0.3 roughly doubles it. Posterior SD then equals the prior
   SD (20).
3. Take-off threshold f*(T) at the prior centre: 0.112 at 25 C for every Ea; at 15 C 0.145 (Ea 35), 0.224 (59),
   0.37 (80), none above about 85 kJ/mol (no take-off possible). At 20 C 0.155 (59), 0.20 (90), 0.43 (150).
4. Onset time vs gap f0 - f*(20 C) at Ea 59: gap 0.0005 -> 22.8 d to 10 % of peak; 0.002 -> 11.0 d; 0.005 -> 6.0;
   0.01 -> 3.0; >= 0.02 -> 0. Peak height unchanged (6.96). Roughly logarithmic divergence (about 4-8 d per unit of
   ln gap): timing, not height, carries the temperature information, and it is controlled by the gap.
5. Prior predictive (4000 draws, priors as frozen; f0 flat on the logit bounds or U(0.05, 0.5)): P(take-off at
   15 C) 0.38-0.48, at 20 C 0.44-0.56, at 25 C 0.50-0.62; P(no threshold exists) 0.42 (15 C), 0.34 (20 C),
   0.28 (25 C). Over half the prior mass predicts no climacteric at 15 C.
6. Fisher eigen-directions (Ea in units of 10 kJ/mol): the sloppiest direction is almost pure Ea (loading 0.85 at
   Ea 59; 0.93 at Ea 90) with SD 3.7 kJ/mol (Ea 59) and 18 kJ/mol (Ea 90, f0 0.35); the stiffest is
   log kclim25 - log theta25 (the 25 C threshold ratio). Correlations of Ea with log theta25 about -0.97.
7. Reference-temperature centring (T_ref 20, 17.5, 15 C instead of 25 C) does NOT help here: the condition number is
   unchanged (1e6-1e7) and the Ea-log kclim correlation gets stronger (-0.91 -> -0.98 at Ea 59), because 6 of 8
   series are at 25 C and the dominant coupling is Ea-theta through the 15 C threshold, not the Arrhenius k-Ea pair.
   This contradicts the textbook expectation for single-rate Arrhenius fits (see arrhenius_identifiability.md).
8. Synthetic recovery dry runs (made-up data, 2 replicates per truth): truth 90 gives kinked optima on the 20 C
   threshold (f0 0.22262 vs f* 0.22254), one-sided profiles (upper limit at the 150 bound) and non-positive-definite
   Laplace Hessians at genuine optima (16 starts agree). A single Powell round mis-flagged a converged fit; fixed by
   repeating up to 3 rounds.
