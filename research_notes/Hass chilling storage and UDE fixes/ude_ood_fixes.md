# Fixes for out-of-distribution failure of a UDE softening rate (Hass Study 1)

AI-written research notes (Claude), 12 Dec 2026. Web research plus a read-only reading of `model/hass_direct_ml/study1_ude.py` and `results_study1/results.json`. Nothing was run, installed or downloaded (so `D:/hass_research_tmp/` was not used). Evidence tags: **[full]** = I read the full text or a substantial part of it; **[abstract]** = abstract or publisher/arXiv summary only; **[snippet]** = search-result snippet or secondary description only. **[code]** = read directly from this project's code, not run.

Blocked or unreadable sources (no CAPTCHA was bypassed): PMC pages for Philipps et al. 2025 (browser-verification page); bioRxiv full text of the same paper (HTTP 403, then 429); ScienceDirect for Henkel et al. 2025 (HTTP 403); Springer for Bräm et al. 2024 (login redirect). Claims from these are marked [snippet] or [abstract].

Builds on: `research_notes/Hass small ML addons and fixes/small_hybrid_insertions.md` (monotone GP fades in extrapolation; C4 and C7 overlap Study 1's failure mode) and `past_works_future_work.md` (Tongonya 2021 Hill form; Guo 2025 kinetic-in-NN). Those points are not repeated beyond what is needed.

## Q0. What the code shows about why the ethylene-dosed fold fails (read before choosing a fix)

### Takeaway
In the leave-ethyl-out fit, the network sees only one distinct input trajectory, because the two remaining treatments get identical covariates. On top of that, the chamber-ethylene input is constant during training and jumps to about +6 standard deviations for dosed fruit. The rate network is therefore unconstrained along every direction the dosed fruit move in. No architecture trick can learn an ethylene effect from those data. Any fix has to bring the effect in from prior structure (the published law) or else flag the case and fall back.

### Cited Findings
- `covariates(treatment, T_C)` sets chamber ethylene to 100 ppm for t < 1 day only when `treatment == "ethyl"`, and 0 otherwise. The published 8-state model is then simulated at 18 C. So "box non" and "noBox" produce **identical** 5-feature trajectories x(t). — [code] `study1_ude.py` lines 39-50
- The data module lists three treatments, `["ethyl", "box non", "noBox"]`. The LOTO-ethyl fit therefore trains on two treatments that share one covariate path. (The brief describes "3 treatments (box/non-box/no-box)" plus a held-out dosed treatment; the code says 3 treatments in total, one of which is ethyl.) — [code] `hass_cranfield_firmness/data.py` line 20; `study1_ude.py` lines 211-214
- The standardiser mean and SD are computed over the covariates of **all** treatments, including the held-out ethyl one. This is covariate-only leakage, not label leakage. — [code] lines 81-84, 185-187
- My arithmetic (not run): 241 grid points, 20 of them with t < 1, 3 conditions. Chamber feature: mean ≈ 0.028, SD ≈ 0.164. Standardised value ≈ -0.17 for every training point and ≈ +5.9 for dosed fruit on day 0-1. In training this input is a constant, so its first-layer weights act only as a bias and are set by initialisation and weight decay, not by data. — derived from [code] lines 42, 49, 81-84
- Results: 5-fold CV MAE 80.4 Hz (ethyl fruit are inside the training pool there). LOTO: box non 81.5, noBox 83.6, **ethyl 226.7**. — [code] `results_study1/results.json`
- The SINDy step fitted an 8-term law with R² = 0.9945 against the UDE rate. It reproduces the network's unidentified function rather than a mechanism. — [code] `results.json` "symbolic"
- The published firmness law is r = kF·Esoft(t), with φ = (F − Ffix)/(F0 − Ffix). — [code] docstring lines 3-5
- Because r does not depend on φ, φ(t) = exp(−∫r) is computed exactly on a 0.05-day grid. — [code] lines 6, 67-70

### Inferences
- The CV-vs-LOTO gap is what you expect when the held-out condition's covariates are inside the training set in CV but outside it in LOTO. It does not show the UDE is worse than the GP at learning.
- With one training trajectory, any learned dependence on ethylene, enzyme or thermal time is confounded with time. The only identifiable thing is "the rate along that one path". That points to fixes that either (a) carry the published functional form, so that a different Esoft path gives a mechanistically scaled rate, or (b) refuse to extrapolate.
- The leakage in the standardiser is minor, but a re-run should fit `m, s` on training folds only, so the fix is not confounded with a pipeline change.

### Gaps
- I did not run the code to confirm the identical covariates numerically, or to see how far Esoft and log10 C2H4 for ethyl fruit sit outside the training range.
- The fruit count per treatment was not checked.

## Q1. Monotonicity constraints (monotone networks, positive weights, Lipschitz bounds)

### Takeaway
Hard (architectural) monotonicity is cheap and is reported to improve plausibility and extrapolation. It only fixes the **direction** of the effect, though, not its **size** outside the data. Direct evidence for hybrid ODEs is thin (one building-energy study, abstract only). Here it is a useful guard-rail but not a fix by itself.

### Cited Findings
- Runje & Shankaranarayana (ICML 2023): non-negative-weight networks with non-saturating activations such as ReLU can represent only convex functions. They fix this with two extra activations built from one monotone activation. They prove universal approximation of continuous monotone functions on compact sets, and report better accuracy than other monotone methods with the fewest parameters. Code: `monotonic-nn` (MonoDense). [abstract] — [PMLR](https://proceedings.mlr.press/v202/runje23a.html); [arXiv 2205.11775](https://arxiv.org/abs/2205.11775v4)
- The approximation guarantee is stated on a compact subset of R^n, so it says nothing about behaviour beyond the training range. [abstract] — [arXiv 2205.11775](https://arxiv.org/abs/2205.11775v4)
- A 2025 arXiv paper notes that penalty-based monotonicity is enforced only in-distribution, which is why hard architectural constraints are preferred for OOD use. [snippet] — [arXiv 2505.02537](https://arxiv.org/pdf/2505.02537)
- Henkel et al. (Building and Environment, 2025) report that monotonicity constraints improve extrapolation relative to classical NNs in a heat-pump MPC case (BOPTEST). No numbers retrieved. [snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0360132325011114) (403); [physXAI toolbox](https://rwth-ebc.github.io/physXAI)
- A monotone GP reduced posterior variance, but "in the extrapolation regime, the monotonic effect starts fading away". [abstract, from earlier note] — [arXiv 2209.00628](https://arxiv.org/abs/2209.00628)
- Shape-constrained symbolic regression (monotonicity via interval arithmetic) produced constraint-conforming models where unconstrained SR did not. Accuracy was worse on both training and test sets. [abstract] — [Kronberger et al. 2022, Evol. Comput. 30(1)](https://arxiv.org/abs/2103.15624v2)
- A follow-up with soft shape penalties reports that "shape constraints help to improve extrapolation behavior". [snippet] — [Haider et al. 2021, arXiv 2107.09458](https://arxiv.org/abs/2107.09458)

### Inferences
- In the Study 1 network, a monotone-increasing constraint on Esoft and C2H4 would stop the rate from going **down** for dosed fruit. A monotone ReLU or softplus net still extrapolates roughly linearly (see Q3, Xu 2021), and a tanh net still saturates, so the size of the rate for dosed fruit stays arbitrary.
- With one training trajectory (Q0), Esoft, C2H4, fclim and thermal time all rise together. A monotone multi-input net cannot tell which one carries the effect. Monotonicity in a **single** input (Esoft) is the version that makes sense.
- Lipschitz bounds cap the slope, not the level. They limit how wrong the extrapolation gets but give it no direction.

### Gaps
- I found no paper testing monotone networks inside a UDE or neural ODE on unseen input forcing. The Henkel numbers could not be read (403).
- No sourced evidence was found on Lipschitz-bounded networks improving hybrid-model extrapolation.

## Q2. Physics-bounded rate forms (mechanistic skeleton × bounded correction; MM/Hill; additive vs multiplicative)

### Takeaway
This has the strongest support in the literature and is the best fit for this case. Keep the mechanistic structure that carries the input (dose, enzyme) and let the network learn only a bounded, minimal correction. Pharmacometrics shows the clearest wins on **unseen dosing regimens** when the dose enters through ODE structure rather than as a learned feature.

### Cited Findings
- Lu et al. (iScience 2021): neural-ODE PK for trastuzumab emtansine, trained on Q3W (647 patients), tested on the unseen Q1W regimen (28 patients). Results: neural-ODE RMSE 10.61 (R² 0.76); NLME 15.21; LightGBM 18.50; LSTM 19.56. Within one regimen, all models were similar. The authors attribute the gain to dosing being built into the model: dose amounts are added to the latent state at each dosing event, and the solver integrates between them. After a simulated dose stop, neural-ODE "correctly predicts zero", while LSTM and LightGBM were "learning from TIME rather than explicit dosing information". [full] — [PMC8283337](https://pmc.ncbi.nlm.nih.gov/articles/PMC8283337)
- Valderrama et al. (CPT:PSP 2024, 13(1):41-53): kept a one-compartment PK model and learned only the unknown absorption term with a NN. They report accurate prediction in extrapolation tasks "including new dosing regimens with different sparsity levels" and for new patients, and say the known structure preserves interpretability. Code: SCAI-BIO/MMPK-SciML. [abstract] — [DOAJ](https://doaj.org/article/b01c91b33a9843feb724d969b1c2d471); [GitHub](https://github.com/SCAI-BIO/MMPK-SciML)
- The 2025 follow-up was more accurate than PopPK for 5-FU and slightly less accurate for sunitinib, so structured hybrids do not always beat the mechanistic model. [snippet] — [Valderrama et al. 2025 PDF](https://klinische-pharmazie.uni-bonn.de/de/pdfs-und-dateien-zum-download/forschung/pdfs/pdf/cpt-pharmacom-syst-pharma-2025-valderrama-comparing-scientific-machine-learning-with-population-pharmacokinetic-and.pdf)
- Bräm et al. (J Pharmacokinet Pharmacodyn 2024, 51): low-dimensional neural ODEs built on PK principles. They name overfitting and extrapolation to unseen data as key challenges. [abstract/snippet] — [PMC10982100](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10982100/) (not readable)
- APHYNITY (Yin et al., ICLR 2021 oral): the dynamics are F = F_phys + F_NN, with the norm of F_NN minimised so that the physical model "explains as much as possible". It reaches forecasting and parameter-identification accuracy close to complete physical models (reaction-diffusion, wave, damped pendulum). [abstract] — [arXiv 2010.04456](https://arxiv.org/abs/2010.04456v6)
- A hybrid polymerisation neural ODE that learns only the unresolved radical term reports better extrapolation and needs as few as 10 data points. [snippet] — [arXiv 2606.02145](https://arxiv.org/pdf/2606.02145)
- Reviews describe hybrid semi-parametric models as having "good extrapolation capabilities, low data requirements" because of the embedded fundamental knowledge (De Azevedo, von Stosch et al. 2020 chapter). Serial structures are harder to train because the NN output is not directly observed. [snippet] — [Schweidtmann, Zhang & von Stosch 2024, Digital Chem. Eng.](https://doaj.org/article/872b28a0ba214c56b7db8fe7ef668f61); [survey arXiv 2401.13836](https://arxiv.org/pdf/2401.13836)
- Hybrid bioreactor models with first-principles equations plus a deep FFNN extrapolated better than a purely data-driven deep network. [snippet] — [bioRxiv 2022.06.07.495118](https://www.biorxiv.org/content/10.1101/2022.06.07.495118v1.full.pdf)
- Inaccurate mechanistic priors can degrade hybrid predictions. [snippet] — [bioRxiv 2025.11.14.688550](https://www.biorxiv.org/content/10.1101/2025.11.14.688550.full.pdf)
- A Hill concentration-response for ethylene action in softening models was proposed by Tongonya, Gwanpua & East 2021. [abstract, from earlier note] — [10.17660/actahortic.2021.1311.34](https://doi.org/10.17660/actahortic.2021.1311.34)

### Inferences
- **Multiplicative, bounded, minimal-norm** is the right form here: r = kF·Esoft(t)·exp(c·tanh(g(z))), with c fixed in advance (for example c = ln 2, so the correction is at most ×2 or ÷2) and an L2 / APHYNITY-style penalty on g. For dosed fruit, the published model's Esoft trajectory then carries the ethylene effect, and the network can only rescale it within the bound. An additive residual r_mech + NN(x) gives no such guarantee, because the NN term extrapolates freely.
- The softening enzyme Esoft already integrates the ethylene history in the published model. So ethylene does not need its own learned Hill or MM term in the rate. That would add an unidentifiable shape, since the training data contain no ethylene contrast (Q0). A Hill swap belongs in the mechanism's ethylene-action term (earlier W5 idea), not in this UDE.
- Choose the input z to the correction so that it varies within the training path: Esoft only, or nothing (a constant scalar kF refit). With one training trajectory, a correction g(Esoft) is formally the same as g(time) in training, but at test time it maps by enzyme level, which is the mechanistically sensible choice.
- The lower bound of this ladder is "published law with kF refitted" (1 parameter). It is the obvious negative control, and it may well beat any NN variant on the ethyl fold. If so, that should be reported.

### Gaps
- I found no published UDE in postharvest physiology using a bounded multiplicative correction. The proposed form is my design, built from the PK and APHYNITY evidence.
- No sourced head-to-head of additive vs multiplicative hybrids on OOD inputs was found.
- The Lu 2021 test set was small (28 patients), and the evidence comes from one drug.

## Q3. Input design (drop or log forcing inputs, states only, clipping, normalisation)

### Takeaway
Removing the chamber-ethylene input and the redundant time-like inputs is the cheapest change and is clearly justified. In training the chamber input is constant, so its learned effect is arbitrary, and theory says MLPs extrapolate linearly or saturate unless the right nonlinearity is built in. Clipping inputs to the training range is a crude but honest guard.

### Cited Findings
- Xu et al. (ICLR 2021): over-parameterised ReLU MLPs trained by GD converge to **linear** functions along directions from the origin, so they "do not extrapolate most nonlinear functions". Extrapolation succeeds when "task-specific non-linearity" is built into the architecture or features. (The proof is for 2-layer NTK-regime networks; broader claims are empirical.) [abstract/snippet] — [arXiv 2009.11848](https://arxiv.org/abs/2009.11848v3)
- Lu 2021: models that took time and dose as plain features learned from time rather than dose and failed on the new regimen. Feeding dose through ODE structure fixed this. [full] — [PMC8283337](https://pmc.ncbi.nlm.nih.gov/articles/PMC8283337)
- Evaluating a data-driven model outside the convex hull of its training data is extrapolation. Staying inside the hull is a necessary but not sufficient condition for validity. [full/abstract] — [Schweidtmann et al. 2021, Optim. Eng., arXiv 2010.03405](https://arxiv.org/pdf/2010.03405)
- Philipps, Schmid & Hasenauer (2025; bioRxiv 2024): a UDE training benchmark for systems biology. Noise and limited data "significantly degrade performance"; regularisation improves accuracy and interpretability. [snippet] — [bioRxiv 2024.11.29.626122](https://www.biorxiv.org/content/10.1101/2024.11.29.626122.full.pdf) (403/429); [PMC12398592](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12398592/) (browser check)

### Inferences
- In Study 1, drop the chamber-ethylene channel. It is constant in the LOTO-ethyl training set (Q0), and its influence on dosed fruit is set by initialisation and weight decay. Thermal time and fclim are near-collinear with Esoft along the single training path. Keeping them lets the net "use" whichever one, and that choice decides the OOD behaviour arbitrarily. A states-only input (Esoft, perhaps log10 C2H4) follows Lu 2021's lesson: let the mechanism carry the forcing.
- Fit the standardiser on training folds only.
- Clipping z to the training range turns linear or saturating drift into a constant. With the bounded multiplicative form (Q2), clipping costs nothing and makes the bound explicit.
- Log-transforming C2H4 (already done) makes the jump smaller but does not remove it.

### Gaps
- The benchmark paper's specific results on input normalisation, multi-start or weight decay could not be read (blocked).

## Q4. Training-data design (simulated ethylene histories, domain randomisation, multiple shooting)

### Takeaway
Simulating more ethylene histories from the mechanistic model gives new **inputs** but no new **firmness labels**. It only helps if the published firmness law supplies pseudo-labels, and then it amounts to shrinking toward the published law (the APHYNITY idea, done more expensively). Domain-randomisation evidence comes from robotics and perception. Multiple shooting does not apply, because φ is integrated in closed form.

### Cited Findings
- Hybrid models are often pre-trained on mechanistic simulations. One Nature Communications study trained a lab-scale hybrid on 10,000 mechanistic-model datasets, then transferred it with augmentation to pilot and industrial scale. [snippet] — [Nat. Commun. 2025, s41467-025-63982-2](https://www.nature.com/articles/s41467-025-63982-2)
- Simulation-grounded networks show bias when the simulator's equations are incomplete. [snippet] — [arXiv 2507.08977](https://arxiv.org/html/2507.08977v2)
- Domain randomisation (Tobin et al. 2017) transferred a network trained only on randomised synthetic images to real robotic grasping. Later work found dynamics randomisation alone insufficient for legged robots without a better actuator model. [snippet] — [arXiv 1703.06907](https://arxiv.org/abs/1703.06907v1)
- Training and calibrating the mechanistic and data-driven parts of parallel hybrids needed separate datasets (wastewater). [snippet] — [Water Sci. Technol. 2024](https://dx.doi.org/10.2166/wst.2024.159)
- In Study 1, r does not depend on φ, so φ(t) = exp(−∫r) is exact. There are no long-horizon ODE gradients for multiple shooting to stabilise. [code] lines 6, 67-70

### Inferences
- Augmenting with simulated dosed histories labelled by r = kF·Esoft amounts to a prior that the rate equals the published law off-data. That is exactly the mechanism-in-the-skeleton choice in Q2, which is cheaper and more transparent.
- Augmentation without labels (for example, consistency or smoothness penalties on simulated inputs) only regularises. It cannot pick the right size of rate.
- If augmentation is used, the write-up must say plainly that the dosed-fruit prediction comes from the published model's assumptions, not from data. This matches the project rule that synthetic trajectories are not independent measurements.

### Gaps
- I found no study of mechanistic-simulation augmentation for a UDE rate term tested on unseen forcing.

## Q5. Symbolic regression after the UDE (SINDy, PySR): when does it help?

### Takeaway
SR fixes extrapolation only when (a) the training data vary enough to pin down the term and (b) the library contains the true form. In the UDE paper both hold (Lotka-Volterra). In Study 1, neither holds for the dosed condition. The 8-term law just copied the network (R² 0.994 to the UDE rate). Shape-constrained SR is the variant with extrapolation evidence.

### Cited Findings
- Rackauckas et al. (2020): a UDE trained on t ∈ [0, 3] for Lotka-Volterra "is then able to accurately extrapolate". Sparse regression on the trained network gave "0 for all terms except for the missing quadratic terms". Plain SINDy on the same data could not recover the exact equations. The paper does not separately analyse NN-only extrapolation. [full, first ~100k characters] — [arXiv 2001.04385v3](https://arxiv.org/html/2001.04385v3)
- SINDy can converge to the correct answer when the library sparsely represents the true term, even when the stated uniqueness conditions fail. [snippet] — [arXiv 2505.16996](https://arxiv.org/pdf/2505.16996)
- Shape-constrained SR conforms to monotonicity where unconstrained SR does not, at some cost in accuracy. [abstract] — [Kronberger et al. 2022](https://arxiv.org/abs/2103.15624v2)
- Study 1's SINDy at every threshold kept the same 8 terms, including −1.87·fclim and −0.07·log10C2H4 (negative ethylene effect). [code] `results.json`

### Inferences
- The negative coefficients on fclim and log10 C2H4 in the Study 1 law show the danger: SR turned an unidentified network into a confident formula in which more ethylene lowers the rate. Use SR after the fix (on a bounded correction g(Esoft)) as an interpretability check only, and require a sign constraint.
- SR is not a fix for this failure.

### Gaps
- No study was found that measures UDE+SR extrapolation under deliberately insufficient input variation.

## Q6. Uncertainty / OOD detection as an honest fallback

### Takeaway
Validity-domain checks (box, convex hull, one-class SVM, kNN distance) are standard in hybrid process modelling and cost almost nothing. Here a simple input-range flag would have fired on every dosed fruit. Ensemble spread is a weaker OOD signal. Either way, the flag should hand over to the mechanistic law or the GP, not just widen intervals.

### Cited Findings
- Kahrs & Marquardt (2007) applied the validity-domain concept to hybrid models. Later work describes the convex hull of training inputs as linear constraints. The hull cannot detect holes or clusters, so a one-class SVM is used for those. [snippet via Schweidtmann et al.] — [arXiv 2010.03405](https://arxiv.org/pdf/2010.03405)
- Elsheikh et al. (2023, distillation column) fade out the data-driven part of a hybrid when operation leaves a one-class-SVM validity domain. [snippet] — [arXiv 2010.03405 search context](https://ar5iv.labs.arxiv.org/html/2010.03405)
- Stoffel et al. (Energy and AI 2023): predictions outside the training domain "are unreliable". They detect extrapolation with kNN and switch to a robust fallback controller. [snippet] — [DOAJ](https://doaj.org/article/ddb3e9ffc5f74988a2edbb1213a4cdb7)
- Ensemble mutual information as an OOD score was 30-40% worse (%FPR@95) than single-model entropy on some datasets. [abstract] — [arXiv 2207.07517](https://arxiv.org/pdf/2207.07517)
- Local ensembles detect extrapolation due to underdetermination, and their scores correlate with ensemble SD. [abstract] — [arXiv 1910.09573](https://arxiv.org/pdf/1910.09573)
- Bootstrap ensembles of neural ODEs have been used to set adaptive thresholds against OOD false alarms. [snippet] — [DX 2026](https://drops.dagstuhl.de/storage/01oasics/oasics-vol148-dx2026/OASIcs.DX.2026.19/OASIcs.DX.2026.19.pdf)

### Inferences
- For Study 1, a per-feature training-range flag (or Mahalanobis or kNN distance on standardised x(t)) is enough. Chamber ethylene at about +6 SD against a constant training value is caught trivially. A seed or bootstrap ensemble of the current UDE might **not** flag it, because every member inherits the same unconstrained direction. Treat ensemble spread as supplementary.
- Report it as: "UDE abstains; fallback = published law (kF refit) or GP". Score the fallback, not the UDE, on flagged fruit.

### Gaps
- I found no study comparing input-range flags with ensembles specifically inside UDEs.

## Q7. Which ONE fix, and how to test it honestly

### Takeaway
**Rank 1: the bounded multiplicative skeleton with a states-only input.** That is r = kF·Esoft(t)·exp(c·tanh(g(Esoft))), with c fixed in advance (for example ln 2), an L2/minimal-norm penalty on g, chamber ethylene, fclim and thermal time removed, Esoft clipped to the training range, and the standardiser fit on training folds. It needs development data only, about half a day of code, and reuses Study 1's loss and folds. Because ethyl has already been seen (226.7), every result on it is **post hoc** and must be labelled that way.

### Ranked list (for this case)

| Rank | Fix | Evidence for better OOD on unseen forcing | Cost | Fit to Study 1 |
|---|---|---|---|---|
| 1 | Mechanistic skeleton × bounded, minimal-norm correction (multiplicative) | Lu 2021 unseen regimen RMSE 10.6 vs 15-20 [full]; Valderrama 2024 new regimens [abstract]; APHYNITY [abstract] | ~0.5 day | Directly targets Q0: the ethylene effect enters through Esoft, and the NN can only rescale within a pre-set bound |
| 2 | Input redesign: drop chamber C2H4 and time-like inputs, train-only standardiser, clip | Xu 2021 [abstract]; Lu 2021 time-vs-dose [full]; validity-domain theory [full/abstract] | ~1 h | Removes the input that is constant in training and jumps to ≈+6 SD at test. Do it together with rank 1 |
| 3 | Validity flag + fallback (range/kNN/one-class SVM → published law or GP) | Stoffel 2023, Elsheikh 2023, Kahrs & Marquardt 2007 [snippet] | ~1 h | Honest whatever happens; fires on all dosed fruit |
| 4 | Monotone constraint in Esoft only (positive-weight 1-D net) | Runje 2023 [abstract]; Henkel 2025 [snippet]; Kronberger 2022 [abstract]; fades in extrapolation [abstract] | ~2 h | Guard-rail on the sign of the correction; adds little once the bound in rank 1 exists |
| 5 | Mechanistic-label augmentation over simulated ethylene histories | Nat. Commun. 2025 pretraining [snippet]; Tobin 2017 (robotics) [snippet] | ~1 day | Same as a prior toward the published law; rank 1 does it more simply |
| 6 | Shape-constrained SR after the fixed UDE | Kronberger 2022 [abstract]; Rackauckas 2020 [full] | ~0.5 day | Interpretability only; the current SR inherited a negative ethylene sign |
| 7 | Ensembles for UQ | Mixed OOD evidence [abstract] | ~1 h (seeds) | Members share the unconstrained direction; supplementary only |
| 8 | Lipschitz bounds | No sourced hybrid evidence | ~2 h | Caps slope, not level |
| 9 | Multiple shooting | n/a | — | Not applicable: φ is closed form |

### Cited Findings
- The project's evaluation rule is to label every method, run it fold-honestly against the hardest baseline, critique it, and only then report. The project instructions also say calibration is not validation and that previously viewed results stay provenance. — local `AGENTS.md`; auto-memory "Method evaluation process"
- Study 1's Chile 12 C check is already marked "previously viewed" in the code, so it is not a clean test either. — [code] line 249

### Inferences
- **How to test (development data only):**
  1. Hash a protocol amendment before running. Fix the form, c, the penalty grid (chosen by inner CV on the two training treatments), the inputs and the seeds.
  2. Run all three LOTO folds plus the same 5-fold CV. Pre-specify non-inferiority on CV and on the box non and noBox folds (no loss of more than a few Hz against 80.4/81.5/83.6), so the fix cannot simply trade in-distribution accuracy for the ethyl fold.
  3. Include two pre-registered comparators on the ethyl fold: the published law with only kF refit (0 NN parameters), and the GP (about 80). If the kF-refit law matches the bounded UDE, report that the gain comes from the mechanism, not the NN.
  4. Label the ethyl result "post hoc, previously viewed holdout, descriptive". Do not call it validation or claim OOD success. Use wording like: "after observing the failure, a structurally constrained variant reduced error on the same treatment from 226.7 to X Hz". Give the flag/abstention rate as well.
  5. Only a new, untouched ethylene-dosed dataset (another lab, cultivar lot or season) can make a confirmatory claim. Name it as future work.
- If the bounded model still misses badly on ethyl, that is informative. It points to the published Esoft pathway as the misspecified part (the mechanism, not the NN), which matches the earlier warning that inaccurate priors degrade hybrids.

### Gaps
- None of the sources is a postharvest UDE. The ranking leans on PK and process-engineering analogies plus the code reading.
- Whether the published Esoft trajectory for dosed fruit leaves the training range of Esoft (making clipping bind) was not checked numerically.
