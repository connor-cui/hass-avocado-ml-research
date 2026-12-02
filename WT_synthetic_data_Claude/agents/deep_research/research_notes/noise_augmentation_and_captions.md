# Multiplicative Gaussian noise augmentation for small scientific time series, and beginner-readable figure captions

Context being fact-checked: each published mean ethylene reading y (uL/kg/h; 5-12 readings per tomato experiment) is copied 2,000 times as y* = y(1 + e), e ~ N(0, s^2), s = 0.05. Here s is an assumed sensitivity setting, not a measured error.

Research limits: PMC and some journal pages (J Cell Biol, PMC mirrors) returned bot checks or 403 errors. Where I saw only search excerpts and not the full text, I say so.

## 1. Why noise injection is used as augmentation, and when relative (multiplicative) noise fits better than additive noise

### Takeaway
Adding small random noise to training inputs is an established regularization and augmentation technique. Bishop (1995) showed that, for small noise, it is equivalent to Tikhonov regularization. Time-series surveys define "jittering" as additive Gaussian noise and "scaling" as multiplication by a random factor near 1. Relative noise fits measurements whose error grows with the size of the value (roughly constant coefficient of variation, CV). Two consequences follow from y* = y(1+e): the spread is proportional to y, and a reading of exactly 0 stays 0 in every copy.

### Cited Findings
- Bishop, C. M. (1995). "Training with Noise is Equivalent to Tikhonov Regularization." *Neural Computation* 7(1): 108-116. DOI 10.1162/neco.1995.7.1.108. For a sum-of-squares error and small noise amplitude, training with added input noise is equivalent to a Tikhonov regularizer that involves only first derivatives of the network function. Direct minimization of the regularized error is a practical alternative to training with noise. An earlier small-noise expansion is credited to Webb (1993). — [Aston Research Portal](https://research.aston.ac.uk/en/publications/training-with-noise-is-equivalent-to-tikhonov-regularization/); [PDF copy](https://pages.cs.wisc.edu/~yliang/cs760_fall18/Bishop_Noise.pdf)
- Iwana, B. K. & Uchida, S. (2021). "An empirical survey of data augmentation for time series classification with neural networks." *PLOS ONE* 16(7): e0254841. DOI 10.1371/journal.pone.0254841. Jittering is "the act of adding noise to time series", typically Gaussian noise at each time step. Its σ is a hyperparameter that must be chosen in advance (σ = 0.03 in their evaluation, following Um et al.). — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0254841)
- Iwana & Uchida state the assumption behind jittering: unseen test patterns differ from training patterns "only ... by a factor of noise". They note that the assumption fails for some datasets, such as contour-based ones. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0254841)
- Iwana & Uchida define scaling as changing "the global magnitude, or intensity, of a time series by a random scalar value". In their evaluation the scalar was drawn from a Gaussian with mean 1 and σ = 0.2. The same multiplier is applied to the whole series. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0254841)
- Iwana & Uchida report that jittering, scaling and magnitude warping gave similar results with modest overall effects on accuracy. They evaluated 12 methods on 128 UCR datasets with 6 network types. Their motivation was that only 12 of the 128 UCR 2018 datasets have more than 1,000 training patterns. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0254841)
- Um, T. T. et al. (2017). "Data Augmentation of Wearable Sensor Data for Parkinson's Disease Monitoring using Convolutional Neural Networks." ICMI 2017. DOI 10.1145/3136755.3136817. Jittering is described as simulating additive sensor noise. Scaling multiplies a window by a random scalar and can change the label when the class depends on intensity. The authors report that label-preserving transforms are not obvious for sensor data. Accuracy improved from 77.54% to 86.88% with appropriate augmentation. — [arXiv 1706.00527](https://arxiv.org/pdf/1706.00527)
- Multiplicative (proportional) measurement error is commonly written X* = δX with E(δ) = 1 and Var(δ) = K. The error SD then scales with the true value, which gives a constant CV. On the log scale the error becomes additive with constant variance. — [ASA JSM 2016 proceedings paper](https://ww2.amstat.org/meetings/proceedings/2016/data/assets/pdf/389704.pdf); [R nlme varConstProp documentation](https://www.rdocumentation.org/packages/nlme/versions/3.1-166/topics/varConstProp)
- Rocke, D. M. & Lorenzato, S. (1995). "A two-component model for measurement error in analytical chemistry." *Technometrics* 37(2): 176-184. A purely proportional error model breaks down near zero, where an additive component dominates and the CV rises. Their model combines additive and proportional error. — [Rocke & Lorenzato PDF](https://dmrocke.ucdavis.edu/Class/BIM283.2025.Winter/Rocke%20and%20Lorenzato%201995.pdf)
- R's nlme package implements this two-component (additive plus proportional) variance structure as `varConstProp`. — [rdocumentation](https://www.rdocumentation.org/packages/nlme/versions/3.1-166/topics/varConstProp)

### Inferences
- With y* = y(1+e), E[y*] = y and SD(y*) = s·|y|. At s = 0.05 every copy has a 5% CV, so a reading of 29 uL/kg/h gets SD ≈ 1.45, and a reading of 1 gets SD 0.05. This follows from the definition and needs no citation.
- A reading of 0 (for example day 0 in the real tomato data, emission [0,1,11,29,10]) gives y* = 0 for all 2,000 copies. Relative noise therefore cannot represent uncertainty at or near zero. This matches Rocke & Lorenzato's point that a pure proportional model fails at low values. Text should say this outright and not imply that zero readings were "perturbed".
- Choosing relative over additive noise is a modeling judgment. It is justified if instrument or biological error scales with level, but no source here establishes a constant CV for tomato ethylene readings. "s = 0.05" should keep the label "assumed".
- s = 0.05 lies within the range of σ values used in the time-series literature (0.03 for jitter, 0.2 for scaling, both in Iwana & Uchida). Those values are conventions from ML benchmarks, not measurements, and do not validate 0.05 for ethylene.
- A distinction matters for the notebook. Um et al. and Iwana & Uchida scale a whole series with one multiplier, while the method under check (as described) draws an independent e for each reading. Notebook text should say which of the two is used. Per-reading draws break the correlation between days. One draw per series keeps the shape and changes only the level.

### Gaps
- I found no published measured CV for ethylene readings from cherry tomato GC or sensor data. It cannot be cited, so 5% stays an assumption.
- I did not find a canonical textbook statement that "relative noise is preferred when error is proportional". The justification above is assembled from measurement-error literature and is a standard but implicit convention.

## 2. Normal-distribution coverage at s = 0.05, and the chance of a negative value

### Takeaway
Yes. About 68.3% of e values fall within ±s and 95% within ±1.96s (95.45% within ±2s). At s = 0.05 a negative y* requires e < -1, a point 20 SDs below the mean. Its probability is about 2.8 × 10^-89, effectively zero, so clipping at zero would never trigger in practice.

### Cited Findings
- NIST/SEMATECH e-Handbook of Statistical Methods, §6.5.1 "What do we mean by 'Normal' data?": 68.27% of the population falls within μ ± 1σ, 95.45% within μ ± 2σ and 99.73% within μ ± 3σ. — [NIST e-Handbook 6.5.1](https://www.itl.nist.gov/div898/handbook/pmc/section5/pmc51.htm)
- Computed with `scipy.stats.norm` in this session (a calculation, not a citation). P(|Z| ≤ 1) = 0.6827, P(|Z| ≤ 1.96) = 0.9500 and P(|Z| ≤ 2) = 0.9545. For s = 0.05, P(e < -1) = Φ(-20) ≈ 2.75 × 10^-89. The 2.5th and 97.5th percentiles of the multiplier (1+e) are 0.902 and 1.098. In other words, about 95% of copies fall within ±9.8% of the published value. — computed (scipy; no URL)

### Inferences
- Correct plain-language wording: "about 68% of copies lie within ±5% of the published value and about 95% within ±10% (strictly ±9.8%)". The phrase "within ±2s" gives 95.45%, and "±1.96s" gives 95.0%. Either is acceptable if stated precisely.
- Any clipping or truncation code (for example `max(y*, 0)`) is harmless at s = 0.05. It would distort the distribution at larger s: clipping piles probability mass at 0 and raises the mean above y. Truncating and redrawing also raises the mean. At s = 0.5 the negative probability is Φ(-2) ≈ 2.3%, which is not negligible. That figure comes from the same 2σ value above.

### Gaps
- None for the arithmetic. No external source was needed beyond the NIST normal-coverage table.

## 3. Known pitfalls: leakage, pseudo-replication, SE vs SD, clipping

### Takeaway
(a) Augment only after splitting, and split by the independent unit (experiment or publication), never by individual copy. (b) The 2,000 copies are not 2,000 independent observations: the real n stays the number of independent measurements. (c) A published SE describes how precise the mean is, not the fruit-to-fruit spread. Converting it needs n (SD = SE·√n), and an SE must never be reused as an SD without n. (d) Clipping is negligible at s = 0.05 but would bias results at larger s.

### Cited Findings
**Leakage and group splits**
- scikit-learn, "Common pitfalls and recommended practices": leakage occurs "when information that would not be available at prediction time is used when building the model", which gives "overly optimistic performance estimates". The page advises: "Always split the data into train and test subsets first, particularly before any preprocessing steps". It also says "never call `fit` on the test data". In its example, feature selection on all data gave 0.76 accuracy on pure noise versus 0.5 (chance) when done after the split. — [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
- scikit-learn cross-validation guide: the i.i.d. assumption "rarely holds in practice". When data have group structure ("samples collected from different subjects, experiments, measurement devices"), "it is safer to use group-wise cross-validation". Also: "all the samples in the validation fold [must] come from groups that are not represented at all in the paired training fold" (GroupKFold). — [scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- Kapoor, S. & Narayanan, A. (2023). "Leakage and the reproducibility crisis in machine-learning-based science." *Patterns* 4: 100804. The paper gives a taxonomy of 8 leakage types and found leakage in at least 294 papers across 17 fields. In their civil-war case study, complex models lost their advantage over logistic regression once leakage was fixed. — [PMC10499856](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856); [project page](https://reproducible.cs.princeton.edu/)
- Augmenting before the split puts copies derived from training points into the test set. A preprint on ML in anthropology reports that bootstrapping before the split can give near-100% accuracy on random data, and that augmentation before splitting contaminates train and test in a similar way. (Preprint, not peer reviewed as seen.) — [arXiv 2209.02811](https://arxiv.org/pdf/2209.02811)
- A migraine-classification preprint found that applying SMOTE before partitioning inflated accuracy, and performance dropped substantially once augmentation was restricted to training folds. (Preprint; case study only.) — [arXiv 2605.23453](https://arxiv.org/pdf/2605.23453)
- A Mendeley dataset/paper ("Towards Reliable Data Augmentation in Machine Learning") reports pre-split augmentation inflating mAP50 by up to 66 percentage points in tomato-disease and rice-pest detection. I could not confirm the venue. — [Mendeley Data](https://data.mendeley.com/datasets/f9k79z29rp/1)

**Pseudo-replication / inflated effective n**
- Hurlbert, S. H. (1984). "Pseudoreplication and the Design of Ecological Field Experiments." *Ecological Monographs* 54(2): 187-211. DOI 10.2307/1942661. Pseudoreplication is the use of inferential statistics to test treatment effects where treatments are not replicated or replicates are not statistically independent. It is described as testing with an error term inappropriate to the hypothesis. It was found in 27% of 176 reviewed experimental studies, and in 48% of those that used inferential statistics. — [UBC PDF](https://www.zoology.ubc.ca/~bio501/R/readings/hurlbert%201984%20ecol%20monogr%20-%20pseudoreplication.pdf); [JSTOR](https://www.jstor.org/stable/1942661)

**SE vs SD**
- Altman, D. G. & Bland, J. M. (2005). "Standard deviations and standard errors." *BMJ* 331: 903. DOI 10.1136/bmj.331.7521.903. SD "is a measure of variability" of individual values. SE is "a measure of the precision of the sample mean". The SE "depends on both the standard deviation and the sample size", while the SD does not tend to change with sample size. The BMJ asks authors to "indicate clearly whether the standard deviation or standard error is being quoted". — [BMJ](https://www.bmj.com/content/331/7521/903)
- The same note cites a review of 88 articles (2002) in which 14% did not say which measure was reported. (Seen in excerpts.) — [BMJ](https://www.bmj.com/content/331/7521/903)
- Krzywinski, M. & Altman, N. (2013). "Points of significance: Error bars." *Nature Methods* 10: 921-922. DOI 10.1038/nmeth.2659. SD, SEM and CI bars show different things. In 2012 Nature Methods figures, s.d. and s.e.m. were used about equally (45% vs 49%) and 95% CIs only once. Error-bar meaning is often misread. (Seen in excerpts only.) — [Nature Methods](https://www.nature.com/articles/nmeth.2659)

### Inferences
- For this project, a model is calibrated only against real tomato points, so the leakage risk is mainly evaluation leakage. If augmented copies of a reading are used both in fitting and in a "test", the test is not independent. Copies from one publication or experiment form a single group and should stay together on one side of any split. This follows from the scikit-learn group rule and matches the AGENTS.md rule against splitting shared-calibration scenarios as independent train/test examples.
- Pseudo-replication applies directly. 2,000 copies of each of 5-12 means do not raise n. Any SE, p-value or CI computed by treating the copies as independent would be far too narrow (by roughly √2000 ≈ 45×, if the copies were wrongly counted as n). The independent unit is the published mean (or the fruit or replicate behind it). The 45× factor is an arithmetic illustration, not a sourced result.
- SE vs SD: the project's primary tomato source calls its Figure 2 error bars SE from three repeats (per AGENTS.md). Fruit-to-fruit SD would be roughly SE·√3 ≈ 1.73·SE, and only if each repeat is one independent fruit or batch. Without a confirmed n, the SE cannot be turned into a fruit-level spread. s = 0.05 should not be described as derived from those error bars unless that calculation was actually done.
- Clipping: see Section 2. It is irrelevant at s = 0.05, and code or text that mentions clipping should say it essentially never fires.

### Gaps
- I found no peer-reviewed benchmark that quantifies pre-split augmentation leakage across many datasets. The evidence consists of ML-library guidance plus case studies and preprints.
- The full text of Cumming, Fidler & Vaux (2007), "Error bars in experimental biology" (*J Cell Biol* 177:7-11, DOI 10.1083/jcb.200611141), was blocked (403). Its rules, such as "describe error bars in the legend" and "state n", are widely cited, but I could not quote them directly here.

## 4. Describing results from augmented data honestly

### Takeaway
Results from noise-perturbed copies of published means are a sensitivity (robustness) analysis under an assumed error level. They show how much an output would move if the readings were about 5% different. They are not new evidence, they are not measured uncertainty, and they do not validate the model.

### Cited Findings
- Iwana & Uchida's jittering rests on the stated assumption that new data differ from training data "only ... by a factor of noise". Augmentation encodes an assumption and does not observe new variation. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0254841)
- Um et al. warn that transforms which seem harmless can change the meaning of the data (label) when the signal's magnitude carries information. — [arXiv 1706.00527](https://arxiv.org/pdf/1706.00527)
- Hurlbert (1984): inference that uses non-independent "replicates" as if independent is invalid. Copies generated from one value are the extreme case. — [UBC PDF](https://www.zoology.ubc.ca/~bio501/R/readings/hurlbert%201984%20ecol%20monogr%20-%20pseudoreplication.pdf)
- Kapoor & Narayanan (2023): leakage produces overoptimistic claims, and much apparent performance disappears once it is removed. — [PMC10499856](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856)

### Inferences (recommended wording; this is judgment, not a sourced rule)
- Use: "We repeated the analysis on 2,000 perturbed copies of each published mean (each value changed by a random ±5%-scale amount, an assumed setting) to see how sensitive the result is to small reading errors."
- Avoid: "2,000 samples", "expanded dataset", "measured variability", "95% confidence interval", "validated on synthetic data", "noise from the experiment".
- State the n that matters: "Based on N published means from M experiments."
- Say what the spread is: a spread of results under assumed 5% relative noise. It is not uncertainty in the true ethylene rate and not fruit-to-fruit variation.
- Mention that zero readings are unchanged by relative noise.
- These match AGENTS.md: synthetic trajectories are never treated as independent measurements, calibration is not validation, and designed envelopes are not called confidence intervals.

### Gaps
- I found no single authoritative guideline that prescribes wording for augmentation-based sensitivity results in the natural sciences. The wording above is synthesized from the leakage and pseudo-replication literature.

## 5. Writing figure captions a beginner can read; percentile bands vs confidence intervals

### Takeaway
Captions are required, not optional. They should explain how to read the figure and say what cannot be shown graphically. They should define every axis (with units), marker, line, band and error bar, and give n and its unit. They should also state which data are measured and which are generated. A band showing the spread of simulations (for example the 2.5th-97.5th percentiles of 2,000 perturbed runs) is a percentile or prediction-spread band, not a confidence interval, and should be labeled that way.

### Cited Findings
- Rougier, N. P., Droettboom, M. & Bourne, P. E. (2014). "Ten Simple Rules for Better Figures." *PLoS Comput Biol* 10(9): e1003833. DOI 10.1371/journal.pcbi.1003833. The rules are: (1) Know Your Audience; (2) Identify Your Message; (3) Adapt the Figure to the Support Medium; (4) Captions Are Not Optional; (5) Do Not Trust the Defaults; (6) Use Color Effectively; (7) Do Not Mislead the Reader; (8) Avoid "Chartjunk"; (9) Message Trumps Beauty; (10) Get the Right Tool. — [PLOS Comput Biol](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)
- Rule 4 quote: "The caption explains how to read the figure and provides additional precision for what cannot be graphically represented." — [PLOS Comput Biol](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)
- Rule 1: "Student audiences require special care since the goal for that situation is to explain a concept." Rule 7 warns against visually leading readers to believe "something that does not exist in your data". — [PLOS Comput Biol](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)
- Labels and units "must be provided elsewhere in your article or be written very clearly on the figure". — [PLOS Comput Biol](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)
- Altman & Bland (2005): readers must be told whether a spread is SD or SE. — [BMJ](https://www.bmj.com/content/331/7521/903)
- Krzywinski & Altman (2013): SD, SEM and CI bars convey different things and are often misinterpreted, so the caption must say which is shown. A CI is an interval estimate for a population quantity. (Seen in excerpts.) — [Nature Methods](https://www.nature.com/articles/nmeth.2659)
- Nature Structural & Molecular Biology editorial (2010): scale bars, error bars and extra notation such as asterisks and arrows should all be defined in the legend. (Seen via search excerpt.) — [NSMB 2010 editorial PDF](https://www.nature.com/articles/nsmb1010-1163.pdf)
- Secondary sources (not Nature's own page; verify before citing as Nature policy) say Nature-style legends begin with a brief title for the whole figure, then describe each panel and its symbols, and state n and what n counts. — [Manusights blog](https://manusights.com/blog/nature-figure-guidelines)

### Inferences (checklist synthesized from the above; convention, not a single rule)
A beginner-readable notebook caption should include:
1. A one-sentence title saying what the figure shows (Rougier Rule 2: the message).
2. Each axis's quantity and unit, in plain words, for example "Ethylene production (uL per kg of fruit per hour)" and "Days after harvest at 25 °C". Hue in HSV degrees should be stated as degrees.
3. What each marker or line is, with measured and generated data kept separate. For example: "Dots are published measured means; the line is the model prediction; the shaded band is from generated (synthetic) copies."
4. What the band means and how it was made. For example: "Shaded band: middle 95% (2.5th-97.5th percentiles) of 2,000 model runs, each fitted to readings changed by random ±5% noise (assumed level)."
5. Error bars: SD or SE, and n with its unit ("SE, n = 3 repeats, as reported by the source").
6. What the figure does not show, for example: "The band is not a confidence interval and not measured fruit-to-fruit variation; zero readings have no spread under relative noise."
7. The real n of independent data behind it.

Percentile band vs CI, as used in this notebook (judgment, based on the definitions above): a CI is an inferential statement about an unknown parameter that depends on sample size and a sampling model (Altman & Bland; Krzywinski & Altman). A band of percentiles across simulated runs under an assumed s describes how the output responds to the assumed input noise. Its width is set by the chosen s, not by the data, and it does not shrink with more real data. Call it a "sensitivity band" or "spread of simulated runs (2.5th-97.5th percentile)".

### Gaps
- I could not retrieve Nature's own author-guidelines page or the full Cumming et al. (2007) text. Nature-specific legend requirements above come from secondary sources.
- I found no controlled study measuring beginner comprehension of captions. The guidance here is expert convention and journal policy, not experimental evidence.
