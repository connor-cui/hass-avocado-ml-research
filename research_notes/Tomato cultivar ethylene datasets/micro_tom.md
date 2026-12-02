# Micro-Tom (MicroTom) fruit ethylene datasets for a Gwanpua-style ethylene + colour model

Scope: published fruit ethylene production readings for tomato cv. Micro-Tom, wild type (WT) or untreated/mock control. Searched December 2026 (PMC, Europe PMC, Frontiers, J-STAGE, Tsukuba/CONICET/SEDICI repositories, Google-style web search). "Opened" means the full text (or an accepted manuscript) was read; "not opened" means only abstract or metadata were seen. No numeric values were extracted. Every curve found is in a figure only, so all data must be digitised. Units marked "unverified" were not stated in the text and must be read from the figure axis.

## Which papers measure ethylene production in WT Micro-Tom fruit, and what are the details?

### Takeaway
I found 14 papers with a verified or near-verified WT/control Micro-Tom fruit ethylene curve, giving about 19 separable control series (counted below). Seven of these also report hue angle or a*. Two of the mentor's four items are the papers already integrated. Mentor item 3 (Kevany 2007) could not be opened and its cultivar is unverified. Mentor item 4 (Steelheart 2022) has no fruit ethylene production measurement in its accepted manuscript. The best new ethylene + hue sources are Bianchetti 2017, Cruz 2018, Su 2015, Hao 2015, Feng 2023 and He 2025.

### Mentor list check
- **Mentor 1 = Tobaruela et al. 2021 (already integrated).** "Ethylene and Auxin: Hormonal Regulation of Volatile Compound Production During Tomato (Solanum lycopersicum L.) Fruit Ripening", Front Plant Sci 12:765897. Authors: Tobaruela EC, Gomes BL, Bonato VCB, de Lima ES, Freschi L, Purgatto E. This is the same paper as the user's "Tobaruela 2021 Fig 1C". — [PMC8702562](https://pmc.ncbi.nlm.nih.gov/articles/PMC8702562/)
- **Mentor 2 = Mitalo et al. 2023 (already integrated).** "Transcriptomic analysis in tomato fruit reveals divergences in genes involved in cold stress response and fruit ripening", Front Plant Sci 14:1227349. Authors: Mitalo OW, Kang SW, Tran LT, Kubo Y, Ariizumi T, Ezura H. This is the same paper as the integrated Mitalo 2023 Fig 1D. A correction exists (Front Plant Sci 2024, 15:1421564); its content was not checked. — [PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- **Mentor 3 = Kevany BM et al. 2007.** "Ethylene receptor degradation controls the timing of ripening in tomato fruit", Plant J 51:458–467, DOI 10.1111/j.1365-313X.2007.03170.x. **Not opened** (Wiley returned 403). The cultivar, and whether fruit ethylene production is plotted, are **unverified**. Abstract-level findings: receptors are degraded in the presence of ethylene, and ethylene exposure of immature fruit advances ripening. — [Scilit record](https://www.scilit.net/publications/4804035b2f2ae45893eaf78f27640941)
- **Mentor 4 = Steelheart C et al. 2022.** "High light stress induces H2O2 production and accelerates fruit ripening in tomato", Plant Sci 322:111348, DOI 10.1016/j.plantsci.2022.111348. Uses Micro-Tom ggp1 mutants and WT.
  - The accepted manuscript was opened by a sub-search. **No fruit ethylene production measurement** was found; ethylene appears only as ACC/1-MCP treatments and gene expression.
  - It does give on-vine MG→RR ripening time for WT: 14.0 ± 0.5 d under normal light and 10.0 ± 1.0 d under high light (± SEM, Table 1). That could serve only as a timing check.
  - Sources: [PubMed 35750294](https://www.pubmed.gov/35750294/); [CONICET repository](https://ri.conicet.gov.ar/handle/11336/211000)

### Cited Findings: one row per dataset

Columns: Ref | Figure | Units | Temp | Timepoints/stages | On-vine vs postharvest | n, error | Colour | Access | Suitability note.

**D1. Mitalo et al. 2023, Front Plant Sci, 10.3389/fpls.2023.1227349. ALREADY INTEGRATED (20 °C control).**
- **Figure and design:** Fig 1D. Non-treated vs 1-MCP fruit (2 µL L⁻¹ for 12 h, applied 2–3 times a week). Storage at 20 °C, and at 5 °C followed by rewarming at 20 °C.
- **Cultivar:** "'Micro-Tom' (TOMJPF00001)".
- **Measurement:** MG harvest, postharvest. Single fruit incubated 1 h at storage temperature; GC-FID.
- **Units:** unverified.
- **Time course:** peel colour and ethylene tracked over about 35 d at 20 °C; the control rise begins around 7 d and peaks around 14 d.
- **n, error:** 10 fruit, SE.
- **Colour:** Hunter a* only (CR-10, n = 6, SE) in Fig 1C; photos in Figs 1A, B, F.
- **Access:** open access, figure only. RNA-seq data in DDBJ (DRR461198–DRR461224).
- **D1b, the 5 °C→20 °C non-treated control:** a second WT series in the same figure. It is a chilling condition, so use it only for testing temperature behaviour, not as a 25 °C replicate.
- Sources: [PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/); [Frontiers full text](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1227349/full)

**D2. Tobaruela et al. 2021, Front Plant Sci, 10.3389/fpls.2021.765897. ALREADY INTEGRATED (Fig 1C CTRL).**
- **Fruit and treatment:** MG harvest, n = 100 fruit per group, ripened at 22 °C (16 h light / 8 h dark, 80% RH).
- **Ethylene method:** 5 fruit held 1 h at 25 °C in an airtight jar; 1 mL headspace on GC-FID.
- **Units:** not stated in the text (results are expressed relative to CTRL); read the axis.
- **Figures and sampling:**
  - Fig 1C: Micro-Tom, sampled at 1, 4 (breaker) and 14 days after harvest, with the ethylene curve monitored during ripening.
  - Fig 6B: a third Micro-Tom experiment, breaker to red (CTRL red at 19 days after harvest).
- **n, error:** n = 3, SD.
- **Colour:** hue angle (HunterLab ColorQuest XE) in Figs 1B and 6A; photos in Figs 1A and 1D.
- **Control ambiguity:** the Methods describe CTRL both as "without treatment" and as buffer-injected.
- **D2b, Fig 6B CTRL:** a separate Micro-Tom experiment in the same paper. It is **not yet integrated** and is a candidate second series, though from the same lab and season (unverified).
- Source: [PMC8702562](https://pmc.ncbi.nlm.nih.gov/articles/PMC8702562/)

**D3. Bianchetti et al. 2017, Sci Rep 7:7822, 10.1038/s41598-017-08448-2. LEAD ALREADY LISTED.**
- **Study:** "Phytochromobilin deficiency impairs sugar metabolism…", Freschi lab (USP). WT is "cv. Micro-Tom"; the mutant is aurea.
- **Figures:** Fig 1d ethylene emission, Fig 1a hue angle, Fig 1c ACC, Fig 1e ACO activity.
- **Development series:**
  - IG1–IG5 at roughly 5, 8, 10, 15 and 22 days after anthesis (DPA)
  - MG at roughly 30 DPA
  - Bk at roughly 34 DPA
  - Bk1–Bk21 in days after breaker
- **Measurement:** fruit developed on the vine, then detached for measurement (sealed vial, flushed, 60 min incubation). Assay temperature not stated; growth at 27/22 °C.
- **Units:** unverified.
- **n, error:** 4 biological samples of at least 5 fruit each, SE.
- **Colour:** hue in Fig 1a.
- **Access:** open access (CC BY), figure only.
- **Suitability:** the best long on-vine ethylene + hue series for Micro-Tom; climacteric timing is anchored to breaker.
- Source: [PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/)

**D4a, D4b. Cruz et al. 2018, Front Plant Sci 9:1370, 10.3389/fpls.2018.01370.**
- **Study:** "Light, Ethylene and Auxin Signaling Interaction Regulates Carotenoid Biosynthesis…", Freschi lab. WT Micro-Tom and the hp2 near-isogenic line (NIL).
- **Treatment:** MG fruit detached and ripened at 25 ± 1 °C under continuous light (about 50 µmol m⁻² s⁻¹, dataset D4a) or darkness (D4b).
- **Ethylene:** Fig 3A, at MG, Bk, Bk1, Bk3, Bk6 and Bk12; peak between Bk and Bk3. Measured as 4 fruit sealed 1 h, GC-FID.
- **Units:** unverified.
- **n, error:** at least 3 biological replicates, SE.
- **Colour:** hue in Fig 2A (CR-400, D65).
- **Access:** open access, figure only.
- **Suitability:** two postharvest WT series at 25 °C, the same temperature as the user's data, with hue. Very good fit.
- Source: [PMC6153336](https://pmc.ncbi.nlm.nih.gov/articles/PMC6153336/)

**D5. Su L et al. 2015, BMC Plant Biol, 10.1186/s12870-015-0495-4.**
- **Study:** "Carotenoid accumulation during tomato fruit ripening is modulated by the auxin-ethylene balance", Chervin lab, Toulouse. Cultivar: "cv. MicroTom".
- **Control and conditions:** MG fruit detached and injected with buffer only (control), kept at 26 °C.
- **Ethylene:** Fig 8, at 6 h, 48 h, 96 h and up to 8 d.
- **Units:** unverified.
- **n, error:** n = 3; bars are LSD (P = 0.05), not SD or SE.
- **Colour:** hue = atan(b*/a*) (CR-400) in Fig 2A (n = 6); photos in Fig 2B.
- **Access:** open access, figure only.
- **Suitability:** good hue + ethylene control near 25 °C, but short, and the control is buffer-injected.
- Source: [PMC4424491](https://pmc.ncbi.nlm.nih.gov/articles/PMC4424491/)

**D6a, D6b. Hao et al. 2015, PLoS Genet 11:e1005649, 10.1371/journal.pgen.1005649.**
- **Study:** SlARF2, Bouzayen/Zouine lab. Cultivar: "cv MicroTom".
- **Fig 7A (D6a):** WT vs SlARF2AB-RNAi at MG, Br, Br+1, Br+2 and Br+3. The text says fruit were "either on fruits kept on the plant or detached"; the legend describes harvested fruit.
- **Fig 7B (D6b):** fruit picked at MG and kept on the bench, measured on days after MG. The specific days are unverified.
- **Ethylene method:** fruit vented 3 h, then sealed 2 h at room temperature; GC-FID; normalised to fruit weight.
- **Units:** unverified.
- **n, error:** at least 10 fruit, SD.
- **Colour:** hue from Br daily to full red (20 fruit per line) in Fig 10A.
- **Access:** open access, figure only.
- **Suitability:** good. D6b is a true postharvest MG time course.
- Source: [PMC4696797](https://pmc.ncbi.nlm.nih.gov/articles/PMC4696797/)

**D7. Chen Y et al. 2019, Front Plant Sci 10:1054, 10.3389/fpls.2019.01054.**
- **Study:** targeted proteomics of ethylene receptors, Chervin lab. WT vs Never-ripe (NR), both cv. Micro-Tom.
- **Ethylene:** Fig 4C at IMG, MG, Br and Br+8; fruit incubated 3 h, GC.
- **Units:** unverified.
- **Conditions:** greenhouse 26/18 °C; assay temperature unverified.
- **n, error:** 3 independent biological replicates, SE.
- **Colour:** photos only (Fig 4A).
- **Access:** open access, figure only.
- **Suitability:** sparse four-point stage series; ethylene only.
- Source: [Frontiers full text](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2019.01054/full)

**D8. Chen Y et al. 2020, Hortic Res 7:17, 10.1038/s41438-020-0239-y.**
- **Study:** SlETR7, Toulouse. Cultivar: "cv. Micro-tom".
- **Ethylene:** Fig 6a, WT vs SlETR7 knockout/overexpression lines, at IMG, MG, Br, Br2, Br5 and Br8 (which points are plotted is partly unverified).
- **Measurement:** detached; rested 1 h, then 1 h in a 125 mL jar; GC.
- **Units and temperature:** unverified; greenhouse 22/18 °C.
- **n, error:** legend n = 3 vs Methods "at least five fruits"; SD.
- **Colour:** CR-400 chromameter readings at IMG–Br5, reported as Fig 5f per a sub-search (whether hue or a*/b* is unverified).
- **Access:** open access, figure only.
- **Suitability:** stage series with colour. The same first author and lab as D7 means possible shared growth batch (unverified).
- Sources: [PMC6994538](https://pmc.ncbi.nlm.nih.gov/articles/PMC6994538/); [Nature](https://www.nature.com/articles/s41438-020-0239-y)

**D9. Chirinos X et al. 2023, Plant Physiol, 10.1093/plphys/kiac464.**
- **Study:** "Transition to ripening in tomato requires hormone-controlled genetic reprogramming initiated in gel tissue", Toulouse. Cultivar: "cv Micro-Tom".
- **Ethylene:** Fig 3E, mock (water-injected) vs auxin. Fruit harvested at 33 DPA (early MG); measurements around 35–37 DPA (exact timepoints unverified).
- **Measurement:** 5 fruit per jar, 1 h at room temperature.
- **Units:** unverified.
- **n, error:** SD; n = 10 (legend) vs 3 jars of 5 (Methods).
- **Colour:** photos only.
- **Access:** open access, figure only.
- **Suitability:** short window; useful only for the onset of ripening.
- Source: [PMC9806557](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806557/)

**D10. He X et al. 2025, PNAS, 10.1073/pnas.2503732122.**
- **Study:** "SlPLT6 controls ripening initiation…". The text uses "MT and AC" wild types; **whether the Fig 1C WT is Micro-Tom is unverified**.
- **Ethylene:** Fig 1C, WT vs plt6, at IMG, MG, Br, Br+3, +5, +7, +10, +20 and +25.
- **n, error:** more than 10 fruit; error type not stated.
- **Method, units, on-vine vs detached:** in the SI, not opened.
- **Colour:** hue in Fig 1D (n > 15); photos in Fig 1A.
- **Access:** open access; Dataset S8 might hold values (not opened).
- **Suitability:** potentially excellent long ethylene + hue series once the background is confirmed.
- Source: [PMC12184660](https://pmc.ncbi.nlm.nih.gov/articles/PMC12184660/)

**D11. Huang W et al. 2022, Plant Cell 34:3280–3300, 10.1093/plcell/koac146.**
- **Study:** "A molecular framework of ethylene-mediated fruit growth and ripening processes in tomato", Guo lab. WT: "tomato cv. 'Micro-Tom'".
- **Ethylene:** Fig 3B, WT vs Nr, rin and slein2-1, at Br+0, +3, +7 and +10.
- **Unverified:** units, assay temperature, and whether fruit were detached or on-vine; also whether Nr and rin are in the Micro-Tom background.
- **n, error:** n = 12, SD.
- **Colour:** no quantitative colour seen.
- **Access:** open access, figure only.
- **Suitability:** good post-breaker WT series; n is large.
- Source: [PMC9421474](https://pmc.ncbi.nlm.nih.gov/articles/PMC9421474/)

**D12. Feng Y et al. 2023, Hortic Res 10:uhad019, 10.1093/hr/uhad019.**
- **Study:** CRISPR SNAC9 mutants; the Methods name Micro-Tom seeds.
- **Ethylene:** **Supplementary Fig S1** (not in the main text), at MG, B, B+3, B+6, B+9 and B+12; the WT peak is at B+3.
- **Measurement:** 20 ± 1 °C; fruit aired 3 h, then sealed 3 h in 20 mL canisters; GC.
- **Units:** unverified.
- **n, error:** 3 replicates, SD (general statistics).
- **Colour:** hue angle in Fig 3b (3 replicates, SD).
- **Access:** open access; ethylene in the supplement (not opened).
- **Suitability:** ethylene + hue at 20 °C.
- Source: [PMC10076210](https://pmc.ncbi.nlm.nih.gov/articles/PMC10076210/)

**D13. Alegre ML et al. 2020, Planta 251:54, 10.1007/s00425-020-03345-x.**
- **Study:** "Deficiency of GDP-L-galactose phosphorylase… reduces tomato fruit yield"; EMS Micro-Tom ggp1 mutants vs WT.
- **Ethylene:** Fig 4b, at green mature, breaker and red (the figure's x-axis reads Green/Pink/Red); greenhouse plants; GC-FID with an alumina column.
- **Units:** **nL g⁻¹ FW h⁻¹** (axis label read from the PDF text).
- **n, error:** at least 3 independent experiments, mean ± SD.
- **Colour:** none.
- **Access:** open copy at SEDICI (UNLP).
- **Suitability:** three-point stage series only; no colour. Low value for fitting, usable as a magnitude check.
- Source: [SEDICI PDF](https://sedici.unlp.edu.ar/bitstream/handle/10915/145333/013-923-479-183-299.pdf-PDFA.pdf.pdf?sequence=1)

**D14 (not opened). Müller GL et al. 2013, Funct Plant Biol 40(5):449–459, 10.1071/FP12272.**
- **Study:** "Expression profile of transcripts encoding cell wall remodelling proteins in tomato fruit cv. Micro-Tom subjected to 15°C storage".
- **Design:** MG fruit stored 7 d at 4, 15 or 20 °C (90–93% RH), with some then held 2 d at 20 °C.
- **Measurements:** ethylene, firmness, colour and pigments. The abstract says ethylene evolution was similar at 15 °C and 20 °C.
- **Unverified:** figure, units, n and colour metric. **Not opened** (CORE 403; INTA copy restricted).
- **Suitability:** a rare multi-temperature postharvest Micro-Tom series; worth requesting.
- Source: [INTA repository record](https://repositorio.inta.gob.ar/handle/20.500.12123/3213)

### Unverified leads (not opened; might contain WT Micro-Tom fruit ethylene)
- **Mubarok S et al. 2015**, J Agric Food Chem 63:7995–8007, 10.1021/acs.jafc.5b02742 (Sletr1-2). Paywalled. The study lines are F1 hybrids with commercial cultivars, and whether WT Micro-Tom ethylene is shown is unverified. — [Mubarok 2023 review listing it](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1079052/full)
- **Mubarok S et al. 2016**, Postharvest Biol Technol 120:1–9, 10.1016/j.postharvbio.2016.04.022. Not opened; whether it measured ethylene is unverified. — [same review](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1079052/full)
- **CRISPR knockouts reported as Micro-Tom in search snippets only:**
  - SlXTH5 knockout, J Plant Physiol ~2024 (ScienceDirect S0176161724001810): earlier ethylene accumulation than WT.
  - SlSAHH2-CRISPR, J Agric Food Chem 2025 (PubMed 40682549).
  - Cultivar, figures and DOIs unverified for both. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0176161724001810); [PubMed 40682549](https://pubmed.ncbi.nlm.nih.gov/40682549/)
- **lncRNA1459 CRISPR**, Li et al. 2018 Plant J, 10.1111/tpj.13872: mutants produced less ethylene; cultivar unverified. — [Wiley](https://onlinelibrary.wiley.com/doi/full/10.1111/tpj.13872)
- **USP theses (Freschi/Purgatto group):**
  - Orsi B. (Micro-Tom carotenoid NILs; abstract mentions altered ethylene production)
  - Gomes BL 2016 (auxin/ethylene volatiles)
  - Tobaruela 2021 thesis (duplicates D2)
  - Source: [Orsi thesis PDF](https://www.teses.usp.br/teses/disponiveis/11/11144/tde-02102023-114220/publico/Bruna_Orsi_versao_simplificada.pdf); [Tobaruela thesis PDF](https://www.teses.usp.br/teses/disponiveis/9/9131/tde-01072021-173958/publico/Eric_de_Castro_Tabaruela_DO_Original.pdf)
- **Bianchetti et al. 2018**, J Exp Bot 69:3573, 10.1093/jxb/ery145 (fruit phytochrome RNAi, Micro-Tom). Not opened; the abstract does not mention ethylene.

### Checked and excluded
- **Okabe Y et al. 2011**, Plant Cell Physiol 52:1994, 10.1093/pcp/pcr134. Micro-Tom TILLING; no fruit ethylene production measured. Only seedling triple response and fruit photos. — [Tsukuba PDF](https://tsukuba.repo.nii.ac.jp/record/25849/files/PCP_52-11.pdf)
- **Okabe Y et al. 2012**, Breed Sci 62:202, 10.1270/jsbbs.62.202. No fruit ethylene measured. — [J-STAGE](https://www.jstage.jst.go.jp/article/jsbbs/62/2/62_202/_article)
- **Mubarok S et al. 2019**, Mol Genet Genomics 294:301 (SlETR4/5, WT Micro-Tom). No fruit ethylene production; shelf life and photos only. — [Tsukuba PDF](https://tsukuba.repo.nii.ac.jp/record/51901/files/MGG_294-2.pdf)
- **Yokotani N et al. 2009**, J Exp Bot 60:3433. WT is Ailsa Craig, not Micro-Tom. — [PMC2724697](https://pmc.ncbi.nlm.nih.gov/articles/PMC2724697/)
- **Breitel DA et al. 2016**, PLoS Genet 12:e1005903. The Fig 5C WT comparison is for ARF2-OX lines transformed into M82; Micro-Tom is used only for ARF2as qPCR lines. — [PMC4784954](https://pmc.ncbi.nlm.nih.gov/articles/PMC4784954/)
- **Liu M et al. 2016**, Plant Physiol 170:1732, 10.1104/pp.15.01859. Micro-Tom with rin/nor/Nr introgressed, but no ethylene emission found (ACC treatment with gene-expression readout only). — [PMC4775140](https://pmc.ncbi.nlm.nih.gov/articles/PMC4775140/)
- **Steelheart C et al. 2020**, Planta 252:36, 10.1007/s00425-020-03440-z. No ethylene production measured. — [SEDICI](https://sedici.unlp.edu.ar/handle/10915/136300)
- **Shinozaki Y et al. 2015**, Plant J 83:237. Ethylene at fruit set only, not ripening; cultivar unverified.
- **Chen Y et al. 2024**, Hortic Res 11:uhae199. The ethylene panel is Ailsa Craig; Micro-Tom appears in photos only. — [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/)
- **Other exclusions:**
  - Kaulfürst-Soboll et al. 2021 (Fig 7C is ACC content, not emission)
  - Yao et al. 2020 (no ethylene measured)
  - Yang et al. 2014 calmodulin (cv. Rutgers/Moneymaker)
  - Liu et al. 2015 Plant Physiol review (no data)
  - Source: [PMC4677914](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914/)

### Inferences
- **Dataset count:** about 19 WT/control series from 14 papers, if D1b, D2b, D4a/b and D6a/b are counted separately and the unverified D10 and D14 are included. This falls short of the hoped-for 20+ independent datasets. Independent fruit batches number about 12–14.
- **Closest analogues to the user's 25 °C cherry-tomato series (postharvest, colour, near 25 °C):** Cruz 2018 (D4a/b), Su 2015 (D5), Hao 2015 Fig 7B (D6b), Tobaruela Fig 6B (D2b) and Feng 2023 (D12, at 20 °C).
- **On-vine developmental series (DPA/breaker-anchored):** Bianchetti 2017 (D3) and He 2025 (D10). These need a different initial-condition setup, starting at breaker or MG, before they fit a postharvest model.
- **Units:** almost none of the papers state units in the text. Expect nL g⁻¹ h⁻¹ (confirmed only for Alegre 2020) and convert to µL kg⁻¹ h⁻¹ (numerically identical: 1 nL g⁻¹ h⁻¹ = 1 µL kg⁻¹ h⁻¹). Confirm each axis when digitising.
- **Error bars:** they mix SD, SE and LSD. Convert to a common SE only where n is clear; n conflicts exist in D2, D8 and D9.

### Gaps
- Kevany 2007 (mentor 3): full text not accessible here, so the cultivar and the ethylene figure are unverified. It needs institutional access.
- Müller 2013, Mubarok 2015 and Mubarok 2016 are paywalled or restricted and were not opened.
- He 2025 WT background (Micro-Tom vs Ailsa Craig) and its SI methods were not checked.
- Huang 2022 Methods (detached vs on-vine, temperature) were not read.
- No Korean, Indian or Spanish Micro-Tom WT ethylene curves were found. TOMATOMA-specific ethylene papers were not found.
- Search coverage of Chinese CRISPR-in-Micro-Tom papers is incomplete. Many such papers exist, but cultivar and ethylene figures need checking one by one.

## Data accessibility: open repository, supplementary numeric table, or figure-only?

### Takeaway
No source found provides a numeric ethylene table or repository dataset. All curves are figure-only and require digitising (e.g., with WebPlotDigitizer). The only possible numeric sources are He 2025 Dataset S8 and Feng 2023's supplement, and neither was opened.

### Cited Findings
- Tobaruela 2021's data-availability statement says data are in the article/Supplementary Material. The supplementary tables are primers, VOC identifications and p-values, not ethylene values. — [PMC8702562](https://pmc.ncbi.nlm.nih.gov/articles/PMC8702562/)
- Mitalo 2023 deposits only RNA-seq reads in DDBJ (DRR461198–DRR461224); ethylene is figure-only. — [PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- Bianchetti 2017 is CC BY 4.0 with a Supplementary Information PDF and no dedicated data statement. — [PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/)
- Su 2015's supplements (Fig S1, Tables S1–S2) hold no ethylene data. — [PMC4424491](https://pmc.ncbi.nlm.nih.gov/articles/PMC4424491/)
- Feng 2023: "All data related to this manuscript are available in this paper and its supporting materials". The ethylene is in Supplementary Fig S1. — [PMC10076210](https://pmc.ncbi.nlm.nih.gov/articles/PMC10076210/)
- He 2025 has Dataset S8 (metabolite/statistics data); whether it contains ethylene values is unverified. — [PMC12184660](https://pmc.ncbi.nlm.nih.gov/articles/PMC12184660/)
- Open access for D1–D13 (PMC, Frontiers or repository copies). Not opened: D14 Müller 2013, Kevany 2007, Mubarok 2015/2016.

### Inferences
- Digitising will add maybe 2–5% reading error on top of biological error; record it as a data limitation, not as measurement noise.
- Contacting corresponding authors (Freschi, Purgatto, Chervin/Pirrello, Ezura) for the raw numbers would be the cleanest upgrade.

### Gaps
- Supplement contents of D10 and D12 were not inspected.

## Independence: which papers reuse the same experiment, control curve or fruit batch?

### Takeaway
The 14 papers come from roughly 6 lab clusters. Within a cluster, shared growth conditions are likely, and shared fruit batches are possible but undocumented. Treat each lab cluster as a block for train/test splits: hold out a whole lab, not single curves.

### Cited Findings
- **USP Brazil, Freschi/Purgatto/Peres/Rossi:** D2 Tobaruela 2021, D3 Bianchetti 2017, D4 Cruz 2018. Purgatto and Freschi co-author all three; Peres and Rossi co-author D3 and D4. — [PMC8702562](https://pmc.ncbi.nlm.nih.gov/articles/PMC8702562/); [PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/); [PMC6153336](https://pmc.ncbi.nlm.nih.gov/articles/PMC6153336/)
  - The Tobaruela 2021 thesis duplicates D2. — [thesis](https://www.teses.usp.br/teses/disponiveis/9/9131/tde-01072021-173958/publico/Eric_de_Castro_Tabaruela_DO_Original.pdf)
  - D2 Fig 1C and Fig 6B are separate experiments within one study.
- **Toulouse, Bouzayen/Chervin/Pirrello/Zouine:** D5 Su 2015, D6 Hao 2015, D7 Chen 2019, D8 Chen 2020, D9 Chirinos 2023, and possibly D10 He 2025.
  - D7 and D8 share the first author and lab, so the WT batch could overlap (unverified).
  - Same ethylene protocol family (125 mL jars, GC-FID). — [PMC4696797](https://pmc.ncbi.nlm.nih.gov/articles/PMC4696797/); [PMC6994538](https://pmc.ncbi.nlm.nih.gov/articles/PMC6994538/)
- **Tsukuba/Okayama Japan:** D1 Mitalo 2023 only. D1 and D1b share a harvest batch, split across temperatures. — [PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- **La Plata (Argentina) with Bordeaux and Tsukuba:** D13 Alegre 2020. Steelheart 2020/2022 (no ethylene) report the identical WT ripening time of 14.0 ± 0.5 d, which suggests a shared WT population across that group's papers (unverified). — [SEDICI](https://sedici.unlp.edu.ar/handle/10915/136300)
- **Others:** D11 Huang 2022 (Guo lab), D12 Feng 2023 (Tianjin/China; affiliation not verified), D14 Müller 2013 (Rosario/INTA, Argentina). Each is a separate lab.

### Inferences
- **Roughly independent sources (one per lab cluster):** USP, Toulouse, Tsukuba, La Plata, Guo lab, Feng group, Müller group. That gives 6–7 truly independent lab sources, with multiple within-lab replicates in USP and Toulouse.
- **Splitting:** all these WT curves come from different experiments than the user's cherry-tomato data. Use them for out-of-sample validation of the transferred parameters, not pooled into one calibration.
- **Cultivar caveat:** Micro-Tom is a dwarf cultivar carrying a weak brassinosteroid (d) mutation ([PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/)), so its timing may differ from the user's cherry tomato. Treat it as a related-cultivar validation set.

### Gaps
- None of the papers state whether WT controls were shared with other publications. The independence flags above are inferred from authorship and methods.
