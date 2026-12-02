# Ailsa Craig carries the deepest ethylene record

**Target Ailsa Craig (AC).** No other single tomato cultivar comes close on published wild-type fruit ethylene data: the notes yield **31 AC datasets from 27 papers and about 14 separate lab groups**, against 19 datasets from about 8 labs for the runner-up, Micro-Tom. AC also holds the three best untreated postharvest time courses from three unrelated labs: Saladié 2007 (20 °C, daily, with a* colour), Gamrasni 2020 (20 °C, three harvest maturities over 18 d) and Cigliano 2022 (stage series with a CIELAB colour index on the same fruit). That is enough for a train / validation / test split in which no lab or experiment appears on both sides. **Three AC datasets are already in `Ethylene_Integrated_536_With_Hue.xlsx`**: Chen 2022 Fig 1B, Yokotani 2009 Fig 5 and, very likely, Li 2020 Fig 2a (the file's "Tomato Link / WT; I11" rows match its design). AC's weakness is colour. Only three AC papers report instrumental colour, and none reports HSV hue, so the colour half of the model needs an a*-to-hue observation step or photo-based hue. Micro-Tom is the better choice only if hue-paired data matter more than lab count: at least nine of its series carry hue angle or a*, but it is a dwarf line with a brassinosteroid mutation and comes from fewer independent labs. No mutant line is repeated across enough independent studies to support its own split. Every dataset found is figure-only, apart from one AC stage table on Dryad, so digitising is unavoidable. The full per-cultivar inventory is at the end of this report and in the companion CSV.

## Ailsa Craig leads with 31 datasets from about 14 labs

The count matters less than the number of independent sources behind it, because the project rules forbid treating re-splits of one experiment as separate train and test data. Ranked by independent lab groups, the cultivars line up as below. "Integrated" counts were checked against the `Integrated_Data` sheet of the user's workbook, not only against the notes.

| Cultivar | Datasets (rows) | Independent lab groups | With instrumental colour | Already integrated | Best time courses |
|---|---|---|---|---|---|
| **Ailsa Craig** | 31 from 27 papers (+3 leads) | ~14 | 3 (a* or colour index) | 3 | Saladié 2007; Gamrasni 2020; Lu 2001; Wang 2014 |
| Micro-Tom | 19 from 15 papers (+9 leads) | ~8 | 9+ (hue or a*) | 3 | Cruz 2018; Hao 2015 Fig 7B; Mitalo 2023; Kumaran 2025 |
| Momotaro | 12 (cultivar confirmed in 6) | 4 labs, ~5 experiments | 4+ (a*, a*/b*) | 0 | Nakamura 2010; Suga 2014 (15/20/25 °C) |
| M82 | 5 (+3 leads) | 5 | 0 | 1 | Breitel 2016 (16 d from MG) |
| Moneymaker | 6 (4 verified) | ~5 | 0 | 1 | Alba 2000 (every ~12 h, n = 16) |
| Rutgers | 2 naming Rutgers (+6 leads) | ~4 | 0 | 0 | None verified |
| Savior | 3, one experiment | 1 | Hue | 0 | Two growing seasons |
| Moneyberg | 2 | 1 | NAI/NDVI | 1 | Stage series only |

AC's lead comes from its role as the default genetic background for ripening research. Nearly every transgenic or CRISPR paper from the Giovannoni lab, the China Agricultural University Fu/Zhu/Luo group, the Chongqing Chen Guoping lab and the Grierson network re-runs untreated or control AC fruit alongside its mutants. The mutant-line notes reach the same conclusion independently: wild-type AC has more repeated data than any mutant because each mutant paper measures it as the control ([Li 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/); [Gao 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/)).

That abundance has a cost: **most AC rows are 3-to-5-point stage series** (MG, Br, B+3...B+10) measured at an unstated "room temperature". Only a handful are real time courses. The Chongqing lab also seals fruit for 24 h, which can let ethylene build up enough to alter production, so those four papers are best used for curve shape rather than absolute rate ([Dong 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3793022/); [Guo 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5554242/)).

## Three Ailsa Craig time courses can anchor an honest split

Three AC datasets carry the weight. **Saladié et al. 2007 is the closest match to a Gwanpua-style model**: fruit detached at mature green, held at 20 °C, ethylene measured daily for 9 d on six fruit, with Minolta a* colour from the same experiment in Fig 2C ([PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/)). **Gamrasni et al. 2020** adds three untreated control curves at 20 °C and 70% RH, started at MG, breaker and early orange, each sampled every other day for 18 d (about 10 points, n = 3, SE) ([MDPI](https://www.mdpi.com/2073-4395/10/11/1669)). These three curves share one experiment, so they must stay together in one split, but they are valuable for testing initial conditions. **Cigliano et al. 2022** measured ethylene and a CIELAB colour index on the same five fruit at MG, B, B+4 and B+8 ([CNR IRIS PDF](https://iris.cnr.it/retrieve/c751116a-05df-4365-90c6-e7be37214ca5/prod_464406-doc_182127.pdf)).

A second tier supplies near-daily series without matched colour. Lu et al. 2001 sampled AC daily from the start of colour change at 25 °C ([PMC139129](https://pmc.ncbi.nlm.nih.gov/articles/PMC139129/)). Wang et al. 2014 followed fruit for 16 d from breaker, although its axis unit, printed as "ml kg⁻¹ h⁻¹", is probably µL and needs checking ([PMC4071821](https://pmc.ncbi.nlm.nih.gov/articles/PMC4071821/)). The Li 2020 Fig 2b air control gives a short 25 °C time course (12 to 72 h) beside a propylene arm that directly tests the autocatalytic feedback term ([PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/)). Liu 2016 has a 10-point series to B+17, but its control is an empty-vector transgenic line, not untreated fruit ([PMC4997261](https://pmc.ncbi.nlm.nih.gov/articles/PMC4997261/)).

A defensible design splits by lab, not by paper. One workable layout calibrates on Saladié 2007 (Rose lab), validates on the Gamrasni 2020 block (Israel), and tests on Cigliano 2022 (Italy) plus the already-integrated Yokotani 2009 (Okayama, 24 °C). Lu 2001 and Wang 2014 can serve as extra test series. The stage series from the Giovannoni, CAU and Chongqing clusters then become peak-timing and peak-magnitude checks; they should not be fitted as rate data. This layout keeps every experiment on one side of the split, as AGENTS.md requires.

Several AC rows are **not independent of each other**, and the inventory flags them. Chen 2022 appears as a mentor item in both the AC and Moneymaker lists, but it is one experiment and is already integrated ([PMC9501751](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/)). Gao 2018 and Gao 2020 share a first author, staging and jar protocol, so their WT curves may come from shared plantings ([PMC6303401](https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/)). Yan 2013 comes from the same Kubo lab as the integrated Yokotani 2009. Becatti 2009's two curves are paired tunnels from one planting ([UniMi PDF](https://air.unimi.it/bitstream/2434/147324/2/Becatti%20et%20al.%2c%202009.pdf)). The mentor's Thompson 1999 "Fig 3" uses the same MG/Br/Br+3/Br+7 staging as Barry 2005, with overlapping authors, and should be checked so the two are not confused ([PMC1104181](https://pmc.ncbi.nlm.nih.gov/articles/PMC1104181/)). None of these papers states that it reused an earlier WT curve; comparing digitised values is the only way to settle it.

## Micro-Tom carries the most hue data but fewer labs

Micro-Tom is the strongest alternative, and for the colour half of the model it is better than AC. **Cruz et al. 2018 ripened detached MG fruit at 25 °C**, the same temperature as the user's cherry-tomato data, in light and in darkness, and measured hue angle with a CR-400 alongside ethylene from MG to Bk12 ([PMC6153336](https://pmc.ncbi.nlm.nih.gov/articles/PMC6153336/)). Bianchetti 2017 gives the longest on-vine ethylene-plus-hue series, from immature green to 21 days after breaker ([PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/)). Su 2015 (26 °C, hue), Hao 2015 (a bench-ripened MG time course plus hue), Feng 2023 (20 °C, hue) and He 2025 (nine stages with hue, background to confirm) add more ([PMC4424491](https://pmc.ncbi.nlm.nih.gov/articles/PMC4424491/); [PMC4696797](https://pmc.ncbi.nlm.nih.gov/articles/PMC4696797/); [PMC10076210](https://pmc.ncbi.nlm.nih.gov/articles/PMC10076210/); [PMC12184660](https://pmc.ncbi.nlm.nih.gov/articles/PMC12184660/)). A new lead from the Moneymaker search, Kumaran et al. 2025, has a 31-day postharvest ethylene series (n = 30) with CR-400 hue, a* and b*, but its Fig 2k WT cultivar still needs confirming ([Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12095972/fullTextXML)).

Two things hold Micro-Tom back. First, its 15 papers collapse into about **6 to 8 lab clusters**: the USP Freschi/Purgatto group alone supplies Cruz, Bianchetti and Tobaruela, and Toulouse supplies five or six more. Second, **Micro-Tom carries a weak brassinosteroid (d) mutation**, so it is not an unmodified wild type in the sense the brief prefers ([PMC5552807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5552807/)). Three Micro-Tom datasets are already integrated: Mitalo 2023 Fig 1D at 20 °C, Tobaruela 2021 Fig 1C and, very likely, Huang 2022 Fig 3B (the workbook's "WT Tomato; I03" rows match its n = 12, SD, breaker-indexed design) ([PMC10416649](https://pmc.ncbi.nlm.nih.gov/articles/PMC10416649/); [PMC8702562](https://pmc.ncbi.nlm.nih.gov/articles/PMC8702562/); [PMC9421474](https://pmc.ncbi.nlm.nih.gov/articles/PMC9421474/)). Tobaruela 2021 Fig 6B is a second, separate experiment from the same paper that is not yet integrated. (The workbook also holds Tobaruela's Fig 1F 'Sweet Grape' control, which the notes did not cover.)

Momotaro deserves a mention because its data structure is the most Gwanpua-like of all. The Chiba/NARO group tracked individual MG fruit for ethylene rate, cumulative ethylene and a* or a*/b* colour, and one study ran at 15, 20 and 25 °C, which would let the temperature terms be tested ([J-STAGE 2014](https://www.jstage.jst.go.jp/article/jafps/40/6/40_279/_article/-char/en)). But the 12 rows reduce to about five independent experiments from two main labs, the key papers are Japanese-language or paywalled, and two of them (J Food Eng 2020 and Acta Hort 2021) very likely report the same experiment ([Crossref](https://api.crossref.org/works?query.bibliographic=Development%20of%20a%20prediction%20model%20for%20the%20pericarp%20CIE%20a*%20value)). M82 and Moneymaker each have one good time course (Breitel 2016 and Alba 2000) and otherwise only stage snapshots without instrumental colour ([Europe PMC PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML); [PMC59010](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/)). The KU Leuven 'Savior' study is the closest in method to Gwanpua (ethylene, hue and ACS/ACO/ACC in two seasons, plus an open workbook), but it is one lab and one experiment ([Frontiers](https://www.frontiersin.org/articles/10.3389/fpls.2023.1195020); [KU Leuven RDR](https://rdr.kuleuven.be/citation?persistentId=doi:10.48804/CRRW03)).

## No mutant line survives the independence test

No ripening mutant has three independent, same-background fruit-ethylene studies. The best case is **spontaneous nor in AC**, measured by the CAU Fu lab (Gao 2020) and the Wageningen de Maagd lab (Wang 2019, possibly also Aprilyanto 2025 and Wang 2020). That is two labs, and every reading is a stage snapshot ([PMC7307841](https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/); [PMC6368595](https://pmc.ncbi.nlm.nih.gov/articles/PMC6368595/)). CRISPR alleles are lab-specific: RIN-CRISPR-1/2/3 occur only in Li 2020, CR-NOR #11/#19 and nor-like1 #1/#11 only in Fu-lab papers, and nor-cr1/2, nl1-cr1 and rin-cr1 only in de Maagd-lab papers in a Moneyberg background ([PMC12305540](https://pmc.ncbi.nlm.nih.gov/articles/PMC12305540/)). Three alleles in one paper are replicate lines within one experiment, not three studies. CRISPR nulls also behave differently from the spontaneous alleles: RIN knockouts still start ripening, while spontaneous rin acts as a gain-of-function repressor, so the two must never be pooled ([Ito 2017](https://www.nature.com/articles/s41477-017-0041-5.pdf)).

The kinetics argue against mutants too. Spontaneous rin, nor and Cnr lack autocatalytic System-2 ethylene and keep only low System-1 production, so their curves are close to flat ([PMC6370854](https://pmc.ncbi.nlm.nih.gov/articles/PMC6370854/)). A flat curve constrains the basal production term and the feedback switch but says little about rate constants. The partial knockouts are more informative: RIN-CRISPR fruit make about 10% of WT ethylene and nor-like1 fruit about half ([PMC7154718](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154718/); [PMC6303401](https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/)). The Aprilyanto 2025 NOR/NL1 dosage series is the best designed perturbation set, useful as a qualitative test of the feedback term once WT parameters are fixed.

The workbook's mutant rows trace as follows. RIN-CRISPR-1/2/3 match Li 2020. nor-cr1/2 and nl1-cr1 match Aprilyanto 2025, but "nl1-cr2" does not appear in that paper's text and needs re-checking. Nr and Slein2-1 match Huang 2022 in a Micro-Tom background. Never Ripe, Green Flesh and Evergreen remain untraced; the workbook itself notes that they could not be checked against the original scan.

## Every curve must be digitised, and units differ by 1000×

Apart from one source, **no AC dataset has numeric ethylene values in a repository or supplementary table**. The exception is the Chen Guoping lab's SlGT31 deposit on Dryad, which gives AC WT mean and SD in nL g⁻¹ h⁻¹ at B, B+4 and B+7 (CC0) ([Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.vdncjsz18)). That is a coarse stage table, not a time course. Everything else, including Saladié, Gamrasni and Cigliano, must be digitised from figures, and emailing corresponding authors is the only route to raw values. The open repositories searched (DataCite, Zenodo, Dryad, figshare, Mendeley, KU Leuven RDR, 4TU, Data INRAE) turned up no AC postharvest ethylene time series.

Units vary by three orders of magnitude: µL g⁻¹ h⁻¹ (Chen 2022), nL g⁻¹ h⁻¹ (Barry, Vrebalov, Gao 2020), pmol kg⁻¹ s⁻¹ (Gamrasni), and several papers state no unit in the text at all. Since 1 nL g⁻¹ h⁻¹ equals 1 µL kg⁻¹ h⁻¹, the common nL-based papers convert directly to the workbook's unit. The pmol-based Gamrasni curves need a gas-law assumption, which should be recorded the same way the workbook already records its pressure assumption. Error bars mix SD, SE and LSD, and several papers have n conflicts between legend and Methods (Chen 2022, Chen 2020, Chirinos 2023).

The colour mismatch is the larger modelling issue. The user's hue is HSV degrees from images, while the AC sources give a*, a CIELAB colour index or carotenoid content, and Micro-Tom gives CIELAB hue angle. These are different scales. They need a separate observation model or a documented conversion, and must not be pooled directly with HSV hue.

## Conclusion

The search changes the question from "which cultivar has data" to "which cultivar has independent labs". By that test AC wins clearly, and its three best postharvest series (Saladié, Gamrasni, Cigliano) come from three unrelated groups in three countries. That makes a lab-blocked train / validation / test design possible without leaning on the integrated Chen 2022 or Yokotani 2009 rows. The trade-off is that AC teaches the ethylene half of the model well and the colour half poorly. A practical plan is to fit the ethylene states on AC and use Micro-Tom's hue-rich 25 °C series (Cruz 2018 first) as an external check of the colour transform, keeping the two cultivars' parameters separate.

The highest-value next steps are cheap. Digitise Saladié Fig 2A/2C, Gamrasni Fig 2A to 2C and Cigliano Fig 2a/2d, reading each axis unit from the figure. Confirm that the workbook's "Tomato Link" WT rows I11, I03 and I06 really are Li 2020, Huang 2022 and Aprilyanto 2025, so that none of them is counted twice. Then open the Thompson 1999 and Alba 2005 PDFs in a browser, since both are free but were bot-blocked during this research.

## Full inventory by cultivar

The same rows, with units, data access, lab group and suitability notes, are in `Tomato cultivar ethylene datasets - sheet.csv`. "Very likely" in the Integrated column means the workbook's untraced "Tomato Link" rows match that paper's design. Rows prefixed LEAD were found in searches but have no confirmed WT fruit-ethylene figure. Excluded after checking (no fruit ethylene production in the notes): Steelheart 2022, Osorio 2020, Gao 2019 (Hortic Res), Okabe 2011/2012, Mubarok 2019, Liu M 2016, Steelheart 2020, Loayza 2021 (Data in Brief; ethylene applied, not measured) and the Ciptaningtyas 2022 colour-only paper.

#### Ailsa Craig (wild type) - RECOMMENDED (31 datasets from 27 papers (+3 leads), ~14 lab groups, 3 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Saladie M et al., Plant Physiol 144:1012 (2007)](https://doi.org/10.1104/pp.107.097477) | Fig 2A ethylene; Fig 2C a* | Untreated WT (vs DFD), detached at MG | 20 C | Daily for 9 d | Yes: a* (Minolta CR300), same experiment | No | Verified (full text) |
| [Gamrasni D et al., Agronomy 10:1669 (MG start) (2020)](https://doi.org/10.3390/agronomy10111669) | Fig 2A | Untreated control (vs 1-MCP), harvested at MG | 20 C, 70% RH | Every other day for 18 d (~10 points) | Visual colour only (Fig 1) | No | Verified (full text) |
| [Gamrasni D et al., Agronomy 10:1669 (BR start) (2020)](https://doi.org/10.3390/agronomy10111669) | Fig 2B | Untreated control, harvested at breaker | 20 C, 70% RH | Every other day for 18 d | Visual colour only | No | Verified (full text) |
| [Gamrasni D et al., Agronomy 10:1669 (early orange start) (2020)](https://doi.org/10.3390/agronomy10111669) | Fig 2C | Untreated control, harvested at early orange | 20 C, 70% RH | Every other day for 18 d | Visual colour only | No | Verified (full text) |
| [Cigliano RA et al., Hortic Res 9:uhab042 (2022)](https://doi.org/10.1093/hr/uhab042) | Fig 2d ethylene; Fig 2a colour index | Untreated WT AC (vs landrace Lucariello) | Plants grown at 25 C; assay temp unverified | MG, B, B+4, B+8 | Yes: CIELAB colour index (CR-400) on same 5 fruit | No | Verified (full text) |
| [Yokotani N et al., J Exp Bot (2009)](https://doi.org/10.1093/jxb/erp185) | Fig 5 | WT without 1-MCP | 24 C | Days after MG harvest (35 DAA) | Photos (stage only) | Yes | Partly verified |
| [Li S et al., New Phytol 226:460 (stage series) (2020)](https://doi.org/10.1111/nph.16362) | Fig 2a | WT vs RIN-CRISPR | 25 C assay (1 h jar) | IM, B, B+5, B+10 | Colorimeter in Methods; carotenoids (Fig 3) | Very likely (integrated 'WT; I11' matches design) | Verified (full text) |
| [Li S et al., New Phytol 226:460 (air vs propylene) (2020)](https://doi.org/10.1111/nph.16362) | Fig 2b | Detached WT MG fruit in air (control) vs 1000 ppm propylene | 25 C incubator | 12, 24, 36, 48, 72 h | Colorimeter in Methods | No | Verified (full text) |
| [Chen H et al., Int J Mol Sci 23:10788 (AC arm) (2022)](https://doi.org/10.3390/ijms231810788) | Fig 1B | Untreated developmental sampling | 'Room temperature' (no value) | Every 5 d, 20 to 55 DAP | Photos (Fig 1A) | Yes | Verified (full text) |
| [Lu C et al., Plant Cell 13:1819 (2001)](https://doi.org/10.1105/TPC.010069) | Fig 6 | WT vs antisense Rab11 lines | 25 C (1 h sealed) | Daily from start of colour change | Colour index (Fig 4C), different fruit | No | Verified (full text) |
| [Wang S et al., J Exp Bot 65:3005 (2014)](https://doi.org/10.1093/jxb/eru137) | Fig 5B | WT control in FRUITFULL study, detached at BR | Room temperature | Over 16 d from BR | Photo at BR+6 | No | Verified (full text) |
| [Liu D-D et al., Sci Rep 6:31806 (2016)](https://doi.org/10.1038/srep31806) | Fig 2G | Empty-vector (pBIN-GFP) control, not untreated WT | Room temperature | B, B+1, then every 2 d to B+17 (10 points) | Photos only | No | Verified (full text) |
| [Chen Y et al., Hortic Res 11:uhae199 (2024)](https://doi.org/10.1093/hr/uhae199) | Fig 1f | Normal harvest (30 DPA) vs very early harvest (7/15/20 DPA) | Room temperature (lab bench) | MG, BR, BR+5, BR+10, BR+15 | Photos over 42 d | No | Partly verified |
| [Barry CS et al., Plant Physiol 138:267 (2005)](https://doi.org/10.1104/pp.104.057745) | Fig 2A | AC WT vs Gr and Nr-2 | 22 C (2 h sealed) | MG, Br, Br+3, Br+7, Br+10 | None | No | Verified (full text) |
| [Vrebalov J et al., Plant Cell 21:3041 (2009)](https://doi.org/10.1105/tpc.109.066936) | Fig 6A | AC WT vs TAGL1-RNAi | 22 C (2 h sealed) | Days after breaker (exact days unverified) | Carotenoids (HPLC) | No | Verified (full text) |
| [Alba R et al., Plant Cell 17:2954 (2005)](https://doi.org/10.1105/tpc.105.036053) | Unverified | AC vs near-isogenic Nr | Unverified | DPA series (unverified) | Carotenoids measured | No | Not opened |
| [Chen Y et al., PNAS 122:e2405894122 (2025)](https://doi.org/10.1073/pnas.2405894122) | Fig 2D; Fig 3D | WT vs SlERF.D6 CRISPR / overexpression | Unverified | By DPA (WT MG 33, Br 35 DPA) | Pigments only | No | Partly verified |
| [Becatti E et al., J Agric Food Chem 57:10979 (control) (2009)](https://doi.org/10.1021/jf902555x) | Fig 1 | WT, full-sun tunnel (control) | Room temperature (30 min sealed) | MG, BR, RR | Carotenoids and chlorophyll (HPLC) | No | Verified (full text) |
| [Becatti E et al., J Agric Food Chem 57:10979 (UV-B depleted) (2009)](https://doi.org/10.1021/jf902555x) | Fig 1 | WT, UV-B-shielded tunnel | Room temperature | MG, BR, RR | Carotenoids and chlorophyll (HPLC) | No | Verified (full text) |
| [Gao Y et al., J Exp Bot 71:3560 (2020)](https://doi.org/10.1093/jxb/eraa131) | Fig 3A | WT vs CR-NOR, nor, OE-NOR | Room temperature | MG, Br, B+3, B+6, B+9 | Photos; carotenoids (Fig 3B) | No | Verified (full text) |
| [Gao Y et al., Hortic Res 5:75 (2018)](https://doi.org/10.1038/s41438-018-0111-5) | Fig 5a | WT vs nor-like1 CRISPR | Room temperature | MG, Br, B+3, B+6, B+9 | Carotenoids at B+3, B+10; chlorophyll | No | Verified (full text) |
| [Li S et al., Plant Physiol 176:891 (2018)](https://doi.org/10.1104/pp.17.01449) | Supp Fig S5B-C | WT vs RIN-MC lines | 25 C assay (1 h jar) | 'Different stages' (unverified) | a* (CR-10) at IM, BK, BK+3, BK+5, BK+10 (Fig 5A-B) | No | Partly verified |
| [Li J et al., Plant J 121:e70043 (2025)](https://doi.org/10.1111/tpj.70043) | Fig 2A (user lead) | WT vs acs2, acs4, acs2/4 CRISPR | Unverified | Unverified | Unverified | No | Not opened |
| [Dong T et al., Plant Physiol 163:1026 (2013)](https://doi.org/10.1104/pp.113.224436) | Fig 5 | WT (AC++) vs SlMADS1 lines | Room temperature, 24 h sealed | B, B+3, B+7, B+14 | Carotenoids at 38, 42 DPA | No | Verified (full text) |
| [Xie Q et al., Sci Rep 4:4367 (2014)](https://doi.org/10.1038/srep04367) | Fig 3K | WT vs SlFYFL overexpression | Room temperature | B, B+1, B+3, B+7, B+14 | Carotenoids (A450) | No | Verified (full text) |
| [Guo J-E et al., Sci Rep 7:7930 (2017)](https://doi.org/10.1038/s41598-017-08512-x) | Fig 4A | WT vs SlHDA1 RNAi | Room temperature, 24 h sealed | B, B+4, B+7 | Chlorophyll and carotenoids (Fig 2) | No | Verified (full text) |
| [Zhang J et al., Sci Rep 8:3413 (2018)](https://doi.org/10.1038/s41598-018-21672-8) | Fig 6A | WT (AC++) vs SlCMB1 lines | Room temperature, 24 h sealed | B, B+4, B+7 | Carotenoids, lycopene; photos | No | Verified (full text) |
| [Hu Z et al., J Exp Bot (SlGT31) (2023)](https://doi.org/10.5061/dryad.vdncjsz18) | Dryad ethylene file | AC WT vs SlGT31 RNAi and overexpression | Plants 25/18 C; assay temp unverified | B, B+4, B+7 | Carotenoid/lycopene; no colour coordinates | No | Partly verified |
| [Thompson AJ et al., Plant Physiol 120:383 (1999)](https://doi.org/10.1104/pp.120.2.383) | Fig 3 (mentor; unverified) | AC WT vs Cnr | Unverified | MG, Br, Br+3, Br+7 (mentor) | Unverified | No | Not opened |
| [Barry CS, Llop-Tous MI, Grierson D, Plant Physiol 123:979 (2000)](https://doi.org/10.1104/pp.123.3.979) | Text only (no ethylene figure) | Control fruit | Not stated | MG (<0.2), breaker (~0.5 to 1.0) | None | No | Verified (full text) |
| [Yan R et al., Postharvest Biol Technol 86:159 (2013)](https://doi.org/10.1016/j.postharvbio.2013.06.028) | Unverified | Probable WT control in 1-MCP study (with rin, nor) | Unverified | BR, then 3 d later | Unverified | No | Not opened |
| [LEAD: Shinozaki Y et al., Nat Commun (2018)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5785480/) | Unverified | AC RNAi lines (WT arm unverified) | Unverified | Unverified | Unverified | No | Partly verified |
| [LEAD: Su G et al., Plant Cell (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10896287/) | Unverified | AC background | Unverified | Unverified | Unverified | No | Partly verified |
| [LEAD: Chung M-Y et al., Plant J 64:936 (2010)](https://doi.org/10.1111/j.1365-313x.2010.04384.x) | Unverified | SlAP2a RNAi vs WT (over-produces ethylene) | Unverified | Unverified | Unverified | No | Not opened |

#### Micro-Tom (wild type; dwarf cultivar) (19 datasets from 15 papers (+9 leads), ~8 lab groups, 3 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Cruz AB et al., Front Plant Sci 9:1370 (light) (2018)](https://doi.org/10.3389/fpls.2018.01370) | Fig 3A ethylene; Fig 2A hue | WT, detached MG, continuous light | 25 C | MG, Bk, Bk1, Bk3, Bk6, Bk12 | Yes: hue angle (CR-400) | No | Verified (full text) |
| [Cruz AB et al., Front Plant Sci 9:1370 (dark) (2018)](https://doi.org/10.3389/fpls.2018.01370) | Fig 3A; Fig 2A | WT, detached MG, darkness | 25 C | MG, Bk, Bk1, Bk3, Bk6, Bk12 | Yes: hue angle | No | Verified (full text) |
| [Hao Y et al., PLoS Genet 11:e1005649 (postharvest) (2015)](https://doi.org/10.1371/journal.pgen.1005649) | Fig 7B | WT picked at MG, kept on bench | Room temperature | Days after MG (exact days unverified) | Hue (Fig 10A), Br to red, 20 fruit | No | Verified (full text) |
| [Hao Y et al., PLoS Genet 11:e1005649 (stages) (2015)](https://doi.org/10.1371/journal.pgen.1005649) | Fig 7A | WT vs SlARF2AB-RNAi | Room temperature | MG, Br, Br+1, Br+2, Br+3 | Hue (Fig 10A) | No | Verified (full text) |
| [Su L et al., BMC Plant Biol (2015)](https://doi.org/10.1186/s12870-015-0495-4) | Fig 8; hue Fig 2A | Buffer-injected control, detached MG | 26 C | 6 h, 48 h, 96 h, up to 8 d | Yes: hue (CR-400, n=6) | No | Verified (full text) |
| [Bianchetti RE et al., Sci Rep 7:7822 (2017)](https://doi.org/10.1038/s41598-017-08448-2) | Fig 1d; hue Fig 1a | WT vs aurea | Growth 27/22 C; assay temp not stated | IG1 to IG5, MG, Bk, Bk1 to Bk21 | Yes: hue angle | No | Verified (full text) |
| [Tobaruela EC et al., Front Plant Sci 12:765897 (Fig 1C) (2021)](https://doi.org/10.3389/fpls.2021.765897) | Fig 1C; hue Fig 1B | CTRL (buffer-injected; Methods ambiguous) | Ripened 22 C; assay 25 C | Days after harvest (1, 4, 14 and others) | Yes: hue (HunterLab) | Yes | Verified (full text) |
| [Tobaruela EC et al., Front Plant Sci 12:765897 (Fig 6B) (2021)](https://doi.org/10.3389/fpls.2021.765897) | Fig 6B; hue Fig 6A | CTRL, separate experiment | Ripened 22 C; assay 25 C | Breaker to red (19 DAH) | Yes: hue | No | Verified (full text) |
| [Mitalo OW et al., Front Plant Sci 14:1227349 (20 C) (2023)](https://doi.org/10.3389/fpls.2023.1227349) | Fig 1D; a* Fig 1C | Non-treated control | 20 C | ~35 d after MG harvest | a* (CR-10, n=6); photos | Yes | Verified (full text) |
| [Mitalo OW et al., Front Plant Sci 14:1227349 (5 C then 20 C) (2023)](https://doi.org/10.3389/fpls.2023.1227349) | Fig 1D | Non-treated control, 5 C for 14 d then rewarmed | 5 C then 20 C | 14 d cold, then 20 C | a* | No | Verified (full text) |
| [Kumaran et al., New Phytol (2025)](https://doi.org/10.1111/nph.70127) | Fig 2k | WT (Micro-Tom background; recheck) vs autophagy RNAi | Unverified | 31-day postharvest series | Yes: CR-400 hue, a*, b* | No | Partly verified |
| [Feng Y et al., Hortic Res 10:uhad019 (2023)](https://doi.org/10.1093/hr/uhad019) | Supp Fig S1; hue Fig 3b | WT vs SNAC9 CRISPR | 20 C | MG, B, B+3, B+6, B+9, B+12 | Yes: hue angle | No | Partly verified |
| [He X et al., PNAS (2025)](https://doi.org/10.1073/pnas.2503732122) | Fig 1C; hue Fig 1D | WT vs plt6 (WT is Micro-Tom or AC; unverified) | Unverified | IMG, MG, Br, Br+3, +5, +7, +10, +20, +25 | Yes: hue (n>15) | No | Partly verified |
| [Huang W et al., Plant Cell 34:3280 (2022)](https://doi.org/10.1093/plcell/koac146) | Fig 3B | WT vs Nr, rin, slein2-1 | Unverified | Br+0, +3, +7, +10 | None quantitative | Very likely (integrated 'WT Tomato; I03' matches n=12, SD) | Partly verified |
| [Chen Y et al., Front Plant Sci 10:1054 (2019)](https://doi.org/10.3389/fpls.2019.01054) | Fig 4C | WT vs Never-ripe (NR) | Greenhouse 26/18 C; assay unverified | IMG, MG, Br, Br+8 | Photos only | No | Verified (full text) |
| [Chen Y et al., Hortic Res 7:17 (2020)](https://doi.org/10.1038/s41438-020-0239-y) | Fig 6a | WT vs SlETR7 knockout / overexpression | Greenhouse 22/18 C; assay unverified | IMG, MG, Br, Br2, Br5, Br8 (partly unverified) | CR-400 readings (Fig 5f; metric unverified) | No | Verified (full text) |
| [Chirinos X et al., Plant Physiol (2023)](https://doi.org/10.1093/plphys/kiac464) | Fig 3E | Mock (water-injected) vs auxin | Room temperature | ~35 to 37 DPA (unverified) | Photos only | No | Verified (full text) |
| [Alegre ML et al., Planta 251:54 (2020)](https://doi.org/10.1007/s00425-020-03345-x) | Fig 4b | WT vs ggp1 | Greenhouse; assay unverified | Green, Pink (breaker), Red | None | No | Verified (full text) |
| [Muller GL et al., Funct Plant Biol 40:449 (2013)](https://doi.org/10.1071/FP12272) | Unverified | MG fruit stored at 4, 15 or 20 C | 4, 15, 20 C, then 2 d at 20 C | 7 d storage plus 2 d | Colour and pigments (metric unverified) | No | Not opened |
| [LEAD: Mubarok S et al., J Agric Food Chem 63:7995 (2015)](https://doi.org/10.1021/acs.jafc.5b02742) | Unverified | Sletr1-2 F1 hybrids with commercial cultivars | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: Mubarok S et al., Postharvest Biol Technol 120:1 (2016)](https://doi.org/10.1016/j.postharvbio.2016.04.022) | Unverified | Unverified | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: SlXTH5 knockout, J Plant Physiol (2024)](https://www.sciencedirect.com/science/article/abs/pii/S0176161724001810) | Unverified | SlXTH5 knockout vs WT | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: SlSAHH2 CRISPR, J Agric Food Chem (2025)](https://pubmed.ncbi.nlm.nih.gov/40682549/) | Unverified | SlSAHH2 CRISPR vs WT | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: Orsi B, USP thesis](https://www.teses.usp.br/teses/disponiveis/11/11144/tde-02102023-114220/publico/Bruna_Orsi_versao_simplificada.pdf) | Unverified | Micro-Tom carotenoid NILs | Unverified | Unverified | Unverified | No | Not opened |
| LEAD: Gomes BL, USP thesis (auxin/ethylene volatiles) (2016) | Unverified | Unverified | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: Zhang S et al., Plant Biotechnol J (EIN4) (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11331787/) | Unverified | WT is Micro-Tom | Unverified | Unverified | Unverified | No | Partly verified |
| [LEAD: Lin D et al., Plant Biotechnol J (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342619/) | Unverified | WT is MicroTom | Unverified | Unverified | Unverified | No | Partly verified |
| [LEAD: Liu Y et al., Mol Hortic (2026)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13326308/) | Unverified | WT is MicroTom | Unverified | Unverified | Unverified | No | Partly verified |

#### Momotaro (incl. Momotaro York, Supermomotaro) (12 datasets (cultivar confirmed in 6), ~5 independent experiments, 4 lab groups, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Nakamura N et al., Food Preservation Science 36:67 (Japanese) (2010)](https://doi.org/10.5891/jafps.36.67) | Unverified | Untreated MG fruit, individual fruit | 25 C | Continuous monitoring (interval unverified) | Pericarp colour (probably a*) and firmness | No | Partly verified |
| [Nakamura N et al., Food Preservation Science 37:61 (2011)](https://doi.org/10.5891/jafps.37.61) | Unverified | Momotaro and PK331 (normal), PK353 (rin), KGM011 (F1) | 25 C | Unverified | a*; sigmoid a* vs cumulative ethylene (R2=0.97) | No | Partly verified |
| [Suga, Koide, Orikasa T, Nakamura N, Shiina T, Food Preservation Science 40:279 (2014)](https://doi.org/10.5891/jafps.40.279) | Unverified | Untreated MG fruit | 15, 20 and 25 C | Sampled at a*/b* = -0.5, 0, 0.5, 1.5 plus time courses | a*/b*, a*, lycopene, hardness | No | Partly verified |
| [Ciptaningtyas D et al., J Food Eng 278:109945 (2020)](https://doi.org/10.1016/j.jfoodeng.2020.109945) | Unverified | Momotaro York, MG, individual fruit | Several (15/25 C or 12/15/20 C per snippets) | Unverified | CIE a* (sigmoid of cumulative ethylene) | No | Partly verified |
| [Ciptaningtyas D et al., Acta Hortic 1311:83 (2021)](https://doi.org/10.17660/ActaHortic.2021.1311.11) | Unverified | MG fruit (cultivar unverified) | 5, 15 and 25 C | Unverified | a* | No | Not opened |
| [Nakatsuka A et al., Plant Physiol 118:1295 (1998)](https://doi.org/10.1104/pp.118.4.1295) | Unverified | Untreated stages plus 1-MCP and propylene | 22 C (search summary; unverified) | IG, MG, turning, pink, red, fully ripe | Stages by colour; no instrumental colour confirmed | No | Partly verified |
| [Nakatsuka A et al., Plant Cell Physiol 38:1103 (1997)](https://doi.org/10.1093/oxfordjournals.pcp.a029094) | Unverified | Ripening from turning; 1-MCP (cultivar unverified) | Unverified | Turning, pink, red | Red colour development described | No | Not opened |
| [Mathooko FM, Kubo Y, Inaba A, Nakamura R, Postharvest Biol Technol 5:221 (1995)](https://doi.org/10.1016/0925-5214(94)00029-R) | Unverified | CO2 atmospheres and DACP (Momotaro per mentor) | 25 C (mentor) | Unverified | Unverified | No | Not opened |
| [Kubo Y, Hirata O, Inaba A, Nakamura R, J Jpn Soc Hortic Sci 65:403 (1996)](https://doi.org/10.2503/jjshs.65.403) | Unverified | 0 to 60% CO2 (cultivar not stated) | 25 C; 60% CO2 at 5 to 25 C | Unverified | None | No | Not opened |
| [Kubo Y, Sakota K, Inaba A, Nakamura R, J Jpn Soc Hortic Sci 65:409 (1996)](https://agris.fao.org/search/en/records/64722a6777fd37171a733918) | Unverified | 60% CO2 then air (cultivar not stated) | Unverified | Unverified | None | No | Not opened |
| [Choi ST, Bae RN, Korean J Hortic Sci Technol 25:6 (2007)](https://agris.fao.org/search/zh/records/64724abf53aa8c8963056419) | Unverified | Supermomotaro; control vs 1-MCP (250 to 1000 ppb) | 20 C, 90% RH | Unverified | Unverified | No | Partly verified |
| [Unknown authors, Hokkaido Univ bulletin 70(1):19](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/13159/70(1)_p19-27.pdf) | Unverified | Modified atmosphere (Momotaro per search summary) | 15 and 20 C | Unverified | Unverified | No | Not opened |

#### M82 (wild type) (5 verified datasets (+3 leads), 5 lab groups, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Breitel DA et al., PLoS Genet 12:e1005903 (2016)](https://doi.org/10.1371/journal.pgen.1005903) | Fig 5C | WT (M82 inferred) vs ARF2-OX | Room temperature | Every 1 to 3 d for 16 d from MG (39 dpa) | Visual; carotenoids (HPLC) | No | Partly verified |
| [Brisou G et al., J Exp Bot 72:6920 (2021)](https://doi.org/10.1093/jxb/erab330) | Fig 5A; Fig 6A | M82 WT vs slaco1 and sle8 | Shelf life 25 +/- 2 C; assay temp not stated | BR to BR+9 d | Photos only | No | Verified (full text) |
| [Wen et al., Plant Biotechnol J 23:4872 (2025)](https://doi.org/10.1111/pbi.70274) | Fig 4a | M82 WT vs SlTFT1/YFT1 | Not stated | 35, 47, 54 dpa (MG, BR, RR) | Photos only | No | Verified (full text) |
| [Yazdani M et al., Plant Biotechnol J 17:33 (2019)](https://doi.org/10.1111/pbi.12945) | Fig 7a | M82 control vs AtOR lines | Not seen | MG, Br, orange, red | Photos only | No | Verified (full text) |
| [Chen H et al., Int J Mol Sci 23:10788 (M82 arm) (2022)](https://doi.org/10.3390/ijms231810788) | Fig 1B | Untreated developmental sampling | 'Room temperature' | Every 5 d, 20 to 55 DAP | Photos | Yes | Verified (full text) |
| [LEAD: Karlova R et al., Plant Cell 23:923 (M82 construct) (2011)](https://doi.org/10.1105/tpc.110.081273) | Unverified | Second AP2a construct in M82 | Unverified | Unverified | Unverified | No | Partly verified |
| [LEAD: yft1 (EIN2) vs M82, Theor Appl Genet (2015)](https://doi.org/10.1007/s00122-015-2660-4) | Unverified | yft1 vs red-fruited M82 | Unverified | Unverified | Unverified | No | Not opened |
| [LEAD: Naeem et al., Plant Sci (GR24 in yft3) (2025)](https://doi.org/10.1016/j.plantsci.2025.112484) | Unverified | Unverified | Unverified | Unverified | Unverified | No | Not opened |

#### Moneymaker (wild type) (6 datasets (4 verified), ~5 lab groups, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Alba R, Cordonnier-Pratt M-M, Pratt LH, Plant Physiol 123:363 (2000)](https://doi.org/10.1104/pp.123.1.363) | Fig 3B | Dark control, red, red then far-red (no ethylene effect) | 23 C | ~Every 12 h for ~16 d from MG (39 DPA) | Lycopene (HPLC); no hue or a* | No | Verified (full text) |
| [Chen H et al., Int J Mol Sci 23:10788 (MM arm) (2022)](https://doi.org/10.3390/ijms231810788) | Fig 1B | Untreated developmental sampling | 'Room temperature' | Every 5 d, 20 to 55 DAP | Photos | Yes | Verified (full text) |
| [Karlova R et al., Plant Cell 23:923 (2011)](https://doi.org/10.1105/tpc.110.081273) | Fig 3C | WT (Moneymaker inferred) vs AP2a RNAi | Room temperature | Br, Br+7 | Photos; carotenoids and chlorophyll (Fig 4) | No | Partly verified |
| [Gimenez E et al., PLoS One 5:e14427 (2010)](https://doi.org/10.1371/journal.pone.0014427) | Table 1 | WT (Moneymaker per notes; not named in table) | Not seen | Breaker+8 only (8.49 +/- 1.21) | None | No | Partly verified |
| [Bemer M et al., Plant Cell 24:4437 (2012)](https://doi.org/10.1105/tpc.112.103283) | Unverified | FUL1/FUL2 silencing (cultivar unverified) | Unverified | Unverified | Unverified | No | Not opened |
| [Yang T, Peng H, Bauchan G, Hortic Res 1:14057 (2014)](https://doi.org/10.1038/hortres.2014.57) | Unverified | Moneymaker and Rutgers plants (cultivar per figure unverified) | Unverified | MG, breaker, orange (peak) | Unverified | No | Partly verified |

#### Rutgers (wild type) (2 datasets naming Rutgers (+6 unverified-cultivar leads), ~4 lab groups, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Saftner RA, Baldi BG, Plant Physiol 92:547 (1990)](https://doi.org/10.1104/pp.92.2.547) | Figures (numbers unverified) | Rutgers, with Liberty and Pik Red | Unverified | Immature green, mature green, ripe | None mentioned | No | Partly verified |
| [Yang T, Peng H, Bauchan G, Hortic Res 1:14057 (2014)](https://doi.org/10.1038/hortres.2014.57) | Unverified | Rutgers and Moneymaker plants | Unverified | MG, breaker, orange | Unverified | No | Partly verified |
| [McGlasson WB, Dostal HC, Tigchelaar EC, Plant Physiol 55:218 (1975)](https://doi.org/10.1104/pp.55.2.218) | Unverified | 'Normal strain' vs rin; propylene vs untreated | Unverified | 40 to 80% mature fruit; internal ethylene on-vine | None mentioned | No | Partly verified |
| [Plant Physiol 56:544 (ABA and BA on normal and rin fruit) (1975)](https://doi.org/10.1104/pp.56.4.544) | Unverified | Normal vs rin; ABA, benzyladenine | Unverified | Unverified | Unverified | No | Partly verified |
| [Ng & Tigchelaar, 'Action of the nor mutant on fruit ripening'](https://www.semanticscholar.org/paper/Action-of-the-Non-ripening-(nor)-Mutant-on-Fruit-of-Ng-Tigchelaar/4efdffeaedcf9b1eb2597ee9e0804fe8f85b1ae2) | Unverified | Rutgers vs nor (snippet) | Unverified | Unverified | Unverified | No | Partly verified |
| ['Action of the rin on fruit ripening of tomato', J Jpn Soc Hortic Sci 53:79](https://www.jstage.jst.go.jp/article/jjshs1925/53/1/53_1_79/_article) | Unverified | rin vs normal (cultivar unverified) | Unverified | Unverified | Unverified | No | Not opened |
| [Biggs MS, Woodson WR, Handa AK, Physiol Plant 72:572 (1988)](https://www.scilit.net/publications/728a0da62543ea6c273f4bfb7c1bede4) | Unverified | Fruit moved from 25 C to 35 or 40 C (cultivar unverified) | 25, 35, 40 C | Unverified | None mentioned | No | Not opened |
| [Florida State Hort Soc proceedings (Rutgers at high temperature)](https://journals.flvc.org/fshs/article/download/92071/88266/0) | Unverified | Rutgers fruit with ethylene at high temperature | High temp, then 20 C | Unverified | Red colour development (method unverified) | No | Not opened |

#### Savior (heat-tolerant hybrid, Vietnam) (3 datasets from 1 experiment (2 growing seasons), 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Nguyen TMV et al., Front Plant Sci 14:1195020 (winter crop) (2023)](https://doi.org/10.3389/fpls.2023.1195020) | Fig 1 ethylene; Fig 2 ACS, ACO, ACC, MACC | Untreated, winter-grown | 18 C enclosure; RR fruit stored at 18 C | IMG, MG, BR, TRN, ORG, LR, RR, RR+6, RR+12 | Yes: hue angle (CM-2500d) | No | Verified (full text) |
| [Nguyen TMV et al., Front Plant Sci 14:1195020 (summer crop) (2023)](https://doi.org/10.3389/fpls.2023.1195020) | Fig 1; Fig 2 | Untreated, summer-grown | 18 C enclosure | Same stages; peak shifted to red ripe | Yes: hue angle | No | Verified (full text) |
| [Nguyen MVT et al., KU Leuven RDR kinetic-model workbook (2024)](https://doi.org/10.48804/CRRW03) | Database_kinetic modeling_RDR.xlsx | Cultivar not named on record (Savior likely; unverified) | Not stated | Calibration and validation sets | Hue per preprint snippet (unverified) | No | Not opened |

#### Moneyberg (wild type) (2 datasets, 1 lab group, 1 already integrated (likely))

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Aprilyanto V et al., Plant Physiol 198:kiaf291 (2025)](https://doi.org/10.1093/plphys/kiaf291) | Fig 2A (WT also Fig 6C) | Moneyberg WT (vs nor-cr, nl1-cr, rin-cr lines) | Not stated | 30 dpa, MG, BR, BR+7, BR+14 | Yes: NAI/NDVI remittance spectroscopy (Supp Fig S2) | Very likely (integrated 'WT Tomato; I06' matches) | Verified (full text) |
| [Wang R et al., Sci Rep 9:1696 (2019)](https://doi.org/10.1038/s41598-018-38170-6) | Fig 3b or Fig 2b (notes conflict) | Moneyberg WT vs TF knockouts | Not stated | Breaker, Br+5 | Photos only | No | Verified (full text) |

#### UC-82B (1 dataset, 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Alba R, Cordonnier-Pratt M-M, Pratt LH, Plant Physiol 123:363 (2000)](https://doi.org/10.1104/pp.123.1.363) | Fig 3A | Dark control, red, red then far-red | 23 C | ~Every 12 h from MG (45 DPA) | Lycopene (HPLC) | No | Verified (full text) |

#### Unicon (Korean cherry tomato) (2 datasets (1 with ethylene verified), 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Taye AM et al., Hortic Sci Technol 35:300 (2017)](https://doi.org/10.12972/kjhst.20170033) | Fig 3C-D; a* Fig 2A-B | Air control (vs 3% and 5% CO2), pink and red stages | 10 C, 85% RH | Days 0, 1, 3, 5, 7, 9, 11, 13, 15 | Yes: Hunter a* (n=9) | No | Verified (full text) |
| [Taye AM et al., Horticulturae ('Unicorn', 1-MCP) (2019)](https://doaj.org/article/972a24ae1b334243b74574c837d90888) | Unverified | 1-MCP 0.035 and 0.1 uL/L vs control | Unverified | Unverified | Colour reported (snippet) | No | Not opened |

#### Defunis / Dafnis (1 dataset, 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Park M-H et al., Foods 10:744 (2021)](https://doi.org/10.3390/foods10040744) | Fig 1B; a* Fig 2B | Air control vs 30% or 60% CO2 for 3 h | 4 C for 14 d, then 20 C for 8 d | Before cold storage plus storage days | Yes: a* (CR-400, n=15) | No | Verified (full text) |

#### XinTaiyang (Chinese cherry tomato) (1 dataset (+1 unverified), 1 lab group, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Mou W et al., PLoS One 11:e0154072 (2016)](https://doi.org/10.1371/journal.pone.0154072) | Fig 1C | Water-injected control (also ABA, NDGA arms) | 20 C, 90% RH | Every 3 d for 18 d | Photos (Fig 1A) | Yes | Verified (full text) |
| [Mou W et al., PLoS One 10:e0129598 (2015)](https://doi.org/10.1371/journal.pone.0129598) | Unverified | ABA effects on pigments | Unverified | Unverified | Pigments probable | No | Not opened |

#### Seyit F1 (cocktail tomato, Turkey) (1 dataset, 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Bahar A et al., Horticulturae 8:567 (2022)](https://doi.org/10.3390/horticulturae8070567) | Fig 2; colour Table 3 | Untreated control vs 1-MCP (625, 1250 ppb) | 20 C, 85 to 90% RH | Days 0, 7, 12, 17, 28, 39 | L, a, delta-E (CR-400); no hue | No | Verified (full text) |

#### Liberty (1 dataset (shared experiment), 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Saftner RA, Baldi BG, Plant Physiol 92:547 (1990)](https://doi.org/10.1104/pp.92.2.547) | Figures (unverified) | Liberty (with Rutgers, Pik Red) | Unverified | Immature green, mature green, ripe | None mentioned | No | Partly verified |

#### Pik Red (1 dataset (shared experiment), 1 lab group, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Saftner RA, Baldi BG, Plant Physiol 92:547 (1990)](https://doi.org/10.1104/pp.92.2.547) | Figures (unverified) | Pik Red (with Rutgers, Liberty) | Unverified | Immature green, mature green, ripe | None mentioned | No | Partly verified |

#### Sweet Grape (1 dataset, 1 lab group, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Tobaruela EC et al., Front Plant Sci 12:765897 (Fig 1F) (2021)](https://doi.org/10.3389/fpls.2021.765897) | Fig 1F | CTRL (buffer-injected) | Ripened 22 C; assay 25 C | Days after harvest | Yes: hue | Yes | Partly verified |

#### Rojito (1 dataset, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Salas-Sanjuan et al., Foods (sub-atmospheric storage) (2023)](https://doi.org/10.3390/foods12061197) | Fig 2 | Open-box untreated control | 20 +/- 2 C | Days from turning-stage harvest | Photos | Yes | Partly verified |

#### Panarea (1 dataset, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| Vichi et al., Table 1 (2024) | Table 1 | Tap-water control (plus fertiliser arms) | Not reported | Days since plant fertiliser treatment | None | Yes | Partly verified |

#### TA234 (1 dataset, 1 already integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| Velazquez-Lopez et al., Fig 3a (2020) | Fig 3a | Untreated WT, harvested at breaker | Not reported | Experimental days from breaker | None | Yes | Partly verified |

#### Altadena F1 (1 dataset; listed as integrated in notes but not found in current file)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| Goraj-Koniarska et al., Table 2 (2017) | Table 2 | Unverified | Unverified | Unverified | Unverified | Check: notes say yes, file has no Altadena rows | Not opened |

#### QianXi (Chinese cherry tomato; cultivar unverified) (1 dataset, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Lu L, Mendeley Data (1-MCP, C. laurentii) (2018)](https://doi.org/10.17632/k87vpskjkn.1) | Dataset files | Control vs 1-MCP, C. laurentii, combined | Not checked | Not checked | Not indicated | No | Not opened |

#### Huangfei (Chinese cherry tomato) (1 dataset, 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Storage-temperature study (Chinese journal)](https://bohrium.dp.tech/paper/arxiv/648fc8e1d68f896efa0ef85f) | Unverified | Storage temperatures 0 to 20 C | 0 to 20 C | Unverified | Unverified | No | Not opened |

#### Piccolo (cherry tomato) (1 dataset (ethylene unverified), 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Falagan N, Gage E, Terry LA, Tosetti R, Cranfield CERES dataset (2026)](https://doi.org/10.57996/cran.ceres-2808) | Dataset files | Air / standard CA vs graduated CA | Cold / CA storage (value unchecked) | Not checked | Lycopene; colour unknown | No | Not opened |

#### Marmande (1 dataset (ethylene unverified), 0 integrated)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Saguy I, Mannheim CH, J Food Technol 10:547 (1975)](https://doi.org/10.1111/j.1365-2621.1975.tb00061.x) | Fig 1 (lead; unverified) | Plastic films and chemical dips | 25 C | Unverified | Colour change in unwrapped fruit | No | Not opened |

#### Mutant lines (ripening mutants and CRISPR lines) (No line has 3+ independent same-background studies; spontaneous nor in AC is best (2 labs, stage snapshots))

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| [Li S et al., New Phytol 226:460 (2020)](https://doi.org/10.1111/nph.16362) | Fig 2a | RIN-CRISPR-1, -2, -3 and spontaneous rin (AC) | 25 C assay | IM, B, B+5, B+10 | a* colorimeter; carotenoids | Yes (RIN-CRISPR-1/2/3 rows) | Verified (full text) |
| [Gao Y et al., Hortic Res 5:75 (2018)](https://doi.org/10.1038/s41438-018-0111-5) | Fig 5a | nor-like1 CRISPR #1, #11 (AC) | Room temperature | MG, Br, B+3, B+6, B+9 | Carotenoids, chlorophyll | No | Verified (full text) |
| [Gao Y et al., J Exp Bot 71:3560 (2020)](https://doi.org/10.1093/jxb/eraa131) | Fig 3A | CR-NOR #11, #19; spontaneous nor; OE-NOR (AC) | Room temperature | MG, Br, B+3, B+6, B+9 | Carotenoids (Fig 3B) | No | Verified (full text) |
| [Wang R et al., Sci Rep 9:1696 (2019)](https://doi.org/10.1038/s41598-018-38170-6) | Fig 2b or 3b (notes conflict) | nor-cr1, nor-cr2 (Moneyberg); spontaneous nor (AC) | Not stated | Br, Br+5 | Photos | No | Verified (full text) |
| [Aprilyanto V et al., Plant Physiol 198:kiaf291 (2025)](https://doi.org/10.1093/plphys/kiaf291) | Fig 2A; Fig 6C | nor-cr1/2, nl1-cr1, rin-cr1, dosage series (Moneyberg); nor (AC) | Not stated | 30 dpa, MG, BR, BR+7, BR+14 | NAI/NDVI (Supp Fig S2) | Yes (nor-cr1/2, nl1-cr1/2 rows) | Verified (full text) |
| [Huang W et al., Plant Cell 34:3280 (2022)](https://doi.org/10.1093/plcell/koac146) | Fig 3B | Nr, rin, slein2-1 (Micro-Tom per integrated notes) | Unverified | Br+0, +3, +7, +10 | None | Yes (Nr, Slein2-1 rows; likely) | Partly verified |
| [Chen Y et al., Front Plant Sci 10:1054 (2019)](https://doi.org/10.3389/fpls.2019.01054) | Fig 4C | Never-ripe (NR) in Micro-Tom | Unverified | IMG, MG, Br, Br+8 | Photos | No | Verified (full text) |
| [Barry CS et al., Plant Physiol 138:267 (2005)](https://doi.org/10.1104/pp.104.057745) | Fig 2A | Green-ripe (Gr) and Never-ripe 2 (Nr-2), AC | 22 C | MG, Br, Br+3, Br+7, Br+10 | None | No | Verified (full text) |
| [Thompson AJ et al., Plant Physiol 120:383 (1999)](https://doi.org/10.1104/pp.120.2.383) | Fig 3 (unverified) | Cnr, AC | Unverified | MG, Br, Br+3, Br+7 (mentor) | Unverified | No | Not opened |
| [Li S et al., Plant Physiol 176:891 (2018)](https://doi.org/10.1104/pp.17.01449) | Supp Fig S5B-C | RIN-MC fusion lines (AC) | 25 C | Unverified | a* (CR-10) | No | Partly verified |
| [Ito Y et al., Nature Plants 3:866 (2017)](https://doi.org/10.1038/s41477-017-0041-5) | Unverified | RIN knockout (CRISPR) vs rin | Unverified | Unverified | Moderate red colour reported | No | Not opened |
| [Herner RC, Sink KC, Plant Physiol 52:38 (1973)](https://doi.org/10.1104/pp.52.1.38) | Unverified | rin | Unverified | Unverified | Unverified | No | Not opened |
| [Lanahan MB et al., Plant Cell 6:521 (1994)](https://doi.org/10.1105/tpc.6.4.521) | Unverified | Never ripe (Nr), Pearson background | Unverified | Unverified | Unverified | No | Not opened |
| [Barry CS, Giovannoni JJ, PNAS (2006)](https://doi.org/10.1073/pnas.0602319103) | Unverified | Green-ripe (Gr) | Unverified | Unverified | Unverified | No | Not opened |
| [Wang R et al., Plant Sci 294:110436 (2020)](https://doi.org/10.1016/j.plantsci.2020.110436) | Unverified | rin, nor, Cnr combinations | Unverified | Unverified | Unverified | No | Not opened |
| [Osorio S et al., Plant Physiol (2011)](https://doi.org/10.1104/pp.111.175463) | Unverified | nor, rin, Nr | Unverified | Unverified | Unverified | No | Not opened |
| [Oeller PW et al., Science (1991)](https://doi.org/10.1126/science.1925603) | Unverified | ACS2 antisense | Unverified | Unverified | Unverified | No | Not opened |
| [Nakamura N et al., Food Preservation Science 37:61 (2011)](https://doi.org/10.5891/jafps.37.61) | Unverified | PK353 (rin) and KGM011 (F1) vs Momotaro, PK331 | 25 C | Unverified | a* | No | Partly verified |
| Integrated 'Tomato Link' historical mutants (N18 to N20) | Unverified | Never Ripe, Green Flesh, Evergreen | Unverified | Unverified | None | Yes | Not opened |

#### Cultivar not yet identified / other leads (16 leads; none yet confirmed as a single-cultivar WT ethylene series)

| Study | Figure | Line / treatment | Temp | Time points | Colour | Integrated? | Verification |
|---|---|---|---|---|---|---|---|
| Integrated 'Cherry Tomato Link' (I01) | Fig 2 | MG cherry fruit, air control (no ethylene or 1-MCP) | 25 C (3 h assay) | Days after treatment | Photos matched by group/day | Yes | Not opened |
| Integrated 'Tomato Link' Fig 7 commercial cultivars (N21 to N25) | Fig 7 | Alberty, Gulpembe, Olmeca, Torry, Yukselkoy; MG fruit | Unverified | Unspecified | None | Yes | Not opened |
| ['Optimum procedures for ripening tomatoes' (12 Turkish cultivars)](https://www.researchgate.net/publication/290989126_Optimum_procedures_for_ripening_tomatoes) | Unverified | 12 cultivars, all climacteric | Unverified | Unverified | Unverified | Unknown | Not opened |
| [Zhang et al., Environ Exp Bot (supplementary red light) (2020)](https://doi.org/10.1016/j.envexpbot.2020.104044) | Unverified | Red light vs control | Unverified | Unverified | Unverified | No | Not opened |
| [Lurie S et al., Plant Physiol (reversible inhibition at high temperature)](https://pubmed.ncbi.nlm.nih.gov/12226253) | Unverified | Heated vs control fruit | High temperature then recovery | Unverified | Colour development inhibited | No | Not opened |
| [Picton S, Grierson D, Plant Cell Environ (1988)](https://scilit.com/publications/b2fdcc31feb8c49211c21e62bc1e9ea4) | Unverified | Heated ripening fruit | High temperature | Unverified | Unverified | No | Not opened |
| [Loayza et al., HortTechnology (2020)](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe) | Unverified | Ethylene exposure at 30, 35, 40 C | 30 to 40 C | Unverified | Colour development | No | Not opened |
| [Van de Poel B et al., Plant Physiol (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/) | Unverified | Ethylene + Yang cycle through postclimacteric | Unverified | Unverified | Unverified | No | Partly verified |
| [Van de Poel B et al., BMC Plant Biol (2014)](https://doi.org/10.1186/1471-2229-14-11) | Unverified | Ethylene + Yang cycle | Unverified | Unverified | Unverified | No | Partly verified |
| [Hortic Res uhae095 (dark storage at 20, 12.5, 5 C) (2024)](https://doi.org/10.1093/hr/uhae095) | Unverified | Storage temperatures then rewarming, up to Turning | 20, 12.5, 5 C | Up to Turning | Unverified | No | Partly verified |
| [Salagovic J, Mendeley greenhouse microclimate dataset (2022)](https://doi.org/10.17632/tkbkzdt5nr.2) | PlantData folder | Commercial greenhouse truss tomato | Greenhouse, preharvest | Unverified | Colour, firmness, SSC | No | Not opened |
| [Li C et al., SlNAP1 Additional file 1 (figshare) (2024)](https://doi.org/10.6084/m9.figshare.26710211) | Fig S4 | WT vs slnap1-5, slnap1-16 | Unverified | MG, Br, Br+4, Br+7 | Chlorophyll, carotenoids | No | Partly verified |
| [Kevany BM et al., Plant J 51:458 (2007)](https://doi.org/10.1111/j.1365-313X.2007.03170.x) | Unverified | Ethylene receptor degradation; ethylene-exposed immature fruit | Unverified | Unverified | Unverified | No | Not opened |
| [Gao et al., Plant J (SlNAM1) (2021)](https://doi.org/10.1111/tpj.15512) | Unverified | Unverified | Unverified | Unverified | Unverified | No | Not opened |
| [Li et al., Plant J (lncRNA1459 CRISPR) (2018)](https://doi.org/10.1111/tpj.13872) | Unverified | lncRNA1459 mutants vs WT | Unverified | Unverified | Unverified | No | Not opened |
| Recall-only classic leads (Tigchelaar 1978, Hoffman & Yang 1980, Lyons & Pratt 1964) | Unverified | rin / normal comparisons | Unverified | Unverified | Unverified | No | Not opened |
