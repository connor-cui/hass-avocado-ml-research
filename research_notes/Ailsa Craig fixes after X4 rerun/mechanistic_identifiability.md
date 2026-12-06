# Mechanistic fitting and identifiability of the Gwanpua (2018) ethylene ODE transferred to Ailsa Craig tomato

AI-written research notes (Claude), 2026-12-06. Read-only on the project; no fits were run. Cheap checks
were run from scratch scripts in
`C:\Users\cslha\AppData\Local\Temp\claude\689210968ad53787\acfd8543-134a-4b03-b5cf-e5502c209483\scratchpad\`
(`mi_reduce.py`, `mi_shape.py`, `mi_trade.py`, `mi_series.py`) using the project simulator
(`model/ailsa_craig/simulate_ac.py`) and the saved fit `results/ailsa_craig_fit/fit_qss_k15_lw_x4.json`.
Numbers marked [calc] come from these scripts. Project files read: `simulate_ac.py`, `fit_ac.py`,
`evaluate_ac.py` (skim), `synthetic_recovery.py`, `docs/ailsa_craig_deviations_log.md`,
`docs/ailsa_craig_fit_plan.md`, `reports/Critique of Ailsa Craig fit methods.md` and the earlier critique notes.
DOIs were checked against the Crossref API; "UNVERIFIED" marks numbers seen only in search summaries.

Labels used (as AGENTS.md asks): **confirmed error**, **tomato-specific input**, **transferred assumption**,
**modelling choice**, **data limitation**.

---

## Q1. What the data can identify, and how to reparameterise (fix/profile Km_clim; identifiable combinations; structural vs practical tools)

### Takeaway
In tomato's fast-exchange regime the Gwanpua ethylene module collapses, at each temperature, to an exactly
symmetric sech² (logistic-derivative) peak with three free features: peak time, width rate r = kclim·Δ and
height H ∝ Vmax·kclim·Δ²/4, where Δ = sqrt(1 − 4θ/kclim) and θ = kdiff·Km/Vmax. With a free f0 per series
and a free scale per lab, a single temperature identifies only r (and H·scale). The fourth direction (Δ, i.e.
the take-off threshold f*) is identified only by the 20 °C vs 25 °C contrast through the fixed Ea values, and in
the X4 set that contrast rests on one lab (MA16, the only 25 °C lab). The fix is to estimate in coordinates
(r25, H25, f*25 or Δ25, per-series time to peak), fix or tightly prior the weak one (f*25, equivalently Km
"given kdiff"), and report kclim, θ, Vmax and Km as derived, conditional quantities.

### Cited Findings
- **Reduced model (derivation, extends the earlier critique).** At the quasi-steady state of Eq. 2,
  C* = Vmax·kclim·f(1−f)/kdiff − Km, Eq. 1 becomes df/dt = kclim·f(1−f) − θ and efflux = Vmax·df/dt — earlier
  project derivation in [critic_model_and_fitting.md Q2](<../Critique of Ailsa Craig fit methods/critic_model_and_fitting.md>).
  New step [derivation]: df/dt = −kclim(f − f*)(f − f**) with f*, f** = (1 ∓ Δ)/2 is a Riccati equation with
  constant coefficients, so f(t) is a logistic running from f* to f** at rate r = kclim·Δ, and efflux =
  Vmax·kclim(f − f*)(f** − f) = H·sech²(r(t − t_p)/2) with H = Vmax·kclim·Δ²/4 and
  t_p = ln((f** − f0)/(f0 − f*))/r. Peak height does not depend on f0; f0 only sets t_p.
- **Numerical check against the project simulator [calc, mi_shape.py].** At the X4 best fit the simulated
  curves are symmetric to 3 decimals (fall/rise half-width ratio 0.999–1.001 for f0 = 0.13 at 25 °C and
  0.17/0.20 at 20 °C). Half-width at half-maximum is 3.00 d at 25 °C and 5.06 d at 20 °C, matching the
  analytic 1.763/r (2.99 and 5.05 d). Peak height is 13.43 (25 °C) and 6.96 µL kg⁻¹ h⁻¹ (20 °C, both f0
  values), so height is set by temperature only. The QSS phase is not exact near take-off: for f0 = 0.13 at
  25 °C the analytic t_p is 6.33 d vs 6.83 d simulated (max |f − f_logistic| = 0.044), because the C-equation
  relaxation rate kdiff·C*/(Km + C*) is slow when C* is small [calc, mi_reduce.py]. Shape and height are
  exact; timing near the threshold carries a ~0.5 d finite-kdiff correction.
- **Fitted values in this frame [calc].** X4 fit (`fit_qss_k15_lw_x4.json`): kclim = 0.505/0.758 d⁻¹,
  θ = 0.066/0.075, f* = 0.155/0.112, Δ = 0.691/0.776, r = 0.349/0.589 d⁻¹ at 20/25 °C.
- **Only one 25 °C lab in the primary set [calc, mi_series.py].** X4 series: SAL07, GAM20 (3), CAN09 (2) at
  20 °C; MA16 (3) at 25 °C; 75 points in total, CAN09 series have 3 points each.
- **How the 25/20 °C ratios depend on the weak direction [calc].** With Ea_clim = 59 and Ea_diff = 19 kJ/mol,
  kclim(25)/kclim(20) = 1.501 and kdiff(25)/kdiff(20) = 1.140. Holding the 20 °C width and height fixed and
  moving along the ridge: f*20 = 0.003 → r25/r20 = 1.50, H25/H20 = 1.50; f*20 = 0.155 (current) → 1.69, 1.90;
  f*20 = 0.25 → 1.97, 2.58; f*20 = 0.35 → 2.78, 5.15. So the 25 °C prediction from 20 °C training labs
  (the MA16 LOLO fold) depends directly on a parameter that 20 °C data cannot see.
- **Recovery signature matches that ridge.** Synthetic recovery (12 replicates): median log ratios Vmax +0.150,
  kclim +0.135, θ25 +0.302, Km +0.420 — [deviations log, identifiability section](<../../docs/ailsa_craig_deviations_log.md>);
  [synthetic_recovery_scr.out](<../../results/ailsa_craig_fit/_synthetic_recovery_scr.out>). Holding r and H
  fixed, d ln Vmax = d ln kclim = −d ln Δ (observed 0.150 vs 0.135), d ln θ ≈ (2.8–4.0)·d ln kclim, and
  ln Km = ln θ + ln Vmax − ln kdiff (0.302 + 0.150 = 0.452 vs observed 0.420) [derivation].
- **Profiles say the same.** X4 profile: Km_clim no lower limit; Vmax 0.065–1.197 around 0.115 (−0.58 / +2.34
  log units); kclim_ref 0.118–0.498 around 0.212 (−0.59 / +0.85) — [profile_qss_k15_lw_x4_summary.csv](<../../results/ailsa_craig_fit/profile_qss_k15_lw_x4_summary.csv>).
  Lab bootstrap θ25 0.069–0.185, kclim25 0.65–1.66 — [bootstrap_qss_k15_lw_x4_summary.csv](<../../results/ailsa_craig_fit/bootstrap_qss_k15_lw_x4_summary.csv>).
- **Exact scaling symmetry.** (C, Vmax, Km) → (cC, cVmax, cKm) leaves f(t) unchanged and multiplies efflux by c,
  so with free lab scales absolute Vmax and Km rest on the sum-to-zero prior — [critic_model_and_fitting.md Q2](<../Critique of Ailsa Craig fit methods/critic_model_and_fitting.md>).
  This mirrors the classical Michaelis–Menten result that when substrate is far below Km only Vmax/Km is
  estimable — [Choi, Rempala & Kim 2017, Sci Rep 7:17018](https://doi.org/10.1038/s41598-017-17072-z).
- **Tools.** Profile likelihood detects structural (flat) and practical (one-sided plateau) non-identifiability
  and gives likelihood-based intervals — [Raue et al. 2009, Bioinformatics 25:1923](https://doi.org/10.1093/bioinformatics/btp358).
  Wieland et al. review the structural/practical distinction and recommend profiles for resolving practical
  non-identifiability — [Wieland et al. 2021, Curr Opin Syst Biol 25:60](https://doi.org/10.1016/j.coisb.2021.03.005).
  Prediction profile likelihood profiles a model prediction (e.g. peak day for a new lab) instead of a
  parameter — [Kreutz et al. 2012, BMC Syst Biol 6:120](https://doi.org/10.1186/1752-0509-6-120); integration-
  based prediction bands are a faster alternative — [Hass et al. 2016, Bioinformatics 32:1204](https://doi.org/10.1093/bioinformatics/btv743).
  Structural tools: DAISY (differential algebra, global identifiability) — [Bellu et al. 2007](https://doi.org/10.1016/j.cmpb.2007.07.002);
  StructuralIdentifiability.jl (Julia; local/global identifiability and identifiable functions) — [Dong et al. 2023, SIAM J Appl Algebra Geom 7:194](https://doi.org/10.1137/22M1469067),
  [docs](https://docs.sciml.ai/StructuralIdentifiability/dev/); overview of structural methods — [Villaverde 2016 review, PLoS Comput Biol 12:e1005153](https://doi.org/10.1371/journal.pcbi.1005153).
  Sloppiness (FIM eigenvalues spread over many decades, stiff/sloppy combinations) — [Gutenkunst et al. 2007, PLoS Comput Biol 3:e189](https://doi.org/10.1371/journal.pcbi.0030189);
  [Transtrum, Machta & Sethna 2015, J Chem Phys 143:010901](https://doi.org/10.1063/1.4923066).
  Collinearity index (already used in `evaluate_ac.ident`) — [Brun, Reichert & Künsch 2001, WRR 37:1015](https://doi.org/10.1029/2000WR900350).
  Parameter-effects curvature can be reduced by reparameterisation, while intrinsic curvature cannot —
  [Bates & Watts 1980, JRSS B 42:1](https://doi.org/10.1111/j.2517-6161.1980.tb01094.x).

### Inferences
- **Not an error, an interpretation fix (modelling choice).** The equations remain faithful (no confirmed
  equation error). What changes is what can be claimed: the data identify r(T), the product H·scale, and per-
  series peak times; kclim, θ, Vmax and Km individually are identified only through Ea assumptions plus one
  25 °C lab.
- **Recommended estimation coordinates (no new parameters, same five-state model):**
  1. log r25 = log(kclim25·Δ25) — peak width; expected stiff.
  2. log H25 — peak height at 25 °C with lab scale 1 (replaces log Vmax). Shrinks the 1350 collinearity index
     because the Vmax–scale direction becomes an explicit H–scale trade-off anchored by the lab prior.
  3. f*25 (or logit Δ25) — the threshold; the weak direction. **Fix it** (e.g. at the current 0.112 with
     0.05/0.20 sensitivities) or give it an informative prior (see Q4 for a tomato temperature constraint).
     Fixing Km_clim "given kdiff = 15" is equivalent once Vmax is free; fixing f*25 is cleaner because it is
     the quantity that actually controls the 20→25 °C extrapolation.
  4. Per series, t_p,i in 25 °C-equivalent days (or log t_p) instead of logit f0. It is near-linear in the data
     (peak day), it cannot fall below threshold (any finite t_p maps to f0 > f*), its prior can come from
     tomato timing knowledge, and it pools across temperatures without the gap construction. Map back with
     f0 = f* + Δ/(1 + exp(r·t_p)) and correct the ~0.5 d finite-kdiff offset by a one-dimensional root-find on
     the simulator if exact timing matters.
  Back-transform to kclim_ref, θ, Vmax, Km for reporting, always "conditional on kdiff = 15, Ea_clim = 59,
  Ea_diff = 19 and f*25 = …".
- **Structural check worth one run:** StructuralIdentifiability.jl's identifiable-functions routine on the
  two-state ODE with output y = s·kdiff·C/ρ and a QSS initial condition should return s·Vmax, Km/Vmax (θ given
  kdiff), kclim, kdiff and f0 as the identifiable set with finite kdiff. That would show the remaining problem is
  practical (fast-exchange limit), not structural, which is what the profiles and recovery show. Julia is
  needed; the analytic reduction above may make this optional.
- **Practical diagnostics to add:** (a) eigen-decomposition of JᵀJ on the full Jacobian (shared + f0 + lab
  scales) in the old and new coordinates, reporting the eigenvector of the smallest eigenvalue — expected to
  load on Δ/f* (and Vmax–Km–scale in old coordinates); (b) prediction profiles for the held-out MA16 peak day
  and height, since prediction, not parameters, is the goal.
- **MA16 fold is structurally degenerate for f*.** With MA16 held out, every training series is at 20 °C, so
  f*/Δ is set only by bounds and priors, and the 25 °C forecast inherits that arbitrariness. The fold's
  fitted Vmax (0.157 vs 0.100–0.109 in other folds) and Km (0.0008 vs 0.0005) drift along the ridge in the
  predicted direction — [lolo_qss_k15_lw_x4_fold_parameters.csv](<../../results/ailsa_craig_fit/lolo_qss_k15_lw_x4_fold_parameters.csv>).
  Any temperature-transfer claim from the X4 LOLO should be labelled as resting on the fixed Ea values.

### Gaps
- No structural-identifiability software was run (Julia not checked on this machine).
- The finite-kdiff timing correction was measured at one parameter set only.
- A background check (`mi_trade.py`, refit of 6 synthetic series at 20/25 °C with kclim forced ×0.5–×4) did
  not finish within this session; its result is not reported.

---

## Q2. Why synthetic recovery is biased upward, and how to correct it

### Takeaway
The upward bias (11/12 replicates above truth) is best explained by estimation along the weak Δ/f* ridge,
which has a hard wall on one side: Δ < 1 forces kclim25 > r25 (0.589 d⁻¹), only 0.25 log units below the
true 0.758, while the ridge is open upward. Noisy refits therefore scatter mostly upward, moving kclim, Vmax,
θ and Km together in exactly the proportions the reduced model predicts. Clipping at zero in the generator and
the small number of starts and replicates are secondary contributors that the current design cannot separate.
Reparameterising (Q1), fixing f*25 and a cleaner recovery design should remove most of it.

### Cited Findings
- Recovery design: truth = full-data MAP; synthetic log(y+0.1) = log(model+0.1) + N(0, σ_fit), then y clipped at
  0; 12 random starts per replicate, truth not a start, σ held at truth, 12 replicates — [synthetic_recovery.py](<../../model/ailsa_craig/synthetic_recovery.py>).
- Results: kclim_25C median ratio ×1.14 (9/12 within 25 %), θ25 ×1.35 (3/12), Km ×1.52 (2/12), Vmax ×1.16;
  noise-on-real-data controls (5 %/10 %) show no bias (|median log ratio| ≤ 0.03) — [_synthetic_recovery_scr.out](<../../results/ailsa_craig_fit/_synthetic_recovery_scr.out>).
- Real fit: 51/100 starts reach the best cost; a second optimum at cost 5.24 is reached by ~37 % of starts and
  captures the Km profile path — [deviations log](<../../docs/ailsa_craig_deviations_log.md>).
- Box (1971) showed that least-squares estimates in nonlinear models are biased, with the bias given by model
  curvature and largest for poorly determined parameters — [Box 1971, JRSS B 33:171](https://doi.org/10.1111/j.2517-6161.1971.tb00871.x);
  a second-order bias formula for nonlinear regression is in [Cook, Tsai & Wei 1986, Biometrika 73:615](https://doi.org/10.1093/biomet/73.3.615).
  Parameter-effects curvature depends on the parameterisation — [Bates & Watts 1980](https://doi.org/10.1111/j.2517-6161.1980.tb01094.x).
  Firth's penalty removes first-order ML bias — [Firth 1993, Biometrika 80:27](https://doi.org/10.1093/biomet/80.1.27).
- MA16-MG1 has values down to 0.002 µL kg⁻¹ h⁻¹ [calc, mi_series.py]; its non-detects are flagged as censored
  in `fit_ac.CENSORED`.

### Inferences
- **Mechanism 1 (main, modelling choice + data limitation): ridge with a wall.** The recovery's joint shifts
  (Vmax ≈ kclim, θ larger, Km ≈ θ + Vmax on the log scale) are what moving along Δ at fixed r and H does
  (Q1). Δ ≤ 1 bounds the ridge below (θ → 0) but not above (f* → 0.5), and the profiles are asymmetric the same
  way (Vmax −0.58/+2.34). A Box-type curvature bias plus a one-sided boundary gives a median shifted upward.
  The 12-start budget may also leave some replicates in the cost-5.24 basin, which sits on the same ridge.
- **Mechanism 2 (generator artefact): clipping at zero.** For a near-zero model value, log(y+0.1) − log 0.1
  ≈ max(ε, 0), so about half the draws are clipped up to the floor and the mean shifts up by about
  σ/√(2π) ≈ 0.19 log units at σ = 0.48 [derivation]. The fitter treats these as exact Gaussian values,
  inflating early pre-climacteric points (mainly MA16-MG1). This is a mis-specification the real-data fit does
  not have in the same form, so it biases the recovery, not necessarily the real estimates.
- **Mechanism 3 (MAP vs truth).** Truth is itself a MAP under the f0 and lab priors; refitting the MAP to data
  simulated from a MAP shrinks toward the prior a second time. The f0 prior is very weak (information 0.16 vs
  data ~900), so this is probably minor except for the lab scales, whose prior supplies 17–42 % of the precision
  — [critique report](<../../reports/Critique of Ailsa Craig fit methods.md>).
- **Corrective design (cheap, fold-honest, allowed by AGENTS.md as a labelled recovery study):**
  1. Generate without the clip (keep the log(y+0.1)-scale noise unclipped), or simulate censoring at a stated
     LOD and fit with the existing Tobit option. Comparing the two isolates mechanism 2.
  2. Add the truth as one start and use ≥ 40 random starts; report how often the replicate's best beats the
     truth's own cost on that replicate. If refits started from truth also drift, the bias is statistical;
     if not, it is optimisation.
  3. Repeat in the Q1 coordinates with f*25 fixed. Expected result: r25 and H25 nearly unbiased; the bias moves
     into (or disappears with) the fixed coordinate.
  4. 12 replicates is enough to detect the sign (11/12, sign-test p ≈ 0.006) but not to size the bias; use
     ≥ 50 if a bias correction is to be reported.
  5. If a weak coordinate is kept free, report a parametric-bootstrap bias estimate or use a posterior median
     under an explicit prior rather than the MAP. Firth-type penalties are possible but rarely used for ODEs.
- **The +0.1 offset (modelling choice).** Keep it as the primary scale, matching the scoring metric, but note
  it makes values below ~0.05 µL kg⁻¹ h⁻¹ almost uninformative and creates the floor that clipping exploits.
  The existing Tobit option is the correct likelihood for those points. It scored neutral in X4 LOLO (cold
  1.107 vs 1.127, warm 0.832 vs 0.829 for v2) — [lolo_qss_k15_tobit_lw_x4_summary.csv](<../../results/ailsa_craig_fit/lolo_qss_k15_tobit_lw_x4_summary.csv>) —
  so it can be adopted for coherence without a score claim.

### Gaps
- None of the corrective experiments has been run; the ridge explanation is inferred from the reduced model,
  the profiles and the recovery pattern, not tested directly.
- No Box-bias calculation was done at the truth.

---

## Q3. A hierarchical / NLME design that is feasible in Python for 9–10 series, and fold-honest scoring

### Takeaway
A small hierarchical model is feasible on a laptop if it is written in the identifiable coordinates of Q1:
shared (log r25, log H25), fixed f*25 and Ea values, a series-level random effect on log time to peak with
stage as a fixed effect, and a lab-level random effect on log scale, with informative half-normal priors on
both SDs because 4 labs cannot estimate a variance. Score it by refitting per LOLO fold and predicting from
the posterior predictive: cold = new lab and new series effects drawn from their population distributions;
warm = the same draws reweighted by the first k points. For log-RMSE the right point forecast is the predictive
mean of log(y + 0.1), which should hedge mistimed peaks the way the mean curve does. Expect better-calibrated
and fairer cold-start predictions, not a change in shape: the symmetric sech² peak stays the structural limit.

### Cited Findings
- Weakly informative half-t priors on group SDs are recommended when the number of groups is small —
  [Gelman 2006, Bayesian Analysis 1:515](https://doi.org/10.1214/06-BA117A); penalised-complexity priors give
  a principled way to shrink a random-effect SD toward 0 — [Simpson et al. 2017, Stat Sci 32:1](https://doi.org/10.1214/16-STS576).
- Bayesian workflow (prior predictive checks, simulation-based checks, model expansion) —
  [Gelman et al. 2020, "Bayesian workflow", arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Non-centred parameterisation is standard for sparse hierarchical Stan models and can be vital for sampler
  performance — [Gorinova et al., arXiv:1811.00890](https://arxiv.org/pdf/1811.00890) (search summary).
  Convergence diagnostics: rank-normalised R̂ — [Vehtari et al. 2021, Bayesian Analysis 16:667](https://doi.org/10.1214/20-BA1221).
- HBOMS is a Python package that writes and fits Stan code for hierarchical ODE models of replicate time series,
  with "random", "fixed" and "const" parameter types; it needs CmdStan (via cmdstanpy) — [HBOMS docs](https://hboms.readthedocs.io/en/latest/readme_link.html),
  [GitHub](https://github.com/chvandorp/hboms). Stan/Torsten pharmacometric workflow — [Margossian et al., arXiv:2109.10184](https://ar5iv.labs.arxiv.org/html/2109.10184).
- Frequentist NLME alternatives: SAEM — [Kuhn & Lavielle 2005, CSDA 49:1020](https://doi.org/10.1016/j.csda.2004.07.002);
  nlmixr (R) — Fidler et al. 2019, CPT Pharmacometrics Syst Pharmacol (DOI 10.1002/psp4.12445, resolves at
  Crossref); Laplace-approximated marginal likelihood via automatic differentiation — [TMB, Kristensen et al. 2016, JSS 70(5)](https://doi.org/10.18637/jss.v070.i05).
- Leave-one-out evaluation of Bayesian models; PSIS-LOO is unreliable when whole groups are left out
  (high Pareto k), so exact refits are the safe choice for leave-one-group-out — [Vehtari, Gelman & Gabry 2017, Stat Comput 27:1413](https://doi.org/10.1007/s11222-016-9696-4).
- Under squared error the optimal point forecast is the predictive mean — [Gneiting 2011, JASA 106:746](https://doi.org/10.1198/jasa.2011.r10138).
- Population-only predictions for new individuals are often poor; a few individual observations fix most of the
  error (vancomycin, 31 models) — [maturity_cold_start.md Q3](<../Critique of Ailsa Craig fit methods/maturity_cold_start.md>), citing [Broeker et al. 2019](https://pubmed.ncbi.nlm.nih.gov/30872102/).
- Fruit-level biological-age shift SD ≈ 2–3 d within a grower and season (field tomato) — [Tran et al. 2017, Front Plant Sci 8:608](https://doi.org/10.3389/fpls.2017.00608).
- Current X4 benchmarks: Mechanistic v2 cold 1.127, warm 0.829 (mean log-RMSE) —
  [lolo_qss_k15_lw_x4_summary.csv](<../../results/ailsa_craig_fit/lolo_qss_k15_lw_x4_summary.csv>); mean curve and
  template as stated in the brief (cold 0.84 for the mean curve).

### Inferences
- **Concrete model (all within the five-state architecture):**
  - y_ij on log(y + 0.1) ~ Normal(log(s_l·g(t_ij; r(T), H(T), t_p,i) + 0.1), sqrt(σ² + sd_dig,ij²)), with the
    existing Tobit term for censored points. g is the Gwanpua ODE (two states) or, for speed, its exact sech²
    QSS form plus the measured finite-kdiff timing correction.
  - Shared: log r25 ~ N(log 0.59, 0.5²); log H25 ~ N(log 10, 1²) (weak; scales absorb level); f*25 fixed
    (sensitivity 0.05/0.11/0.20); Ea_clim fixed at 59 kJ/mol or a tomato prior (Q4); kdiff fixed at 15 d⁻¹.
  - Series: log t_p,i = μ_stage(i) + σ_t·z_i (non-centred), μ_MG and μ_BR+ with weak priors from tomato timing
    (Q4); σ_t ~ half-N(0, 0.5) on the log-days scale (0.5 ≈ ±65 %, consistent with a few days at 6–10 d).
  - Lab: s_l = σ_s·u_l, σ_s ~ half-N(0, 0.5); no separate sum-to-zero (the hierarchical mean of 0 plus H25
    replaces it). With 4 labs σ_s is prior-dominated; say so and report 0.3/0.5/1.0 prior-scale sensitivities.
  - Optional (only if the decision rule supports it): log b_tail ~ N(0, 0.3²) as the one shape knob (Q5).
  - Do not add a lab-level timing effect, per-lab Ea or per-lab shape: 4 labs cannot inform those variances.
- **Software options on Windows, cheapest first:**
  1. *Laplace/empirical Bayes in the existing scipy code (no new dependencies).* Treat t_p,i and s_l as random
     effects; maximise the Laplace-approximated marginal likelihood over (log r25, log H25, σ_t, σ_s, μ_stage),
     using the Gauss–Newton Hessian of the existing penalised residuals for the log-determinant term (a
     TMB/FOCE-style approximation). Closest to the current code; σ_s from 4 labs will be unreliable, so keep
     a prior penalty on it.
  2. *Full Bayes with the closed-form sech² likelihood in PyMC or NumPyro.* No ODE solver; seconds per fit; the
     cleanest way to get posterior predictive draws for scoring. The ~0.5 d timing correction can be fitted
     once as a function of t_p.
  3. *Full Bayes with the actual ODE in Stan (cmdstanpy or HBOMS).* 9 series × 2 states, rk45/bdf, 4 chains ×
     1000 draws per fit. Should run in minutes per fit but needs a C++ toolchain for CmdStan on Windows (not
     checked here).
- **Fold-honest scoring protocol:**
  1. For each LOLO fold, refit the hierarchical model on the training labs only, with all hyperparameters
     (σ_t, σ_s, μ_stage) learned inside the fold.
  2. *Cold start:* for each posterior draw, draw a new u_lab and new z_i for each held-out series (stage known),
     simulate, and form the predictive distribution of log(y + 0.1) at the held-out times. Point forecast =
     predictive mean of log(y + 0.1) (log-RMSE optimal); also report CRPS and 50/90 % coverage.
  3. *Warm start (k = 2, 3):* reweight the same cold-start draws by the likelihood of the first k points
     (importance sampling; check effective sample size), or run a short MCMC over the held-out lab's u and z
     with population parameters held at posterior draws. Score only points after k.
  4. Compare with one pre-registered primary comparison per task (cold vs mean curve; warm vs template), the
     exact sign-flip test over 4 labs (minimum two-sided p = 0.125, so this is screening, not confirmation),
     and the same verdict required in the 5-lab sensitivity set, as the deviations log already requires.
  5. Report the MA16 fold separately: its 25 °C forecast depends on the fixed f*25/Ea (Q1).
- **Expected effect, stated as an inference:** the main cold-start gain should come from averaging over t_p
  uncertainty (predictive-mean forecast) rather than from shrinkage itself; that is exactly why the mean
  curve wins now. The hierarchical model also makes the warm prior coherent (it is the cold predictive). It
  cannot fix the rise/decline asymmetry (template rise SD 1.5 d vs decline 7.2 d), so warm start may still
  lose to the template.

### Gaps
- No timing of Stan/PyMC fits on this machine; whether CmdStan's toolchain or JAX installs on this Windows setup
  was not checked.
- No published hierarchical model of postharvest ethylene time courses with a new-batch error was found
  (consistent with the earlier maturity note).

---

## Q4. Tomato-specific inputs worth sourcing to replace avocado values as priors

### Takeaway
Tomato sources support (a) the System 1 → System 2 autocatalytic switch that Eq. 1 represents, so the
architecture transfers; (b) an apparent temperature sensitivity of ripening speed of roughly 50–70 kJ/mol
between 20 and 25 °C (derived from extension-table days to full red), close to the transferred 59 kJ/mol; and
(c) timing anchors (mature green to full red ≈ 10 d at 20 °C and 7 d at 25 °C). (b) is useful because the
model's own 20→25 °C rate ratio rises as f* rises, so a tomato prior on that ratio constrains the weak f*
direction. No published tomato value for Km, Vmax or kclim exists in a form that maps onto this model.

### Cited Findings
- System 1 (basal, auto-inhibitory) vs System 2 (autocatalytic) ethylene in tomato; the transition involves a
  switch from ACS1A/ACS6 to ethylene-induced ACS2/ACS4 expression — [Barry, Llop-Tous & Grierson 2000, Plant Physiol 123:979](https://doi.org/10.1104/pp.123.3.979);
  review — [Alexander & Grierson 2002, J Exp Bot 53:2039](https://doi.org/10.1093/jxb/erf072); general
  biosynthesis — [Yang & Hoffman 1984, Annu Rev Plant Physiol 35:155](https://doi.org/10.1146/annurev.pp.35.060184.001103).
  (Details from search summaries of citing papers; full texts not opened.)
- Post-peak decline in tomato tracks loss of ACC-oxidase capacity while ACC remains available — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/), as summarised in the [critique report](<../../reports/Critique of Ailsa Craig fit methods.md>).
- Days to full red (Cantwell 2015, UC Davis Postharvest Technology Center): mature green ≈ 18 d at 12.5 °C,
  12 at 17.5, 10 at 20, 7 at 25 °C; breaker ≈ 16 d at 12.5 °C, 8 at 20, 5 at 25 °C — UNVERIFIED beyond two
  independent search summaries (the page returned 403) — [UC Davis Postharvest tomato page](https://postharvest.ucdavis.edu/node/8181);
  earlier project note gives the same 20 °C values — [maturity_cold_start.md Q2](<../Critique of Ailsa Craig fit methods/maturity_cold_start.md>).
  20 °C is named the best ripening temperature and > 25 °C gives yellower, softer fruit (same source).
- Tomato colour and ripening models use Arrhenius temperature dependence with biological age as a random
  shift — [Tijskens & Evelo 1994, Postharvest Biol Technol 4:85](https://doi.org/10.1016/0925-5214(94)90010-8);
  [Hertog et al. 2004, Postharvest Biol Technol 34:271](https://doi.org/10.1016/j.postharvbio.2004.05.014).
  No Ea value from these papers could be read (abstracts only).
- Lycopene formation in tomato slices: Ea ≈ 92 kJ/mol (cut tissue, not whole-fruit ripening; search summary of
  a [Croatian journal article](https://hrcak.srce.hr/file/346459)) — low relevance.
- Breaker fruit after cold storage peaked in ethylene after ~3 d at 20 °C (chilled fruit; may not transfer) —
  search summary of [PMC6391400](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391400).
- Transferred avocado values in the code: Ea_clim 59, Ea_diff 19 kJ/mol, φ0 2.2e-5 nmol kg⁻¹ s⁻¹ — [simulate_ac.py](<../../model/ailsa_craig/simulate_ac.py>);
  [Gwanpua et al. 2018, Postharvest Biol Technol 136:12](https://doi.org/10.1016/j.postharvbio.2017.10.002).

### Inferences
- **Apparent Ea from the days-to-red table [calc, assuming rate ∝ 1/days]:** MG 10 → 7 d (20 → 25 °C) gives
  ≈ 52 kJ/mol; MG 18 → 7 d (12.5 → 25 °C) ≈ 54 kJ/mol; breaker 8 → 5 d ≈ 68 kJ/mol. A tomato prior of roughly
  N(60, 10²) kJ/mol on the *effective* ripening-rate temperature sensitivity is defensible (tomato-specific
  input, colour-based, cultivar not Ailsa Craig).
- **Why this matters for identifiability:** with Ea_clim = 59 and Ea_diff = 19, the model's r25/r20 is 1.50 at
  f* → 0 and grows with f* (1.69 at the current fit, i.e. an effective ≈ 76 kJ/mol; 1.97 at f*20 = 0.25)
  [calc]. A tomato prior centred near 1.4–1.6 for r25/r20 would push f* down (smaller θ, smaller Km) and is the
  only external information found that bears on the weak direction. Use it as a prior or as the basis for
  fixing f*25, not as validation. Caveat: colour development and ethylene-peak width need not share an Ea.
- **Timing priors for t_p (Q3):** MG → full red ≈ 10 d at 20 °C, and the ethylene climacteric precedes full red,
  so a weak prior for MG time-to-ethylene-peak of ~4–10 d at 20 °C (log-scale SD ~0.5) is plausible; BR+ fruit
  should peak within a few days. These are tomato-specific inputs to be checked against the training folds,
  not taken as precise. Note the project's own stage definitions differ by lab (MA16 stages were assigned by
  day-0 ethylene, an outcome).
- **Do not invent Km.** The Burg & Burg 0.1–1 µL/L tomato response threshold cited in the plan is a tissue-
  sensitivity number, not this model's Km; AGENTS.md forbids building fruit-level Km from DLERKm values.

### Gaps
- No tomato-specific Ea for ethylene production or for the System 2 onset rate was found; no AC-specific
  breaker-to-ethylene-peak interval at 20 or 25 °C was found.
- The Cantwell table could not be opened directly; cultivar and replication unknown.

---

## Q5. Extensions that hit bounds: drop, re-bound or regularise

### Takeaway
Drop basal production, the first-order lag and free Ea_clim in their current form; treat the ripe term as
dropped unless re-run with a shrinkage prior; keep Tobit as a likelihood correction rather than a model
extension; keep the tail exponent as the only pre-registered shape candidate, with a prior. Bound-hitting
here mostly means "the data prefer the nested parent" (basal, lag) or "the parameter is confounded with lab"
(Ea). Neither is evidence for new biology.

### Cited Findings
- Screened-set bound hits: p_basal at lower bound 1e-8 in 5/5 folds; k_lag at the upper bound (~50) in 3/5;
  Ea_clim at 20 kJ/mol lower bound in 2/5; ripe fold GAM20 with Vmax at 1e-3 and kclim_ref ~20 (both bounds);
  tail, fruit spread, censored: none — [deviations log](<../../docs/ailsa_craig_deviations_log.md>).
- X4 LOLO (mean log-RMSE, v2 cold / warm): parent 1.127 / 0.829; basal 1.775 / 0.936; lag 1.115 / 1.013;
  Ea free 1.255 / 0.998; ripe 1.192 / 0.924; tail 1.117 / 0.710; Tobit 1.107 / 0.832; naive 0.936 / 1.310 —
  [lolo_qss_k15_*_lw_x4_summary.csv](<../../results/ailsa_craig_fit/>).
- The tail exponent can raise the fall/rise ratio to only ~1.33 vs ~4.8 in the pooled data — [critique report](<../../reports/Critique of Ailsa Craig fit methods.md>).
  The parent's ratio is 1.000 (Q1 [calc]).
- Testing a parameter on the boundary of its space (k_lag → ∞, p_basal → 0, s_disp → 0) gives non-standard
  (mixture chi-square) likelihood-ratio distributions — [Self & Liang 1987, JASA 82:605](https://doi.org/10.1080/01621459.1987.10478472).

### Inferences
- **basal (p_basal): drop.** Always at the lower bound and the worst cold score (1.775). Its only effect was
  switching off the take-off threshold in the code path. The t_p parameterisation (Q1) removes below-threshold
  failures without it.
- **lag (k_lag): drop as specified.** Upper-bound hits mean the parent is preferred; warm got worse (1.013). If
  retested, use τ_lag = 1/k_lag ∈ [0, ∞) with a half-normal prior so "no lag" is the interior default, and
  judge with a boundary-aware test (Self & Liang). It would also need ≥ 3 post-peak points per series, which
  few X4 series have.
- **Ea free: drop; replace with fixed 59 kJ/mol plus a tomato-informed sensitivity (50/59/70) or a prior.**
  With one 25 °C lab, Ea, that lab's scale and f* are confounded, and the LOLO cold/warm scores worsen. If a
  temperature parameter is ever freed, move T_ref to ~296 K (inside the 20–25 °C data) to decorrelate it from
  kclim_ref, as the earlier critique recommended.
- **ripe (p_ripe): drop unless regularised.** The degenerate GAM20 fold (two parameters at bounds) shows it
  trades off against Vmax and kclim. If kept, give log p_ripe a shrinkage prior toward 0 (e.g. half-normal on
  p_ripe/H25) and report it as exploratory.
- **tail (b_tail): keep as the single pre-registered shape candidate.** No bound hits and the best warm score of
  all variants (0.710 vs 0.829), consistent with the parent being exactly symmetric. Put a prior on log b
  (e.g. N(0, 0.3²)), state that it remains an exploratory, labelled extension (Eq. 1 changed), and judge it with
  the existing rule against the template, not just the parent.
- **Fruit spread (s_disp):** no bound hits, but a symmetric spread barely changes the fall/rise ratio
  (1.00–1.07 in the earlier critique). In the hierarchical design the same idea appears as predictive
  averaging over t_p, which is cheaper and does not need the 32-node quadrature.
- **Tobit:** keep for coherence (non-detects are bounds), no score claim.
- **General rule for the 4-lab set:** any parameter that is free in LOLO but hits a bound in ≥ 2/4 folds should
  be fixed or given a prior before scoring, and that decision recorded in the deviations log before the
  locked test.

### Gaps
- Fold-level bound counts for the X4 (4-lab) runs were not tabulated here; the counts above are from the
  screened 5-lab set in the deviations log.
- No evidence was found that any extension's gain would survive the exact sign-flip test with 4 labs.
