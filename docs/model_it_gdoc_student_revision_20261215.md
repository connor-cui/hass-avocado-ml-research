# Google Doc "conference title abstracts" as revised by the student, read 15 Dec 2026 before citations were added

## 1. H: cold-chain threshold (Hass)

Discovery of a critical temperature-dependent ethylene emission threshold in a mechanistic avocado ripening model

Rank 1 of 7 (AI referee). Likely verdict: Accept, oral. Preference: Oral (Day 3, Modelling for post-harvest management and quality). Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Persea americana, Arrhenius kinetics, cold storage, shelf life, model structure, temperature coefficient

Note: Drafted in the Hass session and checked by two AI reviews before this editorial revision. The emphasis is the newly identified ethylene-feedback transition and its practical relevance to cold-storage forecasting.

Abstract

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters fruit ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated Gwanpua’s nonlinear ethylene-feedback model for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using my predefined statistical metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets from 1964–2025 covering varying temperatures, harvest seasons and refrigeration conditions, my forecasts outperformed temperature-independent predictions in only half. Interestingly, in the 1964 experiment, my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit while the model predicted substantial delays. To explain this discrepancy, I applied Jacobian-based linear stability analysis to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between ethylene production and diffusion, determining whether ethylene perturbations amplify, promoting ripening, or decay. This revealed greater temperature sensitivity of climacteric switching than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively (higher activation energies being more sensitive from temperature changes). With original parameters, feedback gain crosses unity at 3.9 °C, below which small ethylene perturbations decay. Sobol sensitivity analysis confirmed the importance of these activation energies, which accounted for approximately 99% of variance in log-scale ethylene feedback changes when I ran model simulations at 2 and 10 °C. To quantify the threshold’s effect during cold-chain storage, I simulated four weeks in ethylene-free air. Simulated internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing the threshold reverses the model’s ethylene response. This critical threshold discovery helps explain falsely predicted ripening delays after prolonged refrigeration, encouraging future model refinement to improve delivery forecasts and reduce food waste.

## 2. A: locked tomato test (Ailsa Craig)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 298 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but calibrating separate models for every cultivar requires substantial experimental data. Independent cross-laboratory tests of transferred mechanistic fruit-ethylene models remain uncommon. I investigated whether the Gwanpua ‘Hass’ avocado mechanism could forecast ethylene dynamics in ‘Ailsa Craig’ tomato (Solanum lycopersicum). I retained the avocado activation energies and refitted three shared kinetic parameters using nine experimental curves from four laboratories at 20 and 25 °C. I used leave-one-laboratory-out cross-validation, withholding complete laboratories to evaluate generalisation. Following development, I fixed the model, comparison methods and evaluation criteria using a verifiable cryptographic hash, then tested once on four new curves from two independent laboratory groups. Forecasts used only initial ripeness and assumed temperature. The comparison included a constant forecast, two statistical mean curves and a template partly informed by test curves. During development, the model's centred log-ethylene root-mean-square error, a curve-shape metric selected after development but before external testing, was 0.58 versus 0.53 for the strongest reference method. During independent testing, the transferred mechanism outperformed all four reference methods on group-level error, 0.49 and 0.29 versus reference scores ranging from 0.63 to 0.96. Relative to the strongest development baseline, these errors were approximately 49% and 67% lower. Absolute log-scale error, despite poorer performance than the constant forecast during development, was lowest on all four test curves. With two early measurements available, the empirical template remained better in one group. Exploratory sensitivity analysis confirmed that the advantage over the constant forecast and strongest development baseline persisted across all combinations of assumed temperatures from 19 to 25 °C. Analytically, rapid ethylene exchange as assumed for tomato yields symmetric model peaks. These findings suggest that transferring biological feedback mechanisms can enable cross-species ethylene forecasting in new laboratories without complete recalibration, contributing toward reusable mechanistic models for postharvest management.

## 3. D: activation energy (Momotaro)

Profile likelihood and threshold-driven parameter identifiability for simulation-guided experimental design in tomato ethylene kinetics

Rank 3 of 7 (AI referee). Likely verdict: Accept, poster. Preference: Poster. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, Momotaro, activation energy, Arrhenius kinetics, harvest maturity, uncertainty quantification

Note: From the Momotaro session, after two fact-checks and a referee review before this editorial revision. Claude should confirm the exact profile interval interpretation and parameter-bound wording. Do not submit together with X1.

Abstract

Accurate temperature-dependent tomato ripening forecasts require reliable kinetic parameters, particularly the activation energy governing the onset of rapid ethylene production. I investigated how well sparse ethylene measurements can identify this parameter and how experimental design influences estimation precision. I adapted the Gwanpua avocado ethylene mechanism to ‘Momotaro’ tomato (Solanum lycopersicum) using eight curves containing 154 observations from one laboratory at 15, 20 and 25 °C. I applied profile likelihood analysis, varying activation energy while refitting the remaining parameters under a predefined protocol. The estimated activation energy reached the lower search boundary of 20 kJ mol⁻¹, with a profile interval truncated at 20 and extending to 24 kJ mol⁻¹. Consequently, the protocol retained the original avocado value of 59 kJ mol⁻¹ for subsequent model evaluation. Exploratory analysis traced the low estimate to a single harvest lot whose ethylene peaks occurred on days seven, seven and six across the three temperatures. Using the retained parameter, leave-one-temperature-out fits predicted ethylene curve shape more accurately than a statistical growth curve at 15 and 20 °C but with threefold higher error at 25 °C, and higher error in one of two cross-experiment comparisons. I then investigated threshold-dependent identifiability using simulated experiments with log-scale residual standard deviation 0.15. At the assumed maturity, activation energies above 62 kJ mol⁻¹ prevented simulated climacteric onset at 15 °C, widening uncertainty intervals three- to fourfold. In this regime, colder measurements did not improve expected precision, whereas three riper harvest lots distributed across 17.5, 20 and 25 °C more than halved the expected standard deviation. At 59 kJ mol⁻¹ and an assumed maturity distribution, 39% of simulated lots showed no ethylene peak at 15 °C within 120 days. These results identify threshold-aware experimental design and probabilistic onset estimation as key strategies for obtaining informative kinetic parameters and improving temperature-dependent ripening predictions.

## 4. E: hybrid ML (Hass)

100,000-fold acceleration of Bayesian inference through hybrid neural-mechanistic modelling of avocado ripening

Rank 4 of 7 (AI referee). Likely verdict: Accept, poster (oral possible in the computational session). Preference: Poster (or oral in the computational session). Words: 299 of 300 (revised; referee rank applies to previous draft).

Keywords: Persea americana, scientific machine learning, posterior calibration, Markov chain Monte Carlo, fruit firmness, uncertainty quantification

Distinct contribution: computational inference speed and hybrid firmness modelling on Hass data, not the cold-storage stability analysis in abstract 1. Speed refers to posterior inference; five of eight adequate longer-run references met the agreement criterion. Verify any newer Hass results before submitting.

Abstract

Real-time avocado quality assessment requires models that rapidly estimate ripening parameters and predict fruit firmness. Repeated numerical calibration of mechanistic models is computationally expensive, limiting their use in automated postharvest decision systems. I developed a hybrid scientific machine-learning framework for ‘Hass’ avocado (Persea americana) combining neural inference with nonlinear differential equations. I trained an amortised neural posterior estimator to learn the joint posterior distribution of plausible ethylene parameters conditioned on simulated measurements. Amortised inference transfers the computational burden to network training, allowing parameter distributions to be estimated directly for individual fruit batches. I evaluated posterior calibration using 1,000 held-out simulations and benchmarked inference against Markov chain Monte Carlo sampling. To improve firmness forecasts, I also introduced a neural softening-rate term into the mechanistic firmness equation, retaining its biological structure while learning softening dynamics from experimental measurements. My neural estimator generated posterior distributions in eight milliseconds, approximately 100,000 times faster than conventional sampling, which required 14 to 17 minutes. Its median parameter estimates differed from sampling-based references by at most 0.25 log units in both initial reference batches and five of eight batches with adequate longer-run references. To assess predictive accuracy, I cross-validated the hybrid firmness model using laser-vibrometer measurements from 300 fruit, where vibration frequency indicates firmness. The neural model achieved an error of 80.4 Hz, a 14 to 24% reduction relative to the refitted and original mechanisms and comparable to the Gaussian-process error of 78.8 Hz. It also recorded the lowest error on a previously examined Chilean dataset at 12 °C. However, independent four-reading forecasts favoured the original ethylene parameters, and the neural firmness term yielded 226.7 Hz error on an unseen treatment. These methods demonstrate how computationally efficient Bayesian inference and data-driven mechanistic equations can accelerate calibration and improve within-study firmness predictions, advancing responsive avocado quality assessment.

## 5. X1: three cultivars

Provenance-aware ethylene data integration and leakage-controlled synthetic augmentation for postharvest machine learning

Revised candidate 5 of 7 (data-engineering study, not yet refereed). Preference: Poster. Words: 300 of 300.

Keywords: Persea americana, Solanum lycopersicum, observational noise, reproducibility, publication-level holdouts, scientific machine learning

Reoriented from the overlapping three-cultivar synthesis to a distinct, completed data-engineering contribution. Evidence: main branch, results/dataset_audit/20261029_final/REPORT.md and scripts/ethylene_dataset.py. The master contains some source observations used elsewhere, but this abstract reports the data audit and software validation, not the other abstracts’ modelling results. The old referee rank does not assess this new research question.

Abstract

Machine-learning models for fruit ripening require reliable experimental data, yet published ethylene measurements differ in units, maturity classifications and storage conditions. Integrating these observations incorrectly can obscure physiological differences and inflate model accuracy through data leakage, where test information enters training. I developed a provenance-aware data engineering framework that preserves the origin and experimental context of each measurement while harmonising heterogeneous datasets. I reconciled 536 observations across 22 source groups using stable observation and series identifiers, source verification and task-specific eligibility classifications. The framework distinguishes ethylene emission rates from gas concentrations and photographic hue estimates from instrumental colour measurements, preventing incompatible biological quantities from being treated as equivalent. Missing experimental temperatures and time origins were preserved rather than imputed. I then derived datasets for conventional tomato and ‘Hass’ avocado containing the predictors needed for kinetic modelling. To supplement sparse measurements, I implemented multiplicative Gaussian augmentation, generating synthetic observations by perturbing measured ethylene emission with controlled random noise. Each synthetic sample retains its original observation identifier, generation settings and source fingerprint. I partitioned observations by publication so augmented samples from test studies could not enter the training set. The audit identified 39 observations eligible for primary tasks, comprising 27 tomato and 12 avocado measurements, alongside 122 conditional and 266 limited-use observations. A further 109 unresolved records were retained for traceability but excluded from calibration. All 65 molar ethylene conversions agreed with independent recalculations within rounding tolerance. The augmentation pipeline generated 10,000 reproducible samples with time, temperature, time origin and harvest stage as predictors of ethylene emission. Validation checks rejected altered source values, incorrect units and publication leakage, and all 44 local tests passed. By connecting biological measurements to their experimental provenance and separating synthetic samples from independent observations, this framework establishes a reproducible computational foundation for postharvest model calibration and evaluation.

## 6. X2: error budget (Ailsa Craig)

Modelling asymmetric climacteric kinetics through nonlinear state-dependent ethylene production capacity in tomato

Rank 6 of 7 (AI referee). Likely verdict: Accept as a poster on its own; borderline next to A. Preference: Poster. Words: 299 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, nonlinear dynamics, structural error, gas exchange, sensitivity analysis, ripening kinetics

Reoriented toward structural model modification, not abstract 2’s external forecasting performance. Evidence: Ailsa Craig branch, docs/ailsa_craig_error_budget_RESULTS_20261213.md and reports/Ailsa Craig diagnostic fixes.md. Shares the original model and some observations with abstract 2; the variant analyses include two already-scored test laboratories. Treat as a related exploratory study, not an independent replication; reviewer may still prefer combination.

Abstract

Ethylene production in climacteric tomato typically rises rapidly before declining gradually. Accurate representation of this asymmetric trajectory is essential for modelling the transition between maturity stages. I investigated whether introducing a ripening-dependent production capacity could improve the structure of the nonlinear ethylene-feedback mechanism for ‘Ailsa Craig’ tomato (Solanum lycopersicum). I derived the peak behaviour of the autocatalytic equations, in which ethylene stimulates further ethylene production, under the rapid gas exchange assumed for tomato. This analysis revealed that the original mechanism generates approximately symmetric ethylene peaks. Experimental curves, however, rose about three times faster than they declined. To isolate the error attributable to model structure, I fitted shared kinetic parameters and adjusted each observed trajectory’s timing and magnitude, then quantified residual log-scale error. These diagnostic fits assess model form rather than independent forecast accuracy. I compared several nonlinear production functions and selected a state-dependent power term after comparing fits to observed curves. This term allows ethylene production capacity to increase with the fruit’s progression through ripening instead of remaining fixed. Across six laboratories, including two previously evaluated test laboratories, the modification reduced residual structural error from 0.379 to 0.257, a 32% reduction. Restricting the comparison to the four original development laboratories gave a corresponding reduction from 0.392 to 0.278. To explore whether this structural improvement translated into prediction accuracy, I incorporated two early ethylene measurements and predicted subsequent observations. Compared with the original mechanism under the same procedure, my modified model reduced log-scale prediction error by 29%, from 0.988 to 0.703, improving all five laboratory comparisons. Without early measurements, the modified model did not improve forecasts, and the additional measurements improved each model’s predictions in only one laboratory. These results identify state-dependent ethylene production capacity as a mathematically interpretable refinement for reproducing asymmetric ripening trajectories and informing physiological model design.

## 7. X3: failed transfer (Micro-Tom)

Monte Carlo propagation of maturity uncertainty for improving probabilistic ethylene forecasting in Micro-Tom tomato

Rank 7 of 7 (AI referee). Likely verdict: Borderline to accept, poster. Preference: Poster. Words: 299 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, biological maturity, Monte Carlo simulation, initial conditions, predictive intervals, continuous ranked probability score

Distinct contribution: probabilistic prediction given uncertainty in initial ripeness, using Micro-Tom development data. Evidence: claude/micro-tom-f6191f, cultivar_models/micro-tom/results/phase7_dev_results.md and docs/micro-tom_model_it_facts_sheet.md. Coverage and diagnostic results are exploratory, not external validation; verify current sensitivity-set status before submission.

Abstract

Fruit classified at the same maturity stage can begin climacteric ripening at different times, making deterministic forecasts insufficient for managing batch variability. I investigated how uncertainty in the initial physiological state affects probabilistic ethylene predictions in dwarf tomato (Solanum lycopersicum ‘Micro-Tom’), focusing on the reliability of predicted uncertainty intervals rather than individual ripening dates. I evaluated a five-state mechanistic model on seven scored development curves through grouped cross-validation, withholding each of three laboratories, and compared it against a statistical growth-curve model based on SuperImposition by Translation And Rotation. Using Monte Carlo uncertainty propagation, I generated 400 predictive trajectories per series by sampling ripening-onset variability from training trajectories, temperature uncertainty for unreported experimental conditions and log-scale observation noise. I assessed predictive interval coverage, the proportion of centred observations captured by forecast intervals, alongside a centred continuous ranked probability score measuring agreement between predicted distributions and observations independently of overall ethylene level. Accounting for physiological variability improved coverage of nominal 90% predictive intervals from 61% to 83%, with one laboratory improving from 29% to 95%. This greater coverage was accompanied by an 11% reduction in the distributional error score, from 0.633 to 0.564, although the statistical growth-curve model achieved 0.457. To quantify the influence of initial-state estimation, I performed diagnostic fits using the observed ethylene peak day to adjust only the initial climacteric state. Unlike prospective forecasts, these fits deliberately incorporated observed peak timing. The adjustment reduced diagnostic error by 45%, from 0.937 to 0.518 at the middle assumed temperature. Even when simulated peak-day uncertainty had a standard deviation of two days, diagnostic log error was 0.59 versus 0.87 for the constant reference curve. These findings demonstrate the value of propagating uncertainty in fruit maturity into ethylene predictions, supporting decisions based on plausible ripening trajectories rather than a single deterministic forecast.

## Notes: limits and best set

How many to submit, and which

Limit: Model-IT 2027 sets no cap on the number of abstracts per person. Each abstract body must be at most 300 words in English, excluding the separate title and keyword fields, with no tables or figures and with abbreviations spelled out. The official ISHS ROSA author manual confirms the field-specific limit: https://ishs.org/app/uploads/2026/03/rosa_manual_authors.pdf The presenting author submits each one from their own ISHS account by 15 December 2026. Every accepted abstract must be presented in person, and each oral presentation needs a full paper by 31 July 2027. In practice the limit is what you can present and write up.

Recommended set: H (oral), A (oral), D (poster) and E (hybrid inference, poster or computational oral). Candidate 5 now reports the dataset and synthetic-data pipeline rather than the original three-cultivar synthesis. X3 is an additional probabilistic Micro-Tom study subject to verification of the remaining sensitivity analyses. X2 is a related structural model modification using some of the same Ailsa Craig data as A; submit separately only if the conference permits related contributions and the distinction is accepted.

Overlap review: The revised candidate 5 no longer recycles the synthesis headline results. E, candidate 5, X2 and X3 address computational inference, data engineering, structural model form and physiological-state uncertainty respectively. X2 still shares a model and some data with A, so its distinct analytical question does not make it an independent replication. Confirm conference guidance on related abstracts; do not reuse the same findings as independent studies.

All seven texts were drafted by AI (Claude) from the project's checked results and editorially revised by ChatGPT on 15 December 2026. Read, edit and own each one before submitting. Local source drafts: docs/model_it_2027_abstracts_DRAFT.md and docs/model_it_extra_candidates_DRAFT.md (Ailsa Craig branch).

Original pre-revision Google Docs backup (all eight tabs): https://docs.google.com/document/d/17NWsxp1xn464Yxd-vIgmdE2ZzSni1IgQefNL9LjE-ss/edit?usp=drivesdk

The original AI referee rankings apply to the pre-revision draft. Claude: please verify any new scientific wording against the latest repository evidence before submission. Conference-fit audit (15 December 2026): compared the seven abstracts with the preserved pre-revision draft, the repository's Model-IT framing research and referee/fact-check notes. Prioritised a clear horticultural problem, explicit method, experimental sample and benchmark, quantitative results, a distinct contribution and practical implication. Original rankings are not updated acceptance estimates; candidate 5 is a separate data-engineering study, not an accuracy study. Candidate 6 still shares some data with candidate 2. Source research: https://github.com/connor-cui/hass-avocado-ml-research/blob/ailsa-craig-tomato/research_notes/Abstract%20A%20strengthening%20paths/model_it_framing.md and https://github.com/connor-cui/hass-avocado-ml-research/blob/main/research_notes/Hass%20abstract%20novelty%20and%20repairs/model_it_abstract_framing.md

All seven texts were drafted by AI (Claude) from the project's checked results. Read, edit and own each one before submitting. Local copies: docs/model_it_2027_abstracts_DRAFT.md and docs/model_it_extra_candidates_DRAFT.md.

---

# Tab 1 after citations were added (15 Dec 2026)

Discovery of a critical temperature-dependent ethylene emission threshold in a mechanistic avocado ripening model

Rank 1 of 7 (AI referee). Likely verdict: Accept, oral. Preference: Oral (Day 3, Modelling for post-harvest management and quality). Words: 297 of 300 (revised; referee rank applies to previous draft).

Keywords: Persea americana, Arrhenius kinetics, cold storage, shelf life, model structure, temperature coefficient

Note: Drafted in the Hass session and checked by two AI reviews before this editorial revision. The emphasis is the newly identified ethylene-feedback transition and its practical relevance to cold-storage forecasting.

Abstract

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters fruit ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using my predefined statistical metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets, my forecasts outperformed temperature-independent predictions in only half. For Erickson and Yamashita (1964), my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit while the model predicted delays near 0 °C. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between ethylene production and diffusion, determining whether ethylene perturbations amplify, promoting ripening, or decay. This revealed greater temperature sensitivity of climacteric switching than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. With original parameters, feedback gain crosses unity at 3.9 °C, below which small ethylene perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) confirmed the importance of these activation energies, which accounted for approximately 99% of variance in log-scale ethylene feedback changes between 2 and 10 °C. To quantify the threshold’s effect during cold-chain storage, I simulated four weeks in ethylene-free air. Simulated internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing the threshold reverses the model’s ethylene response. This critical threshold discovery helps explain falsely predicted ripening delays after prolonged refrigeration, encouraging future model refinement to improve delivery forecasts and reduce food waste.

References (not part of the 300 words)

Erickson, L.C., and Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. Calif. Avocado Soc. Yearb. 48, 92–95.

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., and Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput. Phys. Commun. 181, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S.H. (2024). Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering (Chapman and Hall/CRC). https://doi.org/10.1201/9780429398490

---

# Tab 1 after the wording polish and new title (15 Dec 2026)

Discovery of a hidden thermal tipping point: dynamical systems analysis of autocatalytic ethylene feedback in a mechanistic avocado ripening model

Rank 1 of 7 (AI referee). Likely verdict: Accept, oral. Preference: Oral (Day 3, Modelling for post-harvest management and quality). Words: 299 of 300 (revised; referee rank applies to previous draft).

Keywords: Persea americana, Arrhenius kinetics, cold storage, shelf life, model structure, temperature coefficient

Note: Drafted in the Hass session and checked by two AI reviews before this editorial revision. The emphasis is the newly identified ethylene-feedback transition and its practical relevance to cold-storage forecasting.

Abstract

Accurate shelf-life forecasting underpins the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration, however, alters the ripening kinetics of climacteric fruit, complicating predictions of maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025, using predefined metrics to compare predicted and observed ripening times relative to a reference temperature. Across four ripening-temperature datasets, the model outperformed temperature-independent predictions in only two. For Erickson and Yamashita (1964), its mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit, whereas the model predicted delays near 0 °C. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene production and diffusion equations, linearised about the ethylene-free state. The resulting eigenvalue captures the balance between production and diffusion, determining whether small ethylene perturbations amplify, promoting ripening, or decay. Climacteric switching proved far more temperature-sensitive than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. Consequently, at the original parameter values, feedback gain crosses unity at 3.9 °C, a thermal tipping point below which perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) attributed approximately 99% of the variance in log-scale feedback changes between 2 and 10 °C to these activation energies. To quantify the consequences for cold-chain storage, I simulated four weeks in ethylene-free air. Internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, demonstrating how crossing the tipping point reverses the model’s ethylene response. This hidden tipping point helps explain falsely predicted ripening delays after prolonged refrigeration and offers a mechanistic target for refining models to improve delivery forecasts and reduce food waste.

References (not part of the 300 words)

Erickson, L.C., and Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. Calif. Avocado Soc. Yearb. 48, 92–95.

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., and Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput. Phys. Commun. 181, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S.H. (2024). Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering (Chapman and Hall/CRC). https://doi.org/10.1201/9780429398490

---

# Tab 1 reference list after the format check (15 Dec 2026)

ISHS style, hanging indent in the Doc.

Erickson, L.C., and Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. California Avocado Society Yearbook _48_, 92–95. https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. _136_, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., and Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput. Phys. Commun. _181_, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S.H. (2024). Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering, 3rd edn (Boca Raton, FL, USA: Chapman and Hall/CRC). https://doi.org/10.1201/9780429398490

---

# Tab 1 abstract, simpler wording restored and lightly raised (15 Dec 2026, current)

Discovery of a hidden thermal tipping point: dynamical systems analysis of autocatalytic ethylene feedback in a mechanistic avocado ripening model

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters fruit ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using my predefined statistical metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets, my forecasts outperformed temperature-independent predictions in only half. For Erickson and Yamashita (1964), my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit, whereas the model predicted delays near 0 °C. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between production and diffusion, determining whether small ethylene perturbations amplify, promoting ripening, or decay. This revealed that climacteric switching is substantially more temperature-sensitive than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. Consequently, with original parameters, feedback gain crosses unity at 3.9 °C, a tipping point below which perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) confirmed the importance of these activation energies, which accounted for approximately 99% of variance in log-scale ethylene feedback changes between 2 and 10 °C. To quantify the tipping point’s effect during cold-chain storage, I simulated four weeks in ethylene-free air. Simulated internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing this point reverses the model’s ethylene response. This discovery helps explain falsely predicted ripening delays after prolonged refrigeration, guiding future model refinement to improve delivery forecasts and reduce food waste.

---

# Tab 1 abstract, student edits plus word cuts (15 Dec 2026, current)

Discovery of a hidden thermal tipping point: dynamical systems analysis of autocatalytic ethylene feedback in a mechanistic avocado ripening model

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using predefined metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets, my forecasts outperformed temperature-independent predictions in only half. For Erickson and Yamashita (1964), my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit, whereas the model predicted delayed ripening. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between production and diffusion, determining whether small perturbations amplify, promoting ripening, or decay. This revealed that climacteric switching is more temperature-sensitive than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. Consequently, with original parameters, feedback gain crosses unity at 3.9 °C, a tipping point below which perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) confirmed the importance of these activation energies, which accounted for 99% of variance in log-scale ethylene feedback changes between 2 and 10 °C. To quantify the tipping point’s effect during storage, I simulated four weeks in ethylene-free air. Internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing this point reverses the model’s ethylene response. This discovery helps explain falsely predicted ripening delays after prolonged refrigeration, guiding model refinement to improve delivery forecasts and reduce food waste.

---

# Tab 1 abstract, student version restored, 299 words (15 Dec 2026, current)

Discovery of a hidden thermal tipping point: dynamical systems analysis of autocatalytic ethylene feedback in a mechanistic avocado ripening model

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters fruit ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using my predefined statistical metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets, my forecasts outperformed temperature-independent predictions in only half. For Erickson and Yamashita (1964), my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit, whereas the model always predicted delayed ripening. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between production and diffusion, determining whether small ethylene perturbations amplify, promoting ripening, or decay. This revealed that climacteric switching is substantially more temperature-sensitive than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. Consequently, with original parameters, feedback gain crosses unity at 3.9 °C, a tipping point below which perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) confirmed the importance of these activation energies, which accounted for 99% of variance in log-scale ethylene feedback changes when forecasting between 2 and 10 °C. To quantify the tipping point’s effect during cold-chain storage, I simulated four weeks in ethylene-free air. Simulated internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing this point reverses the model’s ethylene response. This discovery helps explain falsely predicted ripening delays after prolonged refrigeration, guiding future model refinement to improve delivery forecasts and reduce food waste.

---

# Tab 1 reference list in APA 7 (15 Dec 2026, current; ISHS version is further up)

Erickson, L. C., & Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. *California Avocado Society Yearbook*, *48*, 92–95. https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf

Gwanpua, S. G., Qian, Z., & East, A. R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. *Postharvest Biology and Technology*, *136*, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., & Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications*, *181*(2), 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S. H. (2024). *Nonlinear dynamics and chaos: With applications to physics, biology, chemistry, and engineering* (3rd ed.). Chapman and Hall/CRC. https://doi.org/10.1201/9780429398490

---

# Tab 1 title (15 Dec 2026, current)

Discovery of a hidden thermal tipping point in autocatalytic ethylene feedback within a mechanistic avocado ripening model

---

# Tab 1 reference list back in ISHS style (15 Dec 2026, current)

Literature cited (not part of the 300 words)

Erickson, L.C., and Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. California Avocado Society Yearbook *48*, 92–95. https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. *136*, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., and Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput. Phys. Commun. *181*, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S.H. (2024). Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering, 3rd edn (Boca Raton, FL, USA: Chapman and Hall/CRC). https://doi.org/10.1201/9780429398490

---

# Tab 2 after the edit in the style of abstract 1 (15 Dec 2026, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but calibrating separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting a model from one fruit to another, yet I found no previous study testing a transferred mechanistic fruit-ethylene model on laboratories excluded from its training data. I investigated whether the ‘Hass’ avocado model of Gwanpua et al. (2018) could forecast ethylene dynamics in ‘Ailsa Craig’ tomato (Solanum lycopersicum). I retained the avocado activation energies, which control temperature sensitivity, and refitted three shared kinetic parameters using nine experimental curves from four laboratories at 20 and 25 °C. To evaluate generalisation, I used leave-one-laboratory-out cross-validation (Roberts et al., 2017), withholding one laboratory at a time. I then fixed the model, four reference methods and evaluation criteria before testing once on four withheld curves from two independent laboratory groups. Forecasts used only initial ripeness and assumed temperature, while reference methods included a constant forecast and statistical average curves. I compared curve shapes using centred log-ethylene root-mean-square error, selected after cross-validation but before testing. During cross-validation, the model scored 0.58, slightly behind the strongest reference method at 0.53. On the test laboratories, however, the model outperformed all four reference methods, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These errors were 49% and 67% lower than those of the strongest cross-validation method, suggesting that the avocado mechanism captured tomato ethylene curve shapes beyond its training laboratories. Exploratory analysis showed the advantage over this method persisted across all assumed temperatures from 19 to 25 °C. Mathematical analysis revealed that rapid ethylene diffusion, as assumed for tomato, produces symmetrical forecast peaks, identifying a target for model refinement. These findings suggest that transferring biological feedback mechanisms can enable cross-species ethylene forecasting without complete recalibration, supporting reusable models for transport scheduling.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. *136*, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography *40*, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 3 after the edit in the style of abstract 1 (15 Dec 2026, current)

Profile likelihood and threshold-driven parameter identifiability for simulation-guided experimental design in tomato ethylene kinetics

Rank 3 of 7 (AI referee). Likely verdict: Accept, poster. Preference: Poster. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, Momotaro, activation energy, Arrhenius kinetics, harvest maturity, uncertainty quantification

Note: From the Momotaro session, after two fact-checks and a referee review before this editorial revision. Claude should confirm the exact profile interval interpretation and parameter-bound wording. Do not submit together with X1.

Abstract

Forecasting how quickly tomatoes ripen at different temperatures requires a reliable activation energy, which determines how strongly temperature controls the onset of rapid ethylene production. However, whether data can identify values transferred between fruits is rarely checked. I investigated whether sparse ethylene measurements can identify this parameter and which experiments would estimate it better. I adapted the avocado ethylene model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum) using eight curves (154 observations) from one laboratory at 15, 20 and 25 °C. I applied profile likelihood analysis (Raue et al., 2009), which varies activation energy while refitting the remaining parameters to find values supported by the data. The estimate reached the lowest value allowed in my search, 20 kJ mol⁻¹, with a range reaching 24 kJ mol⁻¹. Because this range had no reliable lower limit, my predefined protocol retained the avocado value of 59 kJ mol⁻¹. I traced the low estimate to a single harvest lot whose ethylene peaked on days seven, seven and six at the three temperatures, revealing little temperature effect on timing. With the avocado value, the model predicted withheld curve shapes more accurately than a statistical curve at 15 and 20 °C, but with threefold higher error at 25 °C and higher error in one of two cross-experiment comparisons. To find informative designs, I simulated experiments assuming log-scale residual noise of 0.15, below the fitted 0.64. At the assumed maturity, activation energies above 62 kJ mol⁻¹ prevented ripening onset at 15 °C, widening uncertainty intervals up to fourfold. Beyond this threshold, colder measurements did not improve precision, whereas adding three riper lots split across 17.5, 20 and 25 °C more than halved expected uncertainty. This suggests harvest maturity, not only temperature range, determines how informative an experiment is, guiding experiments toward better ripening forecasts.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. *136*, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Raue, A., Kreutz, C., Maiwald, T., Bachmann, J., Schilling, M., Klingmüller, U., and Timmer, J. (2009). Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. Bioinformatics *25*, 1923–1929. https://doi.org/10.1093/bioinformatics/btp358

---

# Tab 2 with deeper methods (2026-12-15 03:10 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but calibrating separate kinetic models for every cultivar demands substantial data. Mechanistic transfer learning, which adapts biological equations across species, could overcome this barrier, yet I found no previous study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the nonlinear ethylene-feedback model of Gwanpua et al. (2018) from ‘Hass’ avocado to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled differential equations describe autocatalytic production, in which ethylene activates a climacteric switch that accelerates its own synthesis, counterbalanced by diffusion. I preserved the avocado Arrhenius activation energies, which govern temperature sensitivity, and re-estimated three parameters controlling production, switching and saturation from nine curves across four laboratories using penalised maximum likelihood with multi-start optimisation. To evaluate out-of-sample generalisation, I applied leave-one-laboratory-out cross-validation (Roberts et al., 2017). I then froze the model and conducted one external test on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. Benchmarks comprised a constant forecast, kernel regression, functional averaging and an empirical curve. During cross-validation, the model’s centred log-ethylene root-mean-square error, a curve-shape metric selected afterwards but before testing, was 0.58, narrowly behind the strongest benchmark at 0.53. On external laboratories, however, it outperformed all four benchmarks, achieving errors of 0.49 and 0.29 versus 0.63 to 0.96. These represent 49% and 67% reductions relative to the strongest cross-validation benchmark, suggesting that avocado feedback kinetics capture tomato curve shapes beyond training laboratories. Exploratory sensitivity analysis showed the advantage over this benchmark persisted across all 28,561 assumed-temperature combinations from 19 to 25 °C. Analysing the equations revealed that rapid diffusion, as assumed for tomato, produces symmetrical peaks, pinpointing a target for refinement. These findings position biological feedback as a transferable foundation for cross-species ethylene forecasting, advancing reusable, data-efficient models for postharvest logistics.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2 simplified, Doc comments answered (2026-12-15 03:12 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting a model from one fruit to another, yet I found no previous study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its differential equations describe an autocatalytic feedback loop, in which ethylene activates a climacteric switch that produces more ethylene while diffusion removes it. I kept the avocado activation energies, which control temperature sensitivity, because training data at only 20 and 25 °C could not re-estimate them reliably. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood. To evaluate generalisation, I used grouped k-fold cross-validation (Roberts et al., 2017), withholding one laboratory per fold. I then fixed the model and tested it once on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four simpler benchmarks, including a constant forecast. During cross-validation, the model’s error was 0.58, slightly behind the best benchmark at 0.53. On independent laboratories, however, it outperformed all four benchmarks, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These errors were 49% and 67% below the best cross-validation benchmark, suggesting avocado feedback kinetics captured tomato curve shapes beyond training laboratories. Because test temperatures were unreported, I repeated this comparison across 28,561 temperature combinations, and the advantage always persisted. A quasi-steady-state approximation, which assumes rapid diffusion, revealed that the model produces symmetrical peaks, identifying a target for improvement. Cross-species transfer could therefore reduce experimental costs, improve modelling efficiency and give distributors greater access to transport forecasts.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2 with the student's edits and a Sobol sentence (2026-12-15 03:16 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no previous study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its differential equations describe an autocatalytic feedback loop, in which ethylene activates a climacteric switch that accelerates its production while diffusion removes it. I kept the avocado activation energies, which control temperature sensitivity, because training data at only 20 and 25 °C couldn’t re-estimate them reliably. Sobol analysis showed they influenced forecasts less than temperature or diffusion. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood. To evaluate generalisation, I used grouped k-fold cross-validation (Roberts et al., 2017), withholding one laboratory per fold. I then fixed the model and tested it once on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four simpler benchmarks. During cross-validation, the model’s error was 0.58, slightly behind the best benchmark at 0.53. On independent laboratories, however, it outperformed all four, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These errors were 49% and 67% below the best cross-validation benchmark, suggesting avocado feedback kinetics captured tomato curve shapes beyond training laboratories. Because test temperatures were unreported, I repeated this comparison across 28,561 temperature combinations, and the advantage always persisted. A quasi-steady-state approximation, which assumes rapid diffusion, revealed that the model produces symmetrical peaks, identifying a target for improvement. Cross-species transfer could reduce experimental costs, improve modelling efficiency and give distributors greater access to transport forecasts.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

Evidence: `results/ailsa_craig_fit/gsa_sobol_x4_v2_indices.csv` (total indices: switch energy 0.02-0.15, diffusion energy 0.00-0.07, temperature 0.42-0.56, diffusion rate 0.61-0.90; other parameters held at the fit). Freeing the switch energy raised the development shape error from 0.581 to 0.705 (4-lab, `lolo_qss_k15_ea_lw_x4`).

---

# Tab 2 with the equation detail (2026-12-15 03:22 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no previous study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its two coupled nonlinear ordinary differential equations describe an autocatalytic loop, in which ethylene activates a logistic climacteric switch through Michaelis–Menten-type kinetics, accelerating its production while first-order diffusion removes it. I kept the avocado Arrhenius activation energies, which control temperature sensitivity, because training data at only 20 and 25 °C couldn’t re-estimate them reliably. Sobol analysis showed they influenced forecasts less than temperature or diffusion. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood. To evaluate generalisation, I used grouped k-fold cross-validation (Roberts et al., 2017), withholding one laboratory per fold. I then fixed the model and tested it once on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four simpler benchmarks. In cross-validation, the model’s error was 0.58, slightly behind the best benchmark at 0.53. On independent laboratories, however, it outperformed all four, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These were 49% and 67% below the best cross-validation benchmark, suggesting avocado feedback kinetics captured tomato curve shapes beyond training laboratories. Test temperatures were unreported, but this advantage persisted across all 28,561 combinations tested. A quasi-steady-state approximation, which assumes rapid diffusion, revealed that the model produces symmetrical peaks, a target for improvement. Cross-species transfer could reduce experimental costs, improve modelling efficiency and widen distributors’ access to transport forecasts.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2 with method terms and the student's food-waste ending (2026-12-15 03:25 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no previous study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its two coupled nonlinear ordinary differential equations describe an autocatalytic loop, in which ethylene activates a logistic climacteric switch through Michaelis–Menten-type kinetics, accelerating its production while first-order diffusion removes it. I kept the avocado Arrhenius activation energies, which control temperature sensitivity, because data at 20 and 25 °C couldn’t re-estimate them reliably. Global Sobol sensitivity analysis showed they influenced forecasts less than temperature or diffusion. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood with multi-start optimisation to avoid local optima. Grouped k-fold cross-validation (Roberts et al., 2017) measured generalisation by withholding one laboratory per fold. After freezing the model, I ran one zero-shot external validation on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. In cross-validation, the model’s error was 0.58, slightly behind the best benchmark at 0.53. On independent laboratories, it outperformed all four, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These were 49% and 67% below the best cross-validation benchmark, suggesting avocado feedback kinetics captured tomato curve shapes beyond training laboratories. This advantage persisted across all 28,561 assumed test-temperature combinations. A quasi-steady-state approximation assuming rapid diffusion revealed symmetrical forecast peaks, a target for improvement. Cross-species transfer could reduce experimental costs, improve modelling efficiency and widen access to transport forecasts, helping reduce global food waste.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2, benchmark and constant-energy comments answered (2026-12-15 03:28 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar requires substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled nonlinear ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics, accelerating ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant. Global Sobol sensitivity analysis supported this, showing they influenced forecasts less than temperature or diffusion. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood with multi-start optimisation to avoid local abnormalities. Grouped k-fold cross-validation (Roberts et al., 2017) measured generalisation by withholding one laboratory per fold. After freezing the model, I ran one zero-shot external validation on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks, simpler forecasts ranging from constant values to statistical curves, for a comprehensive comparison. In cross-validation, the model scored 0.58, slightly behind the best benchmark at 0.53. On independent laboratories, it outperformed all four, with errors of 0.49 and 0.29 versus 0.63 to 0.96. These were 49% and 67% below the best cross-validation benchmark, suggesting avocado feedback kinetics captured tomato curve shapes beyond training laboratories. This advantage persisted across all 28,561 assumed test-temperature combinations. A quasi-steady-state approximation assuming rapid diffusion revealed symmetrical forecast peaks, a target for improvement. Cross-species transfer could reduce experimental costs, improve modelling efficiency and widen access to transport forecasts, helping reduce global food waste.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

Note: the energies were fixed before test A (12-06); the Sobol analysis (12-07) supports that choice but was not the reason for it. It varied the switch and diffusion energies only; the production energy is 0 as in the paper.

---

# Tab 2, four more comments answered (2026-12-15 03:36 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled nonlinear ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics, accelerating ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant. Sobol sensitivity analysis supported this, showing they influenced forecasts less than temperature or diffusion. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood with multi-start optimisation to avoid poor fits. To test generalisation, I used grouped k-fold cross-validation (Roberts et al., 2017), withholding one laboratory each time. I then tested the frozen model once on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts, ranging from constant values to statistical curves, serve as reference points. In cross-validation, the model scored 0.58, slightly behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado feedback loop describes tomato ethylene. To ensure consistency, I ran over 28,000 assumed test-temperature combinations, and the model beat this benchmark every time. Cross-species transfer could reduce experimental costs, improve modelling efficiency and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

Note: the symmetrical-peak result was removed by the student. The temperature claim holds against the best cross-validation benchmark (functional mean), not against the kernel mean curve in every combination.

---

# Tab 2, student's rewording plus the "lucky fits" comment (2026-12-15 03:43 EST, current; over 300 words, student will trim)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. To test this approach, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while a separate diffusion factor reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed that they influenced forecasts less than other parameters. I then refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which together help avoid unrealistic or lucky fits. To test generalisation, I used grouped k-fold cross-validation (Roberts et al., 2017), withholding one laboratory each time. I then tested the frozen model once on four curves from two independent laboratory groups, using only initial ripeness and assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse performance, against four benchmarks. These simpler benchmarks/forecasts simply serve as reference points to compare against. In cross-validation, the model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. To ensure consistency, I ran over 28,000 assumed test-temperature combinations, and the model beat the benchmarks every time. Cross-species transfer could reduce experimental costs, improve modelling efficiency and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

Open accuracy points raised with the student: "beat the benchmarks every time" (three benchmarks were checked: true for the functional mean and naive, 92% of combinations for the kernel mean; the template was not checked), "because Sobol" (analysis came after the choice), "accurately describes".

---

# Tab 2, testing sentences in plainer words (2026-12-15 03:46 EST, current; over 300 words, student will trim)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. To test this approach, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while a separate diffusion factor reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed that they influenced forecasts less than other parameters. I then refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which together help avoid unrealistic/lucky fits. To check the model on data it had not trained on, I used k-fold cross-validation (Roberts et al., 2017), hiding one laboratory each time. I then tested the finished model once on four curves from two new laboratory groups, giving it only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse performance, against four benchmarks. These simpler benchmarks/forecasts simply serve as reference points to compare against. In cross-validation, the model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. To ensure consistency, I ran over 28,000 assumed test-temperature combinations, and the model beat the benchmarks every time. Cross-species transfer could reduce experimental costs, improve modelling efficiency and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2, 17 filler words cut (2026-12-15 03:50 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which together help avoid unrealistic/lucky fits. To check the model on data it had not trained on, I used k-fold cross-validation then tested the finished model once on four curves from two new laboratory groups, giving it only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts serve as reference points. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. I ran over 28,000 assumed test-temperature combinations, and the model beat the benchmarks every time. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Roberts, D.R., Bahn, V., Ciuti, S., Boyce, M.S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J.J., Schröder, B., Thuiller, W., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913–929. https://doi.org/10.1111/ecog.02881

---

# Tab 2, testing sentence clarified and Roberts reference removed (2026-12-15 03:56 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic/lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts serve as reference points. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. I then ran over 28,000 assumed test-temperature combinations, and the model beat the benchmarks every time, suggesting that the transfer-learning approach works. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

---

# Tab 2, temperature claim corrected (2026-12-15 03:57 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic/lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts serve as reference points. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. I then stress-tested the model across more than 28,000 assumed temperature combinations, and it beat the best cross-validation benchmark every single time, suggesting that the transfer-learning approach is robust to temperature uncertainty. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Evidence: `results/ailsa_craig_testA/posthoc/sensitivity_temperature_combos_x4.csv`, cold vs functional mean: share 1.0, and 1.0 by more than 10 %, in both clusters (28,561 combinations, post hoc).

---

# Tabs 1-3 after the grammar pass (2026-12-15 03:59 EST, current)

## Tab 1

Discovery of a hidden thermal tipping point in autocatalytic ethylene feedback within a mechanistic avocado ripening model

Rank 1 of 7 (AI referee). Likely verdict: Accept, oral. Preference: Oral (Day 3, Modelling for post-harvest management and quality). Words: 299 of 300 (revised; referee rank applies to previous draft).

Keywords: Persea americana, Arrhenius kinetics, cold storage, shelf life, model structure, temperature coefficient

Note: Drafted in the Hass session and checked by two AI reviews before this editorial revision. The emphasis is the newly identified ethylene-feedback transition and its practical relevance to cold-storage forecasting.

Abstract

Accurate shelf-life forecasting is central to the cold chain, which preserves fruit through refrigerated storage and transport. Refrigeration alters fruit ripening kinetics, complicating predictions of climacteric fruit maturity. I evaluated the nonlinear ethylene-feedback model of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana) against independent experiments spanning 1964 to 2025 using my predefined statistical metrics comparing predicted and experimental ripening-time ratios relative to reference-temperature ripening times. Across four ripening-temperature datasets, my forecasts outperformed temperature-independent predictions in only half. For Erickson and Yamashita (1964), my mean absolute log error was 80% lower than the temperature-independent baseline (0.077 versus 0.387). However, longer storage at cooler temperatures accelerated subsequent ripening in real fruit, whereas the model always predicted delayed ripening. To explain this discrepancy, I applied Jacobian-based linear stability analysis (Strogatz, 2024) to the ethylene-production and diffusion equations with no internal ethylene. The resulting eigenvalue quantifies the balance between production and diffusion, determining whether small ethylene perturbations amplify, promoting ripening, or decay. This revealed that climacteric switching is substantially more temperature-sensitive than diffusion, with Arrhenius activation energies of 59 and 19 kJ mol⁻¹, respectively. Consequently, with the original parameters, feedback gain crosses unity at 3.9 °C, a tipping point below which perturbations decay. Sobol sensitivity analysis (Saltelli et al., 2010) confirmed the importance of these activation energies, which accounted for 99% of variance in log-scale ethylene feedback changes when forecasting between 2 and 10 °C. To quantify the tipping point’s effect during cold-chain storage, I simulated four weeks in ethylene-free air. Simulated internal ethylene fell by over 90% below 2.7 °C but rose by over 900% above 5.0 °C, illustrating how crossing this point reverses the model’s ethylene response. This discovery helps explain falsely predicted ripening delays after prolonged refrigeration, guiding future model refinement to improve delivery forecasts and reduce food waste.

Literature cited (not part of the 300 words)

Erickson, L.C., and Yamashita, T. (1964). Effect of temperature on the ripening of Hass avocados. California Avocado Society Yearbook 48, 92–95. https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., and Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput. Phys. Commun. 181, 259–270. https://doi.org/10.1016/j.cpc.2009.09.018

Strogatz, S.H. (2024). Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering, 3rd edn (Boca Raton, FL, USA: Chapman and Hall/CRC). https://doi.org/10.1201/9780429398490

## Tab 2

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic or lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts serve as reference points. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model accurately describes tomato ethylene dynamics. I then stress-tested the model across over 28,000 assumed temperature combinations, and it beat the best cross-validation benchmark every single time, suggesting the transfer-learning approach is robust to temperature uncertainty. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

## Tab 3

Profile likelihood and threshold-driven parameter identifiability for simulation-guided experimental design in tomato ethylene kinetics

Rank 3 of 7 (AI referee). Likely verdict: Accept, poster. Preference: Poster. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, Momotaro, activation energy, Arrhenius kinetics, harvest maturity, uncertainty quantification

Note: From the Momotaro session, after two fact-checks and a referee review before this editorial revision. Claude should confirm the exact profile interval interpretation and parameter-bound wording. Do not submit together with X1.

Abstract

Forecasting how quickly tomatoes ripen at different temperatures requires a reliable activation energy, which determines how strongly temperature controls the onset of rapid ethylene production. However, whether data can identify values transferred between fruits is rarely checked. I investigated whether sparse ethylene measurements can identify this parameter and which experiments would estimate it better. I adapted the avocado ethylene model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum) using eight curves (154 observations) from one laboratory at 15, 20 and 25 °C. I applied profile likelihood analysis (Raue et al., 2009), which varies activation energy while refitting the remaining parameters to find values supported by the data. The estimate reached the lowest value allowed in my search, 20 kJ mol⁻¹, with a range reaching 24 kJ mol⁻¹. Because this range had no reliable lower limit, my predefined protocol retained the avocado value of 59 kJ mol⁻¹. I traced the low estimate to a single harvest lot whose ethylene peaked on days seven, seven and six at the three temperatures, revealing little temperature effect on timing. With the avocado value, the model predicted withheld curve shapes more accurately than a statistical curve at 15 and 20 °C, but with threefold higher error at 25 °C and higher error in one of two cross-experiment comparisons. To find informative designs, I simulated experiments assuming log-scale residual noise of 0.15, below the fitted 0.64. At the assumed maturity, activation energies above 62 kJ mol⁻¹ prevented ripening onset at 15 °C, widening uncertainty intervals up to fourfold. Beyond this threshold, colder measurements did not improve precision, whereas adding three riper lots split across 17.5, 20 and 25 °C more than halved expected uncertainty. This suggests harvest maturity, not only temperature range, determines how informative an experiment is, guiding experiments toward better ripening forecasts.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

Raue, A., Kreutz, C., Maiwald, T., Bachmann, J., Schilling, M., Klingmüller, U., and Timmer, J. (2009). Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. Bioinformatics 25, 1923–1929. https://doi.org/10.1093/bioinformatics/btp358

---

# Tab 2, condensed to 300 (2026-12-15 04:02 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other model parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic or lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four benchmarks. These simpler forecasts serve as reference points. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model can describe tomato ethylene dynamics. I stress-tested the model across over 28,000 assumed temperature combinations, and it beat the best cross-validation benchmark every single time, suggesting the transfer-learning approach is robust to temperature uncertainty. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

---

# Tab 2, 300 by the counter that splits decimals (2026-12-15 04:04 EST, current)

Mechanistic cross-species transfer learning for out-of-sample forecasting of climacteric ethylene dynamics in tomato

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, in which ethylene activates a climacteric switch through Michaelis–Menten-type kinetics. This switch accelerates ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other model parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic or lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four simpler benchmarks. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark, suggesting the avocado model can describe tomato ethylene dynamics. I stress-tested the model across over 28,000 assumed temperature combinations, and it beat the best cross-validation benchmark every time, suggesting the transfer-learning approach is robust to temperature uncertainty. Cross-species transfer could reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

---

# Tab 2, new title and student edits (2026-12-15 04:13 EST, current)

Crossing the species barrier from avocado to tomato with mechanistic transfer learning for forecasting autocatalytic ethylene dynamics

Rank 2 of 7 (AI referee). Likely verdict: Accept, oral likely (poster fallback). Preference: Oral. Words: 300 of 300 (revised; referee rank applies to previous draft).

Keywords: Solanum lycopersicum, grouped cross-validation, kinetic parameters, external evaluation, biological feedback, forecast skill

Note: Fact-checked and refereed before this editorial revision. The independent test consists of four curves from two laboratory groups, with the shape metric chosen after development. Do not submit together with X1 or X2. Claude should verify the final novelty wording and preferred benchmark terminology.

Abstract

Ripening forecasts help distributors schedule fruit transport, but building separate models for every cultivar demands substantial data. Transfer learning could reduce this burden by adapting models between fruits, yet I found no study testing a cross-species mechanistic ethylene model on laboratories excluded from training. To test this approach, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Its coupled ordinary differential equations describe an autocatalytic system, where ethylene activates the climacteric switch through Michaelis–Menten-type kinetics, accelerating ethylene production while diffusion reduces it. I held both avocado Arrhenius activation energies, which control temperature sensitivity, constant because Sobol sensitivity analysis showed they influenced forecasts less than other model parameters. I refitted three kinetic parameters to nine curves from four laboratories using penalised maximum likelihood and multi-start optimisation, which help avoid unrealistic or lucky fits. I used k-fold cross-validation across the training laboratories, then ran one final test on four curves from two new laboratory groups, giving the model only starting ripeness and an assumed temperature. I scored curve shapes using centred log-ethylene root-mean-square error, where higher means worse, against four simpler benchmarks. In cross-validation, my model scored 0.58, barely behind the best benchmark at 0.53. However, it scored 0.49 on one independent group and 0.29 on the other, while benchmarks scored 0.63 to 0.96. Its errors were 49% and 67% below the best cross-validation benchmark. I then stress-tested the model across 28,561 different assumed temperature combinations, and it beat the best cross-validation benchmark every time, suggesting the transfer-learning approach is robust to temperature uncertainty and can describe tomato ethylene dynamics. Cross-species transfer could substantially reduce experimental costs, improve modelling efficiency, and bring ripening forecasts to climacteric fruits worldwide, helping cut global food waste and strengthen food security.

Literature cited (not part of the 300 words)

Gwanpua, S.G., Qian, Z., and East, A.R. (2018). Modelling ethylene regulated changes in ‘Hass’ avocado quality. Postharvest Biol. Technol. 136, 12–22. https://doi.org/10.1016/j.postharvbio.2017.10.002

---

# Tab 2, bolder title (2026-12-15 04:14 EST, current; body unchanged)

Breaking the species barrier in ethylene forecasting through mechanistic transfer learning of autocatalytic ripening dynamics from avocado to tomato

---

# Tab 2, final check (2026-12-15 04:16 EST, current; body as in "new title and student edits")

Title: Breaking the species barrier in ethylene modelling through mechanistic transfer learning of autocatalytic ripening dynamics from avocado to tomato

All scores rechecked against cluster_scores.csv, the 4-lab LOLO shape scores and sensitivity_temperature_combos_x4.csv. Open point, kept by the student: the Sobol sentence gives the analysis as the reason the energies were held constant.

---

# Tab 3, style rewrite (2026-12-15 04:28 EST, current)

Uncovering a hidden ripening threshold that limits parameter identifiability in a mechanistic tomato ethylene model transferred from avocado

Forecasting when tomatoes ripen helps distributors deliver fruit before it spoils. These forecasts depend on activation energy, which describes how strongly temperature controls the rapid ethylene production driving ripening. However, models often borrow this value from other fruits, and whether real data support it is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum) using eight ethylene curves from one laboratory at 15, 20 and 25 °C. I applied profile likelihood analysis (Raue et al., 2009), which refits the model at many activation energies to find which ones the data support. Surprisingly, the estimate fell to 20 kJ mol⁻¹, the lowest value my search allowed, so my predefined protocol retained avocado’s 59. I traced this low estimate to one harvest lot whose ethylene peaked almost simultaneously at all three temperatures, and simulations later showed the method could underestimate a known value. In cross-validation, hiding one temperature at a time, the model predicted curve shapes better than a statistical benchmark at 15 and 20 °C, but had triple the error at 25 °C and lost one of two cross-experiment tests. To find better experiments, I simulated new ones with less noise than the real data, revealing a hidden threshold. At the assumed harvest maturity, activation energies above 62 kJ mol⁻¹, barely above the avocado value, stopped simulated fruit from ripening at 15 °C, widening uncertainty up to fourfold. Beyond this threshold, colder experiments added no precision, whereas three riper harvest lots split across 17.5, 20 and 25 °C more than halved expected uncertainty. This suggests harvest maturity, not only temperature, determines how informative experiments are. Designing experiments around this threshold could make ripening forecasts more reliable, helping growers deliver fresher tomatoes and cut global food waste.

---

# Tab 4, style rewrite (2026-12-15 04:28 EST, current)

100,000-fold acceleration of Bayesian inference through hybrid neural-mechanistic modelling of avocado ripening

Distributors need to judge avocado ripeness in real time, but fitting a detailed ripening model to each new batch can take a quarter of an hour. Neural networks are much faster, yet they can overlook the biology behind ripening. To combine both strengths, I built a hybrid machine-learning framework for ‘Hass’ avocado (Persea americana) around the differential equations of Gwanpua et al. (2018). First, I trained a neural network on simulated ethylene measurements to perform Bayesian inference, which finds the full range of plausible ripening parameters rather than a single guess. This technique, amortised neural posterior estimation, completes the slow computation once during training, making each new batch almost instant. After checking its calibration on 1,000 unseen simulations, I compared it with Markov chain Monte Carlo sampling, the slower standard method. My network took eight milliseconds instead of 14 to 17 minutes, making it approximately 100,000 times faster, and closely matched five of eight batches with reliable longer-run references. Next, I added a neural term to the model’s firmness equation, letting it learn how quickly fruit softens while keeping its biological structure. In cross-validation on 300 fruit, whose firmness was measured through laser-detected vibrations, its error was 80.4 Hz. This was 14 to 24% below the mechanistic models and close to a purely data-driven Gaussian process at 78.8 Hz. However, error rose to 226.7 Hz on an ethylene treatment excluded from training, and the original parameters forecast better in an independent study, making transfer between studies the next challenge. These results suggest that hybrid models can be fast, accurate and biologically interpretable within the conditions they learn from. This could bring real-time ripeness forecasts to packhouses and supermarkets, helping deliver better avocados and cut global food waste.

---

# Tab 5, style rewrite (2026-12-15 04:28 EST, current)

Unlocking scattered ethylene data for postharvest machine learning through provenance tracking and leakage-controlled synthetic augmentation

Machine learning could predict when fruit will ripen, but it is only as good as the data it learns from. Ethylene measurements are scattered across studies that use different units, maturity labels and storage conditions. Combining them carelessly can mix incompatible quantities or cause data leakage, where test data slips into training and makes a model look more accurate than it is. To solve this, I built a provenance-aware data framework, meaning every measurement keeps a record of where it came from and how it was collected. I reconciled 536 observations from 22 source groups, separating ethylene emission rates from gas concentrations and photographic colour from instrument readings. Missing temperatures and times stayed marked as missing rather than being guessed. I then graded how safely each observation could be used. Surprisingly, only 39 qualified for the main modelling tasks, 27 from tomato (Solanum lycopersicum) and 12 from ‘Hass’ avocado (Persea americana), showing how scarce model-ready ethylene data can be. Another 109 unresolved records were kept for traceability but excluded. To supplement the eligible measurements, I used multiplicative Gaussian augmentation, which creates synthetic samples by adding small random noise to measured ethylene values. Each synthetic sample stays linked to its original measurement, and I split the data by publication, so copies of test data cannot enter training. The pipeline generated 10,000 reproducible samples, which help test a model’s robustness but do not replace new experiments. Automated checks rejected altered values, wrong units and leakage, all 44 software tests passed, and all 65 unit conversions matched independent recalculations. This framework turns scattered measurements into a traceable foundation for postharvest machine learning. It could help researchers worldwide combine their experiments, build more trustworthy ripening forecasts and ultimately cut global food waste.

---

# Tab 6, style rewrite (2026-12-15 04:28 EST, current)

Breaking mathematical symmetry in an autocatalytic ethylene model to capture the rapid rise and slow decline of tomato ripening

As tomatoes ripen, their ethylene production surges quickly and then fades slowly. Models must capture this pattern to predict how fruit moves between ripeness stages. However, I found that the avocado model of Gwanpua et al. (2018) cannot draw this shape when transferred to ‘Ailsa Craig’ tomato (Solanum lycopersicum). I analysed its autocatalytic equations, in which ethylene triggers more ethylene. Under the rapid gas escape assumed for tomato, they produce symmetric peaks that fall as fast as they rise, whereas observed peaks rose about three times faster than they fell. To fix this, I compared several nonlinear production functions and selected the best-fitting one, a state-dependent power term. It lets the fruit’s capacity to produce ethylene grow during ripening instead of staying fixed. I then fitted both versions to curves from six laboratories, two of them previously used for testing, and adjusted each curve’s timing and height so that mainly shape errors remained. My modification cut this structural error by 32%, from 0.379 to 0.257, and by 29% in the four original development laboratories alone. To explore whether a better shape also improves prediction, I gave both versions two early ethylene measurements and forecast the rest. My version reduced error by 29%, from 0.988 to 0.703, and won in all five laboratories compared. However, those early measurements helped in only one laboratory, and without them my version showed no advantage, suggesting that pinpointing when ripening begins is the next challenge. These results show that one interpretable change can correct a built-in limitation of ripening models. More realistic ethylene curves could eventually help growers and distributors time harvests, shipping and sales, delivering fresher tomatoes and cutting global food waste.

---

# Tab 7, style rewrite (2026-12-15 04:28 EST, current)

Forecasting unpredictable ripening through Monte Carlo propagation of hidden maturity uncertainty in ‘Micro-Tom’ tomato ethylene dynamics

Two tomatoes can share the same maturity label at harvest yet start ripening days apart. A forecast that promises one exact date can therefore mislead growers and distributors. Like a weather forecast, a ripening model should instead give a reliable range of outcomes. To test this, I transferred the ‘Hass’ avocado ethylene model of Gwanpua et al. (2018) to dwarf tomato (Solanum lycopersicum ‘Micro-Tom’) and evaluated seven curves using grouped cross-validation, hiding one of three laboratories each time. I then applied Monte Carlo simulation, which runs the model many times with randomly varied inputs. Each forecast combined 400 runs that varied when ripening began, unreported temperatures and measurement noise. Because I focused on curve shape, I removed differences in overall ethylene level before scoring. A reliable 90% range should contain about 90% of observations, but when I ignored uncertainty in ripening onset, the model’s range captured only 61%. Including it raised this to 83%. It also cut the continuous ranked probability score, which measures error across the whole forecast, by 11%, from 0.633 to 0.564, although two simpler curves still scored better, the best at 0.457. To explore whether onset was the weak point, I gave the model the observed peak day and adjusted only its starting ripeness. Error fell by 45%, from 0.937 to 0.518, without changing any ripening rates. Even when that peak day was typically off by two days, error was 0.59, compared with 0.87 for a constant forecast. This suggests that hidden differences in maturity are a major source of forecast error, making maturity measurements at harvest especially valuable. Forecasting a realistic range instead of one date could help growers and distributors plan for uncertainty, ship fruit at the right time and cut global food waste.

Sources checked for the tab 3-7 rewrites: tab 3, origin/claude/momotaro-054e9b; tab 4, docs/model_it_2027_abstracts_DRAFT.md (E and the
10-barrel reference repair) and model/hass_direct_ml/README.md on main; tab 5, results/dataset_audit/20261029_final/REPORT.md on main;
tab 6, docs/ailsa_craig_error_budget_RESULTS_20261213.md; tab 7, phase7_dev_results.md on origin/claude/micro-tom-f6191f.
Tabs 6 and 7 are exploratory development results. (AI-written, Claude)

---

# Tab 3, simulation clause removed (2026-12-15 04:51 EST, current)

Uncovering a hidden ripening threshold that limits parameter identifiability in a mechanistic tomato ethylene model transferred from avocado

Forecasting when tomatoes ripen helps distributors deliver fruit before it spoils. These forecasts depend on activation energy, which describes how strongly temperature controls the rapid ethylene production driving ripening. However, models often borrow this value from other fruits, and whether real data support it is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum) using eight ethylene curves from one laboratory at 15, 20 and 25 °C. I applied profile likelihood analysis (Raue et al., 2009), which refits the model at many activation energies to find which ones the data support. Surprisingly, the estimate fell to 20 kJ mol⁻¹, the lowest value my search allowed, so my predefined protocol retained avocado’s 59. I traced this low estimate to one harvest lot whose ethylene peaked almost simultaneously at all three temperatures. In cross-validation, hiding one temperature at a time, the model predicted curve shapes better than a statistical benchmark at 15 and 20 °C, but had triple the error at 25 °C and lost one of two cross-experiment tests. To find better experiments, I simulated new ones with less noise than the real data, revealing a hidden threshold. At the assumed harvest maturity, activation energies above 62 kJ mol⁻¹, barely above the avocado value, stopped simulated fruit from ripening at 15 °C, widening uncertainty up to fourfold. Beyond this threshold, colder experiments added no precision, whereas three riper harvest lots split across 17.5, 20 and 25 °C more than halved expected uncertainty. This suggests harvest maturity, not only temperature, determines how informative experiments are. Designing experiments around this threshold could make ripening forecasts more reliable, helping growers deliver fresher tomatoes and cut global food waste.

Removed: "and simulations later showed the method could underestimate a known value". It rested on the four true-35 recovery
runs, whose intervals the Momotaro session is rechecking. (AI-written, Claude)

---

# Tab 3, rebalanced to the style of abstracts 1 and 2 (2026-12-15 05:01 EST, current)

Uncovering a hidden ripening threshold that limits parameter identifiability in a mechanistic tomato ethylene model transferred from avocado

Ripening forecasts help distributors deliver tomatoes before they spoil. These forecasts depend on activation energy, which describes how strongly temperature speeds up the process that triggers ripening. However, models often borrow this value from other fruits without checking whether real data support it. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum) using eight ethylene curves at 15, 20 and 25 °C. I applied profile likelihood analysis, which refits the model at many fixed activation energies to reveal which values the data support. Surprisingly, the best estimate kept falling until it reached 20 kJ mol⁻¹, the lowest value my search allowed. The data therefore favoured values far below avocado’s 59, but an estimate at a search limit is unreliable, so my predefined rule kept 59. I traced this low estimate to the only harvest lot measured at all three temperatures, whose ethylene peaked at almost the same time in each. In cross-validation, the model beat a statistical benchmark at 15 and 20 °C, but had triple the error at 25 °C and lost one of two transfers between experiments. To find better experiments, I simulated new ones with less noise than the real data and discovered a hidden threshold. At the assumed harvest ripeness, activation energies above 62 kJ mol⁻¹ stopped simulated tomatoes from ripening at 15 °C. Fruit that never ripens reveals little about how temperature controls ripening, so uncertainty grew up to fourfold. Beyond this threshold, colder storage added no precision, whereas three riper harvest lots, each split across 17.5, 20 and 25 °C, more than halved expected uncertainty. Designing experiments around this discovery could lower research costs, make ripening forecasts more reliable and help deliver fresher tomatoes with less global food waste.

---

# Tab 4, rebalanced to the style of abstracts 1 and 2 (2026-12-15 05:01 EST, current)

100,000-fold acceleration of Bayesian inference through hybrid neural-mechanistic modelling of avocado ripening

Avocados can pass from firm to overripe within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each new batch can be slow. Neural networks are much faster, yet rarely explain their predictions. To combine both strengths, I built a hybrid framework that joins neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network performs Bayesian inference, which finds the full range of ripening parameters that could explain the ethylene measurements. I used amortised neural posterior estimation, where the network learns from simulated batches in advance, so the slow work happens only once. It then needed eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo sampling, the standard method. This is roughly 100,000 times faster, making slow calculations almost instant. To check accuracy, I confirmed its calibration on 1,000 unseen simulations and compared it with longer Monte Carlo runs, where it closely matched five of the eight batches with reliable references. My second network learns how quickly fruit softens, while the original equations still describe the underlying biology. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It also came within about 2% of a Gaussian process, a flexible method that ignores biology. However, its error nearly tripled under an ethylene treatment excluded from training, and a redesigned inference network was inaccurate on an independent study, so broader training data are needed. These results suggest neural networks can make ripening models faster and more accurate without discarding their biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and global food waste.

---

# Tab 5, rebalanced to the style of abstracts 1 and 2 (2026-12-15 05:01 EST, current)

Unlocking scattered ethylene data for postharvest machine learning through provenance tracking and leakage-controlled synthetic augmentation

Machine learning could help predict when fruit will ripen, but a model is only as trustworthy as the data it learns from. Decades of ethylene measurements exist, yet they are scattered across studies with different units, temperatures and definitions of ripeness. Combining them carelessly can mix incompatible values or cause data leakage, where information from the test set slips into training and makes a model look better than it really is. To solve this, I built a provenance-aware data pipeline, which records where every measurement came from and how it was collected. I first brought together 536 observations from 22 source groups, then confirmed all 65 unit conversions through independent recalculation. Next, I graded each observation by how safely it could be used, marking unknown values as missing rather than guessing them. Surprisingly, only 39 observations, about 7%, met every requirement for modelling untreated fruit, with 27 from conventional tomato (Solanum lycopersicum) and 12 from ‘Hass’ avocado (Persea americana). Many others were valid but came from treated fruit, mutants or other species, revealing how little comparable data exist. To stretch these scarce data further, I used multiplicative Gaussian data augmentation, which creates synthetic samples by adding small random changes to real ethylene values. Each synthetic sample stays linked to its original measurement. I could therefore set up grouped k-fold cross-validation across the four tomato publications, keeping every sample derived from test data out of training. The pipeline generated 10,000 reproducible samples, while automated checks rejected altered values, wrong units and leaked test data. These samples cannot replace experiments, but they help test how well models handle noisy measurements. By turning scattered measurements into a traceable, reusable foundation, this framework could reduce repeated experiments, speed up trustworthy ripening models and help cut costs and global food waste.

---

# Tab 6, rebalanced to the style of abstracts 1 and 2 (2026-12-15 05:01 EST, current)

Breaking mathematical symmetry in an autocatalytic ethylene model to capture the rapid rise and slow decline of tomato ripening

A ripening tomato behaves like a chain reaction. A little ethylene triggers much more, so production surges quickly before fading slowly. Capturing this shape matters because distributors need to know when fruit will ripen and how long it will last. However, I discovered that the avocado model of Gwanpua et al. (2018) cannot reproduce it when transferred to ‘Ailsa Craig’ tomato (Solanum lycopersicum). Analysing its autocatalytic differential equations revealed that when ethylene escapes the fruit quickly, as assumed for tomato, the predicted peak becomes symmetric, falling as fast as it rises. Real peaks typically rose about three times faster than they fell, so adjusting the existing parameters could not fix the mismatch. To break this symmetry, I compared several nonlinear production functions and chose the best-fitting one, a state-dependent power law. This lets the fruit’s capacity to make ethylene grow as it ripens instead of staying fixed. I fitted both versions to curves from six laboratories, including two used in earlier testing, then aligned each curve’s timing and height to isolate errors in shape. My modification cut this structural error by 32%, from 0.379 to 0.257 on a log scale, matching observed curves more closely. Next, I gave both versions the first two ethylene measurements from each curve and forecast the rest. My version beat the original in all five laboratories tested, reducing average error by 29%, although a simple average-shaped curve scored slightly better. Without those measurements it showed no advantage, and adding them improved forecasts in only one laboratory, so predicting when ripening starts remains the main challenge. These findings show that one interpretable change can reduce a hidden structural error in ripening models. More realistic forecasts could help growers and distributors time harvests and deliveries, lowering costs, providing fresher produce and cutting global food waste.

---

# Tab 7, rebalanced to the style of abstracts 1 and 2 (2026-12-15 05:01 EST, current)

Forecasting unpredictable ripening through Monte Carlo propagation of hidden maturity uncertainty in ‘Micro-Tom’ tomato ethylene dynamics

Two tomatoes can share the same maturity label at harvest yet start ripening days apart. This hidden difference means that a forecast promising one exact date can mislead growers and distributors. Like a weather forecast, a ripening model should instead describe how likely different outcomes are. To test this approach, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018), a system of coupled ordinary differential equations, to dwarf tomato (Solanum lycopersicum ‘Micro-Tom’). I used k-fold cross-validation to predict seven ethylene curves from three laboratories, hiding one laboratory from training each time. I then applied Monte Carlo simulation, which repeated each forecast 400 times with different ripening start times, temperatures and measurement noise. Together, these runs form a 90% prediction interval, a range that should contain about 90% of real measurements. I focused on curve shape, so I removed each curve’s average ethylene level before scoring. When I ignored differences in starting ripeness, the range captured only 61%, revealing that the model was overconfident. Including them raised coverage to 83%, giving a more realistic picture of forecast uncertainty. This also improved the continuous ranked probability score, which grades the entire forecast, by 11%, although a statistical growth curve and a constant forecast still scored better. To explore whether starting ripeness was the weak point, I adjusted only this value until the predicted peak matched the observed day. With this hindsight, shape error fell by 45% without changing any ripening rates. Even with random timing errors of typically two days, it stayed about one-third lower than a constant forecast. This suggests that measuring maturity more precisely at harvest could substantially improve ripening forecasts. Planning around a realistic range instead of one uncertain date could help growers and distributors reduce costs, deliver fresher tomatoes and cut global food waste.

Pattern taken from abstracts 1 and 2: everyday opening and gap, named methods with a short plain gloss, a few numbers each followed by
its meaning, one compact limitation, broad ending. An independent AI reviewer read all five cold and checked them against the result
files; its fixes are in. Student choices in tab 3: no Raue citation, laboratory count not stated. (AI-written, Claude)

---

# Tab 3, rebuilt around the design recommendation (2026-12-15 05:13 EST, current)

Uncovering a hidden climacteric threshold that reshapes experimental design for measuring temperature sensitivity in mechanistic tomato ethylene models

Forecasting when tomatoes ripen depends heavily on one number. The Arrhenius activation energy describes how strongly temperature accelerates the climacteric, the ethylene surge that drives ripening. Models routinely borrow this number from other fruits, yet its practical identifiability, meaning whether experiments can actually measure it, is rarely tested. To confront this problem, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). Profile likelihood analysis of eight ethylene curves pushed the estimate to my search limit of 20 kJ mol⁻¹, far below avocado’s 59, so these data could not determine it reliably. I therefore simulated the same experiment across many activation energies, using idealised measurement noise, and uncovered a hidden climacteric threshold. Beyond 62 kJ mol⁻¹, just above avocado’s value, simulated tomatoes at the assumed harvest maturity never began ripening at 15 °C. Without a climacteric, cold measurements revealed almost nothing about temperature sensitivity, making confidence intervals three to four times wider. To turn this discovery into practical guidance, I used Fisher information, which quantifies how much each experiment can reveal. The results challenge the classic strategy of testing ever colder temperatures. At 75 to 90 kJ mol⁻¹, adding a 12 °C treatment or extending 15 °C storage to 60 days provided virtually no new information. Crossing the threshold changed everything. At 75 kJ mol⁻¹, with three additional harvest lots, either raising the coldest treatment from 15 to 17.5 °C or using riper fruit reduced uncertainty by 61%. At 90 kJ mol⁻¹, only combining both strategies more than halved the original uncertainty. I therefore recommend designing temperature and harvest maturity together, so that even the coldest fruit undergo a measurable climacteric. This could spare laboratories uninformative trials, sharpen ripening forecasts, deliver fresher tomatoes and cut global food waste.

Keywords: Solanum lycopersicum, Momotaro, activation energy, Arrhenius kinetics, harvest maturity, experimental design

Sources (origin/claude/momotaro-054e9b, `results/evaluation/`): threshold 62.4 kJ/mol at 15 °C and f0 0.24 (fact-check v51 row 16); interval
widths 3.1 to 3.9 times the width at 59 (`cliff_curve.json`); expected SD of the activation energy, frozen model (`design_high_ea.json`):
at 75, three split lots 15/20/25 °C 7.22, with 17.5 °C 2.81, riper (f0 0.35) at 15/20/25 °C 2.81; at 90, real design 10.02, warmer only 7.79,
riper only 6.70, both 4.54; 12 °C or 15 °C to day 60 changes the SD by under 0.1 % at 75, 85 and 90. Local Fisher information, synthetic.
With an added per-series timing error (tau 0.3) the gains are smaller. The cross-validation results were left out, wins and losses alike.
(AI-written, Claude)

---

# Tab 3, student's 10:19 to 10:28 UTC comments applied (2026-12-15 05:30 EST, current; title and keywords unchanged)

The Arrhenius activation energy plays a role in ripening models by describing how strongly temperature changes the speed of ripening. Models often borrow this value from other fruits, yet whether experiments can measure it, known as practical identifiability, is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). I applied profile likelihood analysis to eight ethylene curves to find which activation energies the data support. The best estimate, 20 kJ mol⁻¹, cannot be fully trusted because it was the lowest my search allowed and relied mainly on one batch of fruit. I therefore simulated the experiment across many activation energies, using idealised noise, and uncovered a hidden climacteric threshold, beyond which the ethylene surge driving ripening cannot start. Above 62 kJ mol⁻¹, just over the published avocado value, simulated tomatoes at the assumed harvest maturity did not ripen at 15 °C. Such fruit reveal little about temperature sensitivity, making uncertainty in the activation energy three to four times greater. To find better experiments, I used Fisher information, which quantifies how much each experiment can reveal. Beyond the threshold, the classic strategy of testing colder temperatures added virtually no information. Instead, I simulated adding three harvest lots, batches of fruit picked together and divided among three storage temperatures. Moderately beyond the threshold, either raising the coldest temperature from 15 to 17.5 °C or picking riper fruit reduced uncertainty by 61%. Further beyond it, only combining both more than halved the original uncertainty. Among the designs compared, the optimal method was choosing storage temperature and harvest maturity together, so that even the coldest fruit ripen. This could make experiments more efficient and ripening models stronger, helping the fruit transport and storage industry plan deliveries and manage quality.

Same design results as the entry above. "Moderately beyond the threshold" is 75 kJ/mol and "further beyond it" is 90 kJ/mol; 61 % compares with
the same three added lots at 15/20/25 °C. "Optimal" is limited to the designs compared. (AI-written, Claude)

---

# Tab 4, student's comments and wording edits applied (2026-12-15 05:40 EST, current)

Avocados can overripen within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each new batch can be slow. Neural networks are faster, yet rarely explain their predictions. To combine both strengths, I joined neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network performs Bayesian inference, which finds the range of ripening parameters that could explain ethylene measurements. I used amortised neural posterior estimation, where the network learns in advance from 120,000 simulations. It then needed eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo sampling, the standard existing method. This is roughly 100,000 times faster. On 1,000 unseen simulations, its 95% uncertainty ranges contained the true values 93 to 96% of the time. On real batches, it closely matched 84% of estimates from longer, stable Monte Carlo runs. My second network learns only the softening rate, using ethylene and enzyme levels from the original equations, so the model stays centred on underlying biological processes. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It came within about 2% of a Gaussian process, a flexible method that ignores biology and uses pure statistics. However, both approaches struggled beyond their training conditions. Firmness error nearly tripled for fruit given ethylene gas, a treatment withheld from training, and an extended inference network was inaccurate on another study, so more varied data are needed. These results suggest neural networks can make ripening models faster and more accurate without ignoring the underlying biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and food waste.

Evidence (origin/main, `model/hass_direct_ml/`): 95 % coverage 92.8 to 95.9 % on 1,000 unseen simulations (declared check);
84 % is 27 of 32 parameter medians within 0.3 of the longer reference, over the 8 median-adequate barrels (post hoc count from
`results_reference_repair/repair_2b_all.json`; the declared per-barrel rule is 5 of 8, misses in T01, T06 and T10).
Overfitting check (post hoc, saved fold networks, nothing refitted): mean absolute error 79.4 Hz on training fruit, 80.4 Hz on
held-out fruit, so the 226.7 Hz ethylene failure is extrapolation, not overfitting to the training fruit.

# Tab 3, student's live edits (2026-12-15 05:40 EST, current)

The Arrhenius activation energy plays a role in ripening models by describing how strongly temperature changes the speed of ripening. Models often borrow this value from other fruits, yet whether experiments can measure it, known as practical identifiability, is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). I applied profile likelihood analysis to eight ethylene curves to find which activation energies the data support. The best estimate, 20 kJ mol⁻¹, cannot be fully trusted because it relied mainly on one batch of fruit. I therefore simulated the experiment across many activation energies, using idealised noise, and uncovered a hidden climacteric threshold, beyond which the ethylene surge driving ripening cannot start. Above 62 kJ mol⁻¹, just over the published avocado value, simulated tomatoes at the assumed harvest maturity did not ripen at 15 °C. Such conditions reveal little about temperature sensitivity, making uncertainty in the activation energy three to four times greater. To find better experiments, I used Fisher information, which quantifies how much each experiment can reveal. Beyond the threshold, the classic strategy of testing colder temperatures added virtually no information. Instead, I simulated adding three harvest lots, batches of fruit picked together and divided among three storage temperatures. Moderately beyond the threshold, either raising the coldest temperature from 15 to 17.5 °C or picking riper fruit reduced uncertainty by 61%. Further beyond it, combining both halved more than half the original uncertainty. Among the designs compared, the optimal method was choosing storage temperature and harvest maturity together, so that even the coldest fruit ripen. This could make experiments more efficient and ripening models stronger, helping the fruit transport and storage industry plan deliveries and manage quality.

(AI-written, Claude, with the student's edits)

---

# Tab 4, limitations removed at the student's request, three more comments applied (2026-12-15 05:50 EST, current)

Avocados can overripen within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each new batch can be slow. Neural networks are faster, yet they typically don’t account for the biological processes. To combine both strengths, I joined neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network performs Bayesian inference, which finds the range of ripening parameters that could explain ethylene measurements. I used simulation-based inference, training the network on 120,000 simulated batches so it learned which ripening parameters produce each ethylene pattern. After this, the model only needed eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo sampling, the standard existing method. This is roughly 100,000 times faster. To check accuracy, I tested it on 1,000 new simulations where I knew the answers. Its 95% uncertainty ranges contained the true values 93 to 96% of the time, almost exactly as expected. On real batches, 84% of its estimates closely matched longer, stable Monte Carlo runs, so it usually reached the same answer as the slow method. My second network learns only the softening rate, using ethylene and enzyme levels from the original equations, so the model stays centred on underlying biological processes. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It came within about 2% of a Gaussian process, a flexible method that ignores biology and uses pure statistics. These results suggest neural networks can make ripening models faster and more accurate without ignoring the underlying biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and food waste.

Removed by the student's decision: the ethylene-treatment failure (226.7 Hz against 80.4 Hz) and the 2c network's miss on the Eaks 1983
study. Both stay true and should be stated in the talk, poster or paper. (AI-written, Claude, with the student's edits)

---

# Tabs 3 and 4, student's 10:51 to 10:54 UTC comments applied (2026-12-15 05:56 EST, current)

Tab 3:

The Arrhenius activation energy plays a role in ripening models by describing how strongly temperature changes ripening speed. Models often borrow this value from other fruits, yet whether experiments can measure it, known as practical identifiability, is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). I applied profile likelihood analysis to eight ethylene curves to find which activation energies they support. The best estimate, 20 kJ mol⁻¹, cannot be fully trusted because it relied mainly on one batch of fruit. I therefore simulated the experiment across many activation energies, using idealised noise, and uncovered a hidden climacteric threshold. Before 62 kJ mol⁻¹, just over the published avocado value (59 kJ mol⁻¹), simulated tomatoes of the assumed harvest maturity ripened in 15 °C storage. Past this point, the ethylene surge driving ripening never started, so none ripened. Without ripening, the experiment revealed almost nothing about temperature sensitivity, making activation energy uncertainty three to four times greater. To find better experiments, I used Fisher information, which quantifies how much each can reveal. Beyond the threshold, the classic strategy of testing colder temperatures added virtually no information. Instead, I simulated three extra harvest lots, batches picked together and divided across three temperatures. Moderately beyond the threshold, either raising the coldest temperature from 15 to 17.5 °C or picking riper fruit reduced uncertainty by 61%. Further beyond it, combining 17.5 °C storage with riper fruit more than halved the original uncertainty. Among the designs compared, the optimal method was choosing storage temperature and harvest maturity together, so that even the coldest fruit could still ripen in the model. This could make experiments more efficient and models stronger, helping the fruit transport and storage industry manage quality.

Tab 4:

Avocados can overripen within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each batch can be slow. Neural networks are faster, yet typically do not account for biology. To combine both strengths, I joined neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network performs Bayesian inference, which finds the range of ripening parameters that could explain ethylene measurements. I used simulation-based inference, training the network on 120,000 simulated batches so it learned which ripening parameters produce each ethylene pattern. It then needed only eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo sampling, the standard existing method. This is roughly 100,000 times faster. However, speed means little if the answers are wrong. I first tested the network on 1,000 new simulations where I knew the truth, and its 95% uncertainty ranges captured it 93 to 96% of the time, as expected. On real batches, 84% of its estimates closely matched the slow method’s stable results. In other words, it usually reached the same answer almost instantly. My second network learns only the softening rate, using ethylene and enzyme levels from the original equations, so the model stays centred on underlying biological processes. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It also came within about 2% of a Gaussian process, a flexible method that ignores biology and uses pure statistics. These results suggest neural networks can make ripening models faster and more accurate without ignoring the underlying biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and food waste.

(AI-written, Claude, with the student's edits)

---

# Tab 4, accuracy section and novelty wording strengthened at the student's request (2026-12-15 05:59 EST, current)

Avocados can overripen within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each batch can be slow. Neural networks are faster, yet typically do not account for biology. To combine both strengths, I developed a novel hybrid framework that fuses neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network uses simulation-based Bayesian inference, learning from 120,000 simulated batches which ripening parameters could explain each ethylene pattern. It then needed eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo, the standard existing method. This roughly 100,000-fold acceleration enables near-instant inference. However, speed means little if the answers are wrong. I challenged the network with 1,000 new labelled simulations. Its 95% uncertainty ranges captured the true answers 93 to 96% of the time, showing well-calibrated confidence. On real batches, 84% of its estimates closely matched the slow method’s stable results. In other words, an answer that once took about 15 minutes now arrives faster than a blink, and is usually the same one. My second network learns only the softening rate, using ethylene and enzyme levels from the original equations, so the model stays centred on underlying biological processes. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It also came within about 2% of a Gaussian process, a flexible method that ignores biology and uses pure statistics. These results demonstrate that neural networks can make ripening models dramatically faster and more accurate while staying grounded in the underlying biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and food waste.

"Novel": the 13 Dec literature search (`reports/Hass abstract novelty and repairs.md`, origin/main) found no simulation-based inference applied
to a postharvest or ripening model, not checked in Google Scholar or Scopus. Other neural and mechanistic hybrids for avocado exist, so do not
claim the first hybrid model. (AI-written, Claude, with the student's edits)

---

# Tab 3, reason added for why colder storage adds no information (2026-12-15 06:02 EST, current)

The Arrhenius activation energy plays a role in ripening models by describing how strongly temperature changes ripening speed. Models often borrow this value from other fruits, yet whether experiments can measure it, known as practical identifiability, is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). I applied profile likelihood analysis to eight ethylene curves to find which activation energies they support. The best estimate, 20 kJ mol⁻¹, cannot be fully trusted because it relied mainly on one fruit batch. I simulated the experiment across many activation energies, using idealised noise, and uncovered a hidden climacteric threshold. Before 62 kJ mol⁻¹, just over the published avocado value (59 kJ mol⁻¹), simulated tomatoes of the assumed harvest maturity ripened in 15 °C storage. Past this point, the ethylene surge driving ripening never started, so none ripened. Without ripening, the experiment revealed almost nothing about temperature sensitivity, making activation energy uncertainty three to four times greater. To find better experiments, I used Fisher information, which quantifies how much each can reveal. Beyond the threshold, the classic strategy of colder storage added virtually no information because those fruit never ripened either. Instead, I simulated three extra harvest lots, batches picked together and divided across three temperatures. Moderately beyond the threshold, raising the coldest temperature from 15 to 17.5 °C or picking riper fruit reduced uncertainty by 61%. Further beyond, combining 17.5 °C storage with riper fruit more than halved the original uncertainty. Among the designs compared, the optimal method was choosing storage temperature and harvest maturity together, so even the coldest fruit could still ripen in the model. This could make experiments more efficient and models stronger, helping the fruit transport and storage industry manage quality.

(AI-written, Claude, with the student's edits)

---

# Tab 4, new title and more technical accuracy sentence (2026-12-15 06:08 EST, current)

Title: A novel hybrid neural-mechanistic framework enabling 100,000-fold faster Bayesian inference in avocado ripening models

Avocados can overripen within days, so distributors need rapid forecasts. Mechanistic models explain the biology behind ripening, but fitting one to each batch can be slow. Neural networks are faster, yet typically do not account for biology. To combine both strengths, I developed a novel hybrid framework that fuses neural networks with the ordinary differential equations of Gwanpua et al. (2018) for ‘Hass’ avocado (Persea americana). My first network uses simulation-based Bayesian inference, learning from 120,000 simulated batches which ripening parameters could explain each ethylene pattern. It then needed eight milliseconds per batch, compared with 14 to 17 minutes for Markov chain Monte Carlo, the standard existing method. This roughly 100,000-fold acceleration enables near-instant inference. However, speed means little if the answers are wrong. I tested the network with 1,000 new labelled simulations. Its 95% uncertainty ranges captured the true answers 93 to 96% of the time, showing well-calibrated confidence. On real batches, 84% of its estimates closely matched the slow method’s stable results. The network therefore reproduced most Monte Carlo posterior estimates at a small fraction of the computational cost. My second network learns only the softening rate, using ethylene and enzyme levels from the original equations, so the model stays centred on underlying biological processes. In cross-validation on existing data from 300 fruit, its firmness error was 24% lower than the original model and 14% lower than a refitted version. It also came within about 2% of a Gaussian process, a flexible method that ignores biology and uses pure statistics. These results demonstrate that neural networks can make ripening models dramatically faster and more accurate while staying grounded in the underlying biology. Real-time forecasts could help packhouses and supermarkets sell avocados at their best, reducing costs and food waste.

(AI-written, Claude, with the student's edits)

---

# Tab 3, final run-through: new title, context-first opening (2026-12-15 06:17 EST, current)

Title: A hidden climacteric threshold governs activation energy identifiability and redefines optimal experimental design in a mechanistic tomato ripening model

Predicting tomato ripening during transport requires knowing how strongly temperature changes ripening speed. Ripening models describe this sensitivity with the Arrhenius activation energy, often borrowed from other fruits. However, whether experiments can measure it, called practical identifiability, is rarely checked. To test this, I transferred the ‘Hass’ avocado model of Gwanpua et al. (2018) to ‘Momotaro’ tomato (Solanum lycopersicum). I applied profile likelihood analysis to eight ethylene curves to find which activation energies they support. The best estimate, 20 kJ mol⁻¹, cannot be fully trusted because it relied mainly on one fruit batch. I simulated the experiment across many activation energies, using idealised noise, and uncovered a hidden climacteric threshold. Below 62 kJ mol⁻¹, just above the published avocado value (59 kJ mol⁻¹), simulated tomatoes of the assumed harvest maturity ripened in 15 °C storage. Past this point, the ethylene surge driving ripening never started, so none ripened. Without ripening, the experiment revealed almost nothing about temperature sensitivity, making activation energy uncertainty three to four times greater. To design better experiments, I used Fisher information, which quantifies how much each design reveals. Beyond the threshold, the classic strategy of colder storage added virtually no information because those fruits never ripened. Instead, I simulated three extra harvest lots, batches picked together and divided across three temperatures. Moderately beyond the threshold, raising the coldest temperature from 15 to 17.5 °C or picking riper fruit reduced uncertainty by 61%. Further beyond, combining 17.5 °C storage with riper fruit more than halved uncertainty. Among the designs compared, the optimal strategy was choosing storage temperature and harvest maturity together, so even the coldest fruit could still ripen in the model. This approach could make experiments more efficient and models stronger, helping the fruit transport and storage industry manage quality.

(AI-written, Claude, with the student's edits)
