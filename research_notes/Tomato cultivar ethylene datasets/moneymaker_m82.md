# Fruit ethylene production datasets for tomato cv. Moneymaker and cv. M82 (bonus: UC-82B)

Scope note: about 55 searches and fetches (PMC/Europe PMC full text, publisher pages, web search). Europe PMC full-text queries cover open-access papers only, so paywalled postharvest journals (Postharvest Biol Technol, Sci Hortic, Food Chem) are under-sampled. A dataset counts only if fruit ethylene production was actually measured. Gene-expression-only and image-only papers are listed as excluded.

Unit conversion for the integrated model (data in uL/kg/h): 1 nL g-1 h-1 = 1 uL kg-1 h-1, and 1 uL g-1 h-1 = 1000 uL kg-1 h-1.

## Q1. Moneymaker: which papers report wild-type (WT) fruit ethylene, with what design?

### Takeaway
Only a few verified Moneymaker WT fruit-ethylene datasets exist. The best new one is Alba et al. 2000 (Fig. 3B): a detached postharvest time course sampled about every 12 h at 23 C, n = 16, SE. The mentor's ACS-dosage paper is the same experiment as the already-integrated Chen et al. 2022 Fig. 1B. The mentor's cold-stress paper (Mitalo 2023) has no Moneymaker ethylene curve in the main text. Its ethylene curve is Micro-Tom. Most other Moneymaker WT ethylene data are short stage-wise points (Br, Br+7) from Wageningen transgenic studies.

### Cited Findings

**M1. Chen, Bai, Kusano, Ezura & Wang 2022 (mentor item 1). ALREADY INTEGRATED.**
- Paper: "Increased ACS Enzyme Dosage Causes Initiation of Climacteric Ethylene Production in Tomato", Int J Mol Sci 23(18):10788, DOI 10.3390/ijms231810788, PMC9501751 — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Ethylene is in Fig. 1B only. Genotypes: M82, Ailsa Craig, Moneymaker, S. pimpinellifolium and S. lycopersicum var. cerasiforme. S. pennellii and S. peruvianum are in Supp. Fig. S1. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Design: fruit sampled every 5 d from 20 to 55 DAP, detached. Ethylene was measured after 1 h venting and a 4 h incubation at "room temperate" (sic; no number given). Units uL g-1 FW h-1, GC-FID. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Moneymaker peak: 0.0046 ± 0.00033 uL g-1 h-1 (about 4.6 uL kg-1 h-1). M82 peak: 0.004 ± 0.00107. Cultivated lines peaked at 40–50 DAP. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- n and error: the Fig. 1 legend says SD of five biological replicates, but Methods 4.2 says three. Colour was scored visually only (MG/BR/red), with photos. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Supplementary tables hold primers and sequence data, not numeric ethylene values, so the data are figure-only. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Search summaries gave conflicting stage timing: breaker at 40 ± 2 DAP for "M82 or Ailsa Craig" in one, and Moneymaker breaker at 45 ± 2 DAP and red at 50 ± 2 DAP in another. — [web search summary of PMC9501751](https://www.mdpi.com/1422-0067/23/18/10788)
- Peer review asked for ACS knockdowns; the evidence is correlative. — [MDPI review report](https://mdpi.com/1422-0067/23/18/10788/review_report)

**M2. Alba, Cordonnier-Pratt & Pratt 2000 (mentor item 2). NEW; best Moneymaker time course.**
- Paper: "Fruit-Localized Phytochromes Regulate Lycopene Accumulation Independently of Ethylene Production in Tomato", Plant Physiol 123(1):363–370, DOI 10.1104/pp.123.1.363, PMC59010 — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Ethylene is in Fig. 3 (A: UC-82B; B: MoneyMaker). There is no table. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Design: MoneyMaker fruit were harvested at mature-green (MG3) at 39 DPA and ripened detached. Each fruit was sealed in a 0.946 L jar for 1 h and assayed by GC about every 12 h. Ripening lasted until pigmentation stopped changing, typically about 16 d. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Conditions: units are "uL L-1 kg-1 h-1" as printed. The Fig. 3 legend gives 23 C and 80% RH, but Methods say 100% RH (conflict). n = 16, SE bars. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Treatments: dark control, red light, and red then far-red, all after a 30-min far-red pulse at harvest. Light did not change ethylene production. The text gives maxima only for UC-82B (dark control 8.1); MoneyMaker values must be digitised from Fig. 3B. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Colour: no hue or a*. Lycopene was measured by HPLC (n = 10): dark control 37.2, red light 86.6, R/FR 51.5 ug g-1 FW. The fetch tool reported this for the paper as a whole; it did not say which cultivar the values belong to. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- The extraction tool noted that a Discussion sentence may contradict the "no ethylene effect" result. Check this in the PDF (unverified). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)

**M3. Mitalo, Kang, Tran, Kubo, Ariizumi & Ezura 2023 (mentor item 3). Moneymaker ethylene NOT found.**
- Paper: "Transcriptomic analysis in tomato fruit reveals divergences in genes involved in cold stress response and fruit ripening", Front Plant Sci 14:1227349, DOI 10.3389/fpls.2023.1227349, PMC10416649. A correction was published in 2024. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- The only ethylene figure, Fig. 1D, is Micro-Tom ("ethylene production rates in mature green 'Micro-Tom' tomato fruits"). It covers 20 C for 35 d, and 5 C for 14 d then rewarming, ± 1-MCP. Points are mean ± SE of 10 fruits. Colour is a* (CR-10, n = 6) in Fig. 1C. — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1227349/full); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- Moneymaker fruit were stored at 5 C for 21 d with transfers to 20 C every 7 d. They were used for chilling-injury symptoms, qPCR (Figs 4C, 5C, 6C, 7B, 8C) and 5-azacytidine work. The text reports no Moneymaker ethylene. Supp. Fig. 1 is cited for Moneymaker chilling injury, but its contents were not seen. — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1227349/full)
- Data: RNA-seq is in DDBJ (DRR461198–DRR461224). Supplementary DataSheet_1.zip was not opened. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)

**M4. Karlova et al. 2011, The Plant Cell 23(3):923–941, DOI 10.1105/tpc.110.081273 (AP2a RNAi).**
- The RNAi lines were made in cv. Moneymaker, with Moneymaker as WT control. M82 was used for a second construct and Ailsa Craig for mutant comparisons. — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/)
- Ethylene is in Fig. 3C at Br and Br+7 d. The legend does not name the cultivar, so Moneymaker is an inference. — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/)
- Design: detached fruit at room temperature, sealed 35 min, GC-FID, "normalized for fruit weight" with no unit given. n ≥ 4 fruits, SD, t-test. The legend says 2.5 mL was sampled but Methods say 1.5 mL. — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/)
- Colour: photos only, plus chemically measured carotenoids and chlorophyll (Fig. 4). — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/)

**M5. Bemer et al. 2012, The Plant Cell 24(11):4437–4451, DOI 10.1105/tpc.112.103283 (FUL1/FUL2 silencing). NOT OPENED.**
- The abstract says FUL1/FUL2 "do not regulate ethylene biosynthesis", which implies ethylene was measured. Cultivar, figure and units are unverified. The paper comes from the same Wageningen group as Karlova 2011. — [OUP abstract page](https://academic.oup.com/plcell/article/24/11/4437/6098098); [ADS record](https://ui.adsabs.harvard.edu/abs/2012PlanC..24.4437B/abstract)

**M6. Wang R, Tavano, Lammers, Martinelli, Angenent & de Maagd 2019, Sci Rep 9:1696, DOI 10.1038/s41598-018-38170-6. Moneyberg, not Moneymaker.**
- Knock-outs (ap2a, nac-nor, ful1, ful2) were made in cv. Moneyberg. Ailsa Craig was used for the nor experiments. — [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- Ethylene is in Fig. 3b at Breaker and Br+5. Fruit were detached and jar-sealed 3 h. Units are ppm g-1 h-1, n = 5–6, analysed with a GLM (quasibinomial); the error type for panel b is not stated. — [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- Colour: photos only. — [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)

**M7. Aprilyanto, Wang X, Wang R, Kronenberg, Bos, Peña-Ponton, Angenent & de Maagd 2025, Plant Physiol 198(3):kiaf291, DOI 10.1093/plphys/kiaf291. Moneyberg.**
- WT is cv. Moneyberg; Ailsa Craig is used for the nor comparisons. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Ethylene is in Fig. 2A (also WT in Fig. 6C) at five stages: 30 dpa, MG, BR, BR+7 and BR+14. Units are nL h-1 g-1. Fruit were detached, vented 1 h and jar-sealed 2 h. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Replication: at least 5 fruits per stage, shown as box plots (median, IQR). — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Colour: measured quantitatively by remittance spectroscopy (Pigment Analyzer PA1101), with NAI as a lycopene proxy and NDVI as a chlorophyll proxy. Photos are also included. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Data: the authors say data are in the manuscript and Supporting Information (Figs S1–S9, Tables S1–S7); RNA-seq is in PRJNA1230152. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)

**M8. Giménez et al. 2010, PLoS One 5:e14427, DOI 10.1371/journal.pone.0014427 (Arlequin/TAGL1).**
- Transgenic lines were made in cv. Moneymaker and line SLDG2. The WT cultivar for the ethylene table is not explicitly named (unverified). — [Europe PMC PMC3009712](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3009712/fullTextXML)
- Table 1 gives WT fruit ethylene at Breaker+8 (red ripe) = 8.49 ± 1.21 nL g-1 h-1 (SE, ≥30 samples). Fruit were sealed 2 h in 2.6 L containers. Temperature was not seen in the text. — [Europe PMC PMC3009712](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3009712/fullTextXML)

**M9. Yang T, Peng & Bauchan 2014, Hortic Res 1:14057, DOI 10.1038/hortres.2014.57, PMC4596335 (calmodulins). Partly verified.**
- A search summary of this paper says Moneymaker and Rutgers plants were used, and that ethylene was nearly absent at MG, rose at breaker and peaked at the orange stage. — [USDA PDF](https://www.ars.usda.gov/ARSUserFiles/333/Bauchan/Functional%20analysis%20of%20tomato%20calmodulin%20genes%20during%20fruit%20development%20and%20ripening.pdf); [Hortic Res](https://www.nature.com/articles/hortres201457)
- The full text timed out, so cultivar-per-figure, units and n are unverified. — [Europe PMC metadata](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%2210.1038/hortres.2014.57%22&resultType=core&format=json)

**Checked and excluded for Moneymaker (no WT Moneymaker fruit ethylene production):**
- Kumaran et al. 2025 New Phytol (autophagy), DOI 10.1111/nph.70127: has a 31-day postharvest ethylene series (Fig. 2k, mean ± SE, n = 30) and CR-400 hue/a*/b*. But the RNAi lines and WT are Micro-Tom-background, and Moneymaker was used only for GFP-ATG8 lines. The Fig. 2k WT cultivar needs re-checking. — [Europe PMC PMC12095972](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12095972/fullTextXML)
- Leszczuk et al. 2024 BMC Plant Biol, low O2: Moneymaker, but no ethylene measured. — [Europe PMC PMC11155102](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11155102/fullTextXML)
- Choi et al. 2022 Mol Cells, TOR VIGS: Moneymaker used, but only ethylene-gene qPCR. — [Europe PMC PMC9448650](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9448650/fullTextXML)
- Kaulfürst-Soboll et al. 2021 Front Plant Sci: WT is Micro-Tom, and it measured ACC-derived ethylene in frozen tissue, not production. — [Europe PMC PMC7985349](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7985349/fullTextXML)
- Colombié et al. 2017 New Phytol: Moneymaker, 8–53 DPA composition data in Table S2, but no ethylene. — [Europe PMC PMC6079640](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6079640/fullTextXML)
- Bastías et al. 2014 J Exp Bot, AREB1: Moneymaker, gene expression only. — [Europe PMC PMC4036503](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4036503/fullTextXML)
- Pontiggia et al. 2019 Sci Rep: Money Maker, proteome only. — [Europe PMC PMC6778153](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6778153/fullTextXML)
- Thole, Vain & Martin 2021 Plants: MoneyMaker and M82 among the controls, but no ethylene or colorimeter data in the visible text (Methods partly unread). — [Europe PMC PMC8623658](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8623658/fullTextXML)
- Hoogstrate et al. 2014 Front Plant Sci (ACS4): background is TPAADASU, not Moneymaker. — [PMC4165129](https://pmc.ncbi.nlm.nih.gov/articles/PMC4165129/)
- Yang T et al. 2012 BMC Plant Biol (CAMTA): Rutgers, with no ethylene production. — [Europe PMC PMC3292969](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3292969/fullTextXML)
- THERMOSENSITIVE PARTHENOCARPY 4 (Nat Commun 2025): ethylene in Moneymaker ovaries at −2 DPA, not ripening fruit. — [Nature Commun](https://www.nature.com/articles/s41467-025-59522-7)

### Inferences
- For Gwanpua-style calibration, Alba 2000 Fig. 3B is the only verified Moneymaker postharvest curve with dense sampling (about 12 h over about 16 d, n = 16). Its three light treatments did not change ethylene, so they could act as near-replicate curves from one experiment. They are not independent biological datasets.
- Chen 2022 (already integrated) is the only on-plant developmental Moneymaker series. Karlova 2011 (and probably Bemer 2012) only add Br and Br+7 anchor points.
- Moneyberg datasets (Wang 2019; Aprilyanto 2025) are a separate cultivar name. Keep them in a separate "Moneyberg" list unless a source confirms the relationship. Aprilyanto 2025 is still notable: five stages plus quantitative NAI/NDVI colour.

### Gaps
- Moneymaker values in Alba 2000 Fig. 3B must be digitised; the text gives no numbers.
- Bemer 2012 (paywalled) and Yang 2014 Hortic Res (timeout) were not opened in full.
- Mitalo 2023 Supp. Fig. 1 was not inspected for Moneymaker ethylene.
- Paywalled postharvest journals were not systematically searched. I found no verified Moneymaker postharvest storage study with both ethylene and hue/a*. Older UK/Dutch Moneymaker physiology (1970s–1990s) was not reached.

## Q2. M82: which papers report WT fruit ethylene, with what design?

### Takeaway
Verified M82 WT ethylene datasets, beyond the already-integrated Chen 2022, are:
- Breitel et al. 2016: a detached postharvest time course from MG at 39 dpa, sampled every 1–3 d for 16 d, SE.
- Brisou et al. 2021: BR to BR+9 d.
- Wen et al. 2025: MG/BR/RR at 35/47/54 dpa.
- Yazdani et al. 2019: MG, Br, orange and red.

None reports instrumental colour (hue or a*). Several Europe PMC "M82" hits turned out to use Micro-Tom, Ailsa Craig or other WTs.

### Cited Findings

**K1. Chen et al. 2022 IJMS Fig. 1B. ALREADY INTEGRATED (same experiment as M1).**
- M82 peak was 0.004 ± 0.00107 uL g-1 h-1 (about 4 uL kg-1 h-1). Other details are as in M1. — [PMC9501751](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)

**K2. Breitel, Chappell-Maor, Meir, Panizel, Puig, Hao et al. 2016, PLoS Genet 12(3):e1005903, DOI 10.1371/journal.pgen.1005903 (ARF2). Best M82 time course.**
- The ARF2-OX lines were transformed into cv. M82; the antisense lines used MicroTom. The ethylene section does not name the cultivar, so M82 WT for Fig. 5C is a strong inference. — [Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML)
- Design: mature-green fruit harvested at 39 dpa were held in 250 mL flasks at room temperature. Flasks were sealed 4 h per day and measured every 1–3 d for 16 d (GC-FID). — [Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML)
- Units: ppm × free volume / (g × 4 h), i.e. a per-gram, per-hour rate. Error bars are SE; n for ethylene is not stated (three pooled bio-reps are used elsewhere). — [Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML)
- Timing: the first clear rise was at 9 d post-harvest in WT, versus 5 d in ARF2-OX. — [Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML)
- Colour: visual only, with carotenoids by HPLC. — [Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML)

**K3. Brisou, Piquerez, Minoia, Marcel, Cornille, Carriero, Boualem & Bendahmane 2021, J Exp Bot 72(20):6920–6932, DOI 10.1093/jxb/erab330 (SlACO1/SlE8 TILLING).**
- WT is cv. M82; the EMS mutants were backcrossed to M82. — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335)
- Ethylene: Fig. 5A covers slaco1 versus M82 at BR and 1–9 d after BR. Fig. 6A covers sle8 versus control at 2–9 d after BR. Methods give slightly different day ranges. — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335)
- Design: harvested fruit were sealed 1 h in 1 L containers. Units and measurement temperature were not stated in the text read. — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335)
- Replication: 1–3 bio-reps × 3 fruits, SE, Kruskal–Wallis. — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335)
- Colour: photos only, at RR to RR+80 d. Shelf life was at 25 ± 2 C. — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335)

**K4. Wen, Cao, Zhang L & Zhao L 2025, Plant Biotechnol J 23(11):4872–4892, DOI 10.1111/pbi.70274 (SlTFT1/YFT1).**
- WT is M82. Ethylene is in Fig. 4a at 35/47/54 dpa (MG/BR/RR), peaking at 47 dpa in WT. — [Europe PMC PMC12576456](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12576456/fullTextXML)
- Values are per fresh weight (exact unit not in text). n = 3; error type, temperature and on-vine/detached status are not stated. Colour: photos only. — [Europe PMC PMC12576456](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12576456/fullTextXML)

**K5. Yazdani, Sun, Yuan, … Giovannoni & Li L 2019, Plant Biotechnol J 17(1):33–49, DOI 10.1111/pbi.12945 (AtOR in tomato).**
- Control is cv. M82. Ethylene is in Fig. 7a with 6–10 fruit per stage. — [Europe PMC PMC6330546](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6330546/fullTextXML)
- Pattern: undetectable at MG, peak at orange, similar to the transgenics at red. Units, error type and temperature were not seen in the text. Colour: photos only. — [Europe PMC PMC6330546](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6330546/fullTextXML)

**K6. Karlova et al. 2011: possible M82 data.**
- M82 was used for a second AP2a construct. Whether an M82 WT ethylene series exists is unverified. — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/)

**Unverified M82 leads (not opened):**
- yft1 (EIN2) mutant versus red-fruited M82: a summary of the 2015 TAG paper says "ethylene synthesis and perception were impaired" in yft1. Whether fruit ethylene was quantified, and in which figure, is unverified. — [Springer TAG, DOI 10.1007/s00122-015-2660-4](https://link.springer.com/article/10.1007/s00122-015-2660-4)
- Naeem et al. 2025 Plant Sci, DOI 10.1016/j.plantsci.2025.112484 (GR24 in yft3): the Europe PMC record matched M82 plus ethylene-production terms; full text not opened. — [Europe PMC search](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=(%22cv.%20M82%22%20OR%20%22cultivar%20M82%22%20OR%20%22M82%20background%22%20OR%20%22wild-type%20M82%22%20OR%20%22wild%20type%20M82%22)%20AND%20(%22ethylene%20production%22%20OR%20%22ethylene%20emission%22)%20AND%20fruit%20AND%20ripening&resultType=lite&pageSize=100&format=json)
- SlETR7 knockouts (Hortic Res 2020, DOI 10.1038/s41438-020-0239-y) report ethylene at Br and Br+2 versus WT. Cultivar unverified. — [Hortic Res](https://www.nature.com/articles/s41438-020-0239-y)

**Checked and excluded for M82 (no M82 WT fruit ethylene production):**
- Osorio et al. 2020 PBJ, DOI 10.1111/pbi.13176: M82 on-vine versus off-vine ripening, but no ethylene production (only gene expression and a 10 ppm ethylene treatment). — [Europe PMC PMC6920187](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6920187/fullTextXML)
- Zhang S et al. 2024 PBJ (EIN4): WT is Micro-Tom. — [Europe PMC PMC11331787](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11331787/fullTextXML)
- Zhao Q et al. 2025 Nat Commun: M82, but no fruit ethylene production in the text read. — [Europe PMC PMC12214528](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12214528/fullTextXML)
- Li X et al. 2025 BMC Plant Biol: M82, no ethylene. — [Europe PMC PMC12107895](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12107895/fullTextXML)
- Liu G et al. 2021 Hortic Res: WT is Ligeer 87-5. — [Europe PMC PMC8166902](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8166902/fullTextXML)
- Liu Y et al. 2026 Mol Hortic: MicroTom. — [Europe PMC PMC13326308](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13326308/fullTextXML)
- Lin D et al. 2022 PBJ: MicroTom. — [Europe PMC PMC9342619](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9342619/fullTextXML)
- Su G et al. 2024 Plant Cell: Ailsa Craig. — [Europe PMC PMC10896287](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10896287/fullTextXML)
- Pan et al. 2010 J Exp Bot: no ethylene. — [Europe PMC PMC2852668](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2852668/fullTextXML)
- Shinozaki et al. 2018 Nat Commun: ethylene only for Ailsa Craig RNAi lines; M82 is the atlas only. — [Europe PMC PMC5785480](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5785480/fullTextXML)

### Inferences
- Breitel 2016 is the M82 analogue of Alba 2000: a detached MG-to-ripe postharvest time course (16 d). It is the most useful M82 candidate for fitting onset timing (rise at about 9 d post-harvest in WT). It lacks hue.
- Brisou 2021 gives post-breaker daily resolution (BR to BR+9), useful for the decline phase after the peak.
- Wen 2025 and Yazdani 2019 are three- or four-stage snapshots, best used as validation checks of peak timing (BR or orange), not for fitting rate constants.

### Gaps
- Units and absolute values for Brisou 2021, Wen 2025 and Yazdani 2019 must be read from the figure axes (not in the text read).
- The Breitel 2016 WT cultivar for Fig. 5C should be confirmed in the figure legend or supplementary files.
- No M82 dataset with instrumental colour (hue or a*) plus ethylene was found.

## Q3. Bonus cultivar UC-82B

### Takeaway
Only one UC-82B ethylene dataset was found: Alba et al. 2000 Fig. 3A. UC-82B does not have "several datasets" in this search.

### Cited Findings
- Alba 2000 Fig. 3A: UC-82B harvested at MG at 45 DPA and held at 23 C (detached), assayed about every 12 h, n = 16, SE. Maximal rates were dark control 8.1, red light 6.1 and R/FR 7.5 uL L-1 kg-1 h-1, with no significant treatment effect. — [PMC59010](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- A general web search returned no other UC-82B fruit-ethylene study. — [web search; UC Davis tomato fact sheet](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato)

### Inferences
- UC-82B in Alba 2000 shares the lab, protocol and light treatments with the MoneyMaker curve (Fig. 3B), which makes it a useful paired cultivar comparison.

### Gaps
- Older UC Davis processing-tomato literature on UC-82B was not searched in depth.

## Q4. Data accessibility, and how to judge whether each dataset is independent

### Takeaway
Every verified dataset is figure-only (digitisation needed) except Giménez 2010, which gives one WT value in Table 1. No open repository of numeric fruit-ethylene values was found for Moneymaker or M82. Repositories cited (DDBJ, SRA) hold sequencing data only. Several datasets share labs, and some share experiments.

### Cited Findings
- Chen 2022: supplementary files are primers and sequence tables only. — [PMC9501751](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Aprilyanto 2025: supplementary figures and tables exist; RNA-seq is in PRJNA1230152. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Wang 2019 states "All data in this study are available in the article and supplementary files." — [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)
- Mitalo 2023 data are in DDBJ DRR461198–DRR461224 (RNA-seq). — [PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/)
- Shinozaki 2018 data are in SRA and the Tomato Expression Atlas, not ethylene values. — [Europe PMC PMC5785480](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5785480/fullTextXML)

**Independence flags:**
- Chen 2022 Moneymaker and M82 come from one experiment, one lab and one protocol. They are separate cultivar curves, but not an independent design. The M1 and K1 rows are both already integrated. — [PMC9501751](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)
- Alba 2000 MoneyMaker and UC-82B share one lab and protocol. The three light treatments within each cultivar are one experiment. — [PMC59010](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)
- Karlova 2011 and Bemer 2012 come from the same Wageningen group, so WT controls may be shared (unverified). — [PMC3082273](https://pmc.ncbi.nlm.nih.gov/articles/PMC3082273/); [OUP](https://academic.oup.com/plcell/article/24/11/4437/6098098)
- Wang 2019 and Aprilyanto 2025 are the same group (de Maagd), both Moneyberg WT. Aprilyanto reuses the nor-cr mutants and does not say whether the WT data were reused. — [PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)
- Wen 2025 and Li X 2025 are the same lab (Zhao Lingxia, M82 and yft1); only Wen has ethylene data. — [Europe PMC PMC12576456](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12576456/fullTextXML)

### Inferences
Suggested split for model use (shared-lab groups kept within one split):

| Role | Moneymaker | M82 |
|---|---|---|
| Calibration (time courses) | Alba 2000 Fig. 3B (new), Chen 2022 Fig. 1B (integrated) | Breitel 2016 Fig. 5C, Chen 2022 (integrated) |
| Validation (stage snapshots) | Karlova 2011 Br/Br+7; Giménez 2010 BR+8 | Brisou 2021 BR..BR+9; Wen 2025; Yazdani 2019 |
| Separate cultivar list | Moneyberg: Wang 2019, Aprilyanto 2025 (with NAI colour) | n/a |

- Most stage-wise papers report rates only at Br/Br+n stages, so a dpa or days-after-breaker mapping must be assumed when converting to time. Record that as a modelling choice.
- All temperatures are "room temperature" or about 23 C, except where stated. Arrhenius correction to the user's 25 C data is approximate.

### Gaps
- No Moneymaker or M82 source was found with both ethylene and quantitative hue in one experiment. Colour pairing will rely on photos, or on NAI (Moneyberg).
- Several figure-level details (units, n per point, error type) need confirmation from the figure images or PDFs.
