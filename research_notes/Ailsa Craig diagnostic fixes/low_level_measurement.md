# Low-level ethylene measurement limits and how to model low values in curve fitting

Scope: 13 digitised tomato ethylene series (uL/kg/h, 6 labs), fitted on log(y + 0.1). Points below 1 uL/kg/h have log-RMSE 1.60 and are over-predicted by about 3x. Some series contain reported zeros or non-detects. A left-censored likelihood option exists but is not the default.

Research date: 2026-12-13. About 18 search and fetch calls. Several primary papers were paywalled or returned 403: Cristescu et al. 2013 full text, Pereira et al. 2017 full text, and Helsel 2006 full text. Where a figure comes only from a search-result snippet and not from a page I opened, the bullet says "(snippet only)".

---

## Q1. What detection limits do typical tomato ethylene studies report, and what production rate does that imply?

### Takeaway
Detection limits run from sub-ppb for laser photoacoustic and GC-MS, through roughly 0.005 to 0.1 ppm for classic GC-FID static-headspace work, up to about 1 ppm for some cheap sensors. With a typical tomato jar setup (several litres of free headspace, about 1 kg of fruit, 1 h), a headspace limit of 0.01 to 0.1 ppm works out to roughly 0.04 to 0.4 uL/kg/h. So many reported "0" values and values below about 0.5 uL/kg/h in older GC papers are probably at or near the assay floor, not true zeros. I could not open the Cristescu et al. 2013 comparison table, so the GC-FID numbers below come from scattered primary sources. They are not one authoritative figure.

### Cited findings

**Method-level detection limits (headspace concentration)**
- Cristescu et al. 2013 (*Annals of Botany* 111:347, doi:10.1093/aob/mcs259) is the standard review. It compares GC, electrochemical and optical (laser) detection for sensitivity, selectivity, response time and price. The full text was paywalled, so I could not extract its numeric table. — [OUP abstract](https://academic.oup.com/aob/article/111/3/347/176406)
- A commercial CO2-laser photoacoustic detector (ETD-300, Sensor Sense) is reported to measure ethylene down to about 0.3 nL/L (0.3 ppb) in real time. CO2 interferes and is scrubbed out, and water vapour has to be removed (snippet only, from a 2018 *Plant Methods* paper citing Cristescu). — [Plant Methods 2018, doi:10.1186/s13007-018-0372-x](https://link.springer.com/article/10.1186/s13007-018-0372-x)
- The same paper says laser sensors have a sensitivity of about 1 nL/L. It also says the historical limitation of GC, as traditionally used in plant science, was that it could not measure concentrations below 1 uL/L (snippet only; I could not verify the context of this "1 uL/L" claim). — [Plant Methods 2018](https://link.springer.com/article/10.1186/s13007-018-0372-x)
- Another commercial laser sensor is quoted with an LOD of 0.3 nL/L and a 5 s response time. A quantum-cascade-laser OA-ICOS system reached a detection limit of 10 ppbv with 2 min averaging (snippets only). — [Online real-time detection, AoB Plants, doi:10.1093/aobpla/plt003](https://academic.oup.com/aobpla/article/doi/10.1093/aobpla/plt003/159859); [OA-ICOS, Sensors & Actuators B](https://www.sciencedirect.com/science/article/abs/pii/S0925400514008119)
- GC-MS for attached-fruit headspace (Pereira et al. 2017, *Plant Journal*, doi:10.1111/tpj.13545): LOD 0.41 ± 0.04 nL/L and LOQ 1.37 ± 0.13 nL/L, described as similar to laser-based sensors. A snippet says GC-FID generally lacks the sensitivity to detect physiological concentrations. The full text returned 403. — [Pereira et al. 2017](https://onlinelibrary.wiley.com/doi/full/10.1111/tpj.13545)
- Bulens et al. 2011 (*Plant Methods* 7:17, doi:10.1186/1746-4811-7-17) describe GC (FID, Porabond Q column) as working at the "ppb level" and photoacoustic laser spectroscopy at the "ppt level". They give no explicit LOD for their own protocol. Their intact-fruit method used 1.7 L airtight jars, took 10 mL headspace samples, and allowed 4 to 14 h between readings depending on ripening stage. Blank values in their enzyme assays were typically 15 to 50 ppb ethylene, which is a background level, not an LOD. — [Bulens et al. 2011, PMC3142538](https://pmc.ncbi.nlm.nih.gov/articles/PMC3142538)
- Bulens et al. also say the accumulation period in a closed jar "depends on the rate of ethylene production by the sample", because the ethylene in the jar has to build up to a detectable level. — [Bulens et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3142538)
- Classic flame-ionisation GC from the Burg and Burg era: a more sensitive setup "advanced the limit of detection to 0.005 ppm ethylene in a 5 cc sample". A Nature paper on tomato and apple fruit describes a modified FID GC able to detect 0.03 uL (snippets only; the PDF would not load). — [Burg & Burg, Role of ethylene in fruit ripening (scispace)](https://scispace.com/pdf/role-of-ethylene-in-fruit-ripening-slroyydfg1.pdf); [Nature 186:902](https://www.nature.com/articles/186902a0)
- Sensor reviews (Chen, Wreyford & Nasiri 2022, *Materials* 15:5813, doi:10.3390/ma15175813), Table 1 LODs: GC with an on-chip preconcentrator, 50 ppb theoretical and 170 ppb in practice; GC with an electrochemical detector, 2.3 ppb theoretical and 20 ppb in practice; QEPAS photoacoustic, 7 to 50 ppb; CO2-laser photoacoustic, 3 ppb; chemiresistive metal oxides, 10 to 50 ppb; amperometric CNT, 15 to 200 ppb; colorimetric Pd(II)-SiO2, 170 ppb. The table does not cover GC-FID. — [Chen et al. 2022, PMC9457196](https://pmc.ncbi.nlm.nih.gov/articles/PMC9457196)
- A field-effect ethylene sensor compared against GC on fruit had an LOD of about 1 ppm (v/v) (snippet only). — [Anal. Chim. Acta, ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0003267000864016)

**Typical tomato jar protocols (inputs for the conversion)**
- One tomato study enclosed 10 fruit in 5 L airtight jars for 1 h at 20 C, then injected 1 mL of headspace into a GC-FID and reported results in uL C2H4/kg/h (snippet only). — [search result, Mendeley data / Bio-protocol e4636](https://bio-protocol.org/e4636)
- A cherry-tomato study incubated fruit in a 0.25 L glass container at 25 C for 2 h, injected about 1 mL into a GC-FID and reported nL/g/h (snippet only). — [search result set, same query](https://bio-protocol.org/bio101/e4636)
- A tomato volatiles study weighed fruit, sealed them in a 2 L jar for 30 min at 20 C and withdrew 5.0 mL of headspace (snippet only). — [ResearchGate, tomato volatiles chilling study](https://www.researchgate.net/publication/334838791_Key_tomato_volatile_compounds_during_postharvest_ripening_in_response_to_chilling_and_pre-chilling_heat_treatments)

### Inferences (my arithmetic; the input LODs are from the sources above, the setups are typical values)
- Static (closed-jar) conversion: **rate (uL/kg/h) = C_LOD (uL/L = ppm) x V_free (L) / [m (kg) x t (h)]**. If there is a pre-incubation ethylene background, C means the increase over the incubation.
- Setup A (5 L jar, 10 tomatoes of about 0.1 kg each = 1 kg, about 1 L of fruit volume, so V_free is about 4 L, t = 1 h): rate = 4 x C.
  - C_LOD = 0.005 ppm (Burg-era FID) gives 0.02 uL/kg/h
  - 0.01 ppm gives 0.04 uL/kg/h
  - 0.05 ppm gives 0.2 uL/kg/h
  - 0.1 ppm gives 0.4 uL/kg/h
  - 1 ppm (the "historical GC" claim, or a cheap sensor) gives 4 uL/kg/h
- Setup B (cherry tomato, 0.25 L container, about 0.1 kg fruit, V_free about 0.15 L, t = 2 h): rate = 0.75 x C. Here 0.05 ppm gives about 0.04 uL/kg/h and 1 ppm gives 0.75 uL/kg/h.
- Setup C (short incubation: 2 L jar, 0.5 kg fruit, V_free about 1.5 L, t = 0.5 h): rate = 6 x C. Here 0.1 ppm gives 0.6 uL/kg/h.
- Flow-through laser photoacoustic: rate = C x Q / m. With an assumed flow of 3 L/h (my assumption, not sourced) and 0.1 kg fruit, C_LOD = 0.3 ppb gives about 0.009 uL/kg/h. That is two orders of magnitude below static GC-FID.
- Quantification limits are usually several times the LOD; the Pereira GC-MS LOQ/LOD ratio is about 3.3. So the threshold below which values are not reliably *quantified* in a static GC-FID tomato study is plausibly around 0.1 to 1.5 uL/kg/h. That is the same range as the problem band (< 1 uL/kg/h).
- Mature-green, pre-climacteric tomatoes typically produce well under 1 uL/kg/h (general knowledge, not sourced here). This is consistent with older GC papers reporting "0" or non-detect early in ripening.

### Gaps
- I could not open the Cristescu et al. 2013 table with explicit GC-FID / photoacoustic / electrochemical LODs (paywalled). The report writer should not quote numbers from it without access.
- A search snippet mentioned a GC-FID capillary-column linear range of "0.08 nL to 80 nL of injected C2H4", but I could not tie it to a verifiable source page, so it is left out.
- None of the 13 digitised series' own LODs are known here. Each source paper's methods section should be checked for its jar volume, fruit mass, incubation time and any stated LOD.

---

## Q2. Digitisation error at low values on linear and log axes

### Takeaway
I found no study that quantifies digitisation error at low values specifically. WebPlotDigitizer has been validated for overall reliability and validity. On a linear axis, digitisation error is roughly constant in *absolute* terms (a fraction of the axis range). So for points near zero it can be equal to or larger than the value itself, and it can turn a small positive value into a read-out of 0 or a slightly negative number.

### Cited findings
- Drevon et al. 2017 (*Behavior Modification*, doi:10.1177/0145445516673998): two coders extracted 3,596 data points from 168 series in 36 graphs and reported high intercoder reliability and validity for WebPlotDigitizer. Specific error percentages were not in the accessible abstract. — [PubMed 27760807](https://www.ncbi.nlm.nih.gov/pubmed/27760807)
- A 2026 preprint warns that agreement within a tolerance "is not evidence of equivalent precision". — [PlotGround, arXiv 2610.06825](https://arxiv.org/pdf/2610.06825)
- Digitisation guidance suggests that when two independent digitisations exist, accuracy can be checked by sorting the values and plotting them against each other. — [protocols.io digitisation protocol](https://www.protocols.io/view/digitization-of-data-from-published-plots-v1-0-cskpwcvn.pdf)
- A medRxiv study notes that the accuracy of effect estimates from digitally extracted time-series graphs "is currently unknown". — [medRxiv 2022.09.12.22279878](https://medrxiv.org/content/10.1101/2022.09.12.22279878v1.full.pdf)

### Inferences
- Linear axis: if a figure's y-axis runs 0 to 30 uL/kg/h over about 300 px, one pixel is about 0.1 uL/kg/h, and marker size plus line width add about 2 to 5 px. That gives an additive digitisation error of roughly 0.2 to 0.5 uL/kg/h, independent of the value. This is a purely additive error component, and on log(y + 0.1) it dominates every point below about 1 uL/kg/h.
- Log axis: digitisation error is roughly constant in *relative* terms (proportional), so low values are better preserved. Series digitised from log axes deserve smaller additive error than linear-axis series.
- In practice, record the axis type and range for each series and set a per-series additive SD of about 1 to 2% of the axis span (linear axes). Treat points within about 1 marker height of zero as censored, not as observed values.

### Gaps
- I found no published numbers on digitiser error as a function of value magnitude, or on the difference between linear and log axes.

---

## Q3. How sensitive are log-scale RMSE and fitted parameters to the offset (0.01, 0.1, 1)? Are there published recommendations?

### Takeaway
The offset is an arbitrary tuning knob that decides how much weight near-zero points get. The econometrics literature shows that log(c + y) and arcsinh results depend on units and scale whenever zeros are present. Published advice is to avoid the offset (use a likelihood that handles zeros or censoring) or, failing that, to report sensitivity across a range of c. For this project, the RMSE of 1.60 at y < 1 is about what a handful of reported zeros predicted at 0.3 to 0.5 uL/kg/h would produce under c = 0.1. So the metric may mostly be measuring the offset choice.

### Cited findings
- Chen & Roth, "Logs with zeros? Some problems and solutions" (arXiv 2212.06080; accepted at *Quarterly Journal of Economics*): effects estimated on log(1 + Y) or arcsinh(Y) depend arbitrarily on units. Rescaling Y can produce an effect of any size when the zero versus non-zero margin matters. Their trilemma: no parameter is at once an average of individual effects, unit-invariant and point-identified. Suggested alternatives are Poisson-type models of levels, explicitly calibrating how the two margins are weighted, or estimating the margins separately. Their Proposition 1 is said to apply to all log-like transformations, including log(c + Y) and arcsinh(Y) (the latter from a search snippet). — [arXiv 2212.06080](https://arxiv.org/abs/2212.06080)
- Bellemare & Wichman 2020 (*Oxford Bull. Econ. Stat.* 82:50-61, doi:10.1111/obes.12325): elasticities under arcsinh depend on ad hoc transformation choices. Commentary reports their advice to rescale so that untransformed means exceed about 10. — [EconPapers](https://econpapers.repec.org/RePEc:bla:obuest:v:82:y:2020:i:1:p:50-61); [World Bank Development Impact blog](https://blogs.worldbank.org/en/impactevaluations/interpreting-treatment-effects-inverse-hyperbolic-sine-outcome-variable-and)
- Practitioner sources (lower quality): c works as a tuning parameter, and the spread of estimates across c widens as zeros become more common. Log(y + c) is defensible only if zeros are rare or results hold across a range of c. A common heuristic is c = half the minimum non-zero value (described as unpublished). A Stahel (2008) quartile-based rule applies only when fewer than 25% of values are zero. — [A. Smith, "The log-0 problem"](https://aosmith.rbind.io/2018/09/19/the-log-0-problem/); [MetricGate blog (commercial)](https://metricgate.com/blogs/log-transform-zeros-pitfall/)
- A preprint testing ANOVA-type analyses found that log(x + C) adds large bias regardless of C and recommended Box-Cox instead (preprint, not peer reviewed). — [Research Square rs-10385620](https://www.researchsquare.com/article/rs-10385620)
- Gelman's blog prefers asinh to log(1 + x) and notes that a Poisson-type model can make the adjustment unnecessary. — [Statistical Modeling blog, 2024](https://statmodeling.stat.columbia.edu/2024/08/31/loga-x-not-log1-x/)

### Inferences (my arithmetic)
- Error on the log(y + c) scale for observation y and prediction p is |ln((p + c) / (y + c))|:

| case | c = 0.01 | c = 0.1 | c = 1 |
|---|---|---|---|
| y = 0 (reported zero), p = 0.4 | 3.71 | 1.61 | 0.34 |
| y = 0.05, p = 0.15 (3x over-prediction) | 0.98 | 0.51 | 0.09 |
| y = 0.3, p = 0.9 (3x) | 1.07 | 0.92 | 0.38 |
| y = 5, p = 6 (20%) | 0.18 | 0.18 | 0.17 |

- So moving c from 0.1 to 0.01 roughly doubles or triples the low-band RMSE, and moving it to 1 cuts the low-band RMSE by about 4x. Points above about 5 uL/kg/h are barely affected. A low-band log-RMSE of 1.60 is almost exactly what one reported zero predicted at 0.4 gives under c = 0.1. Before concluding the model is wrong, check how many low-band points are exact zeros or digitised near-zeros.
- Effect on fitted parameters: a small c makes the least-squares objective dominated by the onset and pre-climacteric points. That pulls rate constants and initial conditions toward matching the assay floor, not the climacteric peak. A large c makes the fit effectively proportional above c and ignores shape below c.
- log(y + c) with a constant-variance Gaussian is approximately the combined error model SD(y) ≈ σ·(y + c), i.e. proportional σ plus additive σ·c (see Q5). Choosing c amounts to fixing the additive-to-proportional SD ratio at c, without estimating it. A defensible c is therefore about the size of the realistic additive error: assay LOD-rate plus digitisation resolution, roughly 0.05 to 0.5 uL/kg/h from Q1 and Q2. That argues against 0.01. The data-informed alternative is to estimate the additive term.
- Recommended practice: report the metrics and key parameters at c = 0.01, 0.1, 0.3 and 1 as a sensitivity table, alongside a censored-likelihood fit.

### Gaps
- I found no paper on offset choice specifically for ethylene or respiration-rate curve fitting.
- I found no peer-reviewed Box-Cox versus arcsinh comparison for ODE/kinetic fitting. The Box-Cox recommendation comes from a preprint.

---

## Q4. When should values near the detection limit be treated as censored rather than observed?

### Takeaway
Treat reported zeros, "nd", "<LOD" and values the paper flags as below quantification as **left-censored** at the study's limit, converted to a rate. Do not use them as 0, as LOD/2, or by dropping them. Pharmacometrics (Beal M3; Bergstrand & Karlsson) and environmental statistics (Helsel) agree that substitution and omission bias the estimates, and that likelihood-based censoring is the least biased option. For digitised points near zero on linear axes, censoring at the larger of the assay limit and the digitisation resolution is a reasonable extension. That extension is my inference, not a published rule.

### Cited findings
- Beal 2001 (*J. Pharmacokinet. Pharmacodyn.* 28:481-504, doi:10.1023/A:1012299115260) compared seven methods (M1 to M7) for below-quantification (BQL) data. M3 treats each BQL observation as censored, contributing the probability that the true value lies below the limit. Discarding BQL values or substituting 0 or QL/2 performs worse. Replacing BQL with 0 "should not be used". The paper assumes a CV of no more than 20% at the quantification limit (FDA bioanalytical convention). Beal's own tests used a one-compartment model only. — [Springer PDF](https://link.springer.com/content/pdf/10.1023/A:1012299115260.pdf)
- Bergstrand & Karlsson 2009 (*AAPS J* 11:371-380, doi:10.1208/s12248-009-9112-5):
  - Omitting BQL data caused substantial bias even when the censored fraction seemed small.
  - LOQ/2 substitution moved the bias in an unpredictable direction.
  - M2 was better than omission but often still unsatisfactory.
  - M3 was least biased overall, and the only method unbiased for the drug-effect parameter in one model. It was more imprecise than the full-data fit and less robust: minimisation succeeded in 65 to 75% of runs and covariance steps in only 14 to 22%.
  - The authors call M3 "currently the best option".
  - Their simulations used a combined proportional plus additive error, with the LOQ set where the residual CV was 20%. Censoring was about 19 to 30% of samples overall, and up to 90% of the last sample in one model. No fraction threshold is given.
  — [PMC2691472](https://pmc.ncbi.nlm.nih.gov/articles/PMC2691472)
- Helsel 2006, "Fabricating data: How substituting values for nondetects can ruin results, and what can be done about it" (*Chemosphere*): critiques substituting fractions of the detection limit (full text not opened). — [USGS publication page](https://www.usgs.gov/publications/fabricating-data-how-substituting-values-nondetects-can-ruin-results-and-what-can-be)
- The USGS *Statistics for Censored Environmental Data* chapter: one-half substitution is biased, and the substitute value is essentially arbitrary unless something is known below the limit. Maximum likelihood is listed among the proper distributional methods. — [chapter PDF](https://corpora.tika.apache.org/base/docs/govdocs1/458/458614.pdf)
- Helsel & Lee (NADA for R): the one-half-DL approach "has repeatedly been shown to be inaccurate". — [useR! 2008 abstract](https://r-project.org/nosvn/conferences/useR-2008/abstracts/Helsel+Lee.pdf)
- A Florida DEP review says simple substitution generally performs worse than imputation and maximum-likelihood methods. It suggests roughly 8 to 10 data points with at least 3 detects as a minimum for censored methods. — [FDEP review](https://floridadep.gov/sites/default/files/One-half_RL_ProUCL_Non-detects.pdf)

### Inferences
- Decision rule, per point:
  1. If the paper reports 0, nd or "<x", treat the point as censored at an upper bound U. U is the paper's stated LOD converted to uL/kg/h; if none is stated, use a method-class default from Q1 (for example 0.1 ppm for static GC-FID with that paper's jar, mass and time).
  2. If the point is digitised from a linear axis and lies within about 1 marker height or about 2% of the axis span of zero, censor it at U = max(LOD-rate, digitisation resolution).
  3. Otherwise treat it as observed, with the combined error model from Q5.
- Points just above the LOD (between LOD and about 3 to 5 x LOD, i.e. below the LOQ) can stay observed. Their larger relative error is best handled by the additive component, not by censoring them. This matches the M3 philosophy, where only BQL values are censored and the quantified values carry about 20% CV.
- The Gaussian censored likelihood on the log(y + c) or log scale is Φ((g(U) − g(p)) / σ). This is the Tobit / M3 contribution. With an additive-plus-proportional model on the original scale, use Φ((U − p) / SD(p)).
- Given Bergstrand & Karlsson's robustness warnings, check that the censored fit converges from multiple starts. Compare parameters against the current log(y + 0.1) fit as a sensitivity analysis.
- Making censoring the default for points that are flagged as non-detects in the source is well supported. Making it the default for unflagged low digitised points is a judgement call and should be labelled as a modelling choice.

### Gaps
- The censored fraction above which M3 becomes essential has no published threshold. Bergstrand & Karlsson showed bias even at modest fractions.
- Several of the 13 source papers may not state an LOD at all. Using a default bound is an assumption.

---

## Q5. What combined (additive plus proportional) error models are standard, and how do they affect fits dominated by low values?

### Takeaway
In pharmacometrics the standard is the combined proportional-plus-additive residual model. It is coded either as summed variances, Var = a² + b²·f², or as summed standard deviations, SD = a + b·f. Both are valid and can be chosen by objective function value. On data spanning orders of magnitude, a pure additive model gives huge relative errors at low concentrations, and a pure proportional (log-scale) model over-weights the lowest points. The additive floor `a` is what stops near-zero points from dominating a fit.

### Cited findings
- Proost 2017 (NONMEM comparison; PubMed 28512056) compared the variance-sum and SD-sum codings of the combined proportional plus additive model. Both are valid approaches and selection can be based on OFV. When results are used for simulation, the simulation tool must use the same method as the analysis. A combined model is often preferred over pure proportional or pure additive. — [PubMed 28512056](https://pubmed.ncbi.nlm.nih.gov/28512056/)
- Certara Phoenix NLME documentation: PK concentrations span several orders of magnitude, and on a log scale an additive error model has large errors at low concentrations. The page lists additive, proportional, combined (additive + multiplicative), log-additive and power error options. — [Certara RsNLME residual error options](https://onlinehelp.certara.com/rsnlme/1.1/RsNLME_User_Guide/NLMEModelBldr_TypeSetup/Residual_Error_Model_Options.htm)
- NMusers discussion (J. Ribbing): additive plus proportional on the *log-transformed* scale inflates error at very low concentrations. A cut-off could be used, but the suggestion is to move to additive plus proportional on the original concentration scale (forum, lower authority). — [nmusers mail archive](https://www.mail-archive.com/nmusers@globomaxnm.com/msg06259.html)
- Bergstrand & Karlsson simulated with a combined proportional/additive error (additive component 0.1) and fitted a two-parameter residual model for the more complex models. Censoring and the combined error model are used together as standard practice. — [PMC2691472](https://pmc.ncbi.nlm.nih.gov/articles/PMC2691472)
- Beal 2001 assumes CV ≤ 20% at the quantification limit. This links the additive component to the LOQ: at f = LOQ, SD ≈ 0.2·LOQ. — [Springer PDF](https://link.springer.com/content/pdf/10.1023/A:1012299115260.pdf)

### Inferences
- Concrete option for this project. Fit on the original scale (or equivalently on the log scale with a transform-both-sides likelihood) with SD_ij = sqrt(a_lab² + (b·f_ij)²). `a_lab` combines the assay floor (LOD-rate, about 0.05 to 0.4 uL/kg/h from Q1) and the digitisation resolution (Q2). It can be estimated per lab or fixed from the axis span. `b` is the proportional CV, probably about 0.2 to 0.4 for between-fruit variation. Use the full Gaussian negative log-likelihood (including the log SD term), not weighted least squares with fixed weights. Add the M3 censored term for flagged non-detects.
- Effect on low-value-dominated fits: points with f much smaller than a/b get approximately constant SD a. So a 3x over-prediction at y = 0.1 costs (0.2/a)², which is small when a ≈ 0.3. Fit effort then moves to the rise and peak, where proportional error governs. The low-band "factor of 3 over-prediction" may then turn out to be within measurement error, not a structural failure. The diagnosis should be rerun on standardised residuals.
- Also report log-RMSE restricted to points with y above a per-series quantification threshold (for example 3 x the LOD-rate). Report censored points separately as the proportion of predictions above U. That keeps assay-floor artefacts out of the headline metric.
- If the additive term is estimated, check identifiability. With only 13 series, a per-lab `a` (6 parameters) may be weakly identified. A single shared `a`, or `a` fixed from axis metadata, is safer.

### Gaps
- I found no published use of combined error or censored likelihoods in fruit ethylene curve fitting specifically. The transfer from pharmacometrics is by analogy.
- I found no source quantifying between-fruit CV of tomato ethylene production that could fix `b`. It would have to come from replicate error bars in the source papers.
