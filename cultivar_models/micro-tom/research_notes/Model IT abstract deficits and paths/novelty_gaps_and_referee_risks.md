# Novelty gaps and referee risks for the Micro-Tom ethylene-model study

AI-written (Claude), 2026-12-13. Development-side material only; nothing from a sealed folder was opened. "Verified DOI" means the DOI resolved on the Crossref API to the stated title, first author, year and journal during this session. "(abstract/snippet only)" means I saw only an abstract, record page or search-result summary, not the full text. "(derived)" marks my own reasoning, not a published finding. Searches were limited (about 15 tool calls), so "not found" means not found in these searches, not proven absent.

## Has any study compared a mechanistic fruit-ethylene or ripening ODE model with a shape-invariant / SITAR / functional-data comparator on held-out laboratories, and are tomato ethylene models validated across labs or cultivars?

### Takeaway
I found no published comparison of a mechanistic ethylene or ripening model against SITAR, FPCA or any shape-invariant comparator, and no leave-one-lab-out test of a fruit-ethylene model. Existing tomato and peach ethylene models were tested on their own lab's data, on mutants, or on treatments within one dataset. This gap is real and citable, but it is a gap in validation design, not a positive result: our own test of it says the mechanistic model loses.

### Cited findings
- The source model: Gwanpua, Qian & East (2018), "Modelling ethylene regulated changes in 'Hass' avocado quality", *Postharvest Biology and Technology* 136:12-22, calibrated on ethylene efflux, firmness and skin hue at 5, 10 and 20 C in air or 1 or 10 uL/L ethylene. Verified DOI [10.1016/j.postharvbio.2017.10.002](https://doi.org/10.1016/j.postharvbio.2017.10.002). Crossref lists Gwanpua as first author; one library record lists East first ([CAS record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)), so cite the Crossref order.
- Van de Poel et al. (2014) built a transcriptomics-based kinetic model of ethylene biosynthesis in tomato, calibrated on transcript, protein and metabolite data and validated against ripening mutants described in the literature. Verified DOI [10.1111/nph.12685](https://doi.org/10.1111/nph.12685) (abstract/snippet only). Mutant validation is a different kind of out-of-sample test from held-out labs.
- A 2024 Leuven preprint presents an integrated kinetic model of ethylene biosynthesis and signalling in ripening and stored tomato; the search summary describes its validation as off-vine fruit of the same cultivar and seasons ([bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf), abstract/snippet only, not peer reviewed).
- ETHY (Génard & Gouble 2005, *Plant Physiology*) was tested against peach data from 3 years under different leaf:fruit ratios and irrigation, not across labs or cultivars; it is highly sensitive to ACO/ACS parameters, ATP production, skin permeability, fruit growth and temperature. Verified DOI [10.1104/pp.105.063339](https://doi.org/10.1104/pp.105.063339); [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401).
- A Japanese study fitted a sigmoid relation between pericarp colour and cumulative ethylene across several tomato varieties with R2 = 0.97, except one variety (PK353) that did not fit ([Food Preservation Science 37(2):61](https://www.jstage.jst.go.jp/article/jafps/37/2/37_61/_article/-char/en), snippet only). This is the closest cross-cultivar test found, but it is empirical and descriptive, not a forecast.
- Cultivars differ in ethylene emission level in a plant-factory comparison ('Endeavour' lower, 'Rinnka409' higher than Japanese cultivars) ([AGRIS record](https://agris.fao.org/search/en/records/67597619c7a957febdf78e20), abstract only). This supports treating cultivar as a real source of between-series variation.
- SITAR (Cole et al. 2010) is a shape-invariant mixed model with random size, tempo and velocity, introduced for describing pubertal growth. Verified DOI [10.1093/ije/dyq115](https://doi.org/10.1093/ije/dyq115).
- A 2025 preprint states SITAR's main drawback is that it "cannot readily predict trajectories for new individuals" without re-estimation ([Deep-SITAR, arXiv 2505.09506](https://arxiv.org/pdf/2505.09506), snippet only, preprint).
- The nearest comparator study found compares FPCA with SITAR (not a mechanistic model) for estimating height curves from limited data, using leave-one-out permutation; SITAR is described as reliable with few, variable measurement points but struggling with short, incomplete data ([Králík et al. 2021, *Children*, PMC8535004](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8535004/), abstract only; DOI lookup on Crossref failed during the session).
- Analogies for "mechanistic models lose on prediction" are already in the project's repair report: tumour growth (Benzekry et al. 2014, verified DOI [10.1371/journal.pcbi.1003800](https://doi.org/10.1371/journal.pcbi.1003800)) and the Ebola challenge and phenology transfer cited there ([phase 7 repair report](../../results/phase7_repair_research.md)).

### Inferences
- Defensible novelty wording (derived): "To our knowledge, this is the first leave-one-lab-out, cold-start test of a mechanistic climacteric-ethylene model against a shape-invariant (SITAR) comparator and a naive baseline." Every qualifier matters. Drop "first" if a reviewer can name a counter-example; "to our knowledge" plus a stated search scope is the honest form.
- The study is also, to my knowledge, the first transfer of the Gwanpua avocado structure to tomato (derived from not finding one; low confidence because I did not run a dedicated citation search on papers citing Gwanpua 2018).
- A reviewer will say SITAR was not designed for cold-start prediction (Deep-SITAR snippet). That cuts both ways: it makes SITAR a weaker comparator, so the mechanistic model losing to it is a stronger negative finding, not a weaker one (derived).

### Gaps
- I did not search forward citations of Gwanpua 2018, Van de Poel 2014 or ETHY systematically (Google Scholar "cited by" was not used). A forward-citation check is the main remaining step before claiming "first".
- I did not find whether Hertog, Tijskens or Schouten models were ever tested across labs. Their batch work stays within one grower chain or lab (see question 4).

## Is Micro-Tom used in postharvest ethylene kinetic modelling, and are its climacteric kinetics known to differ from standard cultivars?

### Takeaway
I found no postharvest ethylene kinetic model built on Micro-Tom, and no published side-by-side measurement of Micro-Tom versus a standard cultivar's climacteric ethylene curve (timing or peak height). Micro-Tom's genetics give a reviewer an obvious reason to doubt transfer: it carries dwarf (brassinosteroid) and self-pruning mutations.

### Cited findings
- Micro-Tom carries mutations in SELF-PRUNING (SP) and DWARF (D); the d allele mis-splices a brassinosteroid biosynthesis gene, and a further mutation shortens internodes (Martí et al. 2006, *J. Exp. Bot.* 57:2037-2047). Verified DOI [10.1093/jxb/erj154](https://doi.org/10.1093/jxb/erj154) (abstract/snippet only; the abstract does not address ripening).
- Micro-Tom is promoted as a model system that collects developmental mutants in one background (Carvalho et al. 2011, *Plant Methods*). Verified DOI [10.1186/1746-4811-7-18](https://doi.org/10.1186/1746-4811-7-18) (title verified; content not read).
- Chen, Tang, Fei & Giovannoni (2024), *Horticulture Research* 11:uhae199, harvested Ailsa Craig, M82, Micro-Tom, TS-272, TS-665 and *S. pimpinellifolium* at 7-30 days post-anthesis (DPA) and kept them on one lab bench for 42 days. Verified DOI [10.1093/hr/uhae199](https://doi.org/10.1093/hr/uhae199); full text read from the [NSF PAR copy](https://par.nsf.gov/servlets/purl/10567270).
  - The ethylene result ("peak ethylene was also reduced and the decline in ethylene ... was also extended" in 20- and 15-DPA harvests) appears in the Ailsa Craig paragraph, next to "All Ailsa Craig fruits attained visual red coloration". The text does not report Micro-Tom ethylene curves. I read the extracted text, not the figure, so check Fig. 1f before citing.
  - For Micro-Tom the paper says only that the earliest-harvested fruit "do not turn full red even when we have kept them as long as 90 days", and that its brassinosteroid mutation "can influence pigment accumulation, making such phenotypes difficult to interpret".
  - Ethylene was measured with at least three fruits held together in one closed container as a biological replicate.
- Correction for the project record: the repair report ([phase7_repair_research.md](../../results/phase7_repair_research.md)) attributes the reduced-and-extended ethylene result to "15- and 20-DAA fruit" in a sentence about Micro-Tom and Ailsa Craig. Per the text, the ethylene result is Ailsa Craig, and the unit is DPA (days post-anthesis, same meaning as DAA). It should not be cited as Micro-Tom evidence.
- Ailsa Craig, the standard ethylene reference, peaks about 1-5 days after breaker, coinciding with rapid carotenoid accumulation ([SGN transcriptome paper](https://www.solgenomics.net/ftp/sgn_static_content/community/feature/papers/transcriptome_and_selected.pdf), snippet only); another study places the peak at pink ([PMC2671613](https://pmc.ncbi.nlm.nih.gov/articles/PMC2671613), snippet only).

### Inferences
- "Micro-Tom" is mainly a molecular-genetics model; using it for postharvest kinetic modelling is unusual (derived from absence in searches). That is a mild novelty point and also a risk: the data that exist are from molecular papers whose ethylene curves were secondary figures, often with few time points and pooled fruit, which is why digitisation was needed.
- Because no published Micro-Tom-versus-standard comparison of climacteric kinetics was found, the study cannot claim Micro-Tom ripens faster, slower or with a lower peak. If the abstract compares Micro-Tom with Ailsa Craig, the comparison is the project's own and must say so (derived).
- The brassinosteroid mutation is a plausible reason hue-based maturity covariates may transfer poorly (Chen et al. say so for pigment), not proven for ethylene.

### Gaps
- No source found with Micro-Tom ethylene by day after harvest or breaker-to-red duration after harvest.
- I did not check whether brassinosteroid deficiency is reported to alter ethylene biosynthesis in tomato fruit; that is a separate search a referee could prompt.

## Do published works decompose forecast error into timing and shape (double penalty, time warping, phase error), and is that decomposition a recognised contribution?

### Takeaway
Yes, the decomposition is established in meteorology and hydrology, so the method itself is not novel. What I could not find is its use for postharvest or fruit-ripening forecasts. The honest claim is "we apply a timing/form decomposition from forecast verification to ripening curves", with the hydrology and meteorology papers cited as the source.

### Cited findings
- The double penalty: a forecast with one displacement error is penalised as both a miss and a false alarm under point-wise scores. Gilleland (2021) traces it to Mass et al. (2002) ([Gilleland 2021, ASCMO 7:13](https://ascmo.copernicus.org/articles/7/13/2021)). Mass et al. (2002), *BAMS*, verified DOI [10.1175/1520-0477(2002)083<0407:DIHRPM>2.3.CO;2](https://doi.org/10.1175/1520-0477(2002)083%3C0407:DIHRPM%3E2.3.CO;2) (title verified only).
- The Spatial Forecast Verification Intercomparison Project was set up partly to find methods robust to the double penalty and classified them into filter (neighbourhood) and displacement (feature-based, deformation) methods (Gilleland et al. 2009, *Weather and Forecasting*). Verified DOI [10.1175/2009WAF2222269.1](https://doi.org/10.1175/2009WAF2222269.1) (described via Gilleland's later papers and poster, [poster](https://staff.ral.ucar.edu/ericg/Talks/Gilleland-Poster-2024.pdf)).
- Smoother forecasts are rewarded by scores susceptible to the double penalty; a 2026 metaverification preprint finds both the Fractions Skill Score and a Brier-divergence score assign higher scores to smoother forecasts ([arXiv 2603.15247](https://arxiv.org/html/2603.15247v1), preprint, snippet only). This is the mechanism behind our flat-curve wins.
- Hydrology: Series Distance (Ehret & Zehe 2011) matches hydrologically similar points (rise, recession) rather than same-time points to separate timing and amplitude errors. Verified DOI [10.5194/hess-15-877-2011](https://doi.org/10.5194/hess-15-877-2011). Seibert et al. (2016), "Disentangling timing and amplitude errors in streamflow simulations", automate it and add an error model; they argue RMSE and NSE mix both errors and are hard to use for diagnosis. Verified DOI [10.5194/hess-20-3745-2016](https://doi.org/10.5194/hess-20-3745-2016) ([article](https://hess.copernicus.org/articles/20/3745/2016/hess-20-3745-2016.html)).
- Liu et al. used cross-wavelet transforms to estimate scale-dependent timing errors in hydrographs ([Liu et al., NOAA](https://www.weather.gov/media/owp/oh/hrl/docs/Liu_et_al_JH_Nov2010.pdf), snippet only).
- Dynamic time warping has been proposed as a forecast-evaluation complement to MSE (space-weather Dst forecasts, [arXiv 2006.04667](https://arxiv.org/pdf/2006.04667), preprint) and as a fitting loss for oscillatory biological data with a constrained warping window ([arXiv 2112.13283](https://arxiv.org/pdf/2112.13283), preprint). Phenology work uses DTW, or older phase-shift terms, to realign seasonal curves ([Baumann et al. 2017](https://pages.cms.hu-berlin.de/baumamat/website/publication/baumann_2017_jag/baumann_2017_JAG.pdf)). All snippet only.
- The DTW evaluation literature warns that very large shifts cause miscounted shifts and suggests constrained windows (both preprints above). This supports our bounded ±6 d shift.

### Inferences
- What is new is the setting: separating onset timing from curve form in held-out ripening forecasts, and showing that a mechanistic model and a spline comparator share the timing error but differ in form (derived; no postharvest precedent found).
- A referee from forecasting will expect the shift-optimised score to be reported as diagnostic only, since optimising the shift on the observed curve uses the answer. The project already treats it as report-only; say so explicitly (derived).
- Our ±6 d bounded shift is the 1-D analogue of a displacement or constrained-DTW method; cite Seibert 2016 and Gilleland 2009 as the method family rather than inventing a name (derived).

### Gaps
- I did not find a timing/form decomposition in plant physiology, crop models or postharvest. A targeted search ("phase error" crop model; "timing error" phenology RMSE decomposition) would confirm.
- I did not verify the Gneiting & Raftery (2007, JASA) DOI; only the 2005 technical-report DOI resolved ([10.21236/ADA454828](https://doi.org/10.21236/ADA454828)).

## How do studies handle onset or harvest-maturity variability, and would "onset timing, not mechanism, limits cross-lab ripening forecasts" be a novel, citable message?

### Takeaway
The biological shift factor (Tijskens, Hertog, Schouten) is the established treatment: every fruit or batch follows one kinetic model on a time axis shifted by its maturity at harvest. That literature already says harvest maturity is the main source of batch variation, so "timing dominates" is not new in general. What could be new is showing it in a cross-lab ethylene forecast. But our data do not support "not mechanism": the form error is what decides the loss against SITAR.

### Cited findings
- Tijskens et al. (2005), "The biological shift factor: biological age as a tool for modelling in pre- and postharvest horticulture", *Acta Horticulturae* 687. Verified DOI [10.17660/ActaHortic.2005.687.3](https://doi.org/10.17660/ActaHortic.2005.687.3) ([ISHS page](https://ishs.org/ishs-article/687_3/), abstract only). The shift is a property of the individual, the same at every stage, estimated by indexed or mixed-effects nonlinear regression, and roughly normal across individuals and batches; it can be applied at batch level if within-batch variation is small (from the search summary of related Tijskens/Schouten papers).
- Tijskens, Konopacki & Simčič (2003) traced batch variance to maturity stage at harvest; their colour model explained "well over 95%" of variation ([ISHS 599_36](https://ishs.org/ishs-article/599_36/), snippet only).
- Hertog et al. (2004), "The impact of biological variation on postharvest behaviour of tomato fruit", *Postharvest Biology and Technology*. Verified DOI [10.1016/j.postharvbio.2004.05.014](https://doi.org/10.1016/j.postharvbio.2004.05.014) (title verified; the repair report cites its abstract: initial colour predicted later batch colour with R2-adj 0.96, [Lirias](https://lirias.kuleuven.be/1090377)).
- Schouten et al. (2007), "Modelling quality attributes of truss tomatoes: Linking colour and firmness maturity", *PHB*. Verified DOI [10.1016/j.postharvbio.2007.03.011](https://doi.org/10.1016/j.postharvbio.2007.03.011). Batch-mean colour and firmness biological ages at harvest are linearly related, and the relation "varies per grower, but not per season" ([WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/), abstract only). Grower-level differences are the nearest published analogue to our lab-level timing offsets.
- Field tomato: fruit-specific biological time shifts of 7.01 ± 2.82 d (winter) and 5.39 ± 2.12 d (summer) (Tran et al. 2017, *Front. Plant Sci.*). Verified DOI [10.3389/fpls.2017.00608](https://doi.org/10.3389/fpls.2017.00608).
- Harvest date changes postharvest ethylene biosynthesis and the 1-MCP response in tomato (Bulens et al. 2012, *PHB*). Verified DOI [10.1016/j.postharvbio.2012.05.002](https://doi.org/10.1016/j.postharvbio.2012.05.002) (title only; content not read).
- Earlier harvest lowers peak ethylene and extends the decline in Ailsa Craig, so maturity changes curve form as well as timing ([Chen et al. 2024](https://doi.org/10.1093/hr/uhae199); see question 2 for the cultivar correction).
- Mature-green substages, the 3-5 d operational definition and the Watkins 1962 mixed-stage sample are already cited in the [repair report](../../results/phase7_repair_research.md); I did not re-verify them.

### Inferences
- Better message (derived): "In leave-one-lab-out forecasts, both the mechanistic model and a spline comparator miss onset by about 4-5 days, consistent with unrecorded harvest maturity within 'mature green'; once timing is removed, their forms are close in 2 of 3 labs, and the remaining loss is a peak-shape limit of the transferred structure." This keeps both halves and matches the data.
- "Onset timing, not mechanism, limits..." would be over-claiming: SITAR has the same timing error and still wins, so mechanism (the symmetric logistic-derivative peak) is what loses the comparison. A referee who reads the diagnostics will catch this (derived from the repair report's numbers).
- The novel, citable angle is quantitative: an estimate of how many days of onset error cold-start forecasts carry across labs, with the biological-shift literature as context. That is a contribution only if stated with n (3 folds, 7 scored series) attached.

### Gaps
- I found no study reporting onset-forecast error in days from MG-stage measurements (colour, IAD, chlorophyll fluorescence); the repair report found the same.
- I did not confirm whether any Tijskens/Hertog model was tested on a grower or lab that was left out of calibration.

## What is published on literature-digitised meta-datasets for postharvest models, and on AI-assisted digitisation?

### Takeaway
Human-operated WebPlotDigitizer has one solid validation study (high inter-coder reliability) and a systematic-review study showing software extraction beats manual reading. LLM plot extraction has only preprint benchmarks, with errors around a few percent on clean plots and failures on dense or unlabelled ones. I found no postharvest meta-dataset built from digitised figures. Two AI passes with no human-checked reference is the weakest link a referee will see.

### Cited findings
- Drevon, Fursa & Malcolm, "Intercoder reliability and validity of WebPlotDigitizer in extracting graphed data", *Behavior Modification* (online 2016): two coders extracted 3,596 points from 168 series in 36 graphs across 18 studies with high reliability and validity. Verified DOI [10.1177/0145445516673998](https://doi.org/10.1177/0145445516673998) ([PubMed 27760807](https://www.ncbi.nlm.nih.gov/pubmed/27760807), abstract only). Single-case design graphs, so transfer to log-scale ethylene curves is not shown.
- Jelicic Kadic et al. (2016), *J. Clin. Epidemiol.*: extracting data from figures with software was faster and had higher inter-rater reliability than manual extraction. Verified DOI [10.1016/j.jclinepi.2016.01.002](https://doi.org/10.1016/j.jclinepi.2016.01.002) (title only).
- A protocols.io guide recommends two independent digitisations compared against each other and averaging paired values ([protocols.io](https://www.protocols.io/view/digitization-of-data-from-published-plots-v1-0-cskpwcvn.pdf), snippet only). The project's two-pass design follows this, but with AI passes.
- PlotExtract (Polak & Morgan 2025) uses a vision LLM with a verification step that redraws the plot from the extracted data; on two-axis plots it reports over 90% precision and recall and about 5% or less average relative error ([arXiv 2503.12326](https://arxiv.org/html/2503.12326v1), preprint, abstract/snippet only).
- In a materials-literature workflow, figure-based extraction was the hardest tier (83.49% accuracy); errors came from small axis-title fonts (misread multipliers) and overlapping markers ([arXiv 2604.07584](https://arxiv.org/pdf/2604.07584), preprint, snippet only). Without data labels, LLMs often returned "imaginary data points", worst on scatterplots ([arXiv 2404.19097](https://arxiv.org/pdf/2404.19097), preprint, snippet only).

### Inferences
- Two AI passes agreeing does not establish accuracy if both share a failure mode (for example misreading a log axis or units). A referee will ask for agreement against a human WebPlotDigitizer pass on a subset (derived). Misread multipliers are a documented LLM error and matter for our series with unresolved units.
- Possible novelty, low confidence: an AI-digitised, double-extracted meta-dataset of tomato postharvest ethylene curves, released with provenance, may be the first of its kind (derived from absence; no postharvest digitisation meta-analysis found). It should be framed as a data contribution with stated error, not as validated data.

### Gaps
- No published accuracy figure exists for LLM digitisation of log-scale biological time courses; I found none.
- I did not find any horticulture or postharvest meta-analysis that reports digitisation error.

## What main weaknesses would a referee raise, and how does published work mitigate each?

### Takeaway
The likely attacks, in rough order of severity: too few labs to generalise, losing to a naive flat curve, AI-only digitisation with unit uncertainty, overconfident intervals, a comparator not designed for cold-start prediction, post-hoc diagnostics passed off as findings, and Micro-Tom's atypical genetics. Each has a published mitigation, and most are already partly in the protocol.

### Cited findings
- Few groups: across-fold standard errors strongly understate uncertainty when there are few groups (Varoquaux 2018, [arXiv 1706.07581](https://arxiv.org/abs/1706.07581)); grouped blocking is the right design for hierarchical data (Roberts et al. 2017, cited in the [repair report](../../results/phase7_repair_research.md)). Mitigation: report per-fold results as "k of 3 labs" and do not present p-values as evidence; the minimum sign-flip p with 3 folds is 0.125.
- Naive baseline beats the model: forecasting practice treats a naive benchmark as essential, and scaled errors against it are standard (Hyndman & Koehler 2006, cited in the repair report). Point-wise scores reward smooth forecasts under timing error ([Gilleland 2021](https://ascmo.copernicus.org/articles/7/13/2021); [arXiv 2603.15247](https://arxiv.org/html/2603.15247v1)). Mitigation: report skill against the flat curve openly (negative in 2 of 3 folds) and add a timing-tolerant score as a secondary, declared-before-use metric (Seibert et al. 2016, [10.5194/hess-20-3745-2016](https://doi.org/10.5194/hess-20-3745-2016)).
- Digitisation: human WebPlotDigitizer reliability is established ([Drevon et al.](https://doi.org/10.1177/0145445516673998)); LLM extraction is not, and misreads axis multipliers ([arXiv 2604.07584](https://arxiv.org/pdf/2604.07584)). Mitigation: a human WebPlotDigitizer check on a random subset, with agreement statistics, and a redraw-and-compare check as in PlotExtract ([arXiv 2503.12326](https://arxiv.org/html/2503.12326v1)).
- Under-coverage (0.76 at 90%): iid errors on autocorrelated misfit give too-narrow intervals; AR(1) residual models are standard in population PK/PD (Karlsson et al. 1995; Lambert et al. 2023, both cited in the repair report). Mitigation: report coverage as observed, and treat AR(1) errors and integrating over the onset-shift distribution as exploratory repairs. Lambert et al. caution these fix intervals, not biased point forecasts.
- Comparator choice: SITAR is a description method; prediction for new individuals needs re-estimation ([Cole et al. 2010](https://doi.org/10.1093/ije/dyq115); [Deep-SITAR](https://arxiv.org/pdf/2505.09506), preprint). Mitigation: describe exactly how SITAR was used cold-start (mean curve plus stage-group shift) and note that this handicaps SITAR, so its win is conservative evidence against the model.
- Structural symmetry: the transferred structure gives a symmetric peak (derived in the repair report), while tomato shuts ethylene down at ACO after the climacteric (Van de Poel et al. 2012, *Plant Physiology*, verified DOI [10.1104/pp.112.206086](https://doi.org/10.1104/pp.112.206086); [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)). Mitigation: present this as a mechanistic explanation of the loss, a finding in its own right, and keep any asymmetric-loss variant labelled exploratory.
- Post-hoc analysis: the timing/form split, gap-pooling sensitivity and test-only scale reruns were chosen after seeing development results. Mitigation, from the forecasting literature's convention of separating primary from diagnostic scores (derived): label them diagnostic, keep the hash-locked primary score as the headline, and state that only the sealed test can confirm them.
- Cultivar atypicality: Micro-Tom carries sp and d (brassinosteroid) mutations ([Martí et al. 2006](https://doi.org/10.1093/jxb/erj154)), and no published Micro-Tom ethylene kinetics were found. Mitigation: frame results as Micro-Tom-specific; compare with the project's Ailsa Craig arm only as a within-project contrast.
- Temperature and maturity covariates missing from source papers (for example Chen et al. report only lab-bench conditions, [10.1093/hr/uhae199](https://doi.org/10.1093/hr/uhae199)). Mitigation: the biological shift factor treats unknown maturity as a random time shift ([Tijskens et al. 2005](https://doi.org/10.17660/ActaHortic.2005.687.3); [Tran et al. 2017](https://doi.org/10.3389/fpls.2017.00608)); the protocol's grid-weighting of unstated temperatures should be described.

### Inferences
- The strongest honest abstract (derived): a negative, well-controlled result. "A transferred mechanistic model did not beat a spline comparator or a flat curve in leave-one-lab-out forecasts; both forecasts missed onset by about 4-5 days; the model's remaining deficit is a symmetric peak shape that tomato's post-climacteric ACO shutdown predicts." Negative results with diagnosis are publishable at student level if the controls are visible.
- Words to avoid: "validated" (calibration is not validation, and the test is still sealed), "first" without "to our knowledge", "timing, not mechanism", and "confidence intervals" for designed envelopes.
- The repair report's Chen et al. sentence should be corrected before any abstract cites it (question 2).

### Gaps
- I did not verify Hyndman & Koehler 2006, Roberts 2017, Karlsson 1995 or Lambert 2023 myself; they come from the repair report.
- I did not search for student-level or Model-IT-specific reviewer expectations.
