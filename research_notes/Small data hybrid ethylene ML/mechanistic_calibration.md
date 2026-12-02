# Mechanistic calibration, identifiability and sensitivity: Gwanpua, Qian & East (2018) and kinetic-modelling best practice

Source notes. Page numbers for Gwanpua et al. are PDF pages of the local copy (`papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf`), with the journal page in brackets (PDF p.1 = journal p.12). DOI: https://doi.org/10.1016/j.postharvbio.2017.10.002. Figure numbers (Fig. 3, 8, 9) were read from the figure images embedded in that PDF, because the plot labels are not in the text layer. "[GQE p.X]" below means "Gwanpua et al. 2018, PDF page X", link https://doi.org/10.1016/j.postharvbio.2017.10.002.

## Q1. Which Gwanpua parameters were fitted to which data, and what validation performance did the authors report?

### Takeaway
Nine barrels (3 temperatures x 3 supplied ethylene levels) were used for calibration and three separate barrels (one per temperature, 0.06 uL/L supply at low flow) for validation. All barrels came from one fruit batch. Of the roughly 30 parameters, 7 were fixed (degradation rates and four activation energies set to 0, density set to 956 kg/m3). The rest were fitted together by weighted least squares on normalised data for efflux, firmness and hue, with F0 and Hue0 fitted separately per barrel. The paper reports no calibration R2 or RMSE. The only quantitative validation statistic is MAPE (Fig. 8): ethylene efflux 60 % / 19 % / 280 % at 20 / 10 / 5 C, firmness 68 / 8 / 5 %, and hue 8 / 4 / 1 %. F0 and Hue0 were re-fitted on the validation barrels too.

### Cited Findings
**Experimental design and the calibration/validation split**
- The calibration set had 9 storage treatments, a full factorial of 20, 10 and 5 C x air (<0.05 uL/L), 1 uL/L or 10 uL/L ethylene supply at 100 mL/min. Durations were 8 d (20 C), 14 d (10 C) and 25 d (5 C) (Table 1, treatments 1-9) — [GQE p.3 (p.14)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The validation set had 3 treatments (10, 11, 12) at 20, 10 and 5 C. Each received a 0.06 uL/L supply at a much lower 30-40 mL/min flow, chosen to "potentially promote accumulation" of the fruit's own ethylene. Durations were 8, 14 and 25 d (Table 1; Sec. 2.1.2) — [GQE p.2-3 (pp.13-14)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Each barrel (13 L, about 10 L free volume) held 20 fruit and counted as one treatment. Firmness and skin hue were measured non-destructively on all 20 fruit. Ethylene production was measured on a five-fruit sample (Sec. 2.1.1) — [GQE p.2 (p.13)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- "This single batch of fruit was used for generating data for both model calibration and validation". Validation is therefore within one batch. It is not a test across batches or seasons (Sec. 2.1) — [GQE p.2 (p.13)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The model input was the measured, linearly interpolated ethylene concentration of each barrel's exit gas, not the supplied concentration. Fruit-produced ethylene accumulated, especially at 20 C (Sec. 3.2; Fig. 2 caption) — [GQE p.4-5 (pp.15-16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- In the validation barrels, measured atmospheric ethylene peaked at about 43 uL/L (20 C, day 3) and about 45 uL/L (10 C, day 13). At 5 C it stayed below about 4 uL/L (Fig. 8A, read from the plot) — [GQE p.9 (p.20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Measurements and the observation equation**
- Ethylene "efflux" came from a static jar assay. One fruit sat in a 0.5 L jar for 1-2 h at storage temperature, a 1 mL headspace sample went to a GC, and the result is in nmol kg-1 s-1 using fruit mass, jar free volume and fruit density 956 kg/m3. It is called efflux rather than production because "the ethylene measured may be a result of the concentration of exogenous ethylene applied to the fruit" (Sec. 2.3) — [GQE p.2 (p.13)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Observation model, Eq. 3: eff = kdiff([C2H4] - [C2H4]jar)·10^9/(86400·rho). Assuming [C2H4] >> [C2H4]jar simplifies this to Eq. 4: eff = kdiff[C2H4]·10^9/(86400·rho). Endogenous ethylene is expressed per unit fruit volume, so kdiff is a lumped parameter covering skin diffusion, intercellular diffusion and cell permeation — [GQE p.3 (p.14)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- State equations: Eq. 1 is dfclim/dt = kclim·[C2H4]/(Km,clim+[C2H4])·fclim(1-fclim). Eq. 2 is d[C2H4]/dt = Vmax,C2H4·dfclim/dt + kdiff([C2H4]out-[C2H4]). Eqs. 8-10 are hue and the hue-enzyme/precursor equations, with Michaelis-Menten ethylene regulation of enzyme synthesis. Eq. 11 is Arrhenius, k_i = k_ref,i·exp[-(Ea_i/R)(1/T - 1/Tref)] with Tref = 283 K and R = 8.314 J mol-1 K-1 — [GQE p.2-4 (pp.13-15)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The paper notes that Eq. 1 "implies in the absence of ethylene the fruit can never initiate its ripening", and that real fruit always contain some residual ethylene — [GQE p.3 (p.14)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Estimation procedure (Sec. 3.2)**
- "The model parameters were estimated by fitting the model to time-series calibration data of firmness, hue, and ethylene effusion rates", using storage temperature and the interpolated exogenous ethylene as inputs — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- [C2H4]0 was calculated from the initial efflux eff,0. The total enzyme pools [E,pre]0 for softening and hue were fixed at 100 % — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Fixed for identifiability: kEsoft,deg = kEHue,deg = 0, because degradation is "correlated to the respective rate constants for synthesis… it is not possible to reliable estimate both together". Their activation energies were also 0. EaF = EaHue = 0, so temperature acts through enzyme synthesis. EaC2H4 = 0, so temperature acts through kclim. These "model reductions were aimed at avoiding model over-parameterization" — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002); repeated in the Table 2 footnote — [GQE p.8 (p.19)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Solver and criterion: MATLAB 2015b ode15s, "estimated from the normalised data based on the weighted least squares criterion", implemented in OptiPa (Hertog et al. 2007, Comput. Electron. Agric. 57:99-106). The paper does not give the weights or the normalisation — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002); [OptiPa record](https://scholarhub.vn/publication/:slug/dddc1dfd-8f46-42c8-9ba7-dde3e01f7a54)
- Initial quality varied widely between fruit (firmness about 50-80 N, hue 95-115), so "different initial firmness and hue angle was allowed to be estimated for each treatment during model fitting". In Table 2, F0 and Hue0 are averages over the 9 calibration barrels. The authors read the small SDs (about 5 % of the mean) as evidence that these values represent the 20 fruit in each barrel (Sec. 4.2) — [GQE p.6 (p.17)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Table 2 values (mean ± SD of estimate; units as printed) — [GQE p.8 (p.19)](https://doi.org/10.1016/j.postharvbio.2017.10.002)**

| Parameter | Mean | SD | Units (as printed) | CV of estimate |
|---|---|---|---|---|
| Vmax,C2H4,ref | 0.49 | 0.08 | mol m-3 d-1 | 16 % |
| kdiff,ref | 1.36 | 0.33 | d-1 | 24 % |
| kclim,ref | 0.35 | 0.05 | d-1 | 14 % |
| kEsoft,ref | 0.09 | 0.03 | d-1 | 33 % |
| kEsoft,deg | 0 (fixed) | n.a. | - | - |
| kEHue,ref | 0.10 | 0.01 | d-1 | 10 % |
| kEHue,deg | 0 (fixed) | n.a. | - | - |
| kF,ref | 0.0045 | 0.0013 | d-1 | 29 % |
| kHue,ref | 0.0021 | 0.0003 | d-1 | 14 % |
| Km,clim | 0.016 | 0.007 | "mol -3" (mol m-3) | 44 % |
| Km,Esoft | 0.0019 | 0.0011 | "mol -3" | 58 % |
| Km,EHue | 0.00047 | 0.00023 | "mol -3" | 49 % |
| EaC2H4 (printed "EaC2H2") | 0 (fixed) | n.a. | - | - |
| Eadiff | 19000 | 10000 | J mol-1 | 53 % |
| Eaclim | 59000 | 7800 | J mol-1 | 13 % |
| EaEsoft | 136000 | 11000 | J mol-1 | 8 % |
| EaEHue | 275000 | 16900 | J mol-1 | 6 % |
| EaF, EaHue | 0 (fixed) | n.a. | - | - |
| Ffix | 5.0 | 3.4 | N | 68 % |
| Huefix | 29.5 | 6.1 | hue | 21 % |
| F0* | 64.3 | 5.8 | N | 9 % |
| Hue0* | 109.4 | 4.3 | hue | 4 % |
| eff,0 | 0.000022 | 0.000022 | nmol kg-1 s-1 | 100 % |
| fclim,0 | 0.24 | 0.08 | - | 33 % |
| EHue,0 / EHue,pre,0 | 1.4 / 98.6 | 1.2 / n.a. | % | 86 % |
| Esoft,0 / Esoft,pre,0 | 0.50 / 99.5 | 0.77 / n.a. | % | 154 % |
| rho | 956 | n.a. | kg m-3 | fixed |

(The CV column is my arithmetic, SD/mean. The parameter-to-value mapping was checked with a second, non-layout text extraction of p.8.)

**Calibration fit quality**
- Calibration figures show modelled vs measured efflux (Fig. 3), endogenous ethylene (Fig. 4, simulated only), firmness (Fig. 6) and hue (Fig. 7). The text and figures give no R2, RMSE or other goodness-of-fit number for calibration. Fit is described qualitatively: "The model was able to somewhat describe autocatalytic ethylene evolution" — [GQE p.5 (p.16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Fig. 3 (calibration efflux; points are means of 5 fruit ± SE) shows visible misfits. At 20 C the 1 uL/L treatment peaks at about 1.9 nmol kg-1 s-1 on day 6, but the model peaks at about 0.85. At 10 C the 10 uL/L treatment measured about 0.28 on day 3, but the model gives about 0.05. The model over-predicts 5 C 10 uL/L (about 0.12 vs about 0.03 measured at day 25) (read from the plot) — [GQE p.6 (p.17)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Simulated endogenous ethylene peaks at about 0.04 mol m-3 at 20 C, about 0.016 at 10 C, and stays at or below about 0.009 at 5 C (Fig. 4) — [GQE p.6 (p.17)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Validation procedure and reported numbers (Sec. 3.3, 4.3, Eq. 12, Fig. 8)**
- Validation compared "the trend of the validation data with the simulated evolution", using measured exogenous ethylene, storage temperature and "starting quality values" as inputs. Error was quantified as MAPE, Eq. 12 — [GQE p.4-5 (pp.15-16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Prediction was made "while fitting only the initial firmness, F0, and hue angle, Hue0 (to account for batch-specific starting quality)" (Sec. 4.3) — [GQE p.7 (p.18)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Fig. 8 MAPE values (read from the embedded figure image) — [GQE p.9 (p.20)](https://doi.org/10.1016/j.postharvbio.2017.10.002):
  - Ethylene efflux: 20 C 60 %, 10 C 19 %, 5 C 280 %
  - Firmness: 20 C 68 %, 10 C 8 %, 5 C 5 %
  - Hue: 20 C 8 %, 10 C 4 %, 5 C 1 %
- The authors attribute the 280 % efflux error at 5 C to "very low ethylene concentrations", and say it "did not translate into poor predictions of firmness and skin colour". They acknowledge that firmness at 20 C is the exception to "relatively small" errors — [GQE p.7 (p.18)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- In Fig. 8B at 20 C, the modelled efflux peaks at about 0.86 nmol kg-1 s-1 near day 4.5. Measured values are about 0.5 on days 2-4 and fall to about 0.1-0.2 by days 6-8, so the model overshoots the peak and is late. In Fig. 8C at 20 C, the model starts near 47 N while measured firmness is about 22 N by day 2 (read from plot) — [GQE p.9 (p.20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The Fig. 8 caption defines MAPE as "the mean absolute error (%)". Eq. 12 as extracted shows (1/n)·Σ|yi - ŷi| with the division by yi not visible in the text layer, so the exact formula cannot be fully confirmed from the extraction — [GQE p.5, p.9 (pp.16, 20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Sensitivity analysis (Sec. 3.4, Eq. 13, Fig. 9)**
- One-parameter-at-a-time local relative sensitivity (Lammertyn et al. 2003): I_Qi,Pj = (∂Qi/∂Pj)(Pj/Qi) ≈ [Qi(Pj+ΔPj) - Qi(Pj-ΔPj)]/(2ΔPj)·Pj/Qi, with ΔPj = 10 % of the nominal value. Outputs were firmness and hue only, not efflux. The scenario was 14 d at 20 C in 1 uL/L ethylene — [GQE p.5 (p.16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The Fig. 9 caption describes a different computation: "the ratio of the difference in the simulated output using the upper and lower limits of the model parameter estimates, to the simulated output using the mean parameter estimate". That is, ± the estimated SD, not ±10 %. The two descriptions are inconsistent — [GQE p.9 (p.20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Fig. 9 shape, read from the image. For firmness, kpect (= kF) reaches about -0.95 near day 7.5. Km,clim reaches about +0.5 near day 5. kclim and Vmax reach about -0.45. EaEpect reaches about -0.72, Eaclim about -0.4, and Eadiff is about 0. F0 falls from 1 to about 0.1 while Ffix rises to about 0.9, and fclim,0 reaches about -0.3. For hue, kchl (= kHue) reaches about -0.5, EaEchl about -0.18, and Km,clim and kclim are small (|I| < 0.1). Hue0 falls from 1 to about 0.2 while Huefix rises to about 0.8 — [GQE p.9 (p.20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Authors' conclusions: outputs are "relatively more sensitive to Km,clim, kclim,ref, and Vmax,C2H4,ref". eff,0 has "negligible effect on the output firmness and skin colour". fclim,0, F0 and Hue0 "are likely going to vary from batch to batch" and are the "key stochastic variables". Activation energies, Ffix and Huefix "could be assumed to be common". Identifying fixable parameters needs data from other regions and maturities — [GQE p.10 (p.21)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**Internal inconsistencies to flag (confirmed from the text)**
- The abstract and Sec. 4.2 say the softening Km was "about 15 times larger" than the colour-enzyme Km. Table 2 gives Km,Esoft = 0.0019 and Km,EHue = 0.00047, a ratio of about 4.0. Sec. 4.2 also cites "Table 1" for these values and calls them Km,Epect / Km,Echl — [GQE p.1 (p.12)](https://doi.org/10.1016/j.postharvbio.2017.10.002), [p.7 (p.18)](https://doi.org/10.1016/j.postharvbio.2017.10.002), [p.8 (p.19)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Fig. 9 legends use older names (kEpect, kpect, kEchl, kchl, φC2H4,0, Epect,0, Echl,0) for kEsoft, kF, kEHue, kHue, eff,0, Esoft,0, EHue,0. Table 2 prints "EaC2H2" for EaC2H4 and "mol -3" for mol m-3. The kF and kHue units "d-1" omit the per-% enzyme factor implied by Eqs. 5 and 8 — [GQE p.8-9 (pp.19-20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

### Inferences
- The Fig. 8 numbers are not a clean held-out test. (a) Validation barrels came from the same fruit batch. (b) F0 and Hue0 were re-fitted on the validation data, so firmness and hue MAPE are partly in-sample. Efflux is the only output predicted without any validation-data fitting. (c) MAPE on hue, an offset scale of about 45-110 degrees, deflates relative error compared with firmness or efflux. (d) MAPE explodes near zero, which explains the 280 % at 5 C.
- Calibration fit was judged visually. Any comparison claiming "the mechanistic model achieves R2 = X" on Hass avocado must compute X itself from digitised data. The paper reports no such number.
- The sensitivity analysis covers one scenario (20 C, 1 uL/L) and excludes the efflux output. It says nothing about which parameters the efflux data alone constrain.

### Gaps
- The weighting and normalisation in the weighted least squares objective are not reported. Neither are parameter correlation matrices, so it is unknown how strongly, for example, Vmax and kdiff or kclim and fclim,0 were correlated in the fit.
- The paper has no raw data tables. Reproducing any metric requires digitising Figs. 3, 6, 7 and 8.
- The brief mentions "5 barrels". The paper has 12 barrels (9 calibration, 3 validation) and two non-zero supplied doses plus air. Which five barrels are meant could not be determined from the sources. The recommendations below assume a generic leave-one-barrel-out design.

## Q2. Which parameters are practically identifiable from ethylene efflux alone at 3 temperatures and 2 ethylene doses?

### Takeaway
From efflux alone, only the ethylene sub-model (fclim, [C2H4]) is observed. The hue/firmness enzyme parameters (kEsoft, kEHue, Km,Esoft, Km,EHue, kF, kHue, Ffix, Huefix, enzyme initial pools and their Ea's) are not identifiable at all from efflux, because nothing feeds back into the observed state. Within the ethylene sub-model, kclim,ref, Vmax,ref and the Eaclim/kclim pair are the best-constrained (CV 13-16 % even with all data). kdiff is moderately constrained, through its separate role in uptake of measured exogenous ethylene. Km,clim (44 %), Eadiff (53 %) and especially eff,0/[C2H4]0 (100 %) and fclim,0 (33 %) are weakly constrained. Formal confirmation needs profile likelihood, which Wieland et al. prefer over FIM for nonlinear ODEs. A global sensitivity screen (Morris, then Sobol) should come before it.

### Cited Findings
- Structural non-identifiability arises when parameters are functionally related, so that several parameterisations give identical outputs. Practical non-identifiability arises from limited or noisy data. The profile likelihood detects both and gives confidence intervals (Raue et al. 2009, Bioinformatics 25:1923-1929) — [PubMed 19505944](https://pubmed.ncbi.nlm.nih.gov/19505944); DOI 10.1093/bioinformatics/btp358
- "With recent advances structural identifiability is no longer a major issue; Practical identifiability is still challenging". The authors criticise Fisher-information approaches and recommend the profile likelihood (Wieland et al. 2021, Curr. Opin. Syst. Biol. 25:60-69, DOI 10.1016/j.coisb.2021.03.005) — [arXiv 2102.05100](https://arxiv.org/abs/2102.05100)
- In 17 systems-biology models, sensitivity eigenvalues were roughly evenly spaced in log over many decades ("sloppy"). Individual parameters are hard to pin down, but collective fits can still constrain predictions, so the authors advise focusing on predictions (Gutenkunst et al. 2007, PLoS Comput. Biol. 3:e189) — [arXiv q-bio/0701039](https://arxiv.org/abs/q-bio/0701039)
- A calibration protocol (Villaverde, Pathirana, Fröhlich, Hasenauer, Banga) recommends checking structural identifiability before fitting, with tools such as GenSSI2, SIAN, COMBOS, DAISY or the exact-arithmetic rank method. Non-identifiable parameters should be fixed or merged into identifiable combinations. Profile likelihood also works for structurally non-identifiable parameters, which give flat profiles. FIM intervals "are always symmetric and can be overly optimistic if nonlinearities are present" — [Villaverde et al., arXiv 2105.12008](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Gwanpua et al. had already found kE,deg and kE,synth non-identifiable together and fixed degradation at 0. They also fixed EaC2H4, EaF and EaHue at 0 to avoid over-parameterisation, since temperature cannot be assigned to two serial steps separately — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Global sensitivity options: Morris elementary effects screen importance (mean of |EE|) and nonlinearity or interaction (variance). Sobol first-order and total-order indices give variance-based importance. SALib implements Morris, Sobol (with the Saltelli sampler) and FAST — [SALib docs](https://salib.readthedocs.io/); [SciML global sensitivity docs](https://docs.sciml.ai/DiffEqDocs/v6.19/analysis/global_sensitivity/)
- Gwanpua's own sensitivity analysis was local, one-at-a-time and limited to firmness and hue at one condition — [GQE p.5 (p.16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

### Inferences (structural reasoning from Eqs. 1-4 and Table 2; to be checked by profile likelihood)
- **Not observable from efflux:** Eqs. 5-10 have no feedback into Eqs. 1-2, so every quality-side parameter is structurally non-identifiable from efflux-only data. Fitting them requires firmness or hue data.
- **Observation scaling:** Eq. 4 measures the product kdiff·[C2H4]. If exogenous [C2H4]out = 0 (air barrels), let y = kdiff·[C2H4]. Then dy/dt = kdiff·Vmax·dfclim/dt - kdiff·y, and Vmax enters only through the product kdiff·Vmax. kdiff is then separable only through the relaxation time 1/kdiff, about 0.7 d at Tref, which is short relative to day-scale sampling. The ethylene-dosed barrels break the symmetry, because kdiff·[C2H4]out is a known forcing term. Including dosed treatments is therefore what makes Vmax and kdiff separately identifiable.
- **Km,clim vs kclim:** When [C2H4] << Km,clim, Eq. 1 reduces to (kclim/Km,clim)·[C2H4]·f(1-f), and only the ratio is identifiable. Simulated endogenous ethylene at 5 C (≤0.009 mol m-3) and for most of 10 C (≤0.016) is at or below Km,clim = 0.016 (Fig. 4, p.6). Only the 20 C barrels reach saturation (about 0.04), so Km,clim depends on a few 20 C points. This matches its 44 % CV.
- **fclim,0 vs kclim (and time shift):** For a logistic, changing f0 is nearly equivalent to shifting time. With sparse early sampling and no pre-climacteric points, fclim,0 and kclim,ref will correlate. fclim,0 is also expected to vary between batches (p.10).
- **eff,0 / [C2H4]0:** CV 100 % in Table 2 and negligible sensitivity in Fig. 9. Treat it as practically non-identifiable and fix it (for example to the measured day-0 efflux, or to a small positive seed).
- **Arrhenius pairs:** With three temperatures, (k_ref, Ea) per process is in principle identifiable. Because 5 C efflux is near detection (280 % MAPE in validation), the low-temperature end contributes little information, which degrades Ea precision; compare Eadiff at 53 % CV.
- **Likely identifiable core from efflux at 3 T x (air + 2 doses):** kclim,ref, Eaclim, Vmax,ref, kdiff,ref, with Km,clim and fclim,0 borderline. Candidates to fix at published values: Eadiff (or set to 0), eff,0, and Km,clim if its profile is flat. Single-temperature data, such as the cherry-tomato set at 25 C, cannot identify any Ea. Only rate constants at the experimental temperature are identifiable there, and Ea values must be carried as fixed assumptions.

### Gaps
- No published profile-likelihood or FIM analysis exists for this model. The identifiability statements above are structural reasoning and the Table 2 CVs, not a computed result.
- The detection limit and replicate SD of the GC efflux assay are not reported, so the noise model for a likelihood must be assumed (for example, from SE bars in Fig. 3, which come from n = 5 fruit).

## Q3. How to refit the mechanistic baseline inside each cross-validation fold so the comparison is not in-sample

### Takeaway
Treat the mechanistic model like any learner. Inside each fold, re-estimate the global parameters only from the training barrels, using multi-start optimisation in log-parameter space. Use a Gaussian (Tikhonov) penalty toward the published Table 2 values with SD equal to (or inflated from) the Table 2 SD. Fix the parameters shown to be non-identifiable. Then predict the held-out barrel using only its inputs (temperature, measured exogenous ethylene) plus initial conditions taken from its day-0 observation. Exclude that observation from scoring. Also report a zero-fit "published parameters" baseline, and score all models with identical metrics on identical points.

### Cited Findings
- Overfitting means the model "achieves a good fit in the optimisation, but then fails to generalise". The protocol recommends cross-validation by holding out part of the data and predicting it with the calibrated model, and lists regularisation or model simplification as remedies — [Villaverde et al. protocol](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Tikhonov regularisation "is identical to a normally distributed prior". Prior knowledge of values or bounds, for example from databases, can be added where new experiments are impossible. L1 penalties give sparsity — [Villaverde et al. protocol](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Multi-start recommendations: "at least 50 runs with purely local searches, or at least 10 runs with global or hybrid searches". The best optimum should be found repeatedly (rule of thumb: 5 times). Estimate on log scale and use sensitivity or adjoint gradients — [Villaverde et al. protocol](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Raue et al. 2013 found that deterministic, derivative-based optimisation with sensitivity equations, combined with multi-start Latin hypercube sampling, beat the alternatives "by orders of magnitude in accuracy and speed". A secondary summary adds that reparameterisation helped in one model (PLoS ONE 8:e74335, DOI 10.1371/journal.pone.0074335) — [DOAJ record](https://doaj.org/article/51b4b8a459aa41d087424ebbaa1e71d4); [Freiburg benchmarking summary](https://benchmarking.uni-freiburg.de/index.php/Lessons_Learned_from_Quantitative_Dynamical_Modeling_in_Systems_Biology)
- Gwanpua's own validation re-fitted F0 and Hue0 on the validation barrels — [GQE p.7 (p.18)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Pleiss argues that kinetic analyses "should use the complete time course of the reaction rather than initial velocities", and that a better fit to initial rates "does not guarantee that this model sufficiently describes the underlying mechanism" (Biochemistry 2024, 63:2533-2541, PDF p.4 = journal p.2536) — [DOI 10.1021/acs.biochem.4c00501](https://doi.org/10.1021/acs.biochem.4c00501)

### Inferences (recommended protocol)
1. **Split unit = barrel (treatment)**, never time point. Within-barrel time points share fruit, initial state and atmosphere history, so random time-point splits leak. Use leave-one-barrel-out, or leave-one-temperature-out for a harder extrapolation test. All barrels share one batch, so state that no test crosses batches.
2. **Fold-internal estimation:** refit θ_global = {kclim,ref, Vmax,ref, kdiff,ref, Km,clim, Eaclim, (Eadiff)} on training barrels only. Keep Gwanpua's fixed set (kE,deg = 0, EaC2H4 = EaF = EaHue = 0, rho = 956). Also fix any parameter whose fold-internal profile likelihood is flat.
3. **Penalised objective:** minimise J(θ) = Σ_barrels Σ_t [(y - ŷ)/σ]² + Σ_j [(log θ_j - log θ_j^pub)/s_j]². Here s_j ≈ SD_j/mean_j from Table 2 (for example 0.14 for kclim, 0.44 for Km,clim), or inflated (x2-3) when transferring to another fruit. This is a MAP estimate under log-normal priors. Choose the inflation factor by inner CV on training barrels only.
4. **Multi-start:** at least 50 local starts (Latin hypercube in log space within, for example, ±1 decade of the published values). Record how many starts reach the best objective, and report the spread of fold-wise estimates as a stability diagnostic.
5. **Per-barrel nuisance parameters** (initial conditions): for the held-out barrel, set eff,0 (and F0/Hue0 if quality is modelled) from its first observation, using the same rule the ML models use. Exclude that point from the error metric, or fit it for both model classes equally.
6. **Report three mechanistic baselines:** (a) published Table 2 parameters with no fit, (b) fold-refit with prior, (c) fold-refit without prior. If (c) beats (b) in training but loses in held-out error, that shows overfitting.
7. **Metrics:** report RMSE in native units plus a scale-free metric that does not blow up near zero, such as MAE/mean or RMSE on log(eff + ε). MAPE was 280 % for 5 C efflux in the paper's own validation (p.9), so MAPE alone misleads. Keep the noise model identical (for example, weight by SE from n = 5 fruit) for all competitors.

### Gaps
- No source found applies fold-wise mechanistic refits specifically to postharvest ethylene models. The protocol above transfers general systems-biology guidance.
- The optimal prior inflation for cross-fruit transfer has no literature value. It is a modelling choice and should be labelled as one.

## Q4. How to quantify parameter uncertainty and propagate it to predictions and to mechanistic data augmentation

### Takeaway
For a model this small (2-5 free global parameters in the efflux sub-model), profile-likelihood intervals and either an MCMC posterior (under the log-normal priors above) or a multi-start/bootstrap ensemble are all feasible. Propagate uncertainty by simulating from the posterior or ensemble, or with prediction profile likelihood. FIM-only error bars should be avoided. For augmentation, sample parameters from the fitted posterior or ensemble, not from arbitrary ranges, and label the trajectories as model-generated. Never feed them back as independent measurements for refitting the same model.

### Cited Findings
- UQ options: bootstrap (resample data or re-optimise from different starts), jackknife, Bayesian MCMC (accurate but "often computationally expensive for large models"), and ensembles of calibrated models, including ensembles across model structures. FIM-based methods apply only to structurally identifiable parameters — [Villaverde et al. protocol](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Prediction uncertainty can be propagated by FIM linearisation, prediction profile likelihood (Kreutz et al. 2012), posterior predictive sampling (Vanlier et al. 2012) or ensembles. In a comparison by Villaverde et al. (2019), "PPL and ENS are more generally applicable than PP, and also more accurate than FIM" — [Villaverde et al. protocol](https://ar5iv.labs.arxiv.org/html/2105.12008)
- Profile likelihood gives confidence intervals that remain valid under nonlinearity and flag non-identifiability — [Raue et al. 2009, PubMed](https://pubmed.ncbi.nlm.nih.gov/19505944)
- Sloppy models can give tight predictions despite loose parameters, so uncertainty should be judged on predictions — [Gutenkunst et al. 2007](https://arxiv.org/abs/q-bio/0701039)
- Gwanpua et al. report only asymptotic SDs of estimates (Table 2) and do not propagate them to predictions. Their Fig. 9 uses mean ± SD perturbations one at a time, not joint uncertainty — [GQE p.8-9 (pp.19-20)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The authors propose a hierarchy: activation energies, Ffix and Huefix common to all fruit, while fclim,0, F0 and Hue0 vary by batch or fruit as "key stochastic variables" — [GQE p.10 (p.21)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

### Inferences
- Table 2 SDs are marginal and come from a linearised (OptiPa) fit. Without the correlation matrix, sampling them independently will overstate prediction spread along correlated directions (for example, kclim vs fclim,0). Refit and sample the joint posterior or ensemble instead.
- For mechanistic augmentation, sample batch-level variables (fclim,0, initial states) from a distribution reflecting between-barrel variation. Sample global parameters from the posterior. Add an explicitly labelled observation-noise model. These are designed scenarios. Their envelopes are not confidence intervals for the real fruit.
- Any augmentation must be generated inside each CV fold from the fold-refit model. Otherwise held-out barrel information leaks into the training set.

### Gaps
- No published MCMC or profile-likelihood analysis of the Gwanpua model was found. Computational cost and convergence for this ODE are unverified, though expected to be small given the few parameters.

## Q5. Arrhenius reparameterisation at a reference temperature; jar-assay efflux vs biosynthesis; DLERKm applicability; reporting

### Takeaway
Gwanpua already uses the centred form k = k_ref·exp[-(Ea/R)(1/T - 1/Tref)] with Tref = 283 K. This lies near the mean of 1/T over their 5/10/20 C design (about 284.7 K), which is close to the correlation-minimising choice. Keep the same centring in refits, and re-centre at the data's mean 1/T if the temperature set changes. Measured jar "efflux" is release from fruit, not biosynthesis. In dosed treatments it includes desorption of absorbed exogenous ethylene. The model handles this through kdiff and the [C2H4] state, but an ML model trained on efflux learns efflux, not production. Deep-learning Km predictors (DLERKm) are trained on in-vitro enzyme-substrate Km values and do not license fruit-level regulation constants.

### Cited Findings
**Arrhenius centring**
- Reparameterising Arrhenius at a reference temperature reduces the correlation between pre-exponential factor and activation energy. With a properly chosen T_ref, a single rate constant's parameters can be estimated essentially uncorrelated (Schwaab & Pinto 2007, Chem. Eng. Sci. 62:2750-2764, DOI 10.1016/j.ces.2007.02.020). With several kinetic constants, the 2008 extension (Schwaab, Lemos & Pinto, Chem. Eng. Sci. 63:2895-2906) shows that all correlations cannot always be removed at once — [search summary of both papers](https://eva.fing.edu.uy/mod/resource/view.php?id=189762); DOI 10.1016/j.ces.2007.02.020
- Gwanpua: Tref = 283 K, R = 8.314 (Eq. 11) — [GQE p.4 (p.15)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- Raue et al. 2013 report that reparameterisation helped optimisation for one benchmark model — [Freiburg summary](https://benchmarking.uni-freiburg.de/index.php/Lessons_Learned_from_Quantitative_Dynamical_Modeling_in_Systems_Biology)

**Efflux vs biosynthesis**
- The term "efflux" is used because the measurement may reflect applied exogenous ethylene. Eq. 4 assumes jar headspace << internal concentration during the 1-2 h incubation — [GQE p.2-3 (pp.13-14)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- "The physiological response following exposure to exogenous ethylene was mainly responsible for the increase in endogenous ethylene, rather than the physical process of ethylene diffusing into the fruit, except at 5 C" where endogenous and exogenous concentrations were comparable — [GQE p.5 (p.16)](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- A barrel mass balance (Eq. 14: V = 0.0095 m3, FR = 0.14 m3/d, n = 20, Vfruit = 1.7e-4 m3) reproduced measured exit-gas ethylene. This supports the claim that barrel accumulation is fruit-emitted — [GQE p.5-7 (pp.16-18)](https://doi.org/10.1016/j.postharvbio.2017.10.002)

**DLERKm (Li & Wang 2025, Appl. Sci. 15:4017)**
- DLERKm predicts Km from substrate, product and enzyme sequence (ESM-2, RXNFP, fingerprints, channel attention). Training used SABIO-RK and UniProt reactions from E. coli and H. sapiens only: 10,122 processed samples, 8097 train and 2025 test, random 8:2 split (pp.1, 4-5) — [DOI 10.3390/app15074017](https://doi.org/10.3390/app15074017)
- Test performance on log10 Km: RMSE 0.7711, MAE 0.5454, R2 0.5938, PCC 0.7706 (Table 3, p.9) — [DOI 10.3390/app15074017](https://doi.org/10.3390/app15074017)
- The authors acknowledge that prediction quality varies across samples and is "inevitably influenced by the true Km labels". The limited feature set may overlook other factors (p.17) — [DOI 10.3390/app15074017](https://doi.org/10.3390/app15074017)
- Pleiss: KM is assumed intrinsic to an enzyme and reaction under ideal conditions. It changes with solvent and substrate concentration under non-ideal conditions, and reported kinetic parameters vary widely between labs for the same reaction (PDF p.4 = journal p.2536) — [DOI 10.1021/acs.biochem.4c00501](https://doi.org/10.1021/acs.biochem.4c00501)

**Reporting / FAIR (Pleiss 2024)**
- Methods and results should be FAIR, through standardised formats (EnzymeML on top of SBML), STRENDA reporting of conditions and metadata, and repositories that publish raw data with models. Ad hoc spreadsheet analysis is "error-prone" and rarely repeatable (PDF pp.1-2 = journal pp.2533-2534) — [DOI 10.1021/acs.biochem.4c00501](https://doi.org/10.1021/acs.biochem.4c00501)

### Inferences
- Mean of 1/T for 278.15, 283.15 and 293.15 K corresponds to about 284.7 K (my arithmetic), so Gwanpua's 283 K is near-centred. For a single-temperature data set, Tref should equal the experimental temperature. Ea then becomes a fixed, transferred assumption with no data support.
- RMSE 0.77 in log10 means a typical DLERKm error of about 10^0.77 ≈ 5.9-fold (my arithmetic). Its labels are in-vitro enzyme-substrate Km values from two organisms. Gwanpua's Km,clim, Km,Esoft and Km,EHue are phenomenological half-saturation constants for ethylene regulation of lumped processes: tissue ethylene acting on climacteric transition and on enzyme-system synthesis through receptors and signalling. They are not substrate-binding constants of a sequence-defined enzyme. DLERKm therefore cannot supply or constrain these parameters, and fruit-level Km values must not be derived from it. At most it informs the plausibility of in-vitro constants for defined enzymes such as ACC oxidase. Even that is outside its E. coli / H. sapiens training domain.
- For FAIR reporting of the baseline, publish per-fold parameter estimates, priors, fixed parameters, optimiser settings, number of starts converging, the solver and tolerances, and the exact digitised data, following the spirit of Pleiss's recommendations.

### Gaps
- The exact optimal-T_ref formula from Schwaab & Pinto was not retrieved in full text. The near-centring claim relies on the abstract-level statement plus the mean-1/T heuristic.
- No source quantifies desorption artefacts in 1-2 h jar assays for avocado or tomato after high-ethylene exposure.
