# Transfer learning, meta-learning and hierarchical/Bayesian pooling for a tiny Hass ethylene dataset

Scope: can data from other climacteric fruits, other avocado cultivars or other Hass studies make ML useful for a Hass avocado ethylene model fitted to 5 barrels from one harvest, without breaking scientific validity? Researched 2026-11-16, with a budget of about 20 tool calls. Source status is marked on each item: **[full text]** means I read the full document, **[abstract]** means I saw only an abstract or index record, and **[search snippet]** means the claim comes from a search-engine summary that I could not open. Items marked "not fetched this session" are standard references cited from bibliographic knowledge. Check them before quoting.

Workspace constraint to carry through: under the project rules (AGENTS.md), cherry-tomato data must not be pooled directly into Hass training. A refit must never treat model-generated trajectories as independent measurements, and calibration does not count as validation.

---

## 1. Hierarchical / mixed-effects models of ripening kinetics across batches, cultivars or species

### Takeaway
Postharvest modellers (Hertog, Tijskens, Schouten, Nicolaï, Pedreschi) have used partial pooling for about 20 years. The usual pattern is that **most kinetic parameters stay generic (shared) and only one or two initial-state parameters vary by fruit or batch**, such as "biological age" or initial enzyme E0, or a biological shift factor Δt. The closest Hass example used 24 batches and many fruit per batch, which is far more than 5 barrels. I found no published hierarchical model that pools ethylene kinetics *across species*. Published pooling works across batches, regions and harvest stages within one cultivar.

### Cited findings
- Chilean 'Hass' softening model (Pedreschi, Hernández, Uarrota, Fuentealba, Defilippi, Campos-Vargas, Meneses, Hertog, 2021). This is a simplified mechanistic model of softening during air or CA storage at 5 °C and then shelf life at 20 °C. Most parameters were **generic**. Only F0 (firmness at harvest) and E0 (enzyme complex at harvest) were fruit-specific. Data: **24 batches** from the 2018–2019 season, from coastal, intermediate and interior zones, at two harvest stages defined by dry matter. The model explained **87.6% of variation at batch level and 93.5% at individual-fruit level**. Harvest firmness alone did not separate the batches. **[abstract]** — [ISHS Acta Hortic. 1327_75, DOI 10.17660/ActaHortic.2021.1327.75](https://ishs.org/ishs-article/1327_75/)
- A companion paper in *Postharvest Biol. Technol.* (2021) examined transcript and hormone markers of the E0-defined "physiological age". It obtained E0 from the same Chilean Hass mechanistic softening model. **[search snippet]** — [DOI 10.1016/j.postharvbio.2021.111806 via search result](https://researchers.unab.cl/es/publications/transcriptome-and-hormone-analyses-reveals-differences-in-physiol/)
- The Hass model above builds on the Hertog et al. (2003) mechanistic framework, with each fruit's biological age treated as a fruit-specific parameter (E0). Batch-specific prediction under new logistic chains is possible "provided the distribution of E0 is known". **[search snippet]** — [ci2ma preprint pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- Mixed-effects framing of biological variance, mango firmness case. Besides differences in biological age, the decay *rate* also varied among mangoes, and biological variance dominated total variance. This is contrasted with the older "two-stage" approach (one nonlinear fit per fruit, then statistics on the fitted parameters). **[search snippet; I could not confirm the paper's title or authors from the snippet]** — [ISHS 712_13 index](https://ishs.org/ishs-article/712_13/)
- Schouten, Huijben, Tijskens & van Kooten (2006), "Managing biological variance". They group the methods into analytical (mixed-effects), hybrid, and fully numerical ODE simulation methods such as variance propagation, using tomato colour as the worked example. The abstract reports no quantitative results. **[abstract]** — [ISHS 712_12, DOI 10.17660/ActaHortic.2006.712.12](https://ishs.org/ishs-article/712_12/)
- Hertog, Lammertyn, De Ketelaere, Scheerlinck & Nicolaï (2007), "Managing quality variance in the postharvest food chain", *Trends Food Sci. Technol.* 18(6):320–332. A review running from analytically solvable mixed-effects models to numerical variance propagation, with a tomato-colour example. **[search snippet / abstract]** — [search record](https://www.phtnet.org/research/download/pdf/mb375.pdf)
- Tijskens et al. use a "biological shift factor" (Δt), a stochastic variable that expresses part of the origin of biological variation and stays the same regardless of developmental stage. **[search snippet]** — [Tijskens, Schouten, Jongbloed & Konopacki 2018 chapter, edepot](https://edepot.wur.nl/451579)
- The scale of within-batch Hass heterogeneity is large. In a WUR report on Hass from Chile and Peru (n ≈ 80–100 fruit per batch), "heterogeneity within a batch and between batches was extremely high". Only 50–60% of fruit reached the ready-to-eat window at the same time. Firmness-class pre-sorting did not reduce heterogeneity at ready-to-eat. The authors applied mango ripening formulas to avocado because the temperature behaviour was "very similar". Note that this measured firmness, not ethylene. **[full text]** — [Woltering & Paillart 2019, WFBR Report 1924, DOI 10.18174/503785](https://edepot.wur.nl/503785)
- The source avocado model (Gwanpua/East et al., 2018, "Modelling ethylene regulated changes in 'Hass' avocado quality") was calibrated on fruit stored at 5, 10 or 20 °C under different ethylene concentrations. The search abstract does not mention a hierarchical structure. **[abstract]** — [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)

### Inferences
- The defensible pooling template for this project is the Hertog/Pedreschi one. Keep Gwanpua kinetic constants **shared** (fixed at literature values or given informative priors), and let only one or two **barrel-level random effects** vary. Initial climacteric fraction (fclim_0) or initial enzyme state, the analogue of E0 or Δt, are the natural choices. With 5 barrels, the between-barrel variance itself is very poorly identified. A half-normal or informative prior on that variance, or a fixed value borrowed from Pedreschi-type batch data, would be needed. That is a modelling choice and should be reported as one.
- All published pooling found here is **within cultivar** (Hass across regions and harvest stages). Pooling across species was not found. Using it would be a new assumption, not established practice.
- The Woltering report suggests that 5 barrels from one harvest will probably *understate* real between-batch variation (multiple origins, seasons), so any fitted variance should not be generalised across harvests.

### Gaps
- I could not get full text for the Pedreschi Hass model or the 2005 mango mixed-effects paper. I therefore have no fruit counts per batch, no fitted variance components, and no answer on whether the parameters were estimated jointly (true mixed effects) or in two stages.
- I found no Hertog/Nicolaï kiwifruit or apple paper with explicit batch-level *ethylene-production* random effects in the searches made. The known examples are firmness and colour.
- I found no hierarchical *Bayesian* (MCMC) ripening ODE model for avocado. The search for one returned nothing relevant ([search summary](https://arxiv.org/pdf/2407.06497) is only a Bayesian *design* paper for avocado fruit growth).

---

## 2. Transfer learning / pretraining for small-sample biological time series: what works, and negative transfer

### Takeaway
With 5 barrels × a few time points, the forms of "transfer" with the most support carry a **mechanistic structure** into a statistical model: an informative mean or kernel derived from the ODE (latent force models), informative priors, or residual GPs on top of the mechanism. Generic neural transfer is not among them. Negative transfer is a documented, formally defined risk that grows with domain divergence. Cross-species fruit data is a high-divergence source.

### Cited findings
- Negative transfer: the survey defines a *negative transfer gap* as target error with source data minus target error without it, and calls a positive gap negative transfer. Its causes are grouped as source data quality, target data quality and **domain divergence**. Mitigations are grouped as secure transfer, domain-similarity estimation, distant transfer and NT mitigation. **[abstract / search summary]** — [Zhang, Deng, Zhang & Wu, "A Survey on Negative Transfer", arXiv 2009.00909](https://arxiv.org/abs/2009.00909)
- Latent force models (Álvarez, Luengo & Lawrence, AISTATS 2009; TPAMI 2013) combine Gaussian processes with differential equations. Their stated motivation is that purely data-driven ML struggles "when data is scarce relative to the complexity of the model", while purely mechanistic models need every interaction specified. They have been applied to transcriptional regulation and Drosophila development. **[abstract]** — [PMLR v5](https://proceedings.mlr.press/v5/alvarez09a.html); [Linear LFMs, arXiv 1107.2699](https://arxiv.org/pdf/1107.2699)
- Multi-task GP prediction (Bonilla, Chai & Williams, NIPS 2007) learns an inter-task covariance matrix so that related tasks (here, barrels or studies) share strength. **[not fetched this session]** — [NeurIPS proceedings](https://papers.nips.cc/paper/2007/hash/66368270ffd51418ec58bd793f2d9b1b-Abstract.html)

### Inferences
- In rough order of defensibility for Hass with 5 barrels:
  1. Gwanpua ODE with informative priors on shared parameters (from the avocado paper and other Hass studies) and barrel random effects (section 1). This is "transfer" through priors.
  2. A GP on the *residuals* of the calibrated mechanistic model (mechanistic mean function), with a kernel shared across barrels. Use this only to describe structured misfit, not to extrapolate.
  3. A multi-task GP across barrels, or across Hass studies after unit harmonisation. The learned inter-task correlation is an empirical check on whether the sources are related.
  4. Simulation-based pretraining of an emulator on Gwanpua-model trajectories, using the same model plus a parameter prior. This is allowed only as a surrogate or emulator. It is never a refit that treats generated trajectories as data (AGENTS.md rule).
- Cross-species (tomato, banana, apple) data should enter only as **weak priors on dimensionless or shape quantities**, such as the timing ratio of the climacteric peak or an Arrhenius activation-energy range. Any such transfer should be checked with the negative-transfer gap: fit with and without the source prior and compare held-out Hass error. Report the source prior as a transferred assumption.
- Assay differences (static vs flow-through headspace, uL/kg/h vs nL/g/h, whole fruit vs tissue, wound ethylene) form a domain divergence of their own, separate from species. The tomato tissue study notes that wound ethylene appears about 1 h after cutting ([BMC Plant Biol 2014, 14:11](https://link.springer.com/doi/10.1186/1471-2229-14-11), **[search snippet]**). Tissue-level data should not be mixed with whole-fruit emission.

### Gaps
- I found no documented case study of transfer learning or a multi-task GP applied to *postharvest ethylene* time series, so the ranking above is inference.
- I found no quantitative negative-transfer result for cross-species fruit physiology.

---

## 3. Meta-learning / few-shot regression (MAML, neural processes) for biological curves

### Takeaway
Meta-learners need **many related training tasks** (typically thousands of sampled functions in the benchmarks). This project has 5 barrels, effectively one task family, plus a handful of literature curves. I found no application of neural processes to growth or dose-response curves with few tasks. Meta-learning on real data is not feasible here. The only realistic version is meta-training on simulated mechanistic trajectories, and that amounts to an elaborate prior over the ODE, with no new information added.

### Cited findings
- Neural Processes are presented as meta-learners for few-shot function regression. The CNP variant underfits in complex settings, which motivated the attentive variants. **[abstract / search summary]** — [Garnelo et al. 2018, arXiv 1807.01622](https://arxiv.org/abs/1807.01622)
- MAML's few-shot regression benchmark is sinusoid fitting from K points, with task distributions sampled synthetically. **[abstract]** — [Finn, Abbeel & Levine 2017, arXiv 1703.03400](https://arxiv.org/abs/1703.03400)
- On the same 5-shot sine benchmark, Meta-SGD reported MSE 1.01 ± 0.17 against 1.13 ± 0.18 for MAML. **[search snippet]** — [Li et al., arXiv 1707.09835](https://arxiv.org/abs/1707.09835)
- The closest plant-biology application found uses MAML/Meta-SGD on a pretrained Vision Transformer for few-shot plant growth estimation (canopy width), building tasks by clustering images. It is image-based, not kinetic time series. **[search snippet]** — [arXiv 2609.10749](https://arxiv.org/abs/2609.10749)

### Inferences
- With 5 barrels, a meta-test is a single real task with five replicates. There is no independent task left for validation, so no honest meta-learning estimate is possible.
- Meta-training an NP on Gwanpua simulations amounts to learning the ODE's prior predictive distribution. Using the ODE directly with Bayesian inference is more transparent and avoids an extra layer of model error.

### Gaps
- No source combined NPs or MAML with ripening or ethylene curves. The minimum number of real tasks needed for meta-learning in biology was not found.

---

## 4. Public datasets of climacteric fruit ethylene time courses usable as auxiliary tasks

### Takeaway
I found **no deposited (Zenodo, Dryad, Figshare, Mendeley Data) ethylene time-course dataset** for avocado or tomato in these searches. Usable auxiliary data mostly exists as **figures and tables in papers**. That means digitising, with a different assay, units and replicate convention for each paper. The richest non-public resources are industry/institute datasets (WUR GreenCHAINge, the Chilean Hass consortium), and getting them would need direct requests to the authors.

### Cited findings
- Avocado/Hass sources with tabular or figure data:
  - Hass and feijoa respiration and ethylene kinetic modelling paper (Int. J. Food Prop.). **[search snippet]** — [informahealthcare DOI 10.1080/10942912.2016.1160921](https://informahealthcare.com/doi/abs/10.1080/10942912.2016.1160921)
  - 'Fuerte' avocado respiration and ethylene rates vs temperature from an automated flow system (J. Amer. Soc. Hort. Sci. 109(5):689, 1984). This is a different cultivar. **[search snippet]** — [ASHS PDF](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p689.pdf)
  - Ethylene/propylene effects on respiration in preclimacteric avocado (Plant Physiol. 95:921). **[search snippet]** — [DOI 10.1104/pp.95.3.921](https://zendy.io/pdf-viewer/10.1104/pp.95.3.921)
  - Massey University thesis material on avocado ethylene/respiration. **[search snippet]** — [MRO Massey](https://mro.massey.ac.nz/server/api/core/bitstreams/48a9cdaf-9cf4-4d43-bbf2-df349a070b47/content)
  - avocadosource.com archives of California Avocado Society yearbooks and World Avocado Congress proceedings. These are older tables, with assay details varying. **[search snippet]** — [CAS 1966](https://www.avocadosource.com/CAS_Yearbooks/CAS_50_1966/CAS_1966_PG_128_133.pdf)
  - WUR Hass ripening (firmness, not ethylene), n = 80–100 per batch, several batches and temperatures. Raw data are internal reports only ("for internal use only"). **[full text]** — [WFBR Report 1924](https://edepot.wur.nl/503785)
- Tomato sources (figures only, no deposited data found):
  - Tissue-specific ethylene across development, climacteric and storage, SD of 3 biological replicates. **[search snippet]** — [BMC Plant Biol 14:11](https://link.springer.com/doi/10.1186/1471-2229-14-11)
  - In vivo ethylene and CO2 across development, ripening and storage, 10 biological replicates (Plant Physiol. 2012). **[search snippet]** — [PMC3490579 fig 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/figure/fig2)
  - acs4 / rin mutants with reduced ripening ethylene (BioStudies index). **[search snippet]** — [OmicsDI S-EPMC4165129](https://omicsdi.org/dataset/biostudies-literature/S-EPMC4165129)

### Inferences
- A practical auxiliary pool would be a hand-built table digitised from Hass and avocado papers, with each row tagged by cultivar, harvest maturity (dry matter), storage history, temperature, exogenous ethylene, assay type, units and replicate statistic (SE vs SD). Tomato and other species stay in a separate table used only for prior ranges.
- The best-matched information source is the original Gwanpua/East avocado calibration data (5/10/20 °C × ethylene treatments). Asking those authors for the raw data would be more valuable than any cross-species pool.

### Gaps
- I did not search repository sites directly through their own search interfaces, only through a general web search. A direct Zenodo, Dryad or Mendeley Data query ("Persea americana ethylene", "Musa ethylene ripening", "kiwifruit ethylene 1-MCP") remains to be done.
- Banana, kiwifruit, mango, pear, papaya and apple time-course datasets were not specifically located in this session.

---

## 5. Biological comparability: which ripening-mechanism parameters are plausibly shared across climacteric fruits

### Takeaway
What is shared across climacteric fruits is **qualitative**: the System 1 to System 2 transition and autocatalytic ethylene. Quantitative parameters are species-, cultivar- and assay-specific: rates, capacities, temperature sensitivity, gene family members. Avocado also has a known quirk: it does not ripen on the tree. These differences favour transferring model *structure* and loose *priors*, not parameter values.

### Cited findings
- System 1 is auto-inhibitory basal ethylene in vegetative tissue, non-climacteric fruit and preclimacteric climacteric fruit. System 2 is autocatalytic and specific to climacteric ripening. **[full text not verified; search summary]** — [RSC Food & Function review 2023, d3fb00037k](https://pubs.rsc.org/en/content/articlehtml/2023/fb/d3fb00037k)
- In tomato, ACS6 and ACS1A act in System 1 and are down-regulated by ethylene. ACS2 and ACS4 act in System 2, with SlACS4 in the transition period. **[search snippet]** — [Frontiers Plant Sci 2022, 13:968315](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2022.968315/pdf)
- Ripening-associated ethylene in tomato has two components (autocatalytic regulation study). **[search snippet]** — [OmicsDI S-EPMC2724697](https://omicsdi.org/dataset/biostudies-literature/S-EPMC2724697)
- Avocado is named as a climacteric fruit that shifts from System 1 to System 2. The search found no avocado- or banana-specific ACS/ACO comparison. **[search snippet]** — [PMC11480664](https://pmc.ncbi.nlm.nih.gov/articles/PMC11480664)
- Avocado and mango share similar temperature-dependent softening dynamics: WUR applied mango ripening formulas to avocado. **[full text]** — [WFBR Report 1924](https://edepot.wur.nl/503785)

### Inferences (not directly sourced)
- **Plausibly shared (structure, or a weak prior):** the existence of an autocatalytic positive-feedback term, a preclimacteric-to-climacteric switch variable, Arrhenius-type temperature dependence (with an *order-of-magnitude* range for activation energies), and the sign of the response to exogenous ethylene or 1-MCP.
- **Not shared (must be Hass-specific or fitted):** peak ethylene capacity (an order-of-magnitude difference between species is common), climacteric onset time (depends on harvest maturity, and in avocado on the on-tree ripening inhibition), the enzyme/colour or firmness readouts linked to ethylene, and assay-dependent scaling.
- For this workspace, the cherry-tomato five-state fit can at most show that the Gwanpua structure is *transferable*. Its fitted parameter values should not be priors for Hass, except possibly as a very wide sanity range.

### Gaps
- I found no meta-analysis that quantitatively compares System 2 kinetic parameters (for example, autocatalytic gain or Arrhenius Ea for ethylene production) across species.
- Avocado-specific molecular evidence on System 1/2 genes was not reached in this session.
