# Estimating an Arrhenius activation energy (Ea) from time-course data over a narrow temperature range (15-25 C): why it is weakly identified and what helps

Scope note (AI-written research notes, Claude, 10 Dec 2026). Sealed test data: no paper reporting 'Momotaro' ethylene time courses was opened or read. None was met in this search. If one appears later, record only the citation and mark it "not read (sealed test data)". The two sealed papers named in the brief (Nguyen, Nakano, Maezawa et al. 2006; Win Win Myint, Motonaga et al. 2001) were not opened.

Labels used below: **[established]** means a standard statistical result or something stated in a cited source. **[own calc]** means arithmetic I did from the standard linear-regression formula (scratch script, not part of the project). **[inference]** means my reasoning, which the student should check.

---

## 1. How does Ea precision scale with temperature span and number of temperatures?

### Takeaway
Ea is set only by how much ln k changes across 1/T. Over 15-25 C, 1/T spans just 1.16e-4 K^-1. Each 0.1 of error in the per-series log rate therefore costs about 10 kJ/mol of Ea standard error. With one series per temperature, between-fruit (biological) scatter of about 20% in timing already gives SE(Ea) of about 20 kJ/mol, the same width as the current prior. D-optimal design theory says to put the runs at the two extremes of the widest temperature range the biology allows, and to replicate there. A middle temperature adds no Ea information; it only checks whether the Arrhenius form fits.

### Cited Findings
- For isothermal first-order/Arrhenius (and Bigelow) kinetics, D-optimal designs put the experiments at the limits of the chosen temperature range, with the sampling point where the fractional concentration is about e^-1 **[established]** — [Cunha, Oliveira, Brandão & Oliveira 1997, Bigelow model OED (UCC record)](https://research.ucc.ie/en/publications/optimal-experimental-design-for-estimating-the-kinetic-parameters-4/); summarised alongside the related papers at [UCP repository](https://repositorio.ucp.pt/entities/publication/0834e093-dab8-49fd-bad0-0a85b4a42414/full)
- For a diffusion process with Arrhenius temperature dependence, the recommended plan is two runs, one at each extreme temperature, with replicate samples at the most informative time. Rough prior guesses of the parameters "do not seriously compromise" the design (abstract-level). Non-isothermal designs also depend on heating rate — [Brandão, Oliveira & Cunha 2001 (AGRIS)](https://agris.fao.org/search/en/records/65de248d4c5aef494fda478a)
- With a linearly increasing temperature, experiments should start at the lowest feasible temperature, and each starting temperature has an optimal heating rate (Cunha & Oliveira 2000, J. Food Eng. 46:53-60; abstract-level only) — [UCP repository](https://repositorio.ucp.pt/entities/publication/0834e093-dab8-49fd-bad0-0a85b4a42414/full)
- Van Boekel's rule of thumb: about 5-6 group levels (temperatures) are needed to estimate between-group effects. Even without multilevel modelling, "only 3–4" temperature datasets leave few statistical degrees of freedom whatever the method — [van Boekel 2021, J. Food Eng. 306:110634 (open access)](https://edepot.wur.nl/546115)
- Very strong Ea vs k0 correlation arises from the form of the Arrhenius equation combined with the "limited temperature range that is usually studied", and the food-science literature often neglects it — [van Boekel 2021](https://edepot.wur.nl/546115)
- The 'Hass' avocado ethylene model (Gwanpua/East et al. 2018) was calibrated at 5, 10 and 20 C, a 15 C span, compared with 10 C here (search-abstract level) — [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- Single non-isothermal curves (thermal analysis) cannot pin down Ea uniquely, because different kinetic models fit equally well with different Ea. Multiple heating rates or multiple traces are needed for uniqueness — [Sánchez-Jiménez et al., BMC Chemistry/Chem Cent J 2013](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3598870/); [NIST J. Res. 70A (1966)](https://nvlpubs.nist.gov/nistpubs/jres/070/6/V70.N06.A07.pdf)

### Inferences
- **[established formula]** If each temperature series i gives an estimate of ln k_i with standard error sigma_i, fitting ln k = ln k_ref - (Ea/R)(1/T - 1/T_ref) gives SE(Ea) = R / sqrt( sum_i w_i (x_i - xbar_w)^2 ), where x = 1/T and w_i = 1/sigma_i^2. Precision depends only on the spread of 1/T, not of T.
- **[own calc]** For 15, 20 and 25 C with one series each and equal sigma: sum of (x - xbar)^2 = 6.77e-9 K^-2, so **SE(Ea) ≈ 101 kJ/mol × sigma_lnk**. Examples:
  - sigma_lnk = 0.05 (5% timing error) gives SE(Ea) ≈ 5 kJ/mol.
  - sigma_lnk = 0.10 gives ≈ 10 kJ/mol.
  - sigma_lnk = 0.20 gives ≈ 20 kJ/mol, which equals the prior SD.
- **[own calc]** SE(Ea) per unit sigma_lnk for alternative designs. Fewer kJ/mol is better; the series count is in brackets.

  | Design | SE(Ea)/sigma_lnk (kJ/mol) | corr(ln k25, Ea) with T_ref = 25 C | SE(ln k at T_ref)/sigma, T_ref=25 C vs centred |
  |---|---|---|---|
  | 15, 20, 25 C (3) | 101 | 0.77 | 0.91 vs 0.58 |
  | 15, 25 C only (2) | 101 | 0.71 | 1.00 vs 0.71 |
  | 15/20/25 + 5 extra at 25 C (8) | 73 | 0.47 | 0.40 vs 0.35 |
  | 15 C ×4, 25 C ×4 (8) | 50 | 0.71 | 0.50 vs 0.35 |
  | 12 C ×4, 25 C ×4 (8) | 38 | 0.71 | 0.50 vs 0.35 |
  | 10, 20, 30 C (3) | 51 | 0.53 | 0.68 vs 0.58 |
  | 10, 15, 20, 25, 30 C (5) | 45 | 0.58 | 0.55 vs 0.45 |
  | 5-30 C in 5 C steps (6) | 34 | 0.66 | 0.54 vs 0.41 |

  Points to note:
  - The 20 C series adds nothing to Ea precision. 15+20+25 gives the same SE as 15+25.
  - The five extra 25 C replicates help only a little (101 to 73). They tighten one end of the lever arm, and the single 15 C series then dominates the error.
  - Doubling the 1/T span (10-30 C) halves SE(Ea).
- **[own calc]** Ea to Q10 over 15-25 C: Q10 = exp(Ea × 1.40e-5 per J/mol).

  | Ea (kJ/mol) | Q10 | Rate at 20 C relative to 25 C |
  |---|---|---|
  | 30 | 1.52 | 0.81 |
  | 59 | 2.28 | 0.67 |
  | 90 | 3.53 | 0.54 |
  | 150 | 8.2 | 0.36 |

  Going the other way, Q10 = 2, 2.5 and 3 correspond to Ea = 49.5, 65.4 and 78.5 kJ/mol. In an ODE with one series per temperature, Ea is set mainly by the ratio of time-scales between the 15 C and 25 C series: ln(t15/t25) ≈ 0.0140 × Ea[kJ/mol]. A 10% error in that ratio is about 7 kJ/mol.
- **[inference]** The relevant sigma_lnk is not the measurement noise within one trace. It is the **between-series (fruit/batch) variability in ripening timing**, which has only one realisation per temperature here. The five 25 C replicate traces are the only within-lab estimate of that variance. Their spread in onset time (as a log-ratio) can be plugged into the formula above to predict the achievable SE(Ea) before any ODE fitting. If the replicate CV of onset time is 20-30%, the data cannot narrow an N(59, 20) prior much.
- **[inference]** Why a true Ea of 90 recovers worse: at Ea = 90 the 15 C series runs 3.5× slower than 25 C, compared with 2.3× at 59. If the 15 C observation window ends before the climacteric rise or peak is complete, that series is effectively censored and gives little information on ln k15. The single long lever arm then weakens. Check this by plotting the synthetic truth-90 trajectories against the observation window.
- **[inference]** Widening the range has biological limits. Tomato suffers chilling injury below about 10-12 C. Above about 30 C, ripening and colour (lycopene) development are abnormal, so a single Arrhenius Ea may not hold there. The stated chilling limit and the high-temperature lycopene inhibition were not verified in a source during this search. Within a safe window (about 12-28 C), replicated extremes matter more than extra middle temperatures.

### Gaps
- The full texts of Arabshahi & Lund (1985, J. Food Process Eng. 7:239) and Cohen & Saguy (1985, J. Food Process. Preserv. 9:273; [record](https://cris.huji.ac.il/en/publications/statistical-evaluation-of-arrhenius-model-and-its-applicability-i/), access refused) could not be retrieved. Their specific recommendations on minimum span and number of temperatures are therefore not reported here.
- No published OED result specific to ODE models of climacteric ripening (as opposed to first-order decay) was found.
- No measured between-fruit CV of climacteric onset time for tomato at a fixed temperature was found in this search. The student's own 25 C replicates are the best available estimate.

---

## 2. Reparameterisation: reference temperature, centring, "modified Arrhenius" forms

### Takeaway
Writing k = k_ref·exp[-(Ea/R)(1/T - 1/T_ref)] with T_ref at the (weighted) centre of 1/T removes the k_ref-Ea correlation in a single-rate Arrhenius regression. The reparameterisation changes the geometry of the problem, not the information content: SE(Ea) is unchanged, but the optimiser works on a round valley instead of a thin diagonal one. Here the centre of 1/T for 15/20/25 C is 19.94 C, so T_ref = 25 C sits at the edge (correlation about 0.77). Rescaling Ea as a dimensionless Ea/(R·T_ref) and estimating ln k_ref further helps optimisers and MCMC.

### Cited Findings
- Schwaab & Pinto (2007), Part 1, showed that an optimum reference temperature exists that, for single-rate-constant models, can eliminate the correlation between the Arrhenius parameters. The reparameterised form is k = k_ref·exp[B(1 - T_ref/T)] — [search summary of Schwaab & Pinto 2007, Chem. Eng. Sci. 62:2750-2764, and Schwaab, Lemos & Pinto 2008, Chem. Eng. Sci. 63 (course-page copy)](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)
- In Part 2 (several rate constants), one T_ref per constant does not guarantee removal of all correlations. The authors define norms of the correlation matrix to measure the remaining correlation — [same source](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)
- Van Boekel (2021) says reparameterisation and rescaling are "necessary" to avoid strong correlation and numerical problems in nonlinear regression. The procedure is to centre the predictor 1/T, choosing T_ref "somewhere in the middle" of the temperatures studied. He notes the choice "is not trivial", because the correlation and relative error depend on it — [van Boekel 2021](https://edepot.wur.nl/546115)
- Van Boekel reproduces the Schwaab & Pinto data-weighted optimum, T_ref = Σ[y_i ln y_i]^2 / Σ([y_i ln y_i]^2 / T_i). In his case study it gave 373.57 K, against a plain average of 374.25 K, a small difference here that "may be different for other cases" — [van Boekel 2021](https://edepot.wur.nl/546115)
- Scaling: estimate the dimensionless Ea/(R·T_ref), which is about 15-30 near 100-120 C, and ln(k_ref) instead of Ea in J/mol and k_ref. Optimisers and Stan work best when parameters are of similar magnitude. Rescaling "does not change the estimation itself", only the dimensions — [van Boekel 2021](https://edepot.wur.nl/546115)
- Van Boekel (1996) reviewed statistical problems with the Arrhenius model, including bias from linearising and the need for variance weighting and multiresponse modelling — [J. Food Sci. 61:477, DOI 10.1111/j.1365-2621.1996.tb13138.x (record)](https://www.bohrium.com/paper-details/statistical-aspects-of-kinetic-modeling-for-food-science-problems/812063780123967488-1510)
- The classical two-step analysis (per-temperature k, then linearised Arrhenius) gave "considerable differences" in Arrhenius parameters compared with one-step global fitting. This was attributed to log-linearising concentration data — [van Boekel 2021](https://edepot.wur.nl/546115)
- Tijskens' postharvest models write every rate constant as k_ref·exp[(Ea/R)(1/T_ref - 1/T)] with an explicit T_ref, for example 10 C for respiration and 15 C for keeping quality — [Tijskens 2004 PhD thesis, Wageningen](https://edepot.wur.nl/121554)

### Inferences
- **[own calc]** For one series each at 15/20/25 C, T_ref = 25 C gives corr(ln k25, Ea) ≈ 0.77. Centring at 19.94 C (the harmonic mean, i.e. the mean of 1/T) gives 0. It also lowers SE(ln k_ref) from 0.91σ to 0.58σ, while SE(Ea) stays the same. With the five extra 25 C replicates weighted in, the 1/T centre moves toward 25 C, and T_ref = 25 C correlation falls to about 0.47.
- **[inference]** In this ODE, centring removes only the *Arrhenius* part of the correlation. Ea can still correlate with theta25, initial states or other rates, because those trade off against timing too. This is Schwaab et al.'s Part-2 point for several constants. In practice:
  - put all Arrhenius-scaled rates on the same centred T_ref, about 20 C;
  - estimate log-rates and Ea/(R·T_ref);
  - then recompute the Fisher or posterior correlation matrix to see what correlation remains.
- **[inference]** Reporting can still be at 25 C. k25 is a deterministic transform of (ln k_ref, Ea), and its uncertainty follows by the delta method or posterior samples. Centring is a computational choice, not a scientific change to the Gwanpua model, so it is compatible with the project's "preserve architecture" rule.
- **[inference]** "Modified Arrhenius" forms with T^n prefactors, quadratic-exponential or Ratkowsky-type models add parameters. They are not identifiable from three temperatures and should not be used here. Biological temperature-response reviews discuss such forms for wide ranges — [Jacobs et al. 2025, arXiv:2512.08074](https://arxiv.org/html/2512.08074v3)

### Gaps
- No numeric "before vs after" optimiser benchmark (iterations, failure rate) from a cited source was found. The improvement claims are qualitative in van Boekel 2021 and in the Schwaab & Pinto abstracts. The Schwaab & Pinto full texts were not retrieved.

---

## 3. Typical Ea / Q10 for tomato ripening and climacteric fruit (prior information)

### Takeaway
Published tomato Ea values for postharvest processes cluster at about 50-95 kJ/mol:
- respiration: about 67 kJ/mol;
- lycopene formation in fresh-cut tomato: about 92 kJ/mol;
- fresh-cut firmness loss: about 88-95 kJ/mol.

Generic respiration Q10 at 20-30 C is about 1.5-2.0, which is about 30-50 kJ/mol. No fitted Ea for climacteric *ethylene onset* in tomato was found. The current N(59, 20) prior (Q10 ≈ 2.3 over 15-25 C) sits in the plausible band. A true value near 90 is also plausible for pigment-related processes.

### Cited Findings
- Tomato (cvs 'Maëva', 'Trust'; 8-28 C; n = 917 points), respiration and fermentation gas-exchange model with Arrhenius T_ref = 10 C:
  - Ea of maximum O2 uptake = 67.3 kJ/mol (SE 2.8%);
  - Ea of fermentative CO2 production = 65.2 kJ/mol (SE 6.1%).

  The column order in the extracted table was garbled. The tomato column was identified from the text, which gives tomato's KmO2 = 23.2% and its lowest VmCO2(f) — [Tijskens 2004 thesis, ch. 8, Table 8-2](https://edepot.wur.nl/121554)
- In the same thesis, a re-analysed cauliflower dataset gave SE 177% for the Ea of a secondary parameter, against 8% for the main rate. The Ea of a weakly informed sub-process can be statistically indistinguishable from zero — [Tijskens 2004](https://edepot.wur.nl/121554)
- Tijskens reports that kinetic parameters (k_ref and Ea) "seem to remain unchanged" across product batches and may be specific to a species or cultivar, while batch-specific maturity or initial state varies — [Tijskens 2004, ch. 7](https://edepot.wur.nl/121554)
- Fresh-cut tomato: lycopene formation Ea = 92.4 ± 7.3 kJ/mol, described as "highly dependent on temperature". There was no net lycopene increase below about 8 C. The figure comes from a search snippet of a WUR publication, attributed to Lana et al. "Effects of cutting and maturity on lycopene concentration of fresh-cut tomatoes" — [WUR record](https://research.wur.nl/en/publications/effects-of-cutting-and-maturity-on-lycopene-concentration-of-fres)
- Fresh-cut tomato slices (cv. 'Belissimo', 2-16 C): firmness-loss Ea about 87.5 and 94.8 kJ/mol for outer and radial pericarp. This is search-snippet level and units were not confirmed from the full text — [WUR record](https://research.wur.nl/en/publications/effects-of-storage-temperature-and-fruit-ripening-on-firmness-of-); [Lana 2006 thesis, edepot](https://edepot.wur.nl/121699)
- Tomato colour during storage has been modelled as a logistic function of "biological age" with Arrhenius-type temperature dependence (Tijskens & Evelo 1994, Postharvest Biol. Technol. 4:85). The Ea values were not retrieved — [IIR record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Truss tomato colour/firmness model (Schouten, Huijben, Tijskens & van Kooten 2007, Postharvest Biol. Technol. 45:298-306). Ea values were not retrieved — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Generic postharvest respiration Q10:
  - about 2 as a rule of thumb, but varying by commodity and range (e.g. broccoli 4 at 0-10 C);
  - typical bands about 2.5-4.0 at 0-10 C and 1.5-2.0 at 20-30 C.

  These are secondary lecture material — [UF HOS 5085C lecture (respiration)](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2022_lectures/08%20Respiration%20-%20Internal%20&%20Environmental%20Factors/08-Respiration-Internal%20&%20Environmental%20Factors.pdf); [Yahia 2019 ch. 4](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/Reading%20Assignments/2019-PH_Phys_&_Biochem_of_Fruits_&_Vegs-Yahia/2019-Ch.04-Respiration-Yahia.pdf)
- Arrhenius plots of avocado respiration show a break near the chilling range, attributed to membrane-lipid phase changes. A single Ea should not be extrapolated across the chilling threshold — [Lee & Young 1984 (authors as given in search summary; not verified), J. Amer. Soc. Hort. Sci. 109:689](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p689.pdf)
- Tomato treated with ultrasound plus UV-C gave Ea of 121-200 kJ/mol for quality losses. This is a treated, narrow-range study and not a good prior for untreated ripening — [ResearchGate record](https://www.researchgate.net/publication/335270486_Combination_of_ultrasound_and_ultraviolet-C_irradiation_on_kinetics_of_color_firmness_weight_loss_and_total_phenolic_content_changes_in_tomatoes_during_storage)
- A 2026 review groups tomato-ripening models into families, including Arrhenius/Q10 and thermal-time approaches (abstract only) — [Comput. Electron. Agric. review](https://www.sciencedirect.com/science/article/abs/pii/S0168169926001146)

### Inferences
- **[own calc]** Q10 1.5-2.0 (generic respiration, 20-30 C) corresponds to Ea ≈ 28-50 kJ/mol. Tomato respiration at 67 kJ/mol is Q10 ≈ 2.6. Lycopene and firmness at 88-95 kJ/mol is Q10 ≈ 3.4-3.8. A prior of N(59, 20) puts about 6% of its mass above 90 (z = 1.55). If pigment-linked processes are thought to drive the climacteric-activation step, a prior centred nearer 65-70 with SD about 20 is equally defensible. Either choice should be stated as an assumption.
- **[inference]** These Ea values come from different processes, cultivars, fresh-cut versus whole fruit, and temperature ranges, often colder than 15-25 C. Q10 tends to fall as temperature rises, so cold-range Ea values overstate the 15-25 C value. Treat them as a range for a weakly informative prior, not as a value to transfer.

### Gaps
- No fitted Ea or Q10 for the *onset of autocatalytic ethylene* (system 2) in tomato was found, nor for ACS/ACO activity in vivo. The UC Davis tomato fact sheet, which lists ethylene production by temperature, returned HTTP 403.
- The Tijskens & Evelo (1994) and Schouten et al. (2007) colour Ea values could not be read (no full text).
- The Gwanpua et al. (2018) avocado Ea values were not re-checked here. The project has the PDF locally (`papers/`).

---

## 4. Bayesian approaches: informative/meta-analytic priors, hierarchical priors, and when to fix Ea

### Takeaway
With three temperatures and one series each, the posterior for Ea will mostly reflect the prior unless between-series timing scatter is below about 10%. The honest options are:
- **(a)** a weakly informative literature prior, reporting the prior-to-posterior shrinkage;
- **(b)** a hierarchical model that shares Ea across cultivars or batches while letting batch-level timing vary;
- **(c)** fixing Ea at a literature value and treating it as a scenario parameter in sensitivity analysis.

Fixing Ea is the better choice when the data cannot move the prior: it removes a sloppy direction from the optimiser. It hides uncertainty unless Ea is varied explicitly in sensitivity runs.

### Cited Findings
- Bayesian kinetic modelling gives posterior distributions, pair plots and parameter correlations, so it shows how parameters behave better than least squares does. It also allows more rigorous testing of predictive capacity — [van Boekel 2021](https://edepot.wur.nl/546115); [van Boekel 2020, Trends Food Sci. Technol., "On the pros and cons of Bayesian kinetic modeling in food science"](https://research.wur.nl/en/publications/on-the-pros-and-cons-of-bayesian-kinetic-modeling-in-food-science/)
- Priors should come from expert or literature knowledge, with SDs wide enough that the prior does not dominate. Prior predictive checks confirm the priors cover plausible behaviour — [van Boekel 2021](https://edepot.wur.nl/546115)
- Multilevel (hierarchical, partially pooled) models:
  - split variance across levels;
  - account for correlated measurements within one experiment, a problem van Boekel calls "underestimated" in kinetics;
  - "learn" from related regressions.

  In his case, no-pooling fits suggested strong between-temperature variation that the multilevel fit showed to be small — [van Boekel 2021](https://edepot.wur.nl/546115)
- A multilevel case study on ascorbic-acid degradation found that partial pooling characterises uncertainty better than complete or no pooling, and recommends it where the data support it (Food Res. Int. 2022, abstract-level) — [WUR record list](https://research.wur.nl/en/publications/bayesian-solutions-for-food-science-problems/)
- Kinetic parameters (k_ref, Ea) appear stable across batches, while batch-specific maturity varies. This supports sharing Ea across batches or cultivars with batch-level initial-state effects — [Tijskens 2004](https://edepot.wur.nl/121554)
- Rule of thumb: about 5-6 groups are needed to estimate a between-group variance — [van Boekel 2021](https://edepot.wur.nl/546115)

### Inferences
- **[inference]** Diagnostics to report:
  - prior-to-posterior SD ratio for Ea (e.g. posterior SD/prior SD > 0.7 means the data add little);
  - the posterior Ea vs ln k_ref vs theta25 pair plots.

  If the posterior is essentially the prior, say so. Do not report a "fitted Ea".
- **[inference]** Hierarchical sharing is useful only if other cultivars or datasets have their own temperature series. Example structure: Ea_c ~ N(mu_Ea, tau), with mu_Ea having the literature prior. With fewer than about 5 groups, tau is poorly estimated and needs its own informative half-normal prior. Pooling then mostly means "use the same Ea", close to the fixed-Ea option but with honest uncertainty.
- **[inference]** Use fixed Ea when:
  - synthetic recovery shows Ea's credible or profile interval spans most of the prior;
  - freeing Ea degrades recovery of the 25 C parameters;
  - the downstream question concerns 25 C behaviour.

  In that case, fix Ea at the prior centre and report results at Ea = 39, 59 and 79 (±1 prior SD) or at literature anchors (50, 67, 92). That is a labelled scenario analysis, consistent with the project rule not to call designed envelopes confidence intervals.
- **[inference]** Under the project rules, synthetic recovery can show identifiability, but generated trajectories must not be refit as independent data. Meta-analytic priors must come from non-'Momotaro' literature.

### Gaps
- No published hierarchical Bayesian analysis of Ea for climacteric ripening across tomato cultivars was found.
- No formal meta-analysis of tomato ripening Ea was found. The values in section 3 are a hand-collected range, not a meta-analytic prior.

---

## 5. Global vs local (Fisher) identifiability for Arrhenius parameters in nonlinear ODE models

### Takeaway
Fisher-information (local) analysis is cheap, and for the Arrhenius part it is exactly the 1/T-spread formula above. In a nonlinear ODE it is only valid near the optimum and can miss banana-shaped or one-sided valleys. Profile likelihood (Raue et al. 2009) is the standard check of practical identifiability. A plateau on one side of the Ea profile, for example toward high Ea, matches the "truth-90 recovers poorly" symptom. The Arrhenius model is structurally identifiable with two or more temperatures. The problem here is practical: limited data and correlation.

### Cited Findings
- Raue et al. (2009) propose profile likelihood to detect structural and practical non-identifiability in partially observed ODE models:
  - flat profile = structural non-identifiability;
  - profile that rises but levels off to a plateau on one or both sides = practical non-identifiability;
  - profile that rises on both sides past the threshold = identifiable.

  They also use profiles to suggest additional experiments — [PubMed 19505944, Bioinformatics 25:1923-1929](https://pubmed.ncbi.nlm.nih.gov/19505944); [supplement](https://jeti.uni-freiburg.de/papers/Raue_Bioinformatics_printed_1923_suppl.pdf)
- Practical identifiability is a property of the model *and* the dataset: the same model can be identifiable with rich data and not with sparse data — [Wieland et al., "On structural and practical identifiability" (arXiv 2102.05100)](https://ar5iv.labs.arxiv.org/html/2102.05100)
- An approximate 95% profile-likelihood interval comes from where the normalised log-profile crosses about -1.92 (chi-square, 1 df) — [Murphy, Maclaren & Simpson 2023, arXiv 2307.01539](https://arxiv.org/pdf/2307.01539)
- Strong Ea–k0 correlation is a nuisance for estimation and for error propagation (van Boekel citing De Levie 2012) — [van Boekel 2021](https://edepot.wur.nl/546115)

### Inferences
- **[established]** Arrhenius alone, ln k = a - b·(1/T): two parameters, structurally identifiable from two or more distinct temperatures. The Fisher matrix is that of a straight-line regression in 1/T. Its condition is governed by the 1/T spread and by where T_ref sits.
- **[inference]** In the ODE, Ea's sensitivity at 25 C is zero when T_ref = 25 C, so only the 15 and 20 C series inform it. Profiling Ea with T_ref = 20 C, each point re-optimising all other parameters, gives:
  - a direct check of how much the 25 C replicates constrain things;
  - an interval that captures the asymmetry a Fisher SE misses.

  The likely asymmetry is a long tail toward high Ea if the 15 C series is truncated.
- **[inference]** Workflow:
  1. Compute the Fisher information or Jacobian at the best fit, in centred log-parameters, as a quick screen (eigenvalues, correlations).
  2. Compute profiles for Ea and the strongest correlates (kclim, theta25).
  3. Compare synthetic truths at 59 and 90. One-sided plateaus mean the prior is doing the work.
- **[inference]** "Sloppy" eigen-directions mixing Ea with ln kclim and theta25 are expected. A useful design check: compute the expected Fisher information for a candidate added series (e.g. 12 C or 28 C) using the section-1 formula or the ODE Jacobian, and see how much the smallest eigenvalue rises. This is the OED idea of Raue et al. and Cunha et al.

### Gaps
- No paper was found that profiles Ea specifically in a fruit-ripening ODE. The recommendations above transfer general ODE-identifiability practice and are not taken from a ripening-specific source.
- The Schwaab & Pinto full texts, which discuss confidence-region shape under reparameterisation, were not retrieved.
