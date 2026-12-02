# Tomato ripening mutant lines as a single "cultivar" for a mechanistic ethylene model

Scope note: about 20 tool calls. Full text was read (via Europe PMC XML) for Li et al. 2020, Gao et al. 2018, Gao et al. 2020, Aprilyanto et al. 2025, Wang et al. 2019, Gao et al. 2019, Carvalho et al. 2011 and Mubarok et al. 2023. The other papers below were checked only for bibliographic details through the Europe PMC search API. Their ethylene figures were **not opened** and are marked that way. PMC HTML pages returned a bot-check screen, so links point to DOI or PMC URLs, which may need a browser to open.

## Q1. For each mutant: genetic background(s) and papers with fruit ethylene readings

### Takeaway
Only rin, nor and the CRISPR lines (RIN-CR, NOR-CR, NL1-CR) have more than one modern paper with fruit ethylene in a named background. Even for these, the readings are a few ripening stages (MG, Br, B+3...B+10), shown only in figures, and come from two or three lab groups. No mutant has a repeated time series in one background that could support separate train, test and validation sets.

### Cited Findings

**CRISPR and NAC/MADS lines (the best-documented group; all read in full text)**
- **Li S, Zhu B, Pirrello J, Xu C, Zhang B, Bouzayen M, Chen K, Grierson D (2020) "Roles of RIN and ethylene in tomato fruit ripening and ripening-associated traits", New Phytologist, doi 10.1111/nph.16362.** Background: Ailsa Craig (AC). Lines: three independent RIN knockouts named **RIN-CRISPR-1, -2 and -3**, plus the spontaneous rin mutant for comparison. Method: each fruit sealed in a 300 ml container at **25 °C** for 1 h, then a 1 ml headspace sample run on GC-FID. Stages: immature, breaker, B+5 and B+10, mean of three biological replicates. Colour: Hunter Lab colorimeter, CIE L*a*b* (a*). Carotenoids by HPLC. RIN-CRISPR fruit started ripening at about the same time as WT but made "only 10% WT concentrations of carotenoids and ethylene". Access: open access (PMC7154718), **figure only**. — [Europe PMC / PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/) ; [DOI](https://doi.org/10.1111/nph.16362)
- **Gao Y, Wei W, Zhao X, et al., Fu DQ (2018) "A NAC transcription factor, NOR-like1, is a new positive regulator of tomato fruit ripening", Horticulture Research 5:75, doi 10.1038/s41438-018-0111-5.** Background: AC. Lines: CRISPR **nor-like1 #1 and #11**. Method: GC-FID after 1 h sealed at room temperature, normalised to fruit weight. Stages: MG, Br, B+3, B+6, B+9. Ethylene in both mutant lines was "approximately halved" compared with WT (**Fig. 5a**). Ripening was delayed by 14 days, and chlorophyll loss and lycopene accumulation were also reduced. Access: open access, **figure only**. — [PMC6303401](https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/)
- **Gao Y, Wei W, Fan Z, et al., Fu DQ (2020) "Re-evaluation of the nor mutation and the role of the NAC-NOR transcription factor in tomato fruit ripening", J Exp Bot 71(12):3560-3574, doi 10.1093/jxb/eraa131.** Background: AC. Lines: CR-NOR (**nor #11, nor #19**), the spontaneous **nor** mutant and OE-NOR. Method: fruit rested 2 h at room temperature to let wound ethylene subside, then 2 h incubation, GC-2014. At least 3 biological × 3 technical replicates. Units: **nL g⁻¹ h⁻¹**. Stages: MG, Br, B+3, B+6, B+9 (**Fig. 3A**). Carotenoids are in Fig. 3B and firmness in Fig. 3C. CR-NOR fruit reached colour break only about 3 days late and ended orange-red. Access: open access, **figure only**. — [PMC7307841](https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/)
- **Wang R, Tavano ECR, Lammers M, Martinelli AP, Angenent GC, de Maagd RA (2019) "Re-evaluation of transcription factor function in tomato fruit development and ripening with CRISPR/Cas9-mutagenesis", Sci Rep, doi 10.1038/s41598-018-38170-6.** Background: **Moneyberg**. Lines: **nor-cr1, nor-cr2** and other transcription-factor knockouts. The spontaneous **nor in Ailsa Craig** is included for comparison. Ethylene is reported in **ppm/g/h** at Br and Br+5 d, using 5 or 6 fruits (**Fig. 2b**). Days-to-breaker is also reported. Access: open access, **figure only**. — [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- **Aprilyanto V, Wang X, Wang R, Kronenberg S, Bos F, Peña-Ponton C, Angenent GC, de Maagd RA (2025) "A comprehensive model of tomato fruit ripening regulation by the transcription factors NOR-like1, NAC-NOR, and MADS-RIN", Plant Physiology 198(3):kiaf291, doi 10.1093/plphys/kiaf291.** Backgrounds: **Moneyberg** (WT and the CRISPR lines) and **Ailsa Craig** (WT and nor). Lines: **nor-cr1, nor-cr2, nl1-cr1, rin-cr1**, plus allele-dosage combinations such as nor-cr1/+ nl1-cr1, nor-cr1 nl1-cr1/+, the double mutant nor-cr1 nl1-cr1, and rin-cr1 nor-cr1/2. Ethylene is in **Fig. 2A** as box plots of at least 5 fruits per stage at 5 stages (30 dpa, MG, Br, up to Br+7 d). The double homozygote was measured at 30, 80 and 100 dpa. rin-cr1 ethylene is in **Fig. 6C**. Colour was measured non-destructively by remittance spectroscopy (NDVI for chlorophyll, NAI for anthocyanin/lycopene), shown in Supplementary Fig. S2. Data statement: data are in the manuscript plus Supplementary Figs. S1–S9 and Tables S1–S7, and RNA-seq is in SRA. Whether the supplementary tables hold numeric ethylene values is **unverified**. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/) ; [WUR eDepot PDF](https://edepot.wur.nl/698656)
- **Ito Y, et al. (2017) "Re-evaluation of the rin mutation and the role of RIN in the induction of tomato ripening", Nature Plants 3:866-874, doi 10.1038/s41477-017-0041-5.** RIN-knockout CRISPR fruit still started ripening and showed moderate red colour. The authors describe rin as a gain-of-function allele, not a null. Background, ethylene figure and units: **not opened**. — [Nature Plants PDF](https://www.nature.com/articles/s41477-017-0041-5.pdf) ; [ADS abstract](https://ui.adsabs.harvard.edu/abs/2017NatPl...3..866I/abstract)
- **Gao Y, Zhu N, Zhu X, et al., Qu G (2019) "Diversity and redundancy of the ripening regulatory networks revealed by the fruitENCODE and the new CRISPR/Cas9 CNR and NOR mutants", Hortic Res, doi 10.1038/s41438-019-0122-x.** Background: AC, with nor and Cnr mutants. No fruit-ethylene measurement turned up in a text search of the full text; ethylene appears only in the model and discussion. Treat as **no ethylene data (unverified absence)**. — [PMC6370854](https://pmc.ncbi.nlm.nih.gov/articles/PMC6370854/)
- **Huang W, et al. (2022) "A molecular framework of ethylene-mediated fruit growth and ripening processes in tomato", Plant Cell, doi 10.1093/plcell/koac146.** Lines: **slein2-1** and higher-order sleil and slebf mutants. slein2 fruit show complete cessation of ripening. Full-text fetch failed, so the background, ethylene figure and units are **not opened**. — [PMC9421474](https://pmc.ncbi.nlm.nih.gov/articles/PMC9421474/) ; [PubMed 35604102](https://www.pubmed.gov/35604102/) ; [Plantae summary](https://plantae.org/a-molecular-framework-for-ethylene-mediated-tomato-fruit-development/)

**Classic spontaneous mutants (bibliography verified; ethylene figures not opened)**
- **rin:** Herner RC, Sink KC (1973) "Ethylene production and respiratory behavior of the rin tomato mutant", Plant Physiol 52:38-42, doi 10.1104/pp.52.1.38. Background, units and values **not opened**. — [DOI](https://doi.org/10.1104/pp.52.1.38)
- **rin / Nr (System-1 to System-2 transition):** Barry CS, Llop-Tous MI, Grierson D (2000) Plant Physiol 123:979, doi 10.1104/pp.123.3.979. Whether it includes mutant fruit ethylene is **unverified, not opened**. — [DOI](https://doi.org/10.1104/pp.123.3.979)
- **Nr:** Lanahan MB, Yen HC, Giovannoni JJ, Klee HJ (1994) "The never ripe mutation blocks ethylene perception in tomato", Plant Cell 6:521, doi 10.1105/tpc.6.4.521. The original Nr background is cv. **Pearson** (LA0162), according to the Micro-Tom collection table in Carvalho et al. 2011. Ethylene figure **not opened**. — [DOI](https://doi.org/10.1105/tpc.6.4.521) ; [Carvalho 2011, PMC3146949](https://pmc.ncbi.nlm.nih.gov/articles/PMC3146949/)
- **Gr:** Barry CS, Giovannoni JJ (2006) "Ripening in the tomato Green-ripe mutant is inhibited by ectopic expression of a protein that disrupts ethylene signaling", PNAS, doi 10.1073/pnas.0602319103 (PMC1458509). Full-text download failed, so ethylene data are **not opened**. — [PMC1458509](https://pmc.ncbi.nlm.nih.gov/articles/PMC1458509/)
- **Cnr:** Thompson AJ, Tor M, Barry CS, et al., Seymour GB (1999) "Molecular and genetic characterization of a novel pleiotropic tomato-ripening mutant", Plant Physiol 120:383, doi 10.1104/pp.120.2.383. **Not opened.** Wang et al. 2019 state that Cnr shows "a colourless pericarp with strongly reduced ethylene production". — [DOI](https://doi.org/10.1104/pp.120.2.383) ; [Wang 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- **rin + nor + Cnr together:** Wang R, Lammers M, Tikunov Y, Bovy AG, Angenent GC, de Maagd RA (2020) "The rin, nor and Cnr spontaneous mutations inhibit tomato fruit ripening in additive and epistatic manners", Plant Sci 294:110436, doi 10.1016/j.plantsci.2020.110436. Paywalled. Whether it has ethylene data, and in which background, is **not opened**. — [DOI](https://doi.org/10.1016/j.plantsci.2020.110436)
- **nor / rin / Nr systems biology:** Osorio S, et al., Giovannoni JJ, Fernie AR (2011) Plant Physiol, doi 10.1104/pp.111.175463. Whether ethylene was measured is **unverified, not opened**. — [DOI](https://doi.org/10.1104/pp.111.175463)
- **Micro-Tom near-isogenic lines:** Carvalho RF, et al., Peres LE (2011) Plant Methods 7:18. Nr, Gr, rin, nor, hp1 and others were introgressed into Micro-Tom. In the full text, Nr is characterised by the triple response and fruit colour ("orange/yellowish"). **No fruit ethylene production data were found.** — [PMC3146949](https://pmc.ncbi.nlm.nih.gov/articles/PMC3146949/)
- **ACS2 antisense:** Oeller PW, Lu MW, Taylor LP, Pike DA, Theologis A (1991) "Reversible inhibition of tomato fruit senescence by antisense RNA", Science, doi 10.1126/science.1925603. **Not opened.** — [DOI](https://doi.org/10.1126/science.1925603)
- **Ethylene-receptor mutants (Sletr1-1 and Sletr1-2 in Micro-Tom; Nr) review:** Mubarok et al. 2023, Front Plant Sci, doi 10.3389/fpls.2023.1079052. A qualitative review: the full-text search found no consolidated table of ethylene values. — [PMC9911886](https://pmc.ncbi.nlm.nih.gov/articles/PMC9911886/)

### Inferences
- The only line measured independently in more than one paper with a stated background is the **spontaneous nor in Ailsa Craig**. It appears in Gao 2020 (Fu lab, China) and Wang 2019 (de Maagd lab, Wageningen), and possibly Aprilyanto 2025 and Wang 2020 (unverified). That gives two to four stage-based snapshots, not time courses.
- Each CRISPR line is lab-specific. RIN-CRISPR-1/2/3 appear only in Li 2020 (AC). nor-like1 #1/#11 and CR-NOR #11/#19 appear only in the Fu lab papers (AC). nor-cr1/2, nl1-cr1 and rin-cr1 appear only in de Maagd lab papers (Moneyberg). Different labs' CRISPR alleles of the same gene are different lines, not repeats.

### Gaps
- alc (alcobaca), hp-1/hp-2, Del/DFD, Gr (beyond Barry & Giovannoni 2006), ACO1 antisense (Hamilton 1990, Picton 1993) and the Micro-Tom NIL ethylene papers were not searched individually because of the call budget. No study counts are available for them.
- No ethylene figures were opened for the pre-2010 classic papers. Backgrounds, units, temperatures and magnitudes for Herner & Sink, Lanahan, Thompson, Barry 2000 and Barry & Giovannoni are unverified.
- Numeric values are not in any of the open-access figures checked. Whether Aprilyanto 2025 Supplementary Tables S1–S7 contain ethylene numbers is unverified.

## Q2. Magnitudes in rin/nor/Cnr, and whether the curves are informative for a kinetics model

### Takeaway
Spontaneous rin, nor and Cnr lack autocatalytic System-2 ethylene. Their fruit keep only low System-1 or wound ethylene, so their curves are close to flat. That is useful as a negative control for a feedback term, but it gives almost no information for fitting rate constants. The CRISPR knockouts have reduced but non-zero climacteric peaks (RIN-CR about 10% of WT; nl1-cr about 50%), so they are more informative.

### Cited Findings
- Spontaneous rin, nor and Cnr "are unable to synthesize the system 2 ethylene, while their system 1 ethylene production, such as wounding ethylene, remained functional". Exogenous ethylene does not restore ripening. — [Gao 2019, PMC6370854](https://pmc.ncbi.nlm.nih.gov/articles/PMC6370854/)
- RIN-CRISPR fruit make about 10% of WT ethylene. They cannot induce autocatalytic System-2 ethylene, yet the low ethylene they do make is enough to start ripening, which 1-MCP blocks. — [Li 2020, PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/)
- nor-like1 CRISPR fruit produce about half of WT ethylene. — [Gao 2018, PMC6303401](https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/)
- In Moneyberg, WT ethylene was negligible at 30 dpa and MG and rose toward breaker and over the next 7 d. nor-cr matched WT up to breaker but had a much lower Br+7 peak. Allele dosage of NOR and NL1 lowers the peak step by step. The nor-cr1 nl1-cr1 double mutant produced **no** ripening ethylene. rin-cr1 produced much less than WT and nor-cr1, with a slight rise over time. — [Aprilyanto 2025, PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)

### Inferences
- For a Gwanpua-type five-state model, a flat mutant series mainly constrains the basal (System-1) production term and the feedback switch. The dosage series in Aprilyanto 2025 (WT, then single, then sesqui-, then double mutant) is the closest thing to a designed perturbation series, but it all comes from one lab, one background and one set of figures.
- Units differ between papers (nL g⁻¹ h⁻¹, ppm/g/h, and box plots with stated units unverified). Any pooling would need unit conversion and digitising from figures.

### Gaps
- Absolute magnitudes in µL kg⁻¹ h⁻¹ were not extracted, because the figures were not digitised. The often-quoted near-zero values for spontaneous rin and nor fruit were not verified in a primary figure.

## Q3. Are CRISPR knockouts (rin-CR, nor-CR) distinct from the spontaneous mutants?

### Takeaway
Yes. The spontaneous rin and nor alleles behave as gain-of-function or dominant-negative alleles with severe phenotypes. CRISPR null alleles of the same genes ripen partly. They are different genotypes and must not be pooled.

### Cited Findings
- A RIN knockout did not stop ripening initiation and gave moderately red fruit. rin is a gain-of-function allele whose fusion protein (RIN-MC) actively represses ripening. — [Ito 2017, Nature Plants](https://www.nature.com/articles/s41477-017-0041-5.pdf)
- CR-NOR fruit were only about 3 d late to colour break and became orange-red, with reduced but present ethylene. The spontaneous nor makes a truncated NOR186 protein that enters the nucleus and blocks other NAC transcription factors from binding. — [Gao 2020, PMC7307841](https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/)
- nor-cr mutants in Moneyberg were only slightly delayed, in contrast with the AC nor-s fruit shown for comparison. — [Wang 2019, PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/); [Aprilyanto 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Li 2020 used "RIN-CRISPR" (AC) and spontaneous rin side by side. RIN-CRISPR began ripening at WT timing; rin did not. — [PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/)

### Inferences
- In the user's dataset, rows for "RIN-CRISPR-1/2/3", "nor-cr1/2" and "nl1-cr1/2" should be treated as genotypes separate from rin or nor. They are also not interchangeable across labs: Fu-lab CR-NOR in AC and de Maagd-lab nor-cr in Moneyberg are different alleles in different backgrounds.

### Gaps
- Ito 2017's own ethylene values and background were not opened.

## Q4. Are the same mutant lines remeasured by different labs, or is one control set reused? And can the user's "Tomato Link" series be traced?

### Takeaway
Most mutant ethylene data come from a few lab clusters, and each one reuses its own WT and mutant stocks across papers:
- Fu/Luo/Grierson (China, AC)
- Grierson/Chen/Bouzayen (AC)
- de Maagd/Angenent (Wageningen, Moneyberg)
- Giovannoni/Klee (older classic papers)

Real independent remeasurement of one identical line is rare. Wild-type Ailsa Craig is the genotype measured most often, because nearly every mutant paper re-runs it as the control.

Likely sources for the "Tomato Link" series:
- "RIN-CRISPR-1/2/3": almost certainly Li et al. 2020, New Phytologist.
- "nor-cr1/2" and "nl1-cr1": Wang et al. 2019, Sci Rep and/or Aprilyanto et al. 2025, Plant Physiol.
- "Slein2-1": probably Huang et al. 2022, Plant Cell.

### Cited Findings
- The exact label "RIN-CRISPR-1, -2, -3" (three independent lines, AC) matches Li 2020. — [PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/)
- The labels nor-cr1, nor-cr2 and nl1-cr1 (Moneyberg) are used in Aprilyanto 2025. The full text mentions nl1-cr1 66 times and contains no "nl1-cr2" (text search). nor-cr1 and nor-cr2 also appear in Wang 2019. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/); [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- The allele name "slein2-1" is used in Huang et al. 2022, Plant Cell. — [PMC9421474](https://pmc.ncbi.nlm.nih.gov/articles/PMC9421474/)
- The Fu-lab papers (Gao 2018, Gao 2020) use the same AC WT, the same stages (MG, Br, B+3, B+6, B+9) and the same GC protocol. — [PMC6303401](https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/); [PMC7307841](https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/)
- A web search for a resource called "Tomato Link" found nothing. — (search; no source found)

### Inferences
- **"nl1-cr1/2"**: not found as "nl1-cr2" in Aprilyanto 2025. It may come from another de Maagd-lab paper (for example Wang 2019, where an NL1 knockout label was not confirmed) or from a later paper. **Unverified.**
- **"Never Ripe Tomato", "Nr Tomato", "Green Flesh Tomato"**: no source identified. The two Nr labels may be duplicates from different papers or backgrounds (Pearson vs AC). Green flesh (gf, SGR) is a chlorophyll-retention mutant, not an ethylene mutant. **Unverified.**
- **Overall conclusion:** no tomato ripening mutant has enough repeated, independent, same-background fruit-ethylene time series for honest train/test/validation splits. The best single-lab sets are:
  - Aprilyanto 2025: NOR/NL1/RIN dosage series in Moneyberg, ≥5 fruits per stage, 5 stages
  - Li 2020: RIN-CRISPR-1/2/3 in AC, 4 stages, with a* colour

  Three CRISPR lines in one paper are replicate alleles within one experiment, not independent studies. Wild-type AC, re-measured as the control in at least 4 of the papers above, has more repeated data than any mutant, though each lab still reuses its own WT plants.

### Gaps
- The original paper behind the "Tomato Link" label could not be confirmed. Matching would need the dataset's numeric values compared against digitised Fig. 2A (Aprilyanto), Li 2020's ethylene figure, and Huang 2022.
- Wang 2020 Plant Sci and Osorio 2011 might add AC rin/nor/Cnr/Nr remeasurements, but were not opened.
