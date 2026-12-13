# Post-climacteric decline and long tail of tomato ethylene production, and how mechanistic models represent it

Scope: evidence for fixing the Momotaro decline/tail misfit (observed 0.2-1.0 uL/kg/h on days 20-27 after a 3.5-7 uL/kg/h peak, i.e. a late/peak ratio of roughly 0.03-0.3; the Gwanpua-type model with production tied to dF/dt goes to ~0). Searched 13 Dec 2026. DOIs were checked against Crossref unless marked otherwise. "Abstract-level" means only the abstract or a fetched article page summary was read, not the full methods or equations. Excluded sources (Nguyen, Nakano & Maezawa 2006; Win Win Myint & Motonaga 2001; Acta Hort 1311_11; Sci. Rep. 2022 PMC9114344) were not opened or used.

Access notes: PMC, bioRxiv (403/429), Springer/BMC (login redirect), UC Davis postharvest (403) and Europe PMC full text (500) all refused automated full-text access. The Van de Poel 2012 and Nguyen 2023 article pages were read through the publisher HTML (academic.oup.com, frontiersin.org), but only the first ~100k characters. Numeric curves sit in figures that could not be read.

## 1. Measured shape of tomato ethylene production after the climacteric peak

### Takeaway
In tomato, ethylene production falls after the peak (around turning/orange/pink) towards, but usually not all the way to, the pre-climacteric basal level. How deep and how fast it falls depends on season/growing temperature and on whether the fruit is attached. I found no source in this session that tabulates a numeric late/peak ratio. Whether a Momotaro tail at about 3-30 % of peak is typical has to be argued from qualitative statements plus the Momotaro data itself.

### Cited Findings
- Van de Poel et al. 2012 (Plant Physiol 160:1498-1514, doi 10.1104/pp.112.206086, Crossref-verified): tomato ethylene shows typical climacteric behaviour, peaking at the light-orange to orange stage. In the post-climacteric stages it then declines "close to, without quite reaching, the basal level". Numeric values are only in Fig. 2A, which I could not read. — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545)
- Same paper: harvesting red fruit amplified the decline. Detached red fruit had higher ACS activity and ACS2 expression, lower ACO activity and higher ACC than fruit left on the vine. A search snippet of the abstract says "Harvest of red tomatoes hastens the decline in ethylene production". — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545); [doi](https://dx.doi.org/10.1104/pp.112.206086)
- Same paper: 1-MCP and ethephon given to red-ripe fruit (18 C) could not overcome the post-climacteric decline, apart from a transient effect about 4 d after treatment. The authors call the shutdown developmentally programmed and only moderately ethylene-sensitive. — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545)
- Nguyen et al. 2023 (Front Plant Sci 14, doi 10.3389/fpls.2023.1195020, Crossref-verified), heat-tolerant cv. 'Savior', storage at 18 C. Winter-grown fruit peaked in ethylene at the turning stage and had "dropped to the basal level" by the end of storage (RR+12 d). Summer-grown fruit peaked later (red-ripe) and "remained relatively high" at the end of storage. So whether a tail persists depends on growing conditions within one cultivar. Numbers are only in Fig. 1, which I could not read. — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full)
- Vu Thi Thuy Duong et al. 2016 (Vietnam J. Agri. Sci. 14(7):1075-1081; no DOI checked), 'Savior' ripened off-vine at 22 C, sampled every 2 d for 14 d:
  - Peaks: winter fruit peaked 6 d after harvest (max 2.4 uL/kg/h, breaker-harvested). Summer breaker fruit peaked at day 6 (4.89 uL/kg/h) and summer mature-green fruit at day 8 (5.07 uL/kg/h).
  - After the peak, ethylene "underwent a continuous decrease during the last days" (end values are in the figure only).
  - At 35 C, ethylene stayed low with no significant climacteric.
  - Vine-ripened summer fruit peaked at the turning stage (4.03 uL/kg/h).
  — [VJAS PDF](https://vie.vjas.vn/index.php/vjasvn/article/download/2187/2060) (local copy: `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\research\misfit\vjas\vjas_2187.pdf`)
- A Springer/BMC tomato tissue study (Van de Poel et al. 2014, BMC Plant Biol 14:11, doi 10.1186/1471-2229-14-11, Crossref-verified) is quoted in a search summary: "From the breaker stage on, fruit ethylene production increased drastically ... During the post-climacteric stages ethylene production dropped again gradually." Snippet-only (full text blocked). — [Springer](https://link.springer.com/article/10.1186/1471-2229-14-11)
- Search-summary values for comparison:
  - UC Davis fact sheet: ripe-tomato ethylene production of about 4.3-4.9 uL/kg/h at 20 C and 1.2-1.5 at 10 C. Snippet-only, because the page returned 403.
  - HortTechnology 2020: ethylene-treated mature-green fruit peaked 3-5 d after transfer to 20 C. Snippet-only.
  — [UC Davis tomato fact sheet](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato); [HortTechnology 30(6)](https://journals.ashs.org/horttech/view/journals/horttech/30/6/article-p773.xml)
- Tomato red-ripe peak rates vary widely between cultivars. In one Kenyan study, red-ripe peaks were 5.44 uL/kg/h ('Chonto F1') and 0.39 uL/kg/h ('Nuru F1'). Snippet-only. — [AJFAND 16(1)](http://www.ajfand.net/Volume16/No1/Mwendwa16110.pdf)

### Inferences
- The two best-documented tomato series (Bonaparte/Heinz-type material and 'Savior') agree that the decline is gradual and incomplete in at least some conditions. A residual of a few percent to tens of percent of peak, 10-20 d after the peak, is therefore plausible. A model that goes to ~0 contradicts the qualitative evidence ("without quite reaching the basal level"). It also contradicts the Momotaro data.
- The evidence also shows that the residual is not a constant plateau. It keeps declining, slowly, and in some conditions reaches basal. A term that predicts a flat, non-decaying plateau is the simplest fix but is probably wrong in shape over long horizons.
- Momotaro curves are off-vine (digitised postharvest series) at 25 C. Van de Poel 2012 shows that harvest changes the post-climacteric enzyme balance (ACS up, ACO down, ACC accumulating). An off-vine tail is therefore expected to be ACO-limited.

### Gaps
- No numeric late/peak ratios with days-after-peak were retrieved. They are in figures (Van de Poel 2012 Fig. 2A; Nguyen 2023 Fig. 1; Duong 2016 Fig. 1) that could not be read. Digitising those figures would give independent tail ratios.
- Alexander & Grierson 2002 (J Exp Bot 53:2039-2055) could not be retrieved; Crossref did not answer for its DOI 10.1093/jexbot/53.377.2039. Its statements on post-peak shape are unverified here.
- No systematic source on how the tail ratio varies with storage temperature (20 vs 25 vs 30 C) was found. The only temperature evidence is that 35 C suppresses the climacteric altogether (Duong 2016).

## 2. Biological mechanism of sustained or declining post-climacteric ethylene, and how published kinetic models represent it

### Takeaway
After the peak, tomato ethylene is limited by ACO, not ACS. ACO activity and protein fall (nearly to pre-climacteric levels in Van de Poel 2012), while ACS activity rises again and ACC/MACC accumulate. A residual ACO pool keeps converting an abundant ACC supply, and that is what sustains the tail. Published tomato kinetic models (Van de Poel 2014; Nguyen 2025) represent this through gene-expression-driven enzyme pools with turnover and an MACC sink. They do not use a term tied to the rate of change of a ripening state.

### Cited Findings
- Van de Poel 2012: in the post-climacteric stage, ethylene production is shut down at the level of ACC oxidase. Supporting observations:
  - ACO activity dropped during storage "almost to the low activity observed in preclimacteric fruit".
  - ACS activity rose again at the end of ripening and in storage.
  - ACC levelled off, while MACC kept increasing to about 60 times ACC.
  - SAM fell steadily.
  - ACO1 was the only ACO gene still elevated post-climacteric, and its transcript and protein declined. ACS2 and ACS4 transcripts peaked again post-climacteric.
  — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545)
- Search snippet of the same paper: termination of System-2 autocatalytic ethylene in ripe fruit is proposed to delay senescence and preserve the fruit until seed dispersal. — [search result for PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579) (snippet-only)
- Nguyen et al. 2023 ('Savior', two seasons):
  - In both seasons the ACO activity maximum came one stage before the ethylene peak, and ACO5/ACO6 protein "considerably decreased after the TRN stage".
  - ACS activity "strongly increased again" in postharvest storage, and ACC and MACC "steadily increased throughout fruit ripening and postharvest storage".
  - In winter fruit, ACS limited ethylene during ripening and ACO controlled it during storage. In summer fruit, ACS was limiting throughout.
  — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full)
- Van de Poel et al. 2014, New Phytol 202:952-963 (doi 10.1111/nph.12685, Crossref-verified), abstract-level:
  - Structure: a transcriptomics-based ODE model in which transcript levels drive protein abundance and enzyme activity across the whole biosynthesis pathway (SAM -> ACC -> ethylene, with the MACC side branch). It was calibrated on development, ripening and storage data and validated against ripening mutants.
  - Two conclusions: the dead-end MACC branch "might have a strong effect on eventual ethylene production", and the analysis indicated possible (post-)translational regulation of ACO.
  — [Europe PMC record / Crossref](https://doi.org/10.1111/nph.12685)
- Nguyen et al. 2025, J Exp Bot 76:6453-6471 (doi 10.1093/jxb/eraf055, Crossref-verified), abstract-level; not open access in Europe PMC, and the bioRxiv preprint 10.1101/2024.08.26.607967 was blocked.
  - Structure: a transcriptomics-based ODE model of ethylene biosynthesis and signalling, on- and off-vine. It links gene expression, protein-protein interactions, ethylene production, internal ethylene and receptor binding.
  - Calibration and validation: calibrated on on-vine winter/summer data, then validated on off-vine ripening of mature-green fruit.
  - Findings: the biosynthesis pathway "appeared to be largely driven by gene expression levels", and some parameters took different values for summer and winter fruit.
  — [doi](https://doi.org/10.1093/jxb/eraf055); [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Génard & Gouble 2005, ETHY (Plant Physiol 139:531-545, doi 10.1104/pp.105.063339, Crossref-verified), peach, abstract-level:
  - Structure: ethylene emission comes from a pathway supplied by ATP and regulated by ACS and ACO activities. MACC conjugation reduces ACC availability. The model also includes fruit-volume dilution, skin diffusion, temperature and internal O2/CO2.
  - Sensitivity: the model was "highly sensitive" to the parameters of ACO and ACS activities, ATP production, and skin surface/permeability.
  — [doi](https://doi.org/10.1104/pp.105.063339)
- Schouten, Tijskens et al. 2018, mango firmness model (Front Plant Sci 9:1647):
  - States that after the climacteric peak "ethylene keeps being produced, although at a very low level".
  - The model "assumes fixed levels of ethylene, established after the climacteric peak". It treats post-peak ethylene as a constant input, possibly balanced by loss through the skin.
  - Decline terms in this Tijskens-style model act on enzymes (first-order k_d with Arrhenius dependence), not on ethylene production.
  — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)
- Gwanpua et al. apple work (with Hertog) represented the transition from System 1 to System 2 through a "climacteric state" of the fruit. Snippet-only, from a search summary; that summary also said no Tijskens-Hertog apple/pear model with an explicit post-peak decline term was found. — [ISHS 1154_6](https://ishs.org/ishs-article/1154_6/) (snippet-only)
- Metadata-level (title verified via Crossref, content not read this session):
  - Barry, Llop-Tous & Grierson 2000, "The regulation of ACC synthase gene expression during the transition from System-1 to System-2 ethylene synthesis in tomato", Plant Physiol 123:979-986, doi 10.1104/pp.123.3.979.
  - Hoeberichts, van der Plas & Woltering 2002, "Ethylene perception is required for the expression of tomato ripening-related genes and associated physiological changes even at advanced stages of ripening", Postharvest Biol Technol 26:125-133, doi 10.1016/S0925-5214(02)00012-1. The mango paper cites it for 1-MCP lowering ACO mRNA "even in red ripe tomato fruit".
  — [Crossref 10.1104/pp.123.3.979](https://doi.org/10.1104/pp.123.3.979); [Crossref 10.1016/S0925-5214(02)00012-1](https://doi.org/10.1016/S0925-5214(02)00012-1)

### Inferences
- In terms of the model:
  - The tail is production by a decaying enzyme capacity (ACO) acting on a non-limiting substrate (ACC). A term like p * A(t) * f, with A an ACO-capacity state that decays first-order after the climacteric, matches this best. The constant-p plateau, p_ripe * f, is the special case of no decay.
  - The Gwanpua term Vmax * dF/dt amounts to production that exists only while the state is changing. Biologically this is closest to the transient System-2 burst. No tomato source supports production ceasing exactly when ripening "completes".
- Hoeberichts 2002 (title-level) says ethylene perception still matters at advanced ripening. Together with Van de Poel 2012 ("without quite reaching basal"), that supports residual ethylene in ripe fruit that is physiologically active.
- The published mechanistic tomato models get their decline from expression-driven enzyme turnover. They need omics inputs that this project does not have. The reduced-order equivalent is one extra capacity/decay parameter, not a full pathway.

### Gaps
- Full equations of Van de Poel 2014 and Nguyen 2025 (degradation rate constants of ACO protein, form of the MACC term) were not accessed. Exact ACO protein half-lives from those models are unknown here.
- I found no published reduced-order (Gwanpua-type, 3-5 state) tomato model with an explicit post-climacteric decline or plateau term.

## 3. Identifiability of a sustained-production term, and whether it removes the take-off threshold

### Takeaway
No published identifiability analysis of a sustained-production term inside an autocatalytic onset model was found. The points below are derived from the model structure, not from a source. The two candidate terms have different risks. p_ripe is fairly separable from Vmax and kclim when there are long-tail data, but it changes the onset behaviour: C = 0 is no longer a fixed point whenever f0 > 0. b_tail does not touch the threshold, but it reshapes the whole logistic, so it trades off against kclim and Km.

### Cited Findings
- ETHY's sensitivity analysis found the model most sensitive to the ACO/ACS activity parameters and to skin permeability. In other words, production-capacity and diffusion parameters dominate, which suggests a production term and the gas-exchange/diffusion term are the parameters most likely to compensate for each other. — [Génard & Gouble 2005, doi](https://doi.org/10.1104/pp.105.063339) (abstract-level)
- Nguyen 2025 needed season-specific values for some parameters to fit summer and winter fruit. Post-peak behaviour in one cultivar therefore differs with growing conditions, and a tail parameter fitted to one lot may not transfer. — [doi](https://doi.org/10.1093/jxb/eraf055) (abstract-level)
- Nguyen 2023 found that whether ethylene returns to basal or stays relatively high depends on season (winter vs summer) in one cultivar. That makes a tail parameter a natural candidate for lot-level variation. — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full)

### Inferences
These follow from the model equations given in the brief; no source was found for them.

**p_ripe and the take-off threshold**
- With dC/dt = Vmax dF/dt + p_ripe f - kdiff C and f0 > 0, dC/dt > 0 at C = 0. The state (C = 0, f = f0) is no longer an equilibrium, so the climacteric always takes off.
- In the base model, C0 = 0 with f0 > 0 gives dF/dt = 0 forever (no onset). Any positive C seed starts autocatalysis, so the base model has no true concentration threshold either. Its "threshold" behaviour is a lag set by the C seed, Km and kclim. p_ripe replaces the C-seed dependence with an internally generated seed of size about p_ripe f0 / kdiff.
- In practice: if f0 is small (say 1e-3) and p_ripe is fitted to the tail (where f ≈ 1), the early contribution p_ripe f0 is about 1000 times smaller than the tail rate. It may still be comparable to, or larger than, the fitted positive gas seed and shorten the lag. Check the onset timing of a p_ripe fit against the base fit before accepting it.
- Fix if needed: gate the term so that it acts only after the climacteric. Two options are p_ripe f^n with n ≥ 2, or a capacity state A that starts at 0 and is charged by dF/dt. This keeps the base onset dynamics while still giving a tail.

**p_ripe identifiability**
- At f ≈ 1, the tail of internal ethylene approaches C_tail ≈ p_ripe / kdiff.
- If the observation is emission/production (≈ kdiff C), the tail level identifies p_ripe almost directly, and kdiff is set by how fast C relaxes after the peak.
- If the observation is internal C, only the ratio p_ripe/kdiff is identified from the tail, and p_ripe and kdiff will be strongly correlated unless the peak shape pins down kdiff.
- Correlation with Vmax should be modest: Vmax is fixed by peak height, which comes from dF/dt, and p_ripe by the tail. But p_ripe f also adds to the peak, so the fitted Vmax will drop somewhat.

**b_tail**
- With dF/dt ∝ f(1-f)^b and b > 1, the approach to f = 1 becomes algebraic: 1-f ~ t^(-1/(b-1)) and dF/dt ~ t^(-b/(b-1)). The base model approaches exponentially. This gives a slowly decaying tail with no new production pathway.
- But b also changes the rise and peak width. It will correlate with kclim, Km and Vmax: a larger b lowers the peak dF/dt for the same kclim, so Vmax must rise to compensate.
- It also slows the approach of f to 1 everywhere downstream. Any hue/quality module driven by f or by ethylene will see the change, so b_tail is not a local fix to the ethylene tail.

**Diagnostic**
- For each variant, report the parameter correlation matrix (or a profile likelihood) for {Vmax, kdiff, kclim, Km, p_ripe or b} on the Momotaro fit.
- With only 27-day curves, b_tail is more likely to show a ridge with kclim/Km. p_ripe is more likely to show one with kdiff, if the observation is internal C.

### Gaps
- I found no paper that analyses identifiability of a sustained-production or decline term in a climacteric-state ODE. The statements above are structural reasoning and should be checked numerically on the fitted variants.
- Which observation equation the project uses (emission vs internal C) determines whether p_ripe and kdiff are confounded. This was not visible from the brief.

## 4. Which fix is best supported for tomato: p_ripe, b_tail, decay of production capacity, or a second (senescent) state

### Takeaway
The biology most directly supports a decaying production capacity: an ACO-limited residual that keeps falling slowly. That is p_ripe with a first-order decay, or equivalently a second state that switches production off. A constant p_ripe is acceptable as a parsimonious approximation over 27 days, and Tijskens-type practice (constant post-peak ethylene) has precedent for it. b_tail is the least mechanistically supported: it is a shape change to the state equation, not a production pathway.

### Cited Findings
- Decay of capacity:
  - ACO activity falls nearly to pre-climacteric levels in storage, and the shutdown is "at the level of ACC oxidase" (Van de Poel 2012).
  - ACO5/ACO6 protein fall after turning (Nguyen 2023).
  - Ethylene keeps decreasing, and can reach basal (Nguyen 2023 winter fruit; Duong 2016 "continuous decrease").
  — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545); [Frontiers 2023](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full); [VJAS](https://vie.vjas.vn/index.php/vjasvn/article/download/2187/2060)
- Persistent residual:
  - The decline stops "without quite reaching the basal level" (Van de Poel 2012).
  - Summer 'Savior' fruit "remained relatively high" at RR+12 (Nguyen 2023).
  - In mango, post-peak ethylene continues "at a very low level" and was modelled as a constant (Schouten et al. 2018).
  — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545); [Frontiers 2023](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full); [Frontiers 2018](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)
- Programmed shutdown: the post-climacteric shutdown is developmentally programmed and only moderately ethylene-sensitive (Van de Poel 2012). It is therefore not mainly a loss of autocatalytic feedback, which is what tying production to dF/dt implicitly assumes. — [Plant Physiology (OUP)](https://academic.oup.com/plphys/article/160/3/1498/6109545)
- Tissue-level enzyme turnover: published tomato pathway models represent decline through expression-driven enzyme pools and an MACC sink (Van de Poel 2014; Nguyen 2025). At reduced order, that corresponds to a capacity variable with turnover. — [doi 10.1111/nph.12685](https://doi.org/10.1111/nph.12685); [doi 10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055) (abstract-level)

### Inferences
- Ranking by evidence for tomato:
  1. A decaying capacity / second state. One extra parameter beyond p_ripe. Examples: dC/dt += p f A with dA/dt = -k_A A, or with A charged by dF/dt and decaying. It matches the ACO decline, the continuing slow fall and the ACO-limited off-vine tail.
  2. Constant p_ripe f. A good short-horizon approximation with precedent in Tijskens-style models. It should be gated (f^n or post-climacteric charging) so the onset is unchanged, and labelled as a plateau assumption that over-predicts at long horizons.
  3. b_tail. Phenomenological and not linked to any measured enzyme behaviour. It changes the shape of the f trajectory that drives hue, and it is likely to trade off against kclim/Km.
- Practical recommendation for the labelled variants:
  - Compare base, p_ripe (ungated and gated) and a decaying-capacity variant using the same weighted log-scale objective. Report where the decline/tail share of error (currently 41 %) goes, plus AIC/BIC or held-out-lot error. These are calibration diagnostics, not validation.
  - Also check that the onset lag and the hue fit do not get worse.
  - If the decaying-capacity variant's k_A is not identifiable from 27 days (its profile is flat), fall back to constant gated p_ripe and state this.
- Temperature: the evidence shows 35 C suppresses the climacteric (Duong 2016), and ETHY treats ACO/ACS activities as temperature-dependent. Any tail term would need its own Arrhenius treatment if the model is used across temperatures. No tomato Ea for the tail was found.

### Gaps
- No tomato study directly compares plateau and decay forms of post-peak ethylene against data. The ranking rests on the enzyme-level evidence above, not on a model-selection study.
- No published value for the post-climacteric ACO-capacity decay rate (k_A) in whole tomato fruit was found. Digitising Van de Poel 2012 Fig. 2A or Nguyen 2023 Fig. 1 would give an independent estimate of the decay time constant.
