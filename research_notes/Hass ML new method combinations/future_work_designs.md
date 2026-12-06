# Sub-question 4: new study designs built from future-work and open-problem statements (postharvest modelling, digital twins, SBI and UDE papers, 2020-2026)

Compiled 6 Dec 2026 for pass 2 of the Hass ML method search. These notes build on, and do not repeat, `../Hass ML methods audit/postharvest_field.md` (pass-1 Q6 already lists the field's future-work statements from Guo 2026, Xiong 2026, Jayavigneshwaran 2026, Defraeye 2021, Ma 2025, van der Sman 2025/26, Burdon & Billing 2024). Here those gaps are clustered, extended with new sources, and turned into designs FW-1 to FW-10.

How sources were checked (same labels as pass 1):
- **full text**: the paper body was read here (through an automated text extraction; long quotes were not copied).
- **abstract**: an abstract or publisher/repository/OpenAlex record was read.
- **search-level**: only search snippets were seen; re-check before quoting.
- **metadata only**: title, authors, venue and DOI confirmed through Crossref or OpenAlex; no content read.

No PDFs were saved into the project. The Cranmer et al. PDF was text-extracted into the session scratchpad only.

Project facts below come from the brief, the pass-1 audit, or the task prompt. In particular, the Eaks chilling-injured series were excluded from the project's data, and Study 2c's protocol samples pre-storage with probability 0.4 from U(0, 12) °C × U(7, 45) d.

---

## Q1. The batch's initial state ("biological age", pre-climacteric lag) as a latent variable: how have Tijskens, Hertog, Schouten, van der Sman and others handled it, and could amortized inference estimate it from a batch's first few readings?

### Takeaway
The postharvest literature has treated biological age as a **per-fruit or per-batch random variable with generic, shared kinetics** for about 20 years:
- Hertog et al. 2004 (tomato colour);
- Schouten et al. 2007 (truss tomato colour and firmness);
- Ochoa-Ascencio et al. 2009 (Hass avocado after 1-MCP, two fruit-specific parameters);
- the Tijskens/Schouten "biological shift factor", estimated by mixed-effects nonlinear regression.

The 2025/26 avocado PINN says one state variable is not enough to describe it. Amortized neural estimation of individual-level parameters exists in general (Arruda et al. 2023, amortized nonlinear mixed effects), and amortized forecasting from short early series exists in epidemiology (OutbreakFlow). **I found no study that estimates a fruit batch's biological age, or any postharvest initial state, by amortized inference from its first few readings, or that asks how many early readings are needed.** That makes FW-1 and FW-2 candidate new combinations.

### Cited Findings
- Hertog et al. (2004) built a probabilistic kinetic model in which tomato **biological age is a random variable**. From only the colour distribution measured at harvest, it predicted how variation spread in an independent 'Tradiro' batch stored at 18 °C, with R²adj = 0.96. A "batch model" ties one source of variation (preharvest light) to the distribution of colour-precursor concentrations — [Hertog et al. 2004, doi:10.1016/j.postharvbio.2004.05.014; search-level](https://lirias.kuleuven.be/1090377)
- Schouten, Huijben, Tijskens & van Kooten (2007) wrote truss-tomato colour and firmness models as functions of biological age. Per-batch average colour and firmness biological ages at harvest were linearly related; the relation varied by grower but not by season — [WUR record, "Modelling quality attributes of truss tomatoes: linking colour and firmness maturity"; search-level](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Tijskens and Schouten describe the **biological shift factor** as a time offset that is constant for each fruit, is a property of the individual rather than of sampling time, and can be estimated as a random effect by indexed or mixed-effects nonlinear regression. Tomato firmness during storage is one of their examples — [search-level; the snippet came from a search whose result list included dlib.si and phtnet.org PDFs, so the exact source URL and DOI are unverified](https://dlib.si/stream/URN:NBN:SI:doc-DWZYBT9I/3f0b2f8c-75ff-4fe8-a224-0ea2710e1815/PDF)
- Ochoa-Ascencio, Hertog & Nicolaï (2009) fitted a simplified mechanistic ODE for 'Hass' softening after 1-MCP to 40 batches from eight Michoacán orchards:
  - most parameters were generic across fruit and only **two were unique to each fruit**;
  - the model explained more than 95% of observed variation;
  - Monte Carlo over the distribution of the two fruit-specific parameters predicted batch behaviour.
  - [Ochoa-Ascencio et al. 2009, PBT 51(1):62-72, doi:10.1016/j.postharvbio.2008.06.002; search-level, DOI and title confirmed on Crossref](https://doi.org/10.1016/j.postharvbio.2008.06.002); conference version [Hertog, Ochoa-Ascencio & Nicolaï 2008, Acta Hortic 802:409-414, doi:10.17660/ActaHortic.2008.802.54; search-level](https://ishs.org/ishs-article/802_54/)
- A Chilean Hass model by Pedreschi and colleagues reportedly described 89% of observed variation across 24 batches — [search-level, from the same result set as above](https://ishs.org/ishs-article/1386_6/)
- The avocado PINN abstract says orchard, climate and harvest-time variation sits in the initial pre-climacteric state, which "cannot be described by a single state variable" — [van der Sman, Guo & Pedreschi 2025/26, doi:10.1016/j.postharvbio.2025.113898; abstract, via pass 1](https://doi.org/10.1016/j.postharvbio.2025.113898)
- Burdon & Billing (2024) found that the pre-climacteric period is the main source of fruit-to-fruit variability in Hass, and that averaged curves can mislead — [doi:10.1080/01140671.2024.2363529; abstract, via pass 1](https://doi.org/10.1080/01140671.2024.2363529)
- **Amortized mixed effects exist as a method.** Arruda, Schälte, Peiter, Teplytska, Jaehde & Hasenauer (2023) use conditional normalizing flows to approximate individual-specific posteriors in an amortized way, then infer population parameters. Their applications are cell biology and pharmacology — [doi:10.1101/2023.08.22.554273; abstract (OpenAlex record)](https://doi.org/10.1101/2023.08.22.554273)
- **Amortized borrowing across groups** has a 2026 clinical example. Exchangeability-aware NPE returns a posterior that borrows external-cohort data in one forward pass (about 8 ms per dataset, about 10³ times faster than MCMC baselines). It has no ODE application — [Huang, Lee & He 2026, arXiv:2609.38902 (MLHC 2026); abstract](https://arxiv.org/abs/2609.38902)
- **Amortized inference from limited early data** exists in epidemiology. OutbreakFlow (Radev et al.) uses invertible networks to infer epidemic parameters from limited early COVID-19 case data with uncertainty quantification — [arXiv:2010.00300; search-level](https://ar5iv.labs.arxiv.org/html/2010.00300)
- A caution on short series: a sensitivity-aware amortized inference paper reports that parameter recovery was limited by having only T = 14 data points — [Elsemüller et al. 2024, arXiv:2310.11122; search-level](https://arxiv.org/pdf/2310.11122)
- A search snippet attributes this statement to the missing-data study: BayesFlow's fixed-size summary mechanism handles series of different length, but not values missing at random intermediate points. Study 2c's binary-mask encoding addresses exactly that — [Wang, Hasenauer & Schälte 2024, doi:10.1371/journal.pcbi.1012184; search-level here, full text in pass 1](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11213359/)
- Project fact: the pooled mature-green tomato starting ripeness (0.1375) sits just below the 20 °C take-off threshold f* = 0.1396, so every 20 °C mature-green series was predicted never to ripen — [pass-1 audit](<../../reports/Hass ML methods audit.md>)

### Inferences

#### FW-1. Early-reading biological-age forecaster (amortized, Hass first, tomato second)
1. **What.** An amortized posterior estimator is trained to take **only the first k readings** of a batch (k = 1 to 4) plus its design. It outputs the batch's initial-state posterior (fclim0, optionally with a lag/shift), with the shared kinetics fixed at a fold-specific population posterior. The remaining trajectory is then forecast from the posterior predictive. This combines the Hertog 2004 / Ochoa-Ascencio 2009 idea (generic kinetics plus a random biological age) with amortized individual-level inference (Arruda et al. 2023) and early-data amortized forecasting (OutbreakFlow).
2. **Builds on.**
   - The Study 2b MDN and the Study 2c mask encoding, which already randomises first and last reading days.
   - Study 3's "after 2 readings" setting and its missing baselines (persistence; published mechanism restarted at reading 2).
   - Barrels T01-T10.
   - Second arm: the Ailsa Craig tomato series, where the near-threshold starting ripeness makes "is this batch going to ripen?" a real forecasting question.
3. **New question.** How many early readings are needed before a batch's ripening timing beats the population forecast? And is biological age identifiable at all from pre-climacteric readings, which Burdon & Billing identify as the main source of variability? Current studies infer from whole curves, or (Study 3) from two readings with a degenerate importance sampler.
4. **Novelty.** The components exist; the combination was not found. Searches used:
   - OpenAlex: "amortized inference fruit ripening" (13 hits, none relevant); "neural posterior estimation biological age" (no postharvest hit); "biological age ripening Bayesian hierarchical" (no relevant hit); "simulation-based inference postharvest" (no SBI hit).
   - Web: "amortized Bayesian inference early observations forecast ODE BayesFlow epidemiology few data points" (epidemiology only); "Hertog tomato colour biological age variance batch model independent batch prediction" (non-amortized only).
   - This is absence of evidence. Google Scholar and Scopus were not searched.
5. **Feasibility.** PyTorch MDN, reusing the 2c simulation bank with an added "truncate after reading k" mask. No new simulator code is needed. Estimate (not benchmarked): under 1 GB RAM and 30-90 min CPU training. The exact-MCMC baseline costs minutes per barrel at about 6 ms per ODE solve. **Hardest step:** fold-honest population kinetics. The prior for held-out barrel b must come from the other barrels only, because the audit found prior leakage in Study 3.
6. **Preregistrable criteria.**
   - Primary: on leave-one-barrel-out real data at k = 2, the paired difference in mean CRPS for readings after day k, NPE forecast versus population-prior forecast, has a 90% bootstrap interval entirely below 0. Bootstrap over barrels and report the exact sign-flip p-value, since n = 10.
   - Secondary: NPE is non-inferior to exact per-batch MCMC on the first k readings, with a margin fixed beforehand.
   - **Kill:** on simulated held-out cases, median posterior contraction of fclim0 at k ≤ 3 is below 0.1. Then early readings carry essentially no information; report non-identifiability and stop.
   - **Hardest baseline:** exact MCMC refit of the initial state on the first k readings under the same fold-specific prior. Also report persistence and mechanism-restarted-at-reading-k.
7. **Risks.**
   - Pre-climacteric efflux sits near the floor of the log(efflux + 0.01) transform, so early readings may be nearly uninformative. That would itself be a finding.
   - Barrel T02 sits at the prior edge, so misspecification is possible.
   - With n = 10, intervals will be wide.
   - Tomato colour is not ethylene, so the tomato arm needs its own observation model.

#### FW-2. Is one initial-state dimension enough? (testing van der Sman's claim inside the Gwanpua ODE)
1. **What.** Compare the current 1-D initial state (fclim0) with a 2-D initial state. The second dimension is another *existing* Gwanpua state's initial value, such as the initial ethylene seed or the initial activated-enzyme fraction, so no new pathway is added. The comparison checks identifiability first (SBC plus contraction), then leave-one-barrel-out predictive log score. The claim tested is van der Sman et al.'s statement that a single state variable cannot describe the pre-climacteric state.
2. **Builds on.** The 2b/2c NPE pipeline (a new bank with one extra prior dimension), T01-T10, and Eaks 1983.
3. **New question.** Do the available Hass data support a second dimension of batch variability, or is the van der Sman claim untestable with ethylene-only data?
4. **Novelty.** Not found. Searches: OpenAlex "biological age ripening Bayesian hierarchical"; web "Hertog ... biological age ..."; pass-1 forward-citation sweep of Gwanpua 2018 (0 of 37 citers recalibrate the ethylene module).
5. **Feasibility.** New 5-parameter bank (about 120k simulations at about 6 ms each, roughly 15-30 min CPU in a single process; estimate) and MDN retraining. RAM is similar to 2b. **Hardest step:** choosing a biologically meaningful second dimension without adding a pathway (AGENTS.md rule).
6. **Criteria.**
   - Success: the 2-D model's held-out log predictive density beats the 1-D model, with a paired 90% interval above 0, **and** the second dimension's contraction exceeds 0.2.
   - **Kill:** contraction of the second dimension is below 0.1. Then it is not identifiable; report "the claim cannot be tested with ethylene time series alone".
   - **Hardest baseline:** the 1-D model with lab-specific noise SD.
7. **Risks.** The second dimension trades off against fclim0 (a ridge). Gains may reflect noise-model misfit rather than biology.

### Gaps
- I could not open the full texts of Hertog 2004, Schouten 2007, Ochoa-Ascencio 2009 or the Tijskens & Schouten shift-factor paper, so the names and values of their per-fruit parameters are unverified.
- I did not find Burdon's or Hertog's own text proposing amortized or ML estimation of biological age. None of the snippets mentioned it.
- The Arruda et al. 2023 bioRxiv page returned 403; whether it was later published in a journal is unverified.

---

## Q2. Discontinuous storage histories (cold storage then shelf life, ethylene exposure, 1-MCP): what fails, and what designs would test extrapolation to unseen histories?

### Takeaway
Three kinds of statement recur:
- Models are built and validated under **static temperatures**. Ciptaningtyas et al. 2022 say so explicitly for tomato.
- PINNs struggle with discontinuities in multistage storage (Ma et al. 2025, pass 1).
- Path-dependent effects (carry-over softening after temperature breaks, ethylene and 1-MCP history) break models that see only the current temperature.

Mechanistic ODEs handle stepped inputs naturally. Gwanpua's group built a 1-MCP receptor model for apple, and Hertog's group built one for Hass. **No postharvest SciML paper was found that calibrates on constant conditions and then tests on held-out stepped histories**, and no study was found that measures how amortized posteriors degrade when the test design history lies outside the training design distribution.

### Cited Findings
- Ciptaningtyas et al. (2022) modelled ripening of mature-green tomatoes of three cultivars at five storage temperatures:
  - cultivars Miracle, Rei-getsu and Momotaro York; temperatures 12, 15, 20, 25 and 30 °C; 5 fruit per cultivar per temperature; CIE a* recorded every 24 h until full ripeness;
  - model: a modified sigmoid in storage days plus a time lag (breaker onset at a* = 0), with lag versus temperature fitted by a cubic polynomial;
  - **no held-out validation** (fit statistics are on the same fruit);
  - they say real distribution chains involve changing temperatures, while their model was developed only at static temperature.
  - It is open access under CC BY.
  - [Ciptaningtyas et al. 2022, Sci Rep 12:8241, doi:10.1038/s41598-022-12219-z; full text (Europe PMC XML), DOI confirmed on Crossref](https://doi.org/10.1038/s41598-022-12219-z)
- An earlier paper by the same group modelled the change in a* of mature-green tomato at different storage temperatures as a function of **cumulative ethylene production**. A search snippet says 5 °C storage suppressed the ethylene burst and red colour development — [Ciptaningtyas et al. 2021, Acta Hortic 1311:83 (article 1311.11), doi:10.17660/ActaHortic.2021.1311.11; metadata only (Crossref) plus search-level](https://doi.org/10.17660/actahortic.2021.1311.11)
- A Massey thesis snippet on kiwifruit: an at-harvest softening model fitted fluctuating-temperature profiles well (MAE 0.8-2.1 N), but showed lack of fit on held-out validation data in both the rapid (MAE 20.8 N) and gradual (MAE 8.0 N) softening phases. High-temperature exposure and ethylene were suggested as missing — [Massey Research Online, search-level; exact thesis URL uncertain](https://mro.massey.ac.nz/bitstreams/5b734440-0573-4858-a87c-47357ea00b37/download)
- Search snippets also report carry-over after temperature breaks:
  - apples that had a break in temperature control lost firmness and hue faster afterwards;
  - temperature fluctuation in sweet cherry accelerated firmness loss during later isothermal storage;
  - in grapes, prior exposure did *not* change later transpiration, so history effects depend on the trait.
  - [web search results, search-level; individual papers not opened](https://cris.bgu.ac.il/en/publications/temperature-interruptions-harm-the-quality-of-stored-rustenburg-n-2/)
- **1-MCP models.**
  - Gwanpua et al. built coupled ODEs for 1-MCP inhibition of apple ripening, calibrated on ethylene production, receptor expression, firmness and background colour (overall adjusted R² of 95%) and validated on an independent dataset. Low blocking efficacy was the most likely cause of partial response to delayed 1-MCP treatment — [Acta Hortic 1154.6 (2017), "A conceptual model of the inhibitory effect of 1-methylcyclopropene on ripening of apples", doi:10.17660/ActaHortic.2017.1154.6; search-level plus Crossref metadata; the journal version was not located](https://doi.org/10.17660/actahortic.2017.1154.6)
  - The Hass 1-MCP model with two per-fruit parameters is in Ochoa-Ascencio et al. 2009 (Q1).
- Ma, Turan & Schutyser (2025) report that PINNs struggle with discontinuities in multistage processing and storage — [doi:10.26434/chemrxiv-2025-t2r5k; abstract, via pass 1](https://doi.org/10.26434/chemrxiv-2025-t2r5k)
- Woltering & Paillart (2019): softening of commercially cold-chained Hass almost stopped at 7 °C and was reversible; ripening ran at 18 vs 22 °C after reefer CA transport — [doi:10.18174/503785; full text in part, via pass 1](https://edepot.wur.nl/503785)
- The pass-1 audit found no systematic study of amortized NPE applied to designs outside its training distribution. Study 2c gives "0 °C for 14 d then 20 °C"-type joint designs few training samples — [pass-1 audit](<../../reports/Hass ML methods audit.md>)

### Inferences

#### FW-3. Leave-one-history-out (LOHO): calibrate on constant conditions, predict stepped histories
1. **What.** Every method is calibrated **only on constant-temperature series**, then predicts series with a step change: low-temperature pre-storage followed by 20 °C (the non-chilled Eaks 1983 series), and reefer transport followed by 18 or 22 °C (WUR 2019 firmness). The test separates *history* extrapolation from *condition* extrapolation, the gap that Ciptaningtyas 2022 and Ma 2025 name.
2. **Builds on.** The Gwanpua ODE with piecewise-constant inputs (solve_ivp restarted at each step), the 2b/2c posteriors, the Study 1 UDE and GP baselines, and Eaks 1983 and WUR 2019 (audit item 23 digitisation).
3. **New question.** Does a mechanistic posterior learned from constant histories transfer to unseen discontinuous histories better than black-box or hybrid models? Study 1 failed on an unseen *input value*; this tests an unseen *input sequence*.
4. **Novelty.** Not found for postharvest SciML. Pass 1 found that every published postharvest SciML paper tests temporal extrapolation only. Searches here: web "postharvest model validation dynamic temperature conditions fluctuating storage history ripening prediction fails" (found commodity-level carry-over studies, but no SciML LOHO test); OpenAlex "benchmark postharvest machine learning extrapolation temperature" (190 hits, none a held-out-history test).
5. **Feasibility.** ODE solves and existing posteriors: minutes, under 300 MB (estimate). Hardest step: **finding stepped series with at least 4 post-transfer readings** and separating chilled from non-chilled pre-storage by the original paper's own labels.
6. **Criteria.**
   - Primary: the degradation ratio (CRPS on stepped histories divided by CRPS on held-out constant histories) for the mechanistic posterior predictive is lower than for the GP, with a paired bootstrap interval over series.
   - **Kill:** fewer than 3 independent stepped series can be digitised, in which case report as descriptive only; or the mechanistic model fails the stepped series where the GP does not.
   - **Hardest baseline:** a GP with inputs time, current temperature **and cumulative thermal time**, a history-aware feature. Also a "lag-reset" sigmoid (Ciptaningtyas-type) restarted at transfer.
7. **Risks.**
   - Eaks pre-storage temperatures overlap the chilling range, which confounds history with damage (see Q5).
   - Firmness (WUR) and ethylene (Eaks) need different observation models.
   - Very small n.

#### FW-4. Design-shift stress test for amortized posteriors (a methods contribution)
1. **What.** MDNs are trained on deliberately **restricted design priors** (for example no pre-storage, or temperatures limited to 10-20 °C). Their calibration (SBC, coverage, contraction, and C2ST against exact MCMC on about 20 cases) is then measured on simulated observations from the *excluded* designs as a function of design distance. This puts numbers on the audit's warning that "inside the support" is not "well covered".
2. **Builds on.** The existing 2c simulation bank. Subsets are taken; no new simulations are needed. Uses the 2c design-conditioning code.
3. **New question.** How far outside its training designs can an amortized ripening posterior be trusted? This sets the trust radius for the Eaks 1983 out-of-study test.
4. **Novelty.** The audit found no systematic study (pass-1 searches). This pass found none either: Deistler et al. 2025 do not list design-shift as a studied topic in the parts read (Q6).
5. **Feasibility.** 4-6 small MDN retrains at about 20-40 min each (estimate). RAM is moderate. Purely simulation-based, and allowed because it validates the *computation*, not the biology. **Hardest step:** defining a design-distance metric (for example standardised Euclidean distance over temperature, pre-storage temperature × days, and gas) before running.
6. **Criteria.** This study is descriptive, with a preregistered decision rule: if coverage error exceeds 5 points (one-sided, overconfident) at design distance ≥ d*, then Eaks series at distance ≥ d* from the 2c training density are reported as "outside the trust radius". Kill: none (descriptive), but the d* rule must be frozen before Study 2c is scored. **Hardest baseline:** exact MCMC per test case.
7. **Risks.** Simulated design shift may be milder than real misspecification. Results are specific to this simulator.

### Gaps
- I could not confirm whether Ciptaningtyas et al. 2022 published raw per-fruit data. Europe PMC flags supporting data, but no data availability statement was visible. Digitising figures may be the only route.
- The journal version of the Gwanpua apple 1-MCP model and any public Hass 1-MCP time series were not located, so a 1-MCP history test is data-limited (see FW-10 note in the ranking).
- The Massey kiwifruit snippet's exact thesis could not be opened (connection refused).

---

## Q3. Extrapolation beyond later days: held-out temperature, cultivar, season and lab. Is there a benchmark or protocol paper for postharvest scientific ML, and could the project propose one?

### Takeaway
**No benchmark or protocol paper for held-out-condition evaluation in postharvest scientific ML was found.** The reviews keep asking for one:
- Guo 2026: robust validation of extrapolation;
- Jayavigneshwaran 2026: no cross-cultivar or cross-season protocols, need for standardised datasets;
- Xiong 2026: validation across products and scenarios.

A new, openly licensed tomato dataset (Ciptaningtyas 2022: 3 cultivars × 5 temperatures, CC BY) makes **a real held-out-temperature test of the tomato transfer possible**. The pass-1 audit said the current tomato data could not supply one. Together with the Nguyen 2025 KU Leuven data (winter vs summer seasons), Ailsa Craig multi-lab series, Eaks 1983 and WUR 2019, these could seed a small public held-out-condition benchmark.

### Cited Findings
- Ciptaningtyas et al. 2022: 3 cultivars × 5 temperatures (12-30 °C), daily CIE a*, CC BY, no held-out validation (see Q2) — [doi:10.1038/s41598-022-12219-z; full text](https://doi.org/10.1038/s41598-022-12219-z)
- Guo et al. 2026 recommend robust validation that comprehensively assesses extrapolation; their tomato split tests temporal extrapolation only — [doi:10.1016/j.postharvbio.2025.114103; full text, via pass 1](https://doi.org/10.1016/j.postharvbio.2025.114103)
- Jayavigneshwaran & Dishri 2026 report no cross-cultivar or cross-season transfer protocols, no standardised uncertainty reporting, and that tree models such as XGBoost often beat deep networks on small storage datasets — [doi:10.3389/fsufs.2026.1932749; full text partial, via pass 1](https://doi.org/10.3389/fsufs.2026.1932749)
- Xiong, Zhu & Sun 2026 list external validation, uncertainty quantification and defined applicability domains as deployment prerequisites — [doi:10.1016/j.tifs.2026.105824; abstract, via pass 1](https://doi.org/10.1016/j.tifs.2026.105824)
- Nguyen et al. 2025 calibrated a tomato ethylene-signalling ODE on winter- and summer-grown fruit, with some season-specific parameters. The replication data are open (CC BY-SA 4.0) — [doi:10.1093/jxb/eraf055; abstract, via pass 1](https://doi.org/10.1093/jxb/eraf055); [data doi:10.48804/CRRW03; metadata only](https://doi.org/10.48804/crrw03)
- Philipps, Schmid & Hasenauer (2025) note, as a UDE problem, overfitting "in the absence of a test set to validate generalisation". Their extrapolation tests are temporal (glycolysis predicted beyond the training window) — [doi:10.1038/s41540-025-00550-w, PMC12398592; full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- OpenAlex search "benchmark postharvest machine learning extrapolation temperature" (2018 onwards): 190 hits. The top results were a cold-chain ANN paper, crop-yield and precision-agriculture reviews, a grading review and Guo 2026. **None is a benchmark** — [OpenAlex API query, run 6 Dec 2026](https://api.openalex.org/works?search=benchmark%20postharvest%20machine%20learning%20extrapolation%20temperature)

### Inferences

#### FW-5. PHEX: a public Postharvest Held-out EXtrapolation benchmark built from published data
1. **What.** A small, versioned benchmark: digitised or open time series, a JSON of fixed splits, a scoring script and a datasheet.
   - Splits: leave-one-temperature-out, separated into *interior* temperatures (interpolation) and *end* temperatures (extrapolation); leave-one-cultivar-out; leave-one-lab-out; leave-one-season-out (Nguyen winter/summer); later-day.
   - Proper scores: CRPS, interval score, and 50/90% coverage with width. MAE is secondary.
   - Released on Zenodo with a DOI.
   - It answers the reviews' request for standardised datasets and transfer protocols.
2. **Builds on.**
   - Tomato: Ciptaningtyas 2022 (CC BY), Ciptaningtyas 2021 if its data can be obtained, the project's Ailsa Craig multi-lab series, and Nguyen 2025 RDR.
   - Hass: Eaks 1983, WUR 2019, and the project's own Gwanpua-derived data where the licence allows.
   - The project's LOLO/LOTO code and grouped-split conventions.
3. **New question.** Which model families (mechanistic posterior, hybrid UDE, GP, tree ensembles, empirical sigmoid-with-lag) degrade least when the *condition*, not the day, is new?
4. **Novelty.** Not found. Searches: the OpenAlex benchmark query above; web "postharvest model validation dynamic temperature ..."; pass-1 searches (no held-out-temperature SciML papers).
5. **Feasibility.** Mostly curation: manual digitising (for example WebPlotDigitizer) at perhaps 1-3 days for 5-8 figures (estimate). Model runs are small. Under 500 MB. **Hardest steps:** licence checks for each source (facts digitised from figures are generally reusable, but each must be recorded), and recording digitisation error by digitising twice and reporting the difference.
6. **Criteria.** Release criteria rather than kill criteria: at least 2 species, at least 3 split types, each split with at least 3 held-out groups, and a baseline table with persistence, published-parameter mechanistic model, GP, XGBoost and sigmoid-with-lag. **Kill:** fewer than 2 split types reach at least 3 groups, in which case publish as a data note only.
7. **Risks.**
   - Small groups make benchmark rankings noisy, so report intervals.
   - Mixing a*, hue, firmness and ethylene needs per-target scoring.
   - The temptation to tune on the benchmark: freeze the splits first.

#### FW-6. First real held-out-temperature test of the tomato transfer (Ciptaningtyas 2022)
1. **What.**
   - Fit the project's transferred tomato colour structure (with an informative Ea prior, as in audit item 21) to the 20 and 25 °C series only, matching the project's own calibration range.
   - Predict breaker-onset lag and colour trajectories at 12, 15 and 30 °C for each cultivar. Leaving a cultivar out is a second axis.
   - Observation link: a* is not HSV hue, so a **monotone link from model hue to a* is fitted on the training temperatures only**.
2. **Builds on.** The tomato structure-transfer model, the Ea/T_ref recommendation in the pass-1 audit, and the project's hue pipeline conventions.
3. **New question.** Does the transferred Arrhenius dependence (currently Ea_clim CI 1,800-100,000 J/mol) predict ripening at unseen temperatures? How much does Ea contract when 12-30 °C data are added (reported separately, after the test)?
4. **Novelty.** The authors themselves did no held-out validation (full text). A held-out-temperature test of any transferred tomato ripening model was not found (searches as in FW-5).
5. **Feasibility.** Small nonlinear fits and MCMC: minutes, under 300 MB. **Hardest step:** the a*-to-hue observation link and possible differences between cultivar groups. Note that these are Japanese cultivars, not Ailsa Craig. The project memory focuses on one wild-type cultivar, so label this an **out-of-cultivar secondary check**.
6. **Criteria.**
   - Primary: the observed breaker lags at 12 and 15 °C fall inside the 90% predictive interval for at least 2 of 3 cultivars, **and** the mechanistic CRPS beats the hardest baseline.
   - **Kill:** the a* link cannot be fitted monotonically on the training temperatures, or the figures do not allow per-temperature series to be digitised.
   - **Hardest baseline:** an Arrhenius-on-lag regression fitted to the same two training temperatures (2 parameters). The authors' cubic cannot be fitted to two temperatures, so it is used only as an in-sample reference.
7. **Risks.**
   - 30 °C may behave non-Arrhenius for red colour (my inference; unsourced here).
   - Five fruit per cell gives wide error.
   - The test checks colour timing only, not ethylene.

### Gaps
- Ciptaningtyas 2022's per-fruit data availability is unverified (see Q2).
- I did not check whether any 2025-2026 benchmark exists outside OpenAlex's index (for example a Kaggle-style shelf-life challenge). The searches covered OpenAlex and the web only.

---

## Q4. Standardised uncertainty reporting (coverage, CRPS) in postharvest prediction: any proposals?

### Takeaway
The digital-twin review explicitly notes the **absence of standardised uncertainty reporting**. The uncertainty work that exists is Monte Carlo propagation of parameter confidence regions through shelf-life kinetics (frozen foods) or stochastic shelf-life models, reported without interval-coverage scoring. **No postharvest or shelf-life paper scoring forecasts with CRPS, or using conformal prediction intervals, was found.** A cross-domain warning applies: coverage alone can be inflated by widening intervals, so width (or the interval score) must be reported too.

### Cited Findings
- Jayavigneshwaran & Dishri 2026: no standardised uncertainty reporting in postharvest digital twins — [doi:10.3389/fsufs.2026.1932749; full text partial, via pass 1](https://doi.org/10.3389/fsufs.2026.1932749)
- Giannakourou & Taoukis (2020) argue that ±95% confidence intervals of kinetic parameters, even when calculated, are usually ignored when estimating quality retention. They propose Monte Carlo over joint parameter confidence regions and temperature variability (frozen foods, dynamic cold chain) — ["Holistic approach to the uncertainty in shelf life prediction of frozen foods at dynamic cold chain conditions", Foods 2020, PMC7353492; search-level, DOI not verified](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7353492/)
- A crop-yield forecasting paper warns that if quality is judged only by coverage probability (PICP), coverage can be inflated by widening intervals, so mean width (PINAW) should be reported as well — [arXiv:1904.10959; search-level](https://arxiv.org/pdf/1904.10959)
- Gneiting & Raftery's interval score handles width and coverage together; CRPS is the standard strictly proper score for a continuous outcome — [pass-1 audit citations](<../../reports/Hass ML methods audit.md>)
- OpenAlex "continuous ranked probability score shelf life" (2018 onwards): the top 5 hits were unrelated (peach maturity, food-shelf-life trials, information retrieval). OpenAlex "conformal prediction shelf life fruit": the top hits were shelf-life reviews and a 2026 digital-twin dynamic shelf-life paper (doi:10.1016/j.jspr.2026.103016, metadata only), with no conformal method visible in the titles — [OpenAlex API queries, run 6 Dec 2026](https://api.openalex.org/works?search=conformal%20prediction%20shelf%20life%20fruit)

### Inferences

#### FW-7. Uncertainty report card plus a group-conformal recalibration baseline
1. **What.** One mandatory table for every study, scored only on **real held-out units**: CRPS, log predictive density, interval score at 50% and 90%, empirical coverage with a binomial CI split into below-nominal and above-nominal, mean width, and a PIT/ECDF band. Add **leave-one-group-out split-conformal intervals** wrapped around the GP and mechanistic point forecasts as a recalibration baseline that any Bayesian posterior predictive must beat on interval score.
2. **Builds on.** Saved out-of-fold predictions from Studies 1, 2b and 3 (audit items 3, 4 and 14 already call for intervals and CRPS), plus the tomato LOLO outputs.
3. **New question.** Does the mechanistic posterior's uncertainty beat a distribution-free recalibration of a simple model? This is the uncertainty-side equivalent of "beat the hardest baseline".
4. **Novelty.** CRPS or conformal scoring in postharvest ripening was not found (searches above). The card proposes the standard that the digital-twin review says is missing.
5. **Feasibility.** No new model fits: NumPy/SciPy, minutes. **Hardest step:** obtaining predictive *samples* from studies that saved only point predictions (Study 1's UDE needs ensembles or refits).
6. **Criteria.** For the preregistered comparison "mechanistic posterior predictive vs conformal-GP", the primary metric is the 90% interval score on leave-one-barrel-out readings, with a paired bootstrap interval. **Kill:** none (reporting standard). Any verdict must be labelled post-hoc where outputs already exist.
7. **Risks.** With 10 barrels, split-conformal coverage is coarse: the attainable levels move in steps of about 1/(n+1). This is my inference from standard conformal theory, not from an opened source. Pooling readings within barrels breaks exchangeability, so conformity scores must be computed per group.

### Gaps
- Full texts of postharvest uncertainty papers (Giannakourou 2020; the stochastic fresh-fruit shelf-life model surfaced by search, Chen et al. 2023, J Food Eng, DOI not captured) were not opened. Whether either reports empirical coverage is unknown.
- A dedicated search of Postharvest Biology and Technology for "prediction interval" or "coverage" was not run.

---

## Q5. Chilling injury and cold-storage effects on the ethylene system as a missing mechanism (the project excluded the chilling-injured Eaks series): published model proposals?

### Takeaway
I found **no published mechanistic model coupling chilling damage to the climacteric ethylene system for avocado or tomato.**
- The closest model precedent is the Gwanpua group's own kiwifruit model, which adds a low-temperature storage-breakdown disorder to a firmness model.
- On the physiology side, chilling suppresses ethylene and CO₂ in cherry tomato and both rise after rewarming, ethylene later than CO₂.
- In tomato, 5 °C suppresses the ethylene burst and red colour.

The project's AGENTS.md forbids adding pathways without a demonstrated need. So the defensible design first uses the excluded chilled series as a **positive control for misspecification detection** (FW-8), and adds a damage state only if that test shows systematic misfit (FW-9).

### Cited Findings
- Gwanpua, Zhao, Jabbar, Bronlund & East, "A model for firmness and low temperature-induced storage breakdown disorder of 'Hayward' kiwifruit in supply chain", PBT 185:111789 (issue dated March 2022) — [doi:10.1016/j.postharvbio.2021.111789; metadata only (Crossref)](https://doi.org/10.1016/j.postharvbio.2021.111789)
- Albornoz, Cantwell, Zhang & Beckles (2019), integrative analysis of postharvest chilling injury in cherry tomato. A search snippet says chilling suppresses CO₂ and ethylene output, and both rise after rewarming, with the ethylene peak later than the CO₂ burst — [Sci Rep, doi:10.1038/s41598-019-38877-0; metadata (Crossref) plus search-level](https://doi.org/10.1038/s41598-019-38877-0)
- Ciptaningtyas et al. 2021: 5 °C storage suppressed the ethylene burst and red colour development in mature-green tomato (search-level snippet) — [doi:10.17660/ActaHortic.2021.1311.11; metadata plus search-level](https://doi.org/10.17660/actahortic.2021.1311.11)
- Hass postharvest behaviour and chilling injury with 1-MCP, ethylene and intermittent warming (2022) — [doi:10.15446/rfnam.v75n2.98741; metadata only (OpenAlex)](https://doi.org/10.15446/rfnam.v75n2.98741). A search snippet from this source says Hass chilling injury appears after about 4 weeks at roughly 6 °C, depending on maturity and growing conditions — [search-level](https://revistas.unal.edu.co/index.php/refame/article/download/98741/85203?inline=1)
- A JASHS 109(5):689 study of 'Fuerte' avocado at 6-34 °C used Arrhenius plots. A search snippet says 100 ppm ethylene increased chilling sensitivity — [search-level; authors and DOI not verified](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p689.pdf)
- Woltering & Paillart 2019: softening arrest at 7 °C in cold-chained Hass was reversible — [doi:10.18174/503785; via pass 1](https://edepot.wur.nl/503785)
- Searches: web "chilling injury kinetic model avocado cold storage ethylene ripening model" (no coupled model); web "mathematical model chilling injury tomato ethylene production after cold storage kinetic" (no chilling-ethylene model; empirical kinetics only); OpenAlex "chilling injury model ethylene avocado" (737 hits; top 5 were physiology, not models).

### Inferences

#### FW-8. Chilled series as a positive control for the misspecification detector
1. **What.** Train the unconditional, or design-conditioned, density model on the simulation bank (audit item 10). Score every real Eaks series, **including the chilled series the project excluded**, which are used here only as labelled test cases. Preregister that a working misspecification score should rank chilled series as more out-of-distribution than non-chilled series of similar design.
2. **Builds on.** The 2c simulation bank, the item-10 OOD score, and the Eaks 1983 digitisation (chilled and non-chilled series as labelled in the original paper).
3. **New question.** Does the project's misspecification check actually detect a *known* model failure? Without a positive control, a "pass" on real barrels means little (Deistler et al. 2025 say global diagnostics give only necessary conditions; see Q6).
4. **Novelty.** Not found. Using a known out-of-scope biological condition as a positive control for SBI misspecification detection did not appear in any search here or in pass 1.
5. **Feasibility.** One small density model (a flow or MDN on the 26-point masked series): about 20-40 min CPU and under 1 GB (estimate), after the 2c bank is complete. **Hardest step:** stopping the OOD score from merely flagging *design* differences, because chilled series are also low-temperature series. Use a design-conditioned density, or compare chilled against non-chilled series matched on temperature.
6. **Criteria.**
   - Primary: AUC of the OOD score for chilled versus non-chilled at or above 0.8, with the exact permutation p-value reported.
   - **Kill:** fewer than 3 chilled and 3 non-chilled matched series. Then report as a case study only.
   - If AUC is below 0.6, the detector is declared **unreliable** and the project must not cite an "in-distribution" result as support for real-data validity.
   - Baseline: posterior-predictive residual RMSE ranking from the exact model fit (a simpler detector).
7. **Risks.** Tiny n. Chilling effects at 20 °C may be subtle in ethylene alone. Digitisation noise.

#### FW-9. A gated minimal chilling-damage state (only if FW-3 or FW-8 shows systematic misfit)
1. **What.** Add a single damage accumulator D that grows while temperature is below a threshold (in the style of Gwanpua's kiwifruit low-temperature disorder model). On rewarming, D delays or reduces climacteric ethylene capacity, consistent with the delayed post-rewarming ethylene rise reported for cherry tomato. It has 2 parameters (threshold rate and effect size).
2. **Builds on.** The Gwanpua ODE, Eaks 1983 chilled series, and FW-3/FW-8 results.
3. **New question.** Is chilling the reason cold-stored fruit deviate, and can one extra state capture it?
4. **Novelty.** Not found for avocado or tomato ethylene ODEs (searches listed above).
5. **Feasibility.** ODE fits and leave-one-series-out: minutes. **Hardest step:** identifiability with very few chilled series.
6. **Criteria.**
   - Success: leave-one-chilled-series-out log predictive density improves over the base model, with a paired interval above 0, **and** no worsening on non-chilled series beyond a frozen margin.
   - **Kill:** FW-8 or FW-3 finds no systematic chilled-series misfit. Then the gate stays closed, per the AGENTS.md rule against undemonstrated pathways.
   - Hardest baseline: the base model with a series-specific time-shift (lag) nuisance.
7. **Risks.** Overfitting a mechanism to 2-4 series. Confounding with pre-storage maturity.

### Gaps
- I could not open Gwanpua et al. 2022 (kiwifruit low-temperature disorder) or Albornoz 2019 in full, so their equations and time-series availability are unverified.
- No published Hass chilling-plus-ethylene time series other than Eaks 1983 was located.

---

## Q6. Future-work sections of key SBI and UDE papers (Deistler et al. 2025; Philipps et al. 2025; Cranmer et al. 2020) that match this project's setting

### Takeaway
The methods papers name five gaps that line up with this project:
- robustness to misspecification (Deistler; Cranmer, whose standard remedy is expanding the model with nuisance parameters);
- diagnostics that give only necessary conditions (Deistler);
- limited flexibility with missing or function-valued data, and low simulation budgets (Deistler);
- the trade-off between active learning and amortization, plus multi-fidelity simulators (Cranmer);
- for UDEs: non-identifiability, regularisation balance, the lack of a test set to validate generalisation, and sporadically observed data (Philipps).

FW-4, FW-8 and FW-10 answer the first three with a cheap simulator. The Cranmer multi-fidelity gap does not apply: the ODE takes about 6 ms per solve.

### Cited Findings
- **Deistler et al. 2025, "Simulation-Based Inference: A Practical Guide"**, arXiv:2508.12939 [full text read through automated extraction of about 200k of 213k characters]:
  - neural SBI methods can behave erratically under misspecification (Sec. 3.1);
  - the unconditional-density misspecification check "may miss higher-order discrepancies" (Sec. 3.4);
  - global diagnostics provide only necessary conditions and can themselves mislead; coverage can pass if errors average out across observations; local coverage checks cost much more (Sec. 3.4);
  - Discussion: improving simulation efficiency, accuracy and robustness are named as important directions; networks can overfit when too few simulations are used; exact posteriors are hard to get;
  - Appendices: robustness to misspecification is an active research topic; current methods have limited flexibility with missing, unstructured or function-valued data; tabular foundation models can help at low simulation budgets.
  - None of the three case studies (gravitational waves, drift-diffusion, pyloric circuit) is an ODE time series with missing points.
  - [arXiv:2508.12939](https://arxiv.org/abs/2508.12939)
- **Cranmer, Brehmer & Louppe 2020, "The frontier of simulation-based inference"**, PNAS, doi:10.1073/pnas.1912789117, arXiv:1911.01429 [full text, PDF text-extracted]:
  - Sec. 3C: none of the diagnostics address a misspecified simulator. This is usually handled by expanding the model with more flexibility and nuisance parameters.
  - Sec. 3D: active learning tailors efficiency to one observed dataset while amortization serves all, and the right compromise depends on the number of observations and the posterior's sharpness.
  - Sec. 3B: multi-fidelity simulators had not yet been used in the likelihood-free setting.
  - [arXiv:1911.01429](https://arxiv.org/abs/1911.01429)
- **Philipps, Schmid & Hasenauer 2025, "Current state and open problems in universal differential equations for systems biology"**, npj Syst Biol Appl, doi:10.1038/s41540-025-00550-w [full text, PMC12398592]. The Discussion names:
  - parameter non-identifiability with pronounced uncertainties;
  - the need for regularisation that balances network flexibility against mechanistic interpretability;
  - overfitting risk without a test set to validate generalisation;
  - sparsity-enforcing regularisation or symbolic regression for model selection;
  - future architectures for sporadically observed data;
  - multistart counts of 3,000-30,000.
  - Extrapolation tests are temporal only; the Discussion does not address unseen inputs or conditions.
  - [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- Related: Arruda et al. 2023 (amortized nonlinear mixed effects) and Huang et al. 2026 (amortized data borrowing) show amortized multi-group inference is active, but without fruit or postharvest applications (Q1).
- A 2026 preprint titled "Semi-Amortized Bayesian Inference with Reusable Local Posteriors" exists; it may address the Cranmer active-versus-amortized trade-off — [arXiv:2610.18945; title only (OpenAlex)](https://doi.org/10.48550/arxiv.2610.18945)

### Inferences

#### FW-10. Nuisance-expanded amortized simulator (Cranmer's standard remedy, applied at lab level)
1. **What.** Extend the NPE simulator with **lab or protocol nuisance parameters**: a reading-time shift, a multiplicative scale on efflux, and AR(1) noise correlation. The network outputs the joint posterior, and inference reports θ with the nuisances marginalised. This follows Cranmer et al.'s recommended response to misspecification.
2. **Builds on.** The 2b/2c pipeline. It extends audit item 20 (noise-model sensitivity) from "retrain under alternative likelihoods" to "learn the nuisance jointly". It may overlap with sub-question 1's misspecification-robust NPE, so coordinate with that.
3. **New question.** Does absorbing lab-protocol differences into explicit nuisances improve the out-of-lab (Eaks) predictive score without collapsing θ's contraction?
4. **Novelty.** The generic remedy is textbook (Cranmer 2020). Its application to a fruit-ripening model is new by the pass-1 SBI searches (no SBI in postharvest at all).
5. **Feasibility.** A new bank with 3 more prior dimensions (7 in total), about 20-40 min of simulation, and MDN training of about 1 h (estimates). RAM is similar to 2c. **Must run after 2c training.** **Hardest step:** priors on the nuisances that are informative enough not to absorb biology. Brynjarsdóttir & O'Hagan's warning, via the pass-1 audit, applies.
6. **Criteria.**
   - Success: the Eaks out-of-lab CRPS improves over base NPE (paired interval), while median contraction of θ stays at least 0.3.
   - **Kill:** θ contraction falls below 0.15, meaning the nuisances swallow the signal.
   - Hardest baseline: base 2c NPE plus post-hoc conformal recalibration (FW-7).
7. **Risks.** Confounding between time-shift and fclim0, which is the biological-age ridge again. That interacts with FW-1, so run FW-1 first.

**Mapping of the methods-paper gaps to the designs:**
- Deistler "diagnostics are only necessary conditions" → FW-8 (positive control).
- Deistler "missing / function-valued data" and Philipps "sporadically observed data" → FW-1 (truncated, masked early readings).
- Deistler/Cranmer misspecification → FW-8 and FW-10.
- Philipps "no test set to validate generalisation" → FW-3, FW-5 and FW-6 (held-out history, condition and temperature).
- Cranmer active-vs-amortized → only weakly relevant (10 barrels, cheap simulator); covered by sub-question 1's sequential refinement.
- Cranmer multi-fidelity → not applicable (6 ms simulator).

### Gaps
- The last about 13k characters of Deistler et al. (end of the appendices) were not read.
- Cranmer et al.'s PNAS version was not compared with arXiv v3.
- The Philipps et al. companion paper on UDE uncertainty quantification (Schmid et al. 2025, Phil Trans A 383:20240444) was seen only in a search summary; DOI not verified.

---

## Q7 (synthesis). Which designs first: ranking by value per unit of effort, and which can run in parallel with Study 2c without competing for RAM

### Takeaway
The best value per unit of effort:
1. **FW-7** (uncertainty card; no compute);
2. **FW-6** (first real held-out-temperature tomato test, made possible by a CC BY dataset this pass found);
3. **FW-8** (the excluded chilled Eaks series turned into a positive control for the misspecification check).

FW-1 (early-reading biological age) is the most original combination, but it competes with 2c for RAM and should follow 2c training. All runtime and RAM figures are my estimates for a CPU laptop with 1-2 GB free, not benchmarks.

### Cited Findings
- Study 2c's simulation bank is still running and its network is untrained, so any design that trains networks on the 2c bank must wait — [pass-1 audit; docs/hass_direct_ml_STATUS.md, cited there](<../../reports/Hass ML methods audit.md>)
- Dataset and source citations for each design are given under Q1-Q6 above.

### Inferences

| Rank | Design | Value (why) | Effort | Parallel with 2c? | Novelty status |
|---|---|---|---|---|---|
| 1 | FW-7 Uncertainty report card + group-conformal baseline | Answers the review-named "no standardised uncertainty reporting" gap across all studies; makes verdicts referee-proof | Hours; no new fits (Study 1 needs predictive samples) | **Yes** (NumPy only, <200 MB) | CRPS/conformal in postharvest not found |
| 2 | FW-6 Tomato held-out temperature (Ciptaningtyas 2022) | First real out-of-temperature test of the transfer; directly targets the 1,800-100,000 J/mol Ea width | 1-2 days digitising + minutes of fitting | **Yes** (<300 MB) | Not found; authors did no held-out validation |
| 3 | FW-8 Chilled series as misspecification positive control | Tells the project whether its OOD "pass" means anything; reuses excluded data honestly | ~1 h compute after bank | **After 2c bank is complete**; small model can run alongside 2c *training* only if RAM allows (~0.5-1 GB) | Not found |
| 4 | FW-1 Early-reading biological-age forecaster | Most original combination; answers the batch initial-state gap repeatedly named (van der Sman, Burdon, Hertog) | 2-4 days incl. MCMC baseline | **No**: retrains on 2c bank; run after 2c training | Combination not found |
| 5 | FW-3 Leave-one-history-out | Tests the discontinuous-history gap (Ma 2025; Ciptaningtyas 2022) with existing posteriors | 1-2 days, mostly data | **Yes** (ODE solves, <300 MB) | Not found for postharvest SciML |
| 6 | FW-5 PHEX public benchmark | Field-level contribution answering Guo/Jayavigneshwaran/Xiong; reusable by others | 1-2 weeks curation | **Yes** (curation) | Not found |
| 7 | FW-4 Design-shift stress test | Sets a trust radius for the Eaks out-of-study verdict; methods-level finding | 4-6 small retrains (~2-4 h) | **No**: run after 2c training (d* rule should be frozen before 2c scoring) | Not found (pass 1 + this pass) |
| 8 | FW-2 One vs two initial-state dimensions | Tests van der Sman's single-state claim inside an ethylene ODE | New bank + retrain (~2 h) | **No** | Not found |
| 9 | FW-10 Nuisance-expanded simulator | Cranmer's remedy for misspecification, at lab level | New bank + retrain (~2 h) | **No** | Generic method known; application new |
| 10 | FW-9 Gated chilling-damage state | Fills the missing-mechanism gap only if evidence demands it | Minutes of fitting, but conditional | **Yes**, but only after FW-3/FW-8 | Not found |

Not ranked:
- A 1-MCP / ethylene-perception history test. Model precedents exist (Gwanpua apple 1-MCP; Ochoa-Ascencio 2009), but no open Hass 1-MCP time series was located, so it is data-limited.
- Multi-fidelity SBI (Cranmer): not applicable to a 6 ms simulator.

**Ordering advice.**
- FW-7, FW-6, FW-3 and FW-5 data curation can start now, alongside the running 2c simulation bank.
- FW-4's d* rule must be written and hashed **before** 2c is scored, even though its retrains run later.
- FW-8 comes next, once the bank exists.
- Then FW-1 after 2c training, and FW-1 before FW-10 (shared time-shift / fclim0 ridge).
- Every design needs a hashed protocol with kill criteria before scoring (brief rule). Simulated trajectories appear only for computational validation (FW-4) or training (FW-1, FW-2, FW-8, FW-10), never as measurements.

### Gaps
- Runtime and RAM figures are estimates from the pass-1 facts (about 6 ms per ODE solve; 2b trained on 120k simulations on this laptop). None was benchmarked in this pass.
- Digitisability of the Ciptaningtyas 2022 figures (per-temperature, per-cultivar mean a* curves) and of the stepped-history series for FW-3 has not been checked against the actual figures.
- Novelty statements rest on OpenAlex and web searches only (queries listed under each design); Google Scholar, Scopus and CAB Abstracts were not searched.
