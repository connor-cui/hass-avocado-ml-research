# Independent critique of the model and fitting decisions in the Ailsa Craig (AC) fit of the Gwanpua, Qian & East (2018) ethylene module

Scope: model equations, fixed or free parameters, initial condition, priors, error model, optimisation, profile likelihood, extensions, and the validation choices that bias the performance claims. Reviewed 2026-12-02 from the code, the paper's text extract, the plan, the Stage 2-4 audits and the saved fit/profile/LOLO outputs. Three scratch scripts reproduce every number marked [calc]. They were run with the system Python 3.12 using `.venv` packages; no project file was changed:
`C:\Users\cslha\AppData\Local\Temp\claude\689210968ad53787\acfd8543-134a-4b03-b5cf-e5502c209483\scratchpad\critic1.py`, `...\critic2.py`, `...\critic3.py` (same folder).

Severity key: **Critical** = changes a headline conclusion. **Major** = biases estimates, intervals or a model-selection decision. **Minor** = hygiene; unlikely to change conclusions.

---

## Q1. Equation fidelity to Gwanpua 2018 (Eqs. 1, 2, 4, 11; Vmax units; rho; phi0)

### Takeaway
The adapter reproduces Eqs. 1, 2, 4 and 11 correctly. Treating Vmax as a yield in mol m-3 is the right reading of Eq. 2, even though Table 2 prints mol m-3 d-1. I found no equation error in the base model. The fidelity problems are in the labelled extensions (Q9), not in the paper's equations.

### Cited Findings
- Eq. 1 in the paper is df/dt = kclim [C2H4]/(Km,clim + [C2H4]) f (1 - f), and the code matches it (`dfdt = kclim*c/(km_clim+c)*f*(1-f)**b_tail`, b_tail = 1 by default). Sources: [paper text extract lines 209-230](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>); [simulate_ac.py L36-46](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/simulate_ac.py>).
- Eq. 2 in the extract reads d[C2H4]/dt = Vmax,C2H4·(dfclim/dt) + kdiff([C2H4]out - [C2H4]). The garbled extract contains the "df dt" and "diff" tokens. The frozen core and the adapter both use Vmax·df/dt. Sources: [paper text lines 240-261](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>); [ethylene_model_core.py L52-53](<D:/Connor's_Drive/Codex_Editing/model/ethylene_model_core.py>).
- Table 2 gives Vmax as 0.49 "mol m-3 d-1" and describes it as determining "production at the climacteric maximum". Because Eq. 2 multiplies Vmax by df/dt (units d-1), Vmax must be in mol m-3 for the equation to be dimensionally consistent. The plan already records this. Sources: [paper text lines 257, 798](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>); [plan, model decisions table](<D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md>).
- Eq. 4 (phi = kdiff[C2H4]·1e9/(86400 rho)) and Eq. 11 (Arrhenius, Tref = 283 K) match the code. The paper's avocado rho is 956 kg m-3 (Table 2). The frozen core's 1194.1 is not the paper's value. Sources: [paper text lines 274, 447-456, 827](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>); [ethylene_model_core.py L32](<D:/Connor's_Drive/Codex_Editing/model/ethylene_model_core.py>).
- The paper computes [C2H4]0 from an initial efflux phi_eff,0 = 2.2e-5 nmol kg-1 s-1, and the standard deviation it reports equals the estimate. EaC2H4 is fixed at 0. Source: [paper text lines 464, 479-481, 821](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>).

### Inferences
- Agree with treating Vmax as a yield in mol m-3, and with Ea for Vmax = 0 (as in the paper).
- Agree that rho = 1000 is harmless for the fit. Eqs. 1-2 are exactly invariant under scaling C, Vmax and Km by the same factor (C/(Km+C) does not change), so rho only rescales the reported Vmax and Km in mol m-3. [calc/derivation]
- Converting nmol to uL at the assay temperature (20 vs 25 C, about 1.7% difference) is absorbed by the lab scales. Agree.

### Gaps
- I could not render the PDF page (no poppler or PyMuPDF on this machine), so Eq. 2 was checked against the text extract and the frozen core, not against the typeset equation image.

---

## Q2. Identifiability, and fixing kdiff at 15 d-1 (25 C)

### Takeaway
Fixing kdiff does not affect the fit, and the value is physically argued, so I agree with it. The consequence is not stated clearly enough: in tomato's fast-exchange regime the data identify only kclim, the amplitude Vmax/rho, and the combination theta = kdiff·Km/Vmax. The reported Km (and its "~9 uL/L") is therefore just theta re-expressed through the chosen kdiff. It should not be read as an ethylene sensitivity. The absolute level of Vmax is also anchored only by the lab-scale sum-to-zero assumption.

### Cited Findings
- The Stage 2 free fit gave a collinearity index of 29.7 for kdiff + Km_clim and sensitivity correlations of |r| = 0.99. Source: [stage2_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage2_audit.md>).
- Fit cost across kdiff variants: kdiff(25 C) = 10 gives 7.193, 15 gives 7.098 and 25 gives 7.022. These differences are far below 1.92. The free (phi0-start) fit gave kdiff about 43 d-1 and Km 1.5e-4. kdiff·Km is about 5.7e-3 (fixed fit) and 6.5e-3 (free fit), so the product is consistent. Sources: [fit_qss_k10.json, fit_qss_k15.json, fit_qss_k25.json, fit_dev_full.json](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/>) [calc critic2.py].
- **Reduced model** [derivation, verified numerically]. At the stable quasi-steady state of Eq. 2, C* = Vmax·kclim·f(1-f)/kdiff - Km. Substituting into Eq. 1 gives df/dt = kclim·f(1-f) - theta with theta = kdiff·Km/Vmax, and efflux = Vmax·df/dt. Holding kdiff·Km fixed while kdiff ranges over 10-25 d-1 changes simulated log(y+0.1) by at most 0.07. Over 5-200 d-1 the maximum change is 0.26 [calc critic1.py §C].
- **Exact scaling symmetry** [derivation]. (C, Vmax, Km) to (cC, cVmax, cKm) leaves f(t) unchanged and multiplies efflux by c, which per-lab scales can absorb exactly. With free lab scales, the absolute Vmax and Km are fixed only by the soft sum-to-zero prior (SD 0.05). Including the lab-scale columns, the data-only collinearity index is about 11,500 (shared parameters alone: 14.8) [calc critic1.py §E]. A research note's statement that the model is "structurally identifiable in principle given a known rho" assumes no lab scales. Source: [calibration_and_tomato_models.md L59](<D:/Connor's_Drive/Codex_Editing/research_notes/Fitting Gwanpua model to Ailsa Craig/calibration_and_tomato_models.md>).
- The kdiff basis: Cameron & Yang (1982) report a whole-fruit tomato diffusion resistance of about 7,800 s cm-1, with more than 97% of exchange through the stem scar. Converted, this gives about 11.5 d-1 for a 100 g fruit (C as a gas-phase equivalent), and the note says the relaxation rate could be 5-10x larger once dissolved ethylene capacity is counted. Sources: [Cameron & Yang 1982, PMC1067078](https://pmc.ncbi.nlm.nih.gov/articles/PMC1067078); [tomato_parameter_priors.md Q2](<D:/Connor's_Drive/Codex_Editing/research_notes/Fitting Gwanpua model to Ailsa Craig/tomato_parameter_priors.md>).
- Km = 3.8e-4 mol m-3 is about 9.2 uL/L as a gas-phase equivalent (profile range about 1.2-42 uL/L) [calc critic1.py §H]. The plan's prior range was 2e-6 to 4e-4 mol m-3, based on a tomato response threshold of about 0.1-1 uL/L (Burg & Burg 1962). Source: [plan](<D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md>).

### Inferences
- **Issue (Major for interpretation, none for fit).** Km, Vmax and their CIs are reported as if they were physical estimates. In fact Km = theta·Vmax/kdiff, conditional on the assumed kdiff, rho and the mean-lab anchor. The estimate sits at the top edge of the plan's own range, and above the cited tomato sensitivity threshold.
  - Fix: reparameterise the fit as (log kclim at 25 C, log amplitude Vmax/rho, log theta). Report theta with its profile CI as the identified quantity. Report Km only as "Km given kdiff = 15", with the 10/25 sensitivity shown.
- The Stage 2 collinearity screen (`ident`) looks only at the shared columns. It never shows the exact Vmax/Km/lab-scale direction. Fix: compute collinearity on the full Jacobian (or after projecting out the nuisance columns) and state the symmetry explicitly.
- Agree with fixing kdiff rather than estimating it, and with keeping the 10/25 sensitivity set. Fit quality is invariant, and the stem-scar physics supports 10-25 d-1 for AC-sized fruit.

### Gaps
- AC fruit mass and porosity were not checked, so the kdiff conversion carries roughly a 2x uncertainty from geometry.

---

## Q3. Fixing Ea_clim at the avocado 59 kJ/mol, and how temperature enters

### Takeaway
Ea_clim cannot be identified from these data, so fixing it is defensible. The bigger problem is structural. In this model the peak efflux at a given temperature does not depend on f0: it is set by Vmax, kclim(T) and theta(T). The 25/20 C peak ratio is therefore fixed at 1.87 by Ea_clim = 59 kJ/mol. The data show no such drop at 20 C, so the lab scales absorb the temperature effect: corr(T, log lab scale) = -0.74. That biases the cold-start amplitude, and it makes any "free Ea" estimate depend on the lab prior.

### Cited Findings
- Ea free: 36.9 kJ/mol, profile CI 1.8-100 kJ/mol, with the lower end at the grid edge. Ea fixed gives LOLO cold 1.62 and warm 0.76. Ea free gives cold 1.37 and warm 0.79. Source: [stage3_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md>); [profile_qss_k15_ea_summary.csv](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/profile_qss_k15_ea_summary.csv>).
- Temperature is fully confounded with lab: every lab is at a single temperature. The 20 C labs are SAL07, GAM20 and CAN09; the 24-25 C labs are YOK09, MA16, ITO21, LI20 and WU26. Source: [plan, data splits](<D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md>) [calc critic1.py §A].
- Simulated peak efflux with the fitted shared parameters (lab scale 1) is 5.38 at 20 C and 10.04 at 25 C, identical for every f0 tested. The ratio is 1.87; the area under the curve is about 62 vs 67 uL kg-1 h-1·d. kclim(25)/kclim(20) is 1.29, 1.50 and 1.99 for Ea = 37, 59 and 100 kJ/mol [calc critic1.py §B2, §I; critic2.py].
- Fitted lab scales: CAN09 1.63, SAL07 1.28, GAM20 0.95 (all 20 C) vs MA16 0.75, ITO21 0.88, YOK09 0.86, WU26 0.90, LI20 0.99 (24-25 C). corr(T, log scale) = -0.74. Observed peaks are SAL07 12.2 and GAM20 6.5-7.3 (20 C) vs 5.1-8.8 at 25 C. Source: [fit_qss_k15.json](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json>) [calc critic2.py].
- Gwanpua fixed EaC2H4 at 0 so that temperature acts only through kclim, "aimed at avoiding model over-parameterization". Source: [paper text lines 478-483](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>).

### Inferences
- **Issue M3 (Major).** One fixed Ea_clim controls both peak width and peak height across temperatures, while the total emitted ethylene stays about Vmax(1-f0) whatever the temperature. The data contradict the predicted height ratio, and free lab scales hide this. Three consequences follow:
  1. With s = 0, cold-start amplitudes at 20 C are biased low (and those at 25 C high).
  2. The free-Ea estimate of 36.9 kJ/mol is probably driven by the lab-scale prior trading off against amplitude, not by kinetic information. This is an inference, untested.
  3. The lab scales are not pure assay factors.
- Fix:
  - Keep Ea fixed, but run and report a sensitivity set (e.g. 37 / 59 / 80 kJ/mol) for parameters and LOLO scores.
  - State explicitly that the temperature effect on amplitude is not identified while every lab has a single temperature.
  - Report kclim at 25 C rather than at 283 K: the 283 K value is an extrapolation of about 10-15 K that depends on Ea.
  - If Ea is freed, move Tref to about 296 K so kclim_ref and Ea decorrelate.
  - Re-test whether Ea is free or fixed after the cold-start fix in Q4, since the take-off threshold depends on temperature through Ea_clim - Ea_diff.
- **Issue M6 (Major, process).** Stage 2 says variants are chosen "by leave-one-lab-out performance only". Ea-free was better at cold start (by 0.25, about 15%), yet Ea-fixed stayed the main variant and the pre-set decision rule was never applied to this choice. Fix: apply the rule formally after re-running the cold start with the Q4 fix.

### Gaps
- No tomato-specific Ea for climacteric onset or ethylene was checked in this review (the plan says none was found). I did not search further.

---

## Q4. Steady-state (qss) initial ethylene vs the paper's phi0, and the hidden take-off threshold

### Takeaway
The qss start is a sound, parameter-free improvement over avocado phi0, and I agree with it. The analysis also exposes a hard take-off threshold f*(T) that the audits did not use. **The cold-start failure attributed to "maturity unknown" is mostly an artefact: raw f0 is pooled across temperatures, and the pooled median falls below the 20 C threshold, so the model predicts that 20 C mature-green fruit never ripen.** Pooling the gap above the threshold instead cut cold-start error from 1.59 to 0.88 in an approximate re-run.

### Cited Findings
- qss start: C0 = Vmax·kclim·f0(1-f0)/kdiff - Km, floored at the phi0 value. It cut sigma from 0.59 to 0.45 and removed an artificial early knee. Sources: [simulate_ac.py L84-88](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/simulate_ac.py>); [stage2_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage2_audit.md>).
- The non-zero fixed point is stable: dRHS/dC = -kdiff·C*/(Km+C*) < 0. C = 0 is unstable only if f0 is above f*(T), where kclim·f*(1-f*) = theta [derivation]. With the fitted parameters, f* is 0.1396 at 20 C, 0.1079 at 24 C and 0.1015 at 25 C [calc critic1.py §B].
- Fitted f0 sits just above threshold: YOK09 has a gap of +0.007 and MA16-MG1 +0.006. The data information on these f0 values is about 840-930, against a prior information of 0.16. The time to peak depends logarithmically on the gap: at 25 C, gaps of +0.002, +0.01 and +0.05 give peaks on day 14.7, 9.6 and 5.7. A gap of -0.005 gives no ripening at all (peak about 0.002 uL/kg/h, decaying) [calc critic1.py §B2, §E].
- Cold-start medians: the mature-green (MG) median f0 is 0.1375, below f*(20 C) = 0.1396. In the saved LOLO points, the mechanistic cold predictions for SAL07, GAM20-MG and CAN09-MGH (all 20 C) peak at only 0.0001-0.002 uL/kg/h and decay toward 1e-9. The audit's "SAL07 predicted day 0, observed day 6" is the maximum of a non-ripening, decaying curve. Sources: [lolo_qss_k15_points.csv](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_qss_k15_points.csv>); [stage3_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md>) [calc critic1.py §B3].
- Approximate re-run (full-fit shared parameters; f0 from the training labs only; stage-matched medians). Pooling the median logit gap above f*(T) instead of the median f0 changed the mean per-lab cold log-RMSE from 1.59 to 0.88. By lab: SAL07 4.08 to 1.29, GAM20 1.52 to 0.57, CAN09 2.21 to 1.03; LI20 got worse (0.24 to 0.78). For comparison, naive is 0.883 and the template 0.953. The current-method replication (1.59) matches the saved LOLO value (1.62) closely [calc critic2.py]. Source for baselines: [stage4_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md>).
- The paper notes that Eq. 1 implies fruit cannot ripen without ethylene, while "the fruit will always have some residual endogenous ethylene". Its model nonetheless has no System-1 (basal) production term. Source: [paper text lines 231-234](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>).

### Inferences
- **Issue C1 (Critical).** The Stage 3/4 conclusions "the mechanistic model is worst at cold start" and "for a brand-new lab nothing beats naive" rest largely on a pooling artefact, not on the information content of the data.
  - Fix: pool, per stage, a temperature-invariant maturity coordinate, either logit(f0) - logit(f*(T)) or the predicted time-to-peak in 25 C-equivalent days.
  - Re-run the full LOLO with per-fold refits, then re-apply the decision rule to all variants and additions. The 0.88 figure is approximate because it used full-data shared parameters.
- **Issue M1 (Major, structural).** With no System-1 production, the model's predictions are binary: fruit below f*(T) never ripen in air. Any f0 error near the threshold produces catastrophic log errors.
  - This probably explains why the "ripe" extension (p_ripe·f, which removes the C = 0 fixed point) improved cold start so much (1.62 to 0.94). The gain may come from removing the threshold collapse rather than from a better tail.
  - Fix: test a constant basal production P1 in Eq. 2 (one parameter, the System-1 term the paper itself mentions) as a labelled extension, or at least report the threshold as a structural limitation.
- Because f0 near f* is a gap parameter, raw f0 values cannot be compared across temperatures. The within-study ordering claims (GAM20 and MA16 each at one temperature) remain valid.

### Gaps
- The full per-fold LOLO with gap pooling was not re-run (each fold needs a refit, roughly 14 min per fit); the improvement is approximate.

---

## Q5. Per-series f_clim,0 prior N(logit 0.24, 2.5²); per-lab log-scale prior SD 0.6 with soft sum-to-zero

### Takeaway
The structure is sound: per-series maturity follows Gwanpua 4.4, and a lab multiplier with an anchoring constraint is needed because of the exact scaling symmetry. Because data residuals are down-weighted by 1/sqrt(n) while prior residuals are not, the lab prior is much stronger than the "SD 0.6" label suggests: it supplies 17-42% of each lab scale's precision. The f0 prior is negligible except for CAN09-RRH.

### Cited Findings
- Priors are added as unweighted residual rows (`(x - mu)/2.5`, `s/0.6`, `sum(s)/0.05`), while data residuals carry w = 1/sqrt(n_series). Source: [fit_ac.py L149-167](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py>).
- Gauss-Newton information at the optimum, lab-scale data information vs the individual prior's 2.78 (= 1/0.6²):
  - SAL07 3.83, YOK09 3.91, WU26 4.24, ITO21 4.46, LI20 4.48: prior share about 38-42%;
  - CAN09 8.96: about 24%;
  - MA16 13.2 and GAM20 13.5: about 17%.
  [calc critic1.py §E; the diagonal including the sum row (402.8) is dominated by the sum-to-zero row, which acts on the mean.]
- f0 data information ranges from 3.2 (SAL07) to 930 (MA16-MG1), against a prior information of 0.16. Exception: CAN09-RRH (red ripe, 3 points) has data information 0.15, so its f0 = 0.398 is about half prior, centred on the avocado value 0.24 [calc critic1.py §E].
- Gwanpua 4.4: fclim,0 likely varies "from batch to batch (or fruit to fruit)" and is a key stochastic variable. Gwanpua did not fit fclim,0 per batch. Sources: [paper text lines 886-890](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>); [calibration_and_tomato_models.md L36](<D:/Connor's_Drive/Codex_Editing/research_notes/Fitting Gwanpua model to Ailsa Craig/calibration_and_tomato_models.md>).

### Inferences
- **Issue M4 (Major).** The choice of weighting quietly sets how strong the priors are. Without the 1/n weighting the same SD-0.6 prior would supply only about 5-8% of the precision. Strong shrinkage of the single-series labs pushes their misfit into the shared parameters (and into Ea when it is free).
  - Fix: decide deliberately. Either (a) state that each series counts as about one effective observation (defensible given the residual autocorrelation in Q6) and keep the shrinkage, or (b) estimate the between-lab SD as a random effect (the plan's Stage 4 candidate 1).
  - In either case, report a sensitivity of shared parameters and LOLO to LAB_SD of 0.3 / 0.6 / 1.2.
- Minor: centre the f0 prior on the tomato gap scale (Q4), or drop it. Its only real effect is on CAN09-RRH.
- Minor: "lab" is defined by the paper prefix, so MA16-F1 (MG1) and MA16-AF1 (MG2/MG3), which come from different figures, share one scale. Since peak height at a given temperature does not depend on f0 (Q3), MG1's peak (5.6) cannot differ from MG2/MG3 (8.7). That forces misfit (MG1 log-RMSE 0.69). Fix: assign scales per experiment or figure where assays could differ.

### Gaps
- None beyond the untested LAB_SD sensitivity.

---

## Q6. Error model: log(y+0.1), sd = sqrt(sigma² + digitisation²), 1/sqrt(n) series weights, sigma re-estimated once

### Takeaway
The log-offset error model and the digitisation floor are reasonable. The weighting is a composite likelihood, defensible given autocorrelated residuals, but it has consequences that are not stated: prior strength (Q5), profile calibration (Q8), and a mismatch with per-lab scoring. Re-estimating sigma once is a small inconsistency.

### Cited Findings
- After undoing the weights, the RMS of the standardised residuals is 1.04, so sigma is consistent; the digitisation term is negligible against sigma = 0.45. Within-series lag-1 residual autocorrelation averages 0.27, with values up to 0.77-0.80 (SAL07, MA16-MG1) [calc critic1.py §E].
- `refine_sigma` sets sigma to the RMS of per-series log-RMSE at the round-1 best and is never re-updated. The reported sigma (0.4535) is the round-1 value. Source: [fit_ac.py L216-220, L254-258](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py>); [fit_qss_k15.json](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json>).
- Variant costs are not comparable because each variant has its own sigma: base 7.10 (sigma 0.45), ripe 7.73 (sigma 0.34), tail 8.83 (sigma 0.36) [calc critic2.py].
- The fit gives equal weight per series (GAM20 and MA16 have 3 series each, CAN09 has 2). The LOLO and Stage 4 scoring give equal weight per lab. Sources: [fit_ac.py L153](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py>); [evaluate_ac.py L262-264](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py>).

### Inferences
- Agree with log(y+0.1) given data spanning 0-20 uL/kg/h with zeros. Note the offset caps the log error of the cold-start collapse predictions at about log((y+0.1)/0.1), so the metric is somewhat sensitive to C_LOG when predictions collapse.
- Minor: iterate sigma to convergence, or estimate it jointly with a log-sigma term. Compare variants on -log-likelihood (cost + N_eff·log sigma, with N_eff = 13 series under these weights), not on cost.
- Minor: align weights. Either weight the fit per lab, or score per series as well, so that the optimisation target and the selection metric agree.
- The "double counting" of digitisation error (sigma already includes it) is negligible here. No action needed.

### Gaps
- None.

---

## Q7. Multistart design and the acceptance rule ("starts reaching best")

### Takeaway
The objective landscape looks benign: 10 starts lie within 6e-5 of the best, followed by a gap to 8.35. The reported acceptance statistic is inflated, and the run used fewer starts than the plan required. This is a hygiene issue, not a wrong optimum.

### Cited Findings
- The plan requires at least 100 Latin-hypercube starts and at least 5 starts reaching the best. The qss_k15 run used 40 (round 1) + 18 (round 2). Sources: [plan Stage 3](<D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md>); [fit_qss_k15.json](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json>).
- Round 2 contains the 5 best round-1 solutions as seeds plus max(10, 40//3) = 13 new starts. `starts_reaching_best` (12) counts all of round 2, including the seeds, which converge almost trivially. The tolerance is 1e-3 × cost (about 0.007). The `ok` flag and `max_nfev = 300` truncation are not used to filter. Source: [fit_ac.py L178-189, L254-262](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py>).
- LOLO folds use 12 new starts plus the full-data optimum mapped into the fold, in a single round, with the full-data sigma. Source: [evaluate_ac.py L204-218](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py>).

### Inferences
- Minor:
  - Count only random starts toward the acceptance criterion, and save the seed IDs with the waterfall.
  - Run the planned 100 starts once for the final variant.
- Minor (leakage of initialisation): seeding each fold with an optimum fitted on all labs, held-out lab included, can steer the fold into that basin. Fold estimates were very stable (Vmax 0.089-0.113), so the effect is probably small. Fix: drop `x_map`, or replace it with a fold-only seed. Re-estimate sigma inside each fold.
- Agree with: Latin-hypercube sampling on log bounds for the shared parameters, a sparse Jacobian, and two rounds around a sigma update.

### Gaps
- Without saved seed IDs, I could not tell how many of the 13 random round-2 starts reached the best.

---

## Q8. Profile likelihood (grid ×1.65, Δcost 1.92)

### Takeaway
Δcost = 1.92 is the correct pointwise threshold for a cost of 0.5·Σr² (χ²(0.95,1)/2 = 1.92), but the implementation produces unreliable intervals:
- each grid point is a single local refit from the global optimum;
- several refits failed, giving non-monotone spikes;
- CI endpoints are grid points, not interpolated crossings;
- the reported kclim upper limit equals the estimate itself;
- the planned lab bootstrap was not done.

### Cited Findings
- Profile thresholds in Raue et al. (2009) are χ²-quantiles: df = 1 for pointwise and df = #θ for simultaneous CIs. A parameter is practically non-identifiable if its profile does not cross the threshold. Sources: [Raue et al. 2009, PubMed 19505944](https://pubmed.ncbi.nlm.nih.gov/19505944); [Wieland et al. 2021, arXiv 2102.05100](https://arxiv.org/pdf/2102.05100v1).
- `_profile_point` starts every grid value from x_best: one `least_squares` call with max_nfev = 300 and no continuation. The CI is the min/max of grid points with Δ ≤ 1.92, without interpolation or a contiguity check. Source: [evaluate_ac.py L84-118](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py>).
- Failed or non-monotone points: Km at 2.8e-3 gives Δ = 91.9, but Δ is 5.9 at the next point (4.6e-3); kclim at 2.12 gives Δ = 393, between 143 and 148; Vmax at 1.22 gives Δ = 7.34, below 7.54 at 0.74. Source: [profile_qss_k15_likelihood.csv](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/profile_qss_k15_likelihood.csv>).
- Reported vs interpolated 95% CIs [calc critic1.py §F]:

  | Parameter | Reported | Interpolated |
  |---|---|---|
  | kclim_ref | 0.105-0.174 (upper = estimate) | 0.104-0.280 |
  | Vmax | 0.061-0.165 | 0.060-0.187 |
  | Km | 5.1e-5 to 1.69e-3 | 3.8e-5 to ≥1.69e-3 (upper bound sits next to a failed point) |

  Source: [profile_qss_k15_summary.csv](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/profile_qss_k15_summary.csv>).
- The plan called for "profile CI and lab bootstrap"; the Stage 3 audit reports only profile CIs. Sources: [plan](<D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md>); [stage3_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md>).

### Inferences
- **Issue M2 (Major).** The current CIs are understated on at least one side for every parameter, and their shape is contaminated by optimisation failures. Fix:
  - Profile by continuation outward from the optimum, warm-starting each point from its neighbour.
  - Use a finer step (about 0.1-0.2 in log, or Raue-style adaptive steps).
  - Re-optimise failing points from several starts and require monotone sides.
  - Interpolate the 1.92 crossing.
  - Profile in the identifiable coordinates (theta, Vmax/rho, kclim at 25 C).
- Calibration: under 1/n weights the cost is a composite likelihood, so the χ² threshold is only heuristic. With autocorrelated residuals (mean lag-1 0.27) it is not obviously conservative or liberal. Fix: add the planned lab-level (cluster) bootstrap, or a sandwich/Godambe adjustment, and report both.

### Gaps
- Corrected profiles were not re-computed (each point is a refit); the interpolated numbers above use the existing grid only.

---

## Q9. The two extensions (p_ripe·f in Eq. 2; (1-f)^b in Eq. 1), and better alternatives

### Takeaway
The "ripe" extension was fitted and validated with a wrong initial condition. Its qss formula is not the fixed point once p_ripe > 0, which changes predictions at the data times by up to 1.56 log units. Its Stage 4 rejection is therefore not reliable. The "tail" extension cannot produce the observed asymmetry (it reaches a fall/rise ratio of only 1.33 vs about 4.8 in the data), so its failure says nothing about whether asymmetry matters. Better candidates: a System-1 basal term (removes the threshold, Q4) and a decaying ethylene-forming-capacity state (gives a slow post-peak decline).

### Cited Findings
- Code: `c0 = max(c0, (vmax_t*kclim*f0*(1-f0)**b_tail + p_ripe*f0)/kdiff - km_clim)`. With P = p_ripe·f0 > 0, the true fixed point of Eq. 2 solves the quadratic kdiff·C² + (kdiff·Km - A - P)·C - P·Km = 0, i.e. C = [X + sqrt(X² + 4·kdiff·P·Km)]/(2·kdiff) with X = A + P - kdiff·Km [derivation]. Source: [simulate_ac.py L85-86](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/simulate_ac.py>).
- At the fitted ripe parameters, the code's c0 / exact c0 ratio is 0.11-0.90. For 4 series it is negative (YOK09, GAM20-MG, MA16-MG1, CAN09-MGH), so C0 drops to the tiny phi0 floor, which brings back the early knee that qss was introduced to remove. Maximum |Δlog(y+0.1)| at the data times: MA16-MG1 1.56, WU26 0.89, MA16-MG2 0.82, SAL07 0.54, LI20 0.32 [calc critic1.py §D, critic2.py].
- Stage 4: "ripe" improved cold start by 0.683 (7/8 labs) but failed the no-harm criterion because LI20 worsened by 0.665. "Tail" was judged "better in-sample, worse out-of-lab = overfit". Source: [stage4_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md>).
- Tail fit (b = 2.14): rise half-width 2.86 d vs fall 3.79 d (ratio 1.33). Base model: 3.57 vs 3.57 (symmetric). The template's rise and decline SDs are 1.5 and 7.2 d (ratio about 4.8) [calc critic2.py]. Source for template: [stage3_audit.md](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md>).
- Fruit-to-fruit spread in maturity: Hertog et al. (2004) modelled tomato colour change with a random "biological age" and predicted how the spread of colour evolves during storage from the colour distribution at harvest (cultivars Quest, Style and Tradiro at 12-18 C). Source: [Hertog et al. 2004, Postharvest Biol Technol 34:271-284 (KU Leuven record)](https://lirias.kuleuven.be/1090377). Gwanpua 4.4 likewise calls fclim,0 a fruit-to-fruit stochastic variable ([paper text lines 886-890](<D:/Connor's_Drive/Codex_Editing/results/dataset_audit/20261029_final/source_text/Gwanpua_2018_Hass_Ethylene_Model.txt>)).
- My quick test: averaging the model over a normal spread in the log threshold gap (SD 0 / 0.5 / 1.0 / 1.5) lowers the peak (10.0 to 6.3) and broadens it (rise half-width 3.6 to 5.6 d), but the fall/rise ratio stays between 1.00 and 1.07 [calc critic3.py].
- Tomato System-2 ethylene is shut down at the ACC oxidase step after the peak, a feature the avocado model lacks (per the project's own research note). Source: [calibration_and_tomato_models.md L63](<D:/Connor's_Drive/Codex_Editing/research_notes/Fitting Gwanpua model to Ailsa Craig/calibration_and_tomato_models.md>).

### Inferences
- **Issue (Major; affects the Stage 4 extension decision).** Fix: replace the qss c0 with the exact quadratic root whenever p_ripe > 0, add a unit test (RHS of Eq. 2 = 0 at t = 0 for every extension), then refit and re-run LOLO for "ripe". Until then, treat the "ripe" result as void.
- Extension ranking (inference; untested except the heterogeneity check):
  1. **System-1 basal production P1** (constant) in Eq. 2. One parameter. It is the residual ethylene the paper itself mentions, and it removes the hard threshold behind the cold-start collapse.
  2. **Decaying ethylene-forming capacity.** Add production Vmax2·f·E with dE/dt = -k_sd·f·E, E(0) = 1 (ACO shutdown): two parameters, one state. Alternatively, reuse the paper's own enzyme activation/precursor template (the Eq. 9-10 form) for ethylene-forming capacity. Either gives a slow decline at an interpretable rate, and the second stays within the paper's architecture.
  3. **Fruit heterogeneity in maturity** (Hertog-style). One shared dispersion parameter. It explains lower and broader batch-mean peaks and the peak-height variation within a temperature, but on my test it does not create asymmetry.
  - Generalised-logistic forms such as (1-f)^b are weaker. In this model the decline also ends abruptly once Vmax·kclim·f(1-f) falls below kdiff·Km (C collapses), so slowing f near 1 cannot produce a long tail.
- The large cold-start gain from "ripe" (1.62 to 0.94) is better explained by removing the threshold (Q4) than by better tail fitting. Re-evaluate it against the Q4 gap-pooling fix, which may capture most of the same gain without a new parameter.

### Gaps
- Options 1-2 were not fitted. Their identifiability (P1 against theta; k_sd against kclim) needs checking on the development set.

---

## Q10. Validation details that bias the reported performance

### Takeaway
The LOLO design (refit in each fold, locked test sets, pre-set decision rule, shuffled controls) is good. The cold-start numbers for every mechanistic variant are dominated by the Q4 artefact. The amplitude for a new lab (s = 0) is biased by temperature (Q3). Warm-start comparisons are fair.

### Cited Findings
- Cold start uses the per-stage median f0 of the training series and a lab scale of 1. Warm start fits f0 and the scale on the first 2 points, with priors. The template's warm start uses Q10 = 2 time scaling, a fixed 0.3 SD and priors. Source: [evaluate_ac.py L150-191](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py>).
- Stacking picks w on the other 7 labs only (nested), so the stacking gain is not tuned on the held-out lab. Source: [stage4_ml.py header and `stack`](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py>).
- 3 of 8 labs (SAL07, CAN09, and GAM20 through its MG series) contain cold predictions that collapse to about 0 [calc critic1.py §B3].

### Inferences
- **Critical (same as C1).** Re-run every cold-start comparison (base, Ea-free, ripe, tail, KRR residual, stacking) after fixing the f0 pooling. The ranking "naive > template > mechanistic" may change. My approximate number (0.88) is level with naive (0.883).
- Major: for a new lab, predict the amplitude with an explicit temperature effect (or report results stratified by temperature) rather than s = 0, given the lab-scale/temperature correlation of -0.74.
- Minor: the leakage items from Q7 (full-data seed and full-data sigma in each fold).

### Gaps
- Stage 4 machine-learning details beyond stacking nesting were not reviewed (out of scope).

---

## Q11. Consolidated verdict: issues ranked, with fixes, and decisions I agree with

### Takeaway
One critical issue: the cold-start f0 pooling artefact through the temperature-dependent threshold. Major issues:
- a broken initial condition in the "ripe" extension;
- unreliable profile CIs;
- the temperature effect being absorbed by the lab scales;
- prior strength set implicitly by the weighting;
- Km and Vmax reported as physical rather than conditional;
- the missing System-1 term;
- a variant-selection inconsistency.

The base equations, the fixed kdiff, rho, the qss start and the error model are sound.

### Cited Findings
- All findings above, from [simulate_ac.py](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/simulate_ac.py>), [fit_ac.py](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py>), [evaluate_ac.py](<D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py>), the [results folder](<D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/>) and the scratch calculations.

### Inferences
**Ranked issues and fixes**

| # | Severity | Issue | Fix |
|---|---|---|---|
| C1 | Critical | Cold start pools raw f0 across temperatures. The MG median 0.1375 is below f*(20 C) = 0.1396, so the model predicts that 20 C MG fruit never ripen. Cold log-RMSE 1.59, vs about 0.88 with gap pooling (approximate). | Pool logit(f0) - logit(f*(T)) or time-to-peak; re-run LOLO for all variants; re-apply the decision rule. |
| M1 | Major | Hard take-off threshold (no System-1 production) makes predictions near-binary in f0. | Test a constant basal P1 in Eq. 2 as a labelled extension; otherwise state it as a limitation. |
| M2 | Major | Profile CIs: single refits from x_best fail; no interpolation; kclim upper = estimate; no lab bootstrap. | Continuation, finer adaptive grid, multiple starts at failures, interpolate, identifiable coordinates, cluster bootstrap. |
| M3 | Major | Peak height at a given temperature is fixed by Ea_clim (25/20 ratio 1.87); lab scales absorb it (r = -0.74); free-Ea estimate likely prior-driven. | Ea sensitivity set (37/59/80); temperature-aware amplitude for new labs; report kclim at 25 C; Tref about 296 K if Ea is free. |
| M4 | Major | Unweighted priors against 1/n-weighted data: lab prior supplies 17-42% of scale precision. | Deliberate choice plus LAB_SD sensitivity; or estimate between-lab SD (random effect). |
| M5 | Major (interpretation) | Km and Vmax are only conditionally identified (theta = kdiff·Km/Vmax; mean-lab anchor; rho). Km about 9 uL/L sits above tomato sensitivity. | Reparameterise to (kclim25, Vmax/rho, theta); report Km as conditional on kdiff. |
| M6 | Major (process) | Ea-free better at cold start by LOLO but not selected; rule not applied. | Apply the rule after the C1 fix. |
| M7 | Major | "Ripe" extension's qss c0 is not the fixed point (errors up to 1.56 log units; 4 series fall to the phi0 floor). | Exact quadratic root plus unit test; refit; re-run LOLO. |
| m1 | Minor | 40 starts, not 100; acceptance count includes 5 seeds; `ok` flag ignored. | Count random starts only; run 100 once for the final variant. |
| m2 | Minor | LOLO seeded from the all-lab optimum; full-data sigma in folds. | Fold-only seeds; per-fold sigma. |
| m3 | Minor | sigma updated once; variant costs compared across different sigma. | Iterate or estimate sigma jointly; compare by -log-likelihood. |
| m4 | Minor | Fit weights per series, scoring per lab. | Align the two. |
| m5 | Minor | f0 prior centred on avocado 0.24 (matters only for CAN09-RRH). | Centre on the gap scale or drop it. |
| m6 | Minor | Lab = paper prefix merges MA16-F1 and MA16-AF1. | Scale per experiment/figure where assays may differ. |
| m7 | Minor | "Tail" form cannot create the observed asymmetry, so its failure is uninformative. | Replace with a capacity-decay state (Q9 option 2). |

**Decisions I agree with, and why**
- **Equations 1, 2, 4, 11 as implemented**, with Vmax as mol m-3 and EaC2H4 = 0: faithful to the paper and dimensionally consistent.
- **Fixing kdiff at 15 d-1 (25 C), with a 10/25 sensitivity:** fit cost changes by less than 0.2; the stem-scar physics (Cameron & Yang) supports 10-25 d-1. Only the reporting needs to change (M5).
- **rho = 1000:** it only rescales Vmax and Km (exact symmetry), and it is closer to tomato than 1194.1.
- **qss initial ethylene:** this is the stable slow manifold under fast exchange (1/kdiff about 1.6 h), adds no parameter, removed the artificial knee and cut sigma from 0.59 to 0.45. It is a better tomato analogue of the paper's "C0 from initial efflux" than avocado phi0.
- **Per-series f0** (batch maturity, per Gwanpua 4.4), and **per-lab output-only scale factors with a sum-to-zero anchor:** the exact (Vmax, Km, C) scaling symmetry makes an anchor mandatory, and an output multiplier does not distort the dynamics.
- **Fixing Ea_clim rather than estimating it** (temperature range of only 5 K, confounded with lab), provided the sensitivity set is reported.
- **log(y+0.1) residuals with a digitisation floor:** handles zeros and heteroscedasticity; the standardised residual RMS of 1.04 shows sigma is calibrated.
- **Down-weighting long series** (as a composite likelihood): reasonable given within-series autocorrelation, as long as its effects on the priors and on the CIs are acknowledged.
- **Δcost = 1.92** as the pointwise 95% threshold for cost = 0.5·Σr² (Raue 2009), once the profile computation itself is repaired.
- **LOLO with refits in each fold, locked test sets, the pre-set decision rule, nested stacking and shuffled controls:** good practice that guards against selection optimism.

### Gaps
- Nothing here has been re-run end to end. The C1 and M7 fixes need full refits (about 14 min each, plus 8 folds) before any locked test set is scored.
