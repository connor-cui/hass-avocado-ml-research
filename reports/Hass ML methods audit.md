# Fix the verdicts before adding methods

The Hass direct-ML studies already have a stronger process than most published small-data machine learning. Protocols are hashed before fitting, validation is grouped by the real independent unit, every outcome is reported, and errata stay in place. No postharvest scientific-ML paper found in this review does all of that. What holds the work back from research-grade is that **several verdicts claim more than the evidence and statistics support**.

- **Study 1** is labelled "Met", but one of its three preregistered conditions (the symbolic law) was never validly evaluated.
- **Study 2b**'s agreement with exact MCMC was judged against a reference that never converged, using a median-gap rule that the simulation-based-inference literature does not use, on only two barrels. Its calibration checks would also be passed by a posterior identical to the prior.
- **Study 3** used a sampler that never converged and an emulator with no uncertainty, and was scored on point error. Its "not met" verdict is therefore about that implementation, not about hierarchical Bayes.

Most of the fixes need no new compute: corrected wording, paired intervals from predictions already saved, and extra diagnostics from the trained networks and saved simulation sets. Study 2c is at the cheapest possible moment to strengthen, because its network has not been trained yet. A hashed amendment can still add design-coverage checks, misspecification scores and better agreement metrics without breaking the preregistration.

On novelty, searches of OpenAlex, Semantic Scholar and the web found:
- none of the 37 indexed papers citing Gwanpua 2018 attaches ML to its ethylene module;
- no published simulation-based inference on any fruit-ripening model;
- no postharvest scientific-ML paper that tests on held-out temperatures or treatments.

Neural or physics-informed firmness models for avocado and tomato already exist, so the UDE (universal differential equation) is new in its application, not in kind. The best next methods for a CPU laptop are a properly sampled Study 3b, a constrained and stability-checked Study 1b, a tomato hierarchical model with an informative activation-energy prior, and an experimental design for the next harvest.

*How to read the citations.* Each citation gives the source's DOI or arXiv ID and how far the research notes checked it:
- **full text**: the paper body was read;
- **abstract**: the abstract or a publisher or repository record was read;
- **search-level**: only search snippets, listings or a citing paper were seen; re-check before quoting;
- **metadata only**: title, venue and DOI only.

Project facts link to the project's own files.

## The process beats the field, but the verdicts and statistics lag behind it

### Point thresholds need intervals, and Study 1's headline needs relabelling

The two most-used reporting standards in ML-for-science set out what a referee will check. **REFORMS** has 32 items in 8 sections and asks authors to give the page or section where each item is met. Item 7b asks for "uncertainty estimates… details of how these are calculated", 7c asks for "justification for the choice of statistical tests… and a check for the assumptions", and 8a asks for "evidence of external validity" ([Kapoor et al. 2024, REFORMS, doi:10.1126/sciadv.adk3452, arXiv:2308.07832; full text](https://arxiv.org/abs/2308.07832)). **DOME** (Data, Optimization, Model, Evaluation) makes three things *requirements*, not recommendations: comparison with simple baselines, release of code and hyperparameters, and "confidence intervals/error intervals and statistical tests". It says baselines should be "proven to be statistically inferior" ([Walsh et al. 2021, DOME, doi:10.1038/s41592-021-01205-4, arXiv:2006.16189v4; full text](https://arxiv.org/abs/2006.16189v4)).

Measured against those standards, the project is strong on modelling, leakage and baselines. Its clearest gaps are:
- every success rule is a **point threshold with no interval or test**;
- there is no external validation yet;
- there is no completed REFORMS template or DOME "ML summary table".

The project's 1 December checklist maps to about 15 items it chose itself rather than to the numbered REFORMS items ([Research-standard checklist](<Research-standard checklist (2026-12-01).md>)).

The arithmetic matters most for **Study 1**. Its five fold errors (83.5, 85.9, 69.7, 83.9 and 79.2 Hz) average 80.4 Hz against a Gaussian-process baseline of 78.8 ([project README](../model/hass_direct_ml/README.md)). Fold scores from cross-validation (CV) are correlated, because the training sets overlap. The Nadeau-Bengio correction allows for this by replacing the variance factor 1/n with (1/n + n_test/n_train). Benavoli et al. reproduce this correction exactly and note that it is now commonly applied to k-fold CV ([Benavoli, Corani, Demšar & Zaffalon 2017, JMLR 18(77); full text](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)). For 5-fold CV the factor is 0.45 instead of 0.20, so the corrected standard error (SE) of the UDE's mean is about **4.35 Hz, not 2.90**. That is already larger than the **3 Hz non-inferiority margin** in the protocol.

The right analysis is paired, because every model scored the same 300 fruit:
1. For each fruit i, compute d_i = |error_UDE,i| − |error_GP,i| from the out-of-fold predictions.
2. Bootstrap over fruit (at least 10,000 resamples) to get a 90% interval for the mean of d.
3. Call the UDE non-inferior only if the upper end of that interval is below 3 Hz.

Until this is done, the honest label for Study 1 is "met on the preregistered point rule".

The third condition makes the headline weaker still. "Symbolic law within 5 Hz of the UDE" was evaluated with a law whose terms were chosen from a network trained on all the fruit (erratum 3). In the post-hoc nested check, where terms were chosen inside each fold, fold 0 produced no law at all ([project README](../model/hass_direct_ml/README.md)). The audit notes call relabelling this **the single most important wording fix**. The correct verdict is: conditions 1–2 met on the point rule, and condition 3 not validly evaluable, with its nested version failing in 1 of 5 folds. That wording should replace "Met" in both the README and the SUMMARY.

Study 2's table cell should say "not evaluable", not "not met". Study 2b's headline should carry "(second attempt, after Study 2 failed)". The project should use three verdicts throughout:
- **met**;
- **not met**: a valid test, with an effect in the wrong direction or too small;
- **not evaluable**: the reference or the test itself was invalid.

Benavoli et al. explain why the third label matters: under null-hypothesis testing, a non-significant result "cannot conclude anything", so "not met" without an effect size and interval tells a reader very little ([Benavoli et al. 2017; full text](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)).

On multiple comparisons, the same paper warns that Bonferroni-type corrections depend on how many comparisons the analyst *chooses* to count ([Benavoli et al. 2017; full text](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)). The better practice for this project is to name one primary comparison per protocol, label everything else secondary, and report the total number of comparisons made, including withdrawn ones. Boulesteix's rules point the same way: do not add or drop datasets depending on whether they favour the method, compare against the best available method rather than straw men, and report every result ([Boulesteix 2015, doi:10.1371/journal.pcbi.1004191; full text](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191)).

Probabilistic forecasts should also be scored with a **strictly proper scoring rule**: a score that rewards an honest predictive distribution, not just a good point. Coverage alone rewards very wide intervals, and MAE (mean absolute error) ignores the distribution entirely. Gneiting & Raftery characterise these rules and propose an interval score that "addresses width as well as coverage" ([Gneiting & Raftery 2007, JASA 102(477):359–378; search-level](https://apps.dtic.mil/sti/html/tr/ADA459827/index.html)). The CRPS (continuous ranked probability score) is the standard strictly proper rule for a single continuous outcome ([arXiv:2504.01781; search-level](https://arxiv.org/pdf/2504.01781v2)). Study 3's hierarchical forecasts have full predictive distributions that were never scored this way.

### Hashes prove what the protocol said, not when it was written

Preregistration in ML is real. NeurIPS ran protocol-first review trials in 2020 and 2021, in which papers were submitted "without any experimental results" ([NeurIPS 2020 pre-registration workshop, PMLR v148; search-level](https://neurips.cc/virtual/2020/workshop/16158)). The project's SHA-256 hash shows that the protocol text has not changed since it was hashed. It cannot show *when* it was hashed:
- Git author and committer dates can be set to any value ([commit-date example; search-level](https://gist.github.com/wingsum93/6af4ad0089ad3bc183357011ff202dce)).
- A private GitHub repository is invisible to outside readers.
- The protocol's own "written: 2026-12-03" typo (erratum 7) shows how fragile self-written stamps are.

Two fixes give third-party timing evidence:
- An **OpenTimestamps proof** for git (`git-ots`) records that a commit existed before a given Bitcoin block. Anyone can check it without trusting the author ([git-ots; search-level](https://pypi.org/project/git-ots/)).
- An **OSF registration** gives a frozen public timestamp. OSF's template for analysing data the researcher already knows adds a prior-knowledge question for each author, because "knowing about your prior knowledge is crucial for others to determine the validity of your analyses" ([van den Akker et al., OSF secondary-data template; search-level](https://www.cos.io/blog/preregistering-secondary-data-analyses-yes-you-can)).

Here, "each author" should include the AI agents, whose memory files and earlier reports carry knowledge of every dataset. The existing protocols can be archived on OSF now with the honest label "registered after the fact; hash matches commit X".

### Two AI reviewers are automated review, not independent review

Publishers agree on a few points:
- AI cannot be an author.
- AI used for code or analysis must be described in the Methods section.
- Copy-editing is exempt.

Elsevier's June 2026 policy is the most explicit: "AI-assisted code must be declared in detail in Methods" ([Elsevier generative-AI policy; full text](https://www.elsevier.com/en-au/about/policies-and-standards/generative-ai-policies-for-journals)). The ISEF Generative AI Use Table goes further for student work:
- AI-written code is acceptable only "with explicit citation stating which portions of the code were AI generated and with a log of the prompts";
- using AI "to produce your conclusions" is "never acceptable".

([Society for Science, Generative AI Use Table 2026; full text](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf))

ISEF has been dropped, but the project memory keeps its rigor rules. So the "Honest reading" and "Bottom line" sections and the SUMMARY claims, which read as AI-drafted, need rewriting in the student's own words.

For calibration on what one reviewer catches: in a study of nearly 5,000 papers, GPT-4 feedback overlapped with human reviews on about **31–39% of points**, roughly as much as two humans overlap with each other ([Liang et al., arXiv:2310.01783; search-level](https://arxiv.org/abs/2310.01783v1)). Two agents from one model family, run by the same pipeline, share blind spots. "Independent adversarial review" should therefore be renamed "automated adversarial review (2 AI agents)", and at least one human check (a mentor, teacher or domain scientist) should be added.

The errata already show a risk specific to AI-written code: it can drift away from the protocol. Erratum 2 found clipping where the protocol said truncation. Erratum 3 found a threshold rule the protocol never stated. A short **protocol-to-code conformance test**, run before each hash stamp, would catch this kind of drift. It asserts that prior bounds, truncation, selection rules, epochs and seeds in the code match the protocol.

## Study 1 found an identifiability limit, not a softening law

### The literature treats identifiability as the entry ticket for any "discovered term"

The founding UDE paper presents the method as able to "discover previously unknown governing equations". Its only stated precondition is that "a causal and identifiable relation within the system is present" ([Rackauckas et al. 2020, arXiv:2001.04385; full text](https://arxiv.org/abs/2001.04385)). Systems-biology work from 2024–2026 shows how often that precondition fails:
- Philipps, Schmid & Hasenauer found that "the over-parameterised ANN component consistently hindered parameter identifiability". In one scenario a near-constant network term took over and the mechanistic parameters drifted ([Philipps et al. 2025, doi:10.1038/s41540-025-00550-w; full text](https://doi.org/10.1038/s41540-025-00550-w)).
- Giampiccolo et al. showed "compensation". A mechanistic parameter could slide along a direction that leaves the fit unchanged. A popular "minimise the network's contribution" regulariser then gave a biased estimate ([Giampiccolo et al. 2024, doi:10.1038/s41540-024-00460-3; full text](https://doi.org/10.1038/s41540-024-00460-3)).
- Loman & Baker split identifiability into **parametric** (can the mechanistic parameters be pinned down?) and **functional** (can the learned function itself be pinned down?) ([Loman & Baker, arXiv:2510.14140; abstract](https://arxiv.org/abs/2510.14140)).
- A follow-up identifies broad model classes where unique recovery of an unknown function is impossible ([Loman, Browning & Baker, arXiv:2606.30289; abstract](https://arxiv.org/abs/2606.30289)).

Study 1 fails functional identifiability structurally. The box non and noBox treatments give the network identical inputs, so it sees only **two input trajectories**, and both are smooth functions of time. The 8-term library has a **condition number of 68**, a measure of how strongly the candidate terms overlap ([project README](../model/hass_direct_ml/README.md)). Any rate function that agrees along those two curves fits equally well. That explains both the unstable terms and the collinearity, and it means the withdrawal of the law was the correct call.

Compensation is the likely failure mode, but it was never tested. Thermal time and climacteric fraction both rise smoothly with time in every treatment, so the network can trade one for the other. Giampiccolo's check would cost minutes on this model. It computes a Hessian over all network and mechanistic parameters and reports each mechanistic parameter's projection onto the near-null space, using ε = 1e-5 and δ = 0.05 as published. A small 5-input network has a few hundred weights, so the Hessian fits in memory. The authors themselves say the check is local and its thresholds are arbitrary ([Giampiccolo et al. 2024; full text](https://doi.org/10.1038/s41540-024-00460-3)).

### The ethylene hold-out failed because one input was never seen

The leave-one-treatment-out (LOTO) score on the ethylene treatment was **226.7 Hz, against 81.2 for the GP** ([project README](../model/hass_direct_ml/README.md)). The two non-ethylene treatments have chamber ethylene fixed at zero. When the ethylene treatment is held out, the network has never seen a non-zero value of one of its five inputs, so it extrapolates arbitrarily along that axis. This is an input-coverage failure, not evidence against hybrid modelling.

Hybrid-modelling reviews say hybrids "do not automatically lead to better results" ([von Stosch et al. 2014, doi:10.1016/j.compchemeng.2013.08.008; search-level](https://doi.org/10.1016/j.compchemeng.2013.08.008)). They also flag the need to monitor network outputs outside the training domain. Because of that warning, a research-grade out-of-treatment test should:
- make LOTO the primary generalisation metric;
- report each input's training range against its held-out range;
- state in the protocol whether the claim is about interpolation or extrapolation.

The training protocol also falls short of Philipps et al.'s practice. They used **3,000 to 30,000 random starts**, because UDE loss surfaces have many separate minima. They found that weight decay (an L2 penalty on the network's weights) was the setting that mattered most: successful fits were "more than four times as likely" with tuned weight decay than with none ([Philipps et al. 2025; full text](https://doi.org/10.1038/s41540-025-00550-w)). Their λ scale does not carry over numerically to Study 1's loss. Study 1 instead:
- used a fixed weight decay of 1e-3 in LOTO;
- tuned weight decay on 1,500-step fits but trained for 3,000 steps;
- does not state its number of random starts.

A minimal fix is a sweep of 4–6 weight-decay values chosen by inner CV, 20–50 starts per setting, and the same step count for tuning and final training.

### The selection rule was the weakest link, and the field has standard replacements

"Sparsest law with R² ≥ 0.95 against the network" is a single fit with a hand-set threshold. The field has several standard replacements:
- **Ensemble-SINDy** bootstraps the data and keeps only terms that appear in a large enough share of ensemble fits. It used inclusion thresholds of 0.6 for bagging, roughly doubled the noise robustness of weak-form SINDy, and identified predator-prey dynamics from 21 yearly lynx-hare points ([Fasel et al. 2022, arXiv:2111.10992; full text](https://doi.org/10.48550/arXiv.2111.10992)).
- **Stability selection** chooses the regularisation level automatically, "without requiring manual tuning", and gives "an interpretable criterion for any term's inclusion" ([Maddu et al. 2022, arXiv:1907.07810; search-level](https://arxiv.org/abs/1907.07810)).
- **SINDy-PI** handles rational terms (ratios such as N(x)/D(x)) through an implicit formulation ([Kaheman et al. 2020, arXiv:2004.02322; search-level](https://arxiv.org/abs/2004.02322)). This matters because Gwanpua's ethylene and enzyme kinetics contain Michaelis-Menten saturation, which a polynomial or log library can only approximate with many terms.
- **PySINDy** provides ensembling, weak forms and implicit libraries in pure Python, which suits a laptop ([Kaptanoglu et al. 2022, arXiv:2111.08481, doi:10.21105/joss.03994; abstract](https://arxiv.org/abs/2111.08481)).

None of these papers defines "readable". A defensible working definition combines five properties: few terms, high inclusion probability across resamples and folds, a low condition number, signs that agree with known biology, and selection by AICc (a small-sample information criterion) or by CV rather than a fixed R² cut.

Two alternatives avoid the neural network altogether:
- **Profile-then-regress.** Riezzo et al. first estimated time-varying parameter profiles with a smoothness penalty, then ran symbolic regression on those profiles with AICc selection. This recovered the true model, whereas fitting concentrations directly "struggled to distinguish between structurally different models" ([Riezzo et al. 2026, doi:10.69997/sct.191227; full text](https://doi.org/10.69997/sct.191227)). For Study 1, that means estimating a smooth softening-rate curve r(t) per treatment from log-firmness, then fitting candidate rate laws. It makes the identifiability limit obvious: there are only as many independent curves as distinct treatments.
- **GP latent force model.** Here a Gaussian-process prior sits on the unknown driving term of a mechanistic ODE, so inference becomes ordinary GP regression ([Álvarez, Luengo & Lawrence 2009, PMLR v5; arXiv:1107.2699; search-level](https://proceedings.mlr.press/v5/alvarez09a.html)). With three or four hyperparameters instead of hundreds of weights, it would honestly show wide uncertainty where the data are confounded.

One practical warning: PySR runs on a Julia back-end, and Julia is not installed on this laptop ([Cranmer 2023, arXiv:2305.01582; abstract](https://arxiv.org/abs/2305.01582)).

### Novelty: the application is new, and the negative result is the contribution

Hybrid kinetic-plus-neural models already exist in postharvest science:
- Guo et al. built a SciML (scientific machine learning) framework with a tomato case. Kinetic knowledge inside a network improved temporal extrapolation, and the authors call for "robust validation" of extrapolation ([Guo et al. 2026, PBT 234:114103, doi:10.1016/j.postharvbio.2025.114103; full text](https://doi.org/10.1016/j.postharvbio.2025.114103)).
- Xiao & Li fused a kinetic kiwifruit-softening model with NIR (near-infrared) covariates ([Xiao & Li 2022, doi:10.1016/j.compag.2021.106651; abstract](https://doi.org/10.1016/j.compag.2021.106651)).
- An avocado firmness PINN (physics-informed neural network) exists ([van der Sman, Guo & Pedreschi 2025/26, doi:10.1016/j.postharvbio.2025.113898; abstract](https://doi.org/10.1016/j.postharvbio.2025.113898)).

So "first hybrid ML model for fruit quality" is false. The safe claim is narrower: to the authors' knowledge, a neural rate term inside the Gwanpua ripening ODE, distilled by sparse regression, has not been reported. The more valuable contribution is the documented negative result. With effectively two input trajectories the rate law is not identifiable, and stability checks expose this. No published fruit SciML paper reports a held-out-treatment failure or term instability.

## Studies 2 to 2c pass checks that an uninformative posterior would also pass

### Calibration is necessary but not sufficient, and 2b reports only calibration

Studies 2 and 2b used neural posterior estimation (NPE). A network is trained on many simulations so that, given a measured curve, it returns the parameter posterior instantly. Inference that is learned once and then reused this way is called **amortised**. Studies 2 and 2b checked the results with SBC-style tests (simulation-based calibration: do the true parameters land where the posterior says they should, across many simulated cases?). Specifically, they measured marginal coverage at 50/80/95% and ran a rank chi-square test on held-out simulations ([project README](../model/hass_direct_ml/README.md)). SBC is the standard starting point ([Talts et al. 2018, arXiv:1804.06788; abstract](https://arxiv.org/abs/1804.06788)), but the 2023–2025 literature agrees it is not enough on its own:
- Standard SBC "could never detect… when the posterior is equal to the prior". Modrák et al. fix this with data-dependent test quantities, especially the joint likelihood of the data ([Modrák et al., arXiv:2211.02383, doi:10.1214/23-BA1404; abstract](https://arxiv.org/abs/2211.02383)).
- The 2025 SBI practical guide warns that global checks miss an uninformative posterior: "the prior distribution passes these checks". It adds that marginal SBC "can pass while higher-order moments are wrong" ([Deistler et al. 2025, arXiv:2508.12939; full text, partly read](https://arxiv.org/abs/2508.12939)).
- Hermans et al. make the same point about coverage. A posterior identical to the prior has expected coverage exactly equal to the credibility level, so coverage should be paired with expected information gain, or with classifier two-sample tests when a reference exists ([Hermans et al. 2022, arXiv:2110.06581; full text](https://arxiv.org/abs/2110.06581)).
- Joint and local checks fill the remaining gaps. TARP tests coverage of the whole joint posterior using random reference points ([Lemos et al. 2023, arXiv:2302.03026; abstract](https://arxiv.org/abs/2302.03026)). L-C2ST tests the posterior at a specific real observation rather than on average ([Linhart et al. 2023, arXiv:2306.03580; abstract](https://arxiv.org/abs/2306.03580)). ECDF simultaneous bands replace binned rank histograms ([Säilynoja et al. 2022, arXiv:2103.10522; abstract](https://arxiv.org/abs/2103.10522)).

Every missing check can be run with the trained MDN (mixture density network: a network whose output is a mixture of Gaussians) and the saved held-out simulations:
- **Contraction**: 1 − posterior variance ÷ prior variance. The prior variance is 1 per parameter, so this is trivial to compute.
- **A log-likelihood SBC test quantity.** The likelihood is tractable here, because noise is Gaussian on log(efflux + 0.01).
- **Joint highest-posterior-density (HPD) coverage, or TARP.** This tests correlations between parameters, such as log Vmax and log k_diff.
- **ECDF-band rank plots.**
- **One-sided coverage reporting.** Report coverage below nominal (overconfident) separately from above (conservative).

The ±5-point coverage band is lenient. At 1,000–2,000 test cases, the binomial SE of a 95% coverage estimate is only about 0.5–0.7 points (this report's arithmetic). Study 2b's 95% coverage ranges from **0.93 to 0.96** ([project README](../model/hass_direct_ml/README.md)), so some parameters are slightly overconfident. Hermans et al. argue that approximations "should produce overdispersed credible regions", because excluding plausible values is worse than being too cautious ([Hermans et al. 2022; full text](https://arxiv.org/abs/2110.06581)).

### "Medians within 0.3" is a transparent rule, but not a metric the field uses

The SBI benchmark (sbibm) states that "the choice of performance metric is critical". Its preferred metric is the **classifier two-sample test (C2ST)**: train a classifier to tell NPE samples from reference samples. An accuracy of 0.5 means the two are indistinguishable. The benchmark also warns that posterior-predictive median distance "can be 'gamed' by a good point estimate even if the estimated posterior is poor", and that neural methods beat rejection and SMC-ABC (approximate Bayesian computation, a simulate-and-compare method) in general, though classical ABC "can still be competitive for low-dimensional problems with cheap simulators" ([Lueckmann et al. 2021, sbibm, arXiv:2101.04653; full text](https://ar5iv.labs.arxiv.org/html/2101.04653)). This problem has 4 parameters and roughly 6 ms simulations, which fits that description exactly. Hermans et al. add that an overconfident and a conservative posterior can produce the same classifier score, so C2ST should be paired with coverage ([Hermans et al. 2022; full text](https://arxiv.org/abs/2110.06581)).

Study 2b's criterion has four weaknesses:
1. Interval overlap is almost always satisfied by two broad posteriors.
2. A median gap says nothing about spread, skew or correlation.
3. A tolerance of 0.3 in raw log or logit units is not scaled to posterior width.
4. The reference itself did not converge. R-hat compares variation between and within chains and should be close to 1. It was still **above 1.1**, and the four post-hoc ensembles agreed on medians only to within about 0.15, which is half the tolerance being tested ([project README](../model/hass_direct_ml/README.md)).

sbibm hit the same problem: its own reference MCMC chains "frequently got stuck in single modes" ([Lueckmann et al. 2021; full text](https://ar5iv.labs.arxiv.org/html/2101.04653)).

The upgrade has three parts:
- **Rebuild the reference** with more ensembles started from widely spread points and longer runs, until rank-normalised R-hat is near 1. Vehtari et al. introduced rank-normalised R-hat and bulk and tail effective sample size (ESS); the widely quoted cutoff of 1.01 was not visible on the abstract page and should be checked in their full text ([Vehtari et al. 2021, arXiv:1903.08008, doi:10.1214/20-BA1221; abstract](https://arxiv.org/abs/1903.08008)).
- **Report more agreement measures**: C2ST, standardised median gaps (the gap divided by the reference SD), the ratio of 90%-interval widths, and per-marginal Wasserstein or KS distances.
- **Widen the test set** to every real barrel and about 10 simulated observations whose exact posteriors are known.

The "100,000× faster" claim compares against MCMC. sbibm notes that when the likelihood is available, MCMC "will generally be more efficient" for a single fit ([Lueckmann et al. 2021; full text](https://ar5iv.labs.arxiv.org/html/2101.04653)). So the honest justification for NPE is amortisation (8 ms per batch, which makes repeated recalibration practical), plus a fair comparison against rejection or SMC-ABC at the same 120,000-simulation budget. A budget curve at 10k and 30k simulations would show whether 120k was needed.

### Misspecification is the real-data risk that simulation checks cannot see

Naive NPE can be confidently wrong when the simulator does not match reality (**misspecification**). Cannon, Ward & Schmon ran the first comprehensive study of neural SBI under misspecification. They found it "can have a profoundly deleterious effect" and that "no approach tested prevents failure in all cases" ([Cannon, Ward & Schmon 2022, arXiv:2209.01845; abstract](https://arxiv.org/abs/2209.01845)). RNPE (robust NPE) found naive NPE gave "misleading and erratic posteriors" on misspecified examples ([Ward et al. 2022, arXiv:2210.06564; abstract](https://arxiv.org/abs/2210.06564)). Schmitt et al. showed that posterior error grows with distance from the typical set of simulations, and proposed a maximum-mean-discrepancy (MMD) test to detect this ([Schmitt et al., arXiv:2112.08866; abstract](https://arxiv.org/abs/2112.08866)). The SBI guide's first-line check is to train an unconditional density estimator on the simulated curves and score each real curve; a very low likelihood flags misspecification before the posterior is read ([Deistler et al. 2025; full text, partly read](https://arxiv.org/html/2508.12939)).

The project has a concrete warning sign. Barrel T02 sits near the prior edge, and the Gaussian NPE put mass beyond the ±3 bound (erratum 2). The atanh bound in Study 2b hides this rather than diagnosing it: a misspecified observation simply piles mass against the boundary. Exact MCMC uses the same simulator and likelihood, so agreement with it validates the *computation*, not the *model*. The 2c protocol states this correctly. Real-data validation has to come from posterior predictive fit, forecasts on held-out readings, and out-of-distribution (OOD) scores.

The noise model is another assumption. Independent per-point noise with σ ~ U(0.1, 0.5) on log efflux is unlikely to match autocorrelated respirometry errors measured with different lab methods. Sensitivity-aware amortised inference (SA-ABI) retrains under alternative likelihoods and uses deep ensembles to flag sensitivity ([Elsemüller et al. 2024, arXiv:2310.11122; abstract](https://arxiv.org/abs/2310.11122)), so it is a natural audit for this assumption. RoPE is *not* usable here, because it needs ground-truth parameter measurements ([Wehenkel et al. 2024, arXiv:2405.08719; abstract](https://arxiv.org/abs/2405.08719)).

### Study 2c: the design follows best practice, but "inside the support" is not "well covered"

Study 2c conditions the network on the experimental design and uses a binary mask on a fixed 26-point daily grid. This matches the best-documented approach. Wang, Hasenauer & Schälte found "augment by 0/1" (fill in missing points and append an availability mask) was the most robust encoding for missing time points in ODE models ([Wang, Hasenauer & Schälte 2024, doi:10.1371/journal.pcbi.1012184; full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11213359/)). Two caveats come with that paper:
- it reports no SBC or coverage metrics, and never tests a mismatch between training and test missingness patterns;
- separate work shows naive handling of missing data "can introduce bias" in SBI posteriors ([Verma, Bharti & Garg 2025, arXiv:2503.01287; abstract](https://arxiv.org/abs/2503.01287)).

The notes found no systematic study of amortised NPE applied to designs outside its training distribution.

Every Eaks 1983 design lies inside the training *support*. The protocol samples temperature from U(4, 25) °C and pre-storage from U(0, 12) °C × U(7, 45) days, and zero chamber gas has probability 0.35 ([protocol_2c.json](../model/hass_direct_ml/protocol_2c.json)). But pre-storage happens with probability only 0.4, so a joint region such as "0 °C for 14 days, then 20 °C" receives few samples.

The network is not trained yet; the simulation bank is still running ([STATUS](../docs/hass_direct_ml_STATUS.md)). A hashed pre-training amendment, logged as a deviation, could add four secondary checks:
1. the number of training simulations near each Eaks design vector;
2. design-stratified SBC on held-out simulations that resemble each Eaks design;
3. a check that each Eaks series' first day, last day and number of readings fall inside the trained mask distribution (U{0..4}, U{5..25}, 4–12 readings);
4. an OOD score and C2ST for each Eaks series.

None of these changes the registered primary endpoint. The solver work cap added on 6 December is already logged; reporting how many simulations hit the cap would complete that deviation record. The secondary forecast check (condition on the first readings, score the rest) is the closest thing the project has to real-data validation, and it deserves primary status in the *next* protocol.

### Cheap upgrades the literature names

Three upgrades target the two main weaknesses, overconfidence and model choice:
- **Ensembles.** Deep ensembles or bagging, averaged as a mixture, raise expected coverage on average ([Hermans et al. 2022; full text](https://arxiv.org/abs/2110.06581)).
- **Balanced NPE**, which tends to produce conservative posteriors ([Delaunoy et al. 2023, arXiv:2304.10978; abstract](https://arxiv.org/abs/2304.10978)).
- **A flow ablation.** The MDN choice is defensible for a 4-parameter posterior, since mixtures are the simplest listed estimator and normalising flows the common default ([Deistler et al. 2025; full text, partly read](https://arxiv.org/html/2508.12939)). An honest ablation would compare the MDN with a neural spline flow from the `sbi` toolkit on C2ST ([Boelts et al. 2024, arXiv:2411.17337; abstract](https://arxiv.org/abs/2411.17337)).

All three retrain on the existing simulation bank. Flow matching ([Dax, Wildberger et al. 2023, arXiv:2305.17161; abstract](https://arxiv.org/abs/2305.17161)), the Simformer ([Gloeckler et al. 2024, arXiv:2404.09636; abstract](https://arxiv.org/abs/2404.09636)) and NPE-PFN, which is reported as more robust to misspecification ([Vetter et al. 2025, arXiv:2504.17660; abstract](https://arxiv.org/abs/2504.17660)), are stretch goals. Their memory needs are unverified against the 1–2 GB limit.

## Study 3 tested a sampler that never converged, not hierarchical Bayes

### The sampler shows the textbook funnel signature

Study 3's Metropolis-within-Gibbs sampler finished with **R-hat 1.11–1.35 on the hyperparameters in every fold** ([project README](../model/hass_direct_ml/README.md)). This is the classic pattern of a hierarchical "funnel". Barrel-level parameters and the population SD are tightly coupled, and a sampler that updates one coordinate at a time crawls along that coupling. Betancourt & Girolami describe hierarchical models as introducing "distinctive pathologies" that Hamiltonian Monte Carlo (HMC) can overcome ([Betancourt & Girolami, arXiv:1312.0906; abstract](https://arxiv.org/abs/1312.0906)). The standard fix is a **non-centred parameterisation**: write each barrel's parameter as θ_b = μ + τ·z_b with z_b ~ N(0, 1). It helps when groups are data-poor, which is the case for 9 training barrels with a few readings each. That detail comes from search snippets of the same paper ([Betancourt & Girolami PDF; search-level](https://arxiv.org/pdf/1312.0906)).

Even a good R-hat would not be enough. In the centred eight-schools model, R-hat of about **1.00–1.02** and clean traces coexisted with biased inference that only divergence warnings exposed ([Betancourt 2017, Stan case study; full text, first part](https://mc-stan.org/learn-stan/case-studies/divergences_and_bias.html)). For priors on the group-level SD, Gelman recommends half-t or half-Cauchy rather than inverse-gamma ([Gelman 2006, doi:10.1214/06-BA117A; search-level](https://doi.org/10.1214%2f06-BA117A)).

### The emulator was accurate but uncertainty-blind, and was asked to extrapolate

An emulator is a fast network trained to imitate the ODE. Study 3's emulator passed its test with an RMSE of **0.038 log-units** ([project README](../model/hass_direct_ml/README.md)), but that measures point accuracy only. Bastos & O'Hagan's standard for emulator validation uses fresh simulator runs and checks:
- standardised errors;
- a Mahalanobis distance with a known reference distribution;
- QQ plots;
- errors plotted against each input;
- interval coverage.

In their toy example the observed Mahalanobis distance was 70.4 against an expected 25 (SD 12.4), which flagged a bad emulator ([Bastos & O'Hagan 2009, doi:10.1198/TECH.2009.08019; full text](https://www.asc.ohio-state.edu/statistics/comp_exp//jour.club/BastosOHagan-Tnx2009.pdf)). A deterministic network gives no predictive variance, so neither those diagnostics nor uncertainty propagation are possible as Study 3 was built. Roberts, Dietze & Huggins argue that surrogate error must be propagated "to avoid overconfident conclusions". Their baseline for doing so is a mixture of posteriors over emulator realisations ([Roberts, Dietze & Huggins 2026, arXiv:2601.03532; abstract](https://arxiv.org/abs/2601.03532)).

Erratum 6 adds a direct extrapolation problem: the sampler allowed ±4 from the published values, while the emulator was trained on ±3. Calibrate-emulate-sample exists to avoid exactly this, by training the emulator where the posterior actually lies ([Cleary et al. 2021, arXiv:2001.03689; search-level](https://arxiv.org/abs/2001.03689v1)). Re-simulating forecasts with the exact ODE protects the reported MAE from emulator bias, but it does not fix distortions in posterior shape introduced during sampling.

### "Not met" was close to the expected outcome, and point MAE could not reward the method's strength

When barrels differ little from one another, partial pooling collapses toward complete pooling (τ → 0). A hierarchical population forecast should then roughly tie the shared refit on point MAE, and it did: **0.138 vs 0.132 nmol/kg/s, better on 4 of 10 barrels** ([project README](../model/hass_direct_ml/README.md)). The hierarchical model's real advantage, an honest predictive spread for a new barrel, is invisible to MAE.

The exact inference available with 10 barrels:
- a sign-flip test over 1,024 sign patterns;
- a sign test, where "better on 4 of 10" gives a one-sided p of 848/1024 ≈ 0.83;
- a 9-df t-interval on the +0.005 difference, with a Nadeau-Bengio-corrected interval as a sensitivity check (factor 0.211 against 0.10);
- optionally, Benavoli's Bayesian correlated t-test with a ROPE (region of practical equivalence) of ±0.01 nmol/kg/s, fixed before running. It returns the probabilities that the hierarchical model is better, equivalent or worse ([Benavoli et al. 2017; full text](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)).

Three further problems need fixing:
- **Degenerate importance sampling.** The 2-reading update for T02 rests on an importance sample with ESS 1.4. It should be replaced by an exact refit conditioned on the two readings.
- **Prior leakage.** The prior is centred on published values fitted to these same barrels (erratum 5), so each held-out barrel helped set the prior mean. Fold-specific priors fix this.
- **Missing naive baselines.** The "after 2 readings" setting lacks persistence (carry the last value forward) and "published mechanism restarted at the second reading". These are general practice; no opened source covers them.

For the leave-one-group-out comparison itself, exact refits are the right design. Importance-sampling shortcuts to leave-one-group-out CV can fail unless the held-out group's parameters are integrated out ([Riha et al. 2026, arXiv:2609.05713; abstract](https://arxiv.org/abs/2609.05713)).

Partial pooling is still worth testing properly. In a maize phenology calibration, the fully pooled model gave "over-confident process model parameter estimates", and a cultivar hierarchy cut the residual SD from 5.5 to 4.3 BBCH (a crop growth-stage scale). That comparison was in-sample ([Viswanathan et al. 2022, doi:10.1016/j.ecolmodel.2022.110154; abstract](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html)). The scientific answer Study 3 can give is the posterior of τ: whether there is detectable barrel-to-barrel variation at all.

## The tomato case transfers structure, but the fitted constants need their own test

Reusing a postharvest kinetic structure with refitted parameters has clear precedent. A citing paper reports that Gwanpua's apple firmness model was "further modified… to predict the firmness of kiwifruit with exogeneous ethylene levels" ([Guo, Chauhan, Verschoor & Margert 2024, doi:10.1016/j.jspr.2024.102450; full text](https://edepot.wur.nl/676988)). The kiwifruit version reportedly explained about 97% of the variation, with kinetic parameters that looked generic across 14 grower lines, and was validated on 70 independent batches ([Hertog et al. 2016, doi:10.1016/j.postharvbio.2016.08.002; search-level](https://researchportal.be/nl/node/4977952)). Tomato colour kinetics have been fitted across three cultivars with **biological age as a random variable**. That model predicted how an independent batch's colour distribution spreads from its at-harvest distribution alone, with R² = 0.96 ([Hertog et al. 2004, doi:10.1016/j.postharvbio.2004.05.014; search-level](https://lirias.kuleuven.be/1090377)).

The common pattern is to share the kinetic parameters and let initial state or maturity vary by batch. The notes found no precedent for carrying *fitted values* across species.

That pattern fits the project's most original tomato finding. The pooled mature-green starting ripeness, **0.1375, sits just below the take-off threshold f*(20 °C) = 0.1396**, so every 20 °C mature-green series was predicted never to ripen ([scope report](Hass%20tomato%20transfer%20ISEF%20scope.md)). That is the "batch-specific initial state" problem the Hertog and Tijskens work builds in as a random variable. The defensible framing is to transfer the kinetic structure and the generic kinetic parameters, and to treat starting ripeness as a lab or batch random effect, measured as distance to the temperature-dependent threshold.

Temperature dependence is where transfer is most fragile. The free tomato fit gave **Ea_clim = 36,900 J/mol with a CI of 1,800–100,000** ([scope report](Hass%20tomato%20transfer%20ISEF%20scope.md)). That width is no surprise:
- Cohen & Saguy found the traditional two-step linear Arrhenius fit the least accurate method, with the widest intervals on both Ea and the pre-exponential factor ([Cohen & Saguy 1985, doi:10.1111/j.1745-4549.1985.tb00726.x; abstract](https://cris.huji.ac.il/en/publications/statistical-evaluation-of-arrhenius-model-and-its-applicability-i/)).
- Choosing a reference temperature T_ref well can remove the Ea-k_ref correlation for a single rate constant ([Schwaab, Lemos & Pinto 2008; search-level](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)).

With data only at 20–25 °C, 1/T spans a sliver (about 0.00335–0.00341 K⁻¹). Even with T_ref set near 22.5 °C, only the rate at T_ref is constrained. The fix has three parts: centre T_ref inside the data range, give Ea an **informative prior** from Hass (fitted over 5–20 °C) or from the literature, and report the prior-to-posterior contraction for Ea, which shows whether the tomato data said anything at all. Importing Hass's Ea is itself a transferred assumption. It needs its own test (tomato prediction at a held-out temperature) before any "fitted values carry over" claim, and the current tomato data cannot supply that temperature.

Labs that use different protocols should not be pooled through one random effect. The scope report notes a series that starts at breaker but is labelled mature green ([scope report](Hass%20tomato%20transfer%20ISEF%20scope.md)). A lab effect would absorb biology and protocol together. Better practice is:
- lab-specific observation offsets or scale factors and lab-specific noise SDs, kept separate from the kinetic parameters;
- a lab-level discrepancy term with an informative prior, following Kennedy & O'Hagan's framework of simulator output plus discrepancy plus noise ([Kennedy & O'Hagan 2001, doi:10.1111/1467-9868.00294; search-level](https://ideas.repec.org/a/bla/jorssb/v63y2001i3p425-464.html)).

That prior is necessary because ignoring discrepancy gives "biased and over-confident" parameters, while modelling it confounds it with the parameters unless its prior is informative ([Brynjarsdóttir & O'Hagan 2014, Inverse Problems 30:114007; abstract](https://tonyohagan.co.uk/academic/abs/simmach.html)). Until then, fitted tomato values such as Ea_clim, Km_clim and theta should be read as best-fit tuning values, not physical constants.

The leave-one-lab-out (LOLO) design with refitting is the exact estimand and should stay; it should not be replaced with a PSIS-LOO shortcut. With 4–5 labs the lab-level SD is weakly identified, so report results under at least two τ priors. The synthetic recovery bias (**11 of 12 replicates above the truth**, with Km_clim not identifiable) is consistent with a likelihood ridge plus bounds ([Ailsa Craig STATUS](../docs/ailsa_craig_STATUS.md)). Recovery should be reported for identifiable combinations, such as the rate at T_ref, rather than for individual parameters.

One further test would make the tomato work match how transfer success is judged in the literature: does a model that shares *all* kinetic parameters across labs, with only lab-specific starting ripeness, predict as well as one with free kinetics for each lab?

## Five claims look new, and the field's reviews are asking for them

The forward-citation sweep found **37 works citing Gwanpua 2018 in OpenAlex, and none recalibrates or attaches ML to its ethylene module** ([OpenAlex record for doi:10.1016/j.postharvbio.2017.10.002; metadata only](https://doi.org/10.1016/j.postharvbio.2017.10.002)). The notes also flag a bibliographic check: the project's scope report gives the author order as East, Qian & Gwanpua, which should be confirmed before submission.

Postharvest SciML papers since 2024 all test temporal extrapolation only (predicting later days), never other temperatures, treatments or cultivars:
- a kiwi-softening PINN ([Ma, Turan & Schutyser 2025, doi:10.26434/chemrxiv-2025-t2r5k; abstract](https://doi.org/10.26434/chemrxiv-2025-t2r5k));
- an avocado stem-end-rot PINN ([Guo & Chauhan 2026, doi:10.64898/2026.10.29.762723; abstract](https://doi.org/10.64898/2026.10.29.762723));
- a tomato "Bi-PINN" that matched plain ResNet18 accuracy ([Rashmi & Dakshayini 2026, doi:10.3390/agriengineering8110504; abstract](https://doi.org/10.3390/agriengineering8110504)).

Searches combining simulation-based inference with crop, fruit, postharvest or food kinetics returned no applied study ([Deistler et al. 2025 names particle physics, astrophysics and neuroscience as SBI's discovery fields; full text, partly read](https://arxiv.org/abs/2508.12939)). The one openly reproducible tomato ripening ODE with calibration and validation data is a pathway-level ethylene-signalling model. It has no colour or firmness, which makes it a candidate external testbed rather than a substitute ([Nguyen et al. 2025, doi:10.1093/jxb/eraf055; abstract](https://doi.org/10.1093/jxb/eraf055); data [doi:10.48804/CRRW03; metadata only](https://doi.org/10.48804/crrw03)).

| Claim | Status | Safe wording |
|---|---|---|
| Amortised NPE for a fruit-ripening (ethylene) ODE | Apparently new as an application; the methods (MDN, masks, design conditioning) have precedents | "To our knowledge (OpenAlex, Semantic Scholar and web searches to Dec 2026), the first application of amortised simulation-based inference to a postharvest ripening model" |
| Neural emulator plus hierarchical Bayes for barrel-level ripening parameters | Apparently new as an application | Same scoping; report the null result |
| Any ML attached to the Gwanpua ethylene module | Apparently new (0 of 37 citers) | "First re-use of the module as a quantitative object" |
| Held-out-temperature and held-out-treatment testing of postharvest SciML | Apparently new; the published papers test time only | Strongest positioning claim |
| UDE with symbolic distillation in a softening equation | Application new; method class already done (avocado PINN, tomato KiNN, kiwi PINN) | Claim the identifiability negative result, not "first hybrid" |
| "First SBI in plant science" | Not checked (crop-model calibration not searched) | Do not claim |

The field's own reviews ask for what the project does. Xiong et al. say AI shows value "only when tightly anchored to" explicit mechanisms, and list uncertainty quantification, external validation and defined applicability domains as prerequisites ([Xiong, Zhu & Sun 2026, doi:10.1016/j.tifs.2026.105824; abstract](https://doi.org/10.1016/j.tifs.2026.105824)). A 2026 digital-twin review finds no cross-cultivar or cross-season transfer protocols and no standardised uncertainty reporting ([Jayavigneshwaran & Dishri 2026, doi:10.3389/fsufs.2026.1932749; full text, partial](https://doi.org/10.3389/fsufs.2026.1932749)). Defraeye et al.'s founding digital-twin review proposed using expensive physics models "to generate large datasets to train less expensive ML models", and warned against "un-validated twins" ([Defraeye et al. 2021, doi:10.1016/j.tifs.2021.01.025; full text](https://doi.org/10.1016/j.tifs.2021.01.025)). An 8 ms calibrated Gwanpua posterior is exactly that component. It should be framed as a demonstrated ripening engine, not as a twin, because there is no live sensor loop.

Two biological findings bear on the project's single initial-state parameter. The avocado PINN abstract says the pre-climacteric state "cannot be described by a single state variable" ([van der Sman et al. 2025/26; abstract](https://doi.org/10.1016/j.postharvbio.2025.113898)). Burdon & Billing found the pre-climacteric period is the main source of fruit-to-fruit variability ([Burdon & Billing 2024, doi:10.1080/01140671.2024.2363529; abstract](https://doi.org/10.1080/01140671.2024.2363529)). Whether the NPE identifies fclim0 well is therefore a scientific question in its own right.

For new external data, the most useful finds are:
- the Wageningen GreenCHAINge report: Hass softening at 18 vs 22 °C after commercial shipping, near-arrest at 7 °C, and rate depending on initial firmness. It can be digitised as a third independent Hass firmness lab ([Woltering & Paillart 2019, doi:10.18174/503785; full text, in part](https://edepot.wur.nl/503785));
- a CC BY 'Shepard' avocado cold-storage supplement whose file contents are unverified ([Marques et al. 2024, doi:10.6084/m9.figshare.26977495; metadata only](https://doi.org/10.6084/m9.figshare.26977495)).

## Twenty-four actions: free fixes first, then cheap upgrades, then new studies

The table puts fixes to existing studies first, then new methods. **Cost** uses three tags:
- **None**: no new compute;
- **Retrain**: retrain on existing simulations;
- **New runs**: new simulations, sampling or model fits.

**New protocol?** says whether the item needs a new hashed, preregistered protocol before its results are seen. "Erratum" means a reporting correction logged in place. "Post-hoc label" means an analysis of existing outputs that must be labelled as not preregistered and cannot change a frozen verdict. Runtimes are the notes' feasibility estimates for a CPU laptop with 1–2 GB free, not benchmarks.

| # | Action | Study | Cost | New protocol? | Basis |
|---|---|---|---|---|---|
| 1 | Relabel Study 1 as "conditions 1–2 met on the point rule; condition 3 not validly evaluable (nested version failed in 1 of 5 folds)". Make Study 2's cell "not evaluable" and headline 2b as "second attempt". Use met / not met / not evaluable everywhere, and propagate to SUMMARY | 1, 2, 2b | None | Erratum | Boulesteix R4; Benavoli Sec. 2 |
| 2 | Replace "Methods: research-grade" with checklist evidence. Rename "independent adversarial review" to "automated adversarial review (2 AI agents)" and log which reviewer found each erratum | All | None | Erratum | Liang et al.; DOME |
| 3 | Paired fruit-bootstrap 90% CI for UDE − GP and UDE − mechanism from the saved out-of-fold predictions, plus the Nadeau-Bengio-corrected SE as a sensitivity check | 1 | None | Post-hoc label | DOME; REFORMS 7b/7c; Benavoli Eq. 1 |
| 4 | Exact sign-flip (1,024 patterns), sign test (p ≈ 0.83), 9-df t-CI and corrected CI on the +0.005 difference; report τ's posterior as the scientific answer | 3 | None | Post-hoc label | Benavoli |
| 5 | Calibration add-ons from the trained MDN: contraction, joint HPD coverage or TARP, ECDF-band ranks, one-sided coverage, standardised median gaps and width ratios against the existing MCMC draws | 2b | None | Post-hoc label | Hermans; Deistler; Lemos; Säilynoja |
| 6 | Log-likelihood SBC test quantity (Modrák). Needs ODE solves for posterior draws, about minutes, but no training | 2b | New runs | Post-hoc label | Modrák et al. |
| 7 | Hessian null-space identifiability check on the trained UDE (ε = 1e-5, δ = 0.05) plus a 20–50-retrain profile of one or two mechanistic parameters | 1 | None (Hessian); New runs (profile) | Post-hoc label | Giampiccolo |
| 8 | Study 2c hashed pre-training amendment: design-neighbourhood counts, design-stratified SBC, Eaks mask-range check, OOD score and C2ST per Eaks series, number of capped simulations. Primary endpoint unchanged | 2c | None beyond the planned run | Yes (amendment before training) | Wang 2024; Verma 2025; Deistler |
| 9 | Rebuild the MCMC reference for T02/T05 (more spread-out ensembles, longer runs, rank-normalised R-hat, bulk/tail ESS), then C2ST of NPE against it; report alongside, not instead of, the frozen 2b verdict | 2b, 2c | New runs | Post-hoc label (secondary) | sbibm; Vehtari |
| 10 | OOD and misspecification score for every real curve (T01–T10, Eaks) from an unconditional density model trained on the simulation bank, plus an MMD test | 2b, 2c | Retrain | Post-hoc for 2b; inside item 8 for 2c | Deistler; Schmitt |
| 11 | Reporting infrastructure: filled 32-item REFORMS template, DOME summary table, a one-page simulation description per study (solver, tolerances, inputs), data/missingness table, data-flow diagram, `reproduce_all` script | All | None | No | REFORMS; DOME; MIASE |
| 12 | Provenance: `AI_USE.md` per folder, exported prompt logs with hashes, protocol-to-code conformance test before each stamp, and a student rewrite of all conclusions | All | None | No | Elsevier; ISEF table |
| 13 | Timing evidence: OSF registration or OpenTimestamps proof for every future protocol; retro-archive existing ones, labelled; prior-knowledge field per "author", including AI agents; Zenodo/OSF DOI release | All | None | Applies to all future protocols | OSF template; git-ots; REFORMS 2a/2b |
| 14 | **Study 3b**: non-centred NUTS (NumPyro, or the PyTorch MALA fallback if JAX will not install), sampler clamped to the emulator's ±3 box, half-normal or half-t τ under two priors, divergences and rank R-hat reported, fold-specific priors, exact 2-reading refits, persistence and restart-at-reading-2 baselines, CRPS / log predictive density / 50% and 90% coverage | 3 | New runs | Yes | Betancourt; Riha; Gneiting & Raftery |
| 15 | Deep-ensemble emulator (5 seeds) with ensemble variance added to the likelihood or mixed posteriors; Bastos diagnostics on 200–500 fresh ODE runs drawn from the posterior | 3b | Retrain + New runs | Yes (inside 14) | Bastos & O'Hagan; Roberts et al. |
| 16 | **Study 1b**: closed-box ethylene input for box non, constant inputs removed, network monotone in ethylene, weight decay swept by inner CV with 20–50 starts and matched step counts, LOTO as primary with an input-range table, E-SINDy or stability selection inside folds with a rational (SINDy-PI) library and AICc | 1 | New runs | Yes | Philipps; Fasel; Maddu; Loman & Baker |
| 17 | Non-neural comparators inside 1b: profile-then-regress rate laws and a GP latent-force (log-GP rate) model | 1b | New runs | Yes (inside 16) | Riezzo; Álvarez et al. |
| 18 | NPE robustness upgrades: 5-member ensemble, balanced NPE, credible levels recalibrated from SBC coverage, neural-spline-flow ablation scored by C2ST | 2b/2c follow-up | Retrain | Yes | Hermans; Delaunoy 2023; sbi |
| 19 | Fair-baseline amortisation claim: rejection or SMC-ABC at the same budget, plus a budget curve at 10k / 30k / 120k simulations | 2b/2c follow-up | Retrain + New runs | Yes | sbibm |
| 20 | Noise-model sensitivity: new bank with AR(1) or Student-t noise, comparing real-data posteriors (SA-ABI style); L-C2ST at each real observation | 2b/2c follow-up | New runs | Yes | Elsemüller 2024; Linhart |
| 21 | **Tomato hierarchical Bayes**: shared kinetics, informative Hass or literature Ea prior with T_ref ≈ 22.5 °C, lab random effect on distance-to-threshold starting ripeness, lab-specific offsets and noise, two τ priors, shared-versus-free kinetics test, Ea contraction, recovery reported on identifiable combinations; exact LOLO refits | Tomato | New runs | Yes (freeze test-A protocol first) | Hertog 2004/2016; Cohen & Saguy; Brynjarsdóttir & O'Hagan |
| 22 | Bayesian experimental design for the next harvest: expected information gain on Ea and k_ref over storage temperatures and sampling days, robust over posterior draws | Hass, tomato | New runs | No (design proposal; archive before data) | Rainforth et al. 2024; Plate et al. |
| 23 | External data: digitise the WUR GreenCHAINge Hass firmness curves (third lab), open the Shepard supplement, consider Nguyen 2025 as an SBI testbed | Hass, tomato | New runs | Yes (before scoring) | Woltering & Paillart; Nguyen 2025 |
| 24 | Stretch: amortised hierarchical NPE linking 2b and 3b; flow matching, Simformer or NPE-PFN only after checking RAM; RNPE or the robust-statistics regulariser. Avoid RoPE (needs true θ), PySR (needs Julia), Bonferroni counting, and PSIS-LOO for LOLO | 2–3 | Retrain / New runs | Yes | Habermann et al.; Ward et al.; Huang et al. |

The sources behind the new-method rows are:
- Rainforth et al.'s review of modern Bayesian experimental design, which explains how expected-information-gain design became practical ([Rainforth, Foster, Ivanova & Bickford Smith 2024, doi:10.1214/23-STS915, arXiv:2302.14545; search-level](https://arxiv.org/abs/2302.14545v1));
- Plate et al., who report that optimal design of UDE training data gave "better data efficiency and extrapolation" ([Plate, Martensen & Sager, arXiv:2408.07143; abstract](https://arxiv.org/abs/2408.07143));
- Habermann et al., who describe amortised multilevel models compared against Stan ([Habermann et al. 2025, doi:10.1214/25-BA1570, arXiv:2408.13230; abstract](https://arxiv.org/abs/2408.13230));
- the robust-statistics regulariser, which works across SBI method classes ([Huang et al., arXiv:2305.15871; abstract](https://arxiv.org/abs/2305.15871)).

Items 1–13 are a few days of work, almost none of it compute, and together they close most of what a referee would flag. Item 8 has a deadline: it must be hashed before the 2c network trains. Items 14, 16 and 21 are the three new studies most worth running, because each tests a method properly that the project has so far tested only in a weakened form.

## Conclusion

The audit changes what the project's results mean more than it changes what was found. Read against the literature, Study 1 is a clean demonstration that a hybrid model's "discovered law" is unidentifiable when treatments share inputs, a failure no fruit SciML paper has reported. Study 3 shows that point MAE cannot reward hierarchical pooling when barrels barely differ, which makes the posterior of τ, not the MAE gap, the result worth reporting. Study 2b is the most promising result. It is also the one whose real-data claim rests on the thinnest evidence: two barrels, an unconverged reference, and diagnostics that an uninformative posterior would pass. The recurring lesson is that each method was judged by a test it could pass for the wrong reason, or fail for the wrong reason.

The project's distinctive asset is its testing design, not any single network. Held-out temperatures and treatments, preregistered protocols and honest negatives are exactly what the field's 2026 reviews say is missing. Making that design verifiable (public timestamps, intervals, proper scores, converged references, logged AI provenance) is cheaper than any new model and worth more to a reader. The frozen Study 2c test on Eaks 1983 is the first chance to show the amortised posterior working on a lab it has never seen. If it is strengthened before training, it can produce a defensible result whichever way it comes out.
