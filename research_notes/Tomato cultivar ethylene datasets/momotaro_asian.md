# Fruit ethylene datasets for Momotaro and other East Asian commercial tomato cultivars

Scope: published datasets with measured fruit ethylene production for cv. Momotaro (all variants) and East Asian commercial cultivars. The target use is train/test/validation data for a Gwanpua-style Michaelis-Menten ethylene-and-colour model. Status labels: VERIFIED = confirmed on the publisher page, J-STAGE, Crossref or Europe PMC full text in this session. UNVERIFIED = seen only in a search-engine summary, or only claimed by the mentor's list. NOT OPENED = full text paywalled, or only available as a scanned or Japanese PDF that I could not read. I did not invent any figure numbers or values. Where a field is blank or says "unverified", I could not see it.

Method note: the Japanese PDFs (J-STAGE Food Preservation Science, the Hokkaido bulletin) and the 1998 Plant Physiology scan were downloaded, but they are image or CID-font PDFs, so I could not extract their text. Their figure numbers, units, n and error types are therefore still open. The mentor or Connor can read them directly; all of them are free to download.

## Key Question 1: Per-cultivar list of ethylene datasets (authors, year, journal, DOI, figure/table, units, temperature, timepoints, on-vine vs postharvest, n/error, colour)

### Takeaway
The strongest Momotaro resources come from one Chiba/NARO group (Nakamura, Shiina, Orikasa, Ciptaningtyas, Thammawong). They measured individual-fruit ethylene rate, cumulative ethylene and pericarp colour (a*, a*/b*) on mature-green Momotaro at 12-25 C, and some studies also measured firmness. That is a near-ideal structure for a Gwanpua-type model, but the numbers are figure-only, Japanese-language or paywalled. Outside Momotaro, the only well-documented East Asian datasets with ethylene + colour are Unicon (Korea, 10 C, CO2), Defunis/Dafnis (Korea, CO2 + cold) and XinTaiyang (China, already integrated). For Jinpeng, Dafen, Zuiken, Reiyo, Myoko and Chika I found no ethylene dataset at all.

### Cited Findings

#### List A: Momotaro (Momotaro, Momotaro York, Supermomotaro; House Momotaro / Momotaro 8: none found)

| # | Paper | DOI / URL | Cultivar and material | Temp. and design | Ethylene variable / figure / units | Timepoints | Colour / firmness | n / error | Access | Verification |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Nakatsuka A, Murachi S, Okunishi H, Shiomi S, Nakano R, Kubo Y, Inaba A (1998) *Plant Physiol* 118(4):1295-1305 | 10.1104/pp.118.4.1295; PMC34745 | cv. Momotaro, greenhouse fruit from a commercial farm, harvested at several stages | Developmental/ripening stage series (on-vine harvest, then measured postharvest), plus 1-MCP and propylene treatments | Ethylene production by stage, plus time courses after 1-MCP/propylene; **figure numbers and units unverified** | Mentor: IG, MG, turning, pink, red, fully ripe. A search summary said ethylene was measured at 22 C, with 1-MCP applied at the turning and pink stages (**unverified**) | Stages defined by colour (method unverified); no instrumental colour confirmed | Unverified | Free full text (PMC); my automated fetch hit a captcha and the UNC mirror PDF is a scan | Citation, authors and cultivar VERIFIED |
| M1b | Nakatsuka A, Shiomi S, Kubo Y, Inaba A (1997) *Plant Cell Physiol* 38(10):1103-1110 | 10.1093/oxfordjournals.pcp.a029094 | **Cultivar unverified** (same Okayama lab; the 1998 paper cites it for its 1-MCP methods) | Fruit ripened from the turning stage; 1-MCP | Ethylene production, ACC, ACS/ACO activity rising with ripening (abstract) | Turning to pink to red | Red colour development is described (method unverified) | Unverified | Paywalled, NOT OPENED | Citation VERIFIED (Europe PMC); cultivar UNVERIFIED |
| M2 | Nakamura N, Xu B, Thammawong M, Ito H, Kitagawa M, Inakuma T, Ito Y, Shiina T (2010) *Food Preservation Science* 36(2):67-74 (Japanese) | 10.5891/jafps.36.67 | cv. Momotaro, mature green, **individual fruit** | 25 C, postharvest | Ethylene production rate, cumulative ethylene, CO2 output rate and cumulative CO2; figure numbers and units unverified | Continuous monitoring during ripening (interval unverified) | Pericarp colour (metric unverified, probably a*) plus **firmness**; colour and firmness correlated with cumulative ethylene | Unverified | Free PDF on J-STAGE (Japanese, figure-only); NOT OPENED in readable form | Title, authors, DOI and design VERIFIED |
| M3 | Nakamura N, Thammawong M, Kinbara J, Ito H, Kitagawa M, Inakuma T, Ito Y, Kitazawa H, Ishikawa Y, Kasumi T, Shiina T (2011) *Food Preservation Science* 37(2):61-67 | 10.5891/jafps.37.61 | Momotaro and PK331 (normal), PK353 (*rin*), KGM011 (F1 of PK331 x PK353); mature green | 25 C, postharvest | C2H4 production rate and cumulative C2H4; CO2 output | Unverified | **a\*** value; sigmoid model of a* vs cumulative ethylene, R² = 0.97 across the three non-rin varieties | Unverified | Free on J-STAGE, NOT OPENED | VERIFIED (J-STAGE abstract) |
| M4 | Suga ?, Koide ?, Orikasa T, Nakamura N, Shiina T (2014) *Food Preservation Science* 40(6):279-283 | 10.5891/jafps.40.279 | cv. Momotaro, mature green | **15, 20 and 25 C**, postharvest | Cumulative ethylene production (and presumably rate); figure numbers and units unverified | Fruit sampled when a*/b* reached -0.5, 0, 0.5 and 1.5, plus time courses | **a\*/b\*, a\***, hardness, Brix, ascorbic acid, lycopene. Storage temperature changed the colour-vs-cumulative-ethylene relationship but not the colour-vs-a* relationship | Unverified | Free on J-STAGE (PDF 549 KB), NOT OPENED | Title, DOI, cultivar, temperatures and variables VERIFIED; first names of authors unverified |
| M5 | Mathooko FM, Kubo Y, Inaba A, Nakamura R (1995) *Postharvest Biol Technol* 5:221-233 | 10.1016/0925-5214(94)00029-R | **Momotaro per mentor, unverified** | Mentor: 25 C; CO2-enriched atmospheres and DACP (diazocyclopentadiene) | Ethylene production plus ACC/ACS/ACO (inferred from the title and the lab's companion work; unverified) | Unverified | Unverified | Unverified | Elsevier paywall, NOT OPENED | Citation VERIFIED (Crossref); content UNVERIFIED |
| M6 | Ciptaningtyas D, Kagoshima W, Iida R, Umehara H, Johkan M, Nakamura N, Orikasa T, Thammawong M, Shiina T (2020) *J Food Eng* 278:109945 | 10.1016/j.jfoodeng.2020.109945 | Mature green; the Sci Rep 2022 follow-up says this study observed **Momotaro York** | Several storage temperatures. Search snippets: "quintuplet" samples at 15 and 25 C, and another set at 12, 15 and 20 C (**unverified**) | Individual-fruit ethylene rate and cumulative ethylene; **CIE a\*** modelled as a sigmoid of cumulative ethylene | Unverified | **CIE a\*** | n = 5 per temperature (snippet, unverified) | Paywalled, NOT OPENED | Citation and authors VERIFIED (Crossref); design partly VERIFIED via Sci Rep 2022 ref. 11 |
| M7 | Ciptaningtyas D, Kagoshima W, Iida R, Umehara H, Johkan M, Nakamura N, et al. (2021) *Acta Hortic* 1311:83-90 | 10.17660/ActaHortic.2021.1311.11 | Mature green (cultivar unverified) | 5, 15 and 25 C. At 5 C there was no ethylene burst and no reddening | Cumulative ethylene vs a* | Unverified | a*. Fit at 15/25 C: R² 0.982/0.989, RMSE 1.889/1.485 (search snippet of the ISHS abstract) | Unverified | ISHS paywall, NOT OPENED | Citation VERIFIED (Crossref); numbers UNVERIFIED |
| M8 | Choi ST, Bae RN (2007) *Korean J Hortic Sci Technol* 25(1):6-11 | DOI not listed; [AGRIS](https://agris.fao.org/search/zh/records/64724abf53aa8c8963056419) | **'Supermomotaro'** (Korea) | 1-MCP at 250, 500 and 1,000 ppb for 4 h, then 20 C and 90% RH | Ethylene evolution rose sharply after 2 d in all groups, lower in 1-MCP fruit; respiration was also suppressed | Unverified | Unverified | Unverified | Korean journal, NOT OPENED | VERIFIED (AGRIS abstract) |
| M9 | Unknown authors, Hokkaido Univ. bulletin vol. 70(1):19-27 | [HUSCAP PDF](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/13159/70(1)_p19-27.pdf) | Momotaro (search summary) | Modified atmosphere at 15 and 20 C. A search summary said C2H4 production was lower at low O2 / high CO2 | Unverified | Unverified | Unverified | Unverified | Free scanned PDF; not machine-readable, NOT OPENED | Everything except the URL is UNVERIFIED |
| M10 | Kubo Y, Hirata O, Inaba A, Nakamura R (1996) *J Jpn Soc Hortic Sci* 65(2):403-408 | 10.2503/jjshs.65.403 | Tomato, **cultivar not stated on the abstract page** (same Okayama lab as M5) | 0-60% CO2 at 25 C; 60% CO2 at 5-25 C | Ethylene production and O2 uptake measured with an automated microcomputer system | Unverified | None reported | Unverified | J-STAGE, NOT OPENED | Citation VERIFIED; cultivar UNVERIFIED |
| M11 | Kubo Y, Sakota K, Inaba A, Nakamura R (1996) *J Jpn Soc Hortic Sci* 65(2):409-415 | DOI not shown on AGRIS | Tomato and peach (cultivar not on the abstract page) | 60% CO2, then back to air | Tomato ethylene fell to about half its initial rate under 60% CO2 and recovered in air | Unverified | None | Unverified | NOT OPENED | VERIFIED (AGRIS abstract); cultivar UNVERIFIED |

Checked and excluded for Momotaro:
- Ciptaningtyas D et al. (2022) *Sci Rep* 12:8241, doi 10.1038/s41598-022-12219-z (PMC9114344, CC BY). Colour only: CIE a* of Miracle, Rei-getsu and Momotaro York at 12, 15, 20, 25 and 30 C, n = 5. In the full text I found no ethylene methods or data. Ethylene is mentioned only in the introduction, where the authors say it is hard to measure. PMC lists no supplement. Useful as a colour-only companion to M6/M7, but it fails the ethylene requirement. — [Europe PMC full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML)
- Ciptaningtyas et al. (2021) *Acta Hortic* 1312:455-462, doi 10.17660/ActaHortic.2021.1312.65. Ripening-pattern curve built from a*; probably colour only (UNVERIFIED). — [Crossref](https://api.crossref.org/works/10.17660/actahortic.2021.1312.65)
- Yokota Y et al. (2019) *Food Sci Nutr* 7:773-778, doi 10.1002/fsn3.923. Momotaro at the breaker stage, 25 C, 8 d in pouches. Ethylene appears only in the discussion; no ethylene production data found. Exclude. — [Europe PMC PMC6392880](https://europepmc.org/article/PMC/PMC6392880)
- Yokotani N et al. (2009) *J Exp Bot* 60:3433, PMC2724697. Okayama lab, but the cultivar is **Ailsa Craig**, not Momotaro. Belongs in the Ailsa Craig list.

#### List B: Unicon (Korean cherry tomato)

| # | Paper | DOI | Design | Ethylene | Colour | n / error | Access |
|---|---|---|---|---|---|---|---|
| U1 (lead already listed) | Taye AM, Tilahun S, Park DS, Seo MH, Jeong CS (2017) *Hortic Sci Technol* 35(3):300-313 | 10.12972/kjhst.20170033 | 'Unicon' at pink and red stages; air (control), 3% or 5% continuous CO2; **10 C**, 85 ± 5% RH, up to 15 d | **Fig. 3C-D** ethylene production rate (axis label read as "·kg-1·hr-1", probably µL; prefix unverified). Days 0, 1, 3, 5, 7, 9, 11, 13, 15. 5% CO2 lowered ethylene | **Fig. 2A-B** Hunter a* (n = 9, ±SE); firmness in Fig. 1; lycopene in Fig. 5 | Ethylene n = 3, mean ± SE | Free PDF on KoreaScience, figure-only. VERIFIED from PDF text |
| U2 | Taye AM et al. (2019) *Horticulturae* (MDPI): 1-MCP at 0.035 and 0.1 µL/L on cherry tomato 'Unicorn' (probably a typo for Unicon) | DOI unverified ([DOAJ record](https://doaj.org/article/972a24ae1b334243b74574c837d90888) returned 403) | Same Kangwon lab | Ethylene measurement UNVERIFIED | Colour reported (snippet) | Unverified | Open access (MDPI), NOT OPENED |

#### List C: Defunis / Dafnis (commercial cultivar in Korea; European-bred, so East Asian only as a production cultivar)

| # | Paper | DOI | Design | Ethylene | Colour | n / error | Access |
|---|---|---|---|---|---|---|---|
| D1 | Park M-H, Kim S-J, Lee J-S, Hong Y-P, Chae S-H, Ku K-M (2021) *Foods* 10(4):744 | 10.3390/foods10040744 (PMC8065853) | 'Defunis', harvested between mature green and breaker (Jungyeum, Korea). 30% or 60% CO2 for 3 h, then 4 C for 14 d, then 20 C for 8 d | **Fig. 1B** ethylene production, with an "Initial" inset for before cold storage; units not extracted | **Fig. 2B** a* (Minolta CR-400; n = 15, ±SE); firmness measured | Ethylene mean ± SE of 3 replicates | Open access, figure-only. Data availability: "Not applicable". VERIFIED from full text |

#### List D: XinTaiyang (Chinese cherry tomato, *var. cerasiforme*)

| # | Paper | DOI | Design | Ethylene | Colour | n / error | Access |
|---|---|---|---|---|---|---|---|
| X1 (**already integrated**) | Mou W, Li D, Bu J, Jiang Y, Khan ZU, Luo Z, Mao L, Ying T (2016) *PLoS One* 11:e0154072 | 10.1371/journal.pone.0154072 (PMC4839774) | Mature green from Transfar greenhouses (Zhejiang), June 2014. ABA, NDGA or control, plus an ABA+1-MCP group; **20 C**, 90% RH, 18 d | Fig 1C. Ten fruit sealed in a 2 L jar for 2 h, GC-FID, **µL kg FW-1 h-1**, sampled every 3 d | Fig 1A shows photographs; instrumental colour not checked | 3 replicates, SE | Open access, figure-only. VERIFIED |
| X2 | Mou W, Li D, Luo Z, Mao L, Ying T (2015) *PLoS One* 10:e0129598 | 10.1371/journal.pone.0129598 (PMC4460000) | XinTaiyang, ABA effects on pigments (transcriptomic) | **UNVERIFIED** whether ethylene was measured. X1 calls it "our previous study" | Pigments/colour probable | Unverified | Open access, NOT OPENED |
| X3 | Gao J et al. (2024) *Foods* 13:1147 | 10.3390/foods13081147 (PMC11049243) | Feruloyl glyceride vs *Penicillium expansum* rot. Matched a "Xintaiyang" full-text search | UNVERIFIED | Unverified | Unverified | Open access, NOT OPENED |

#### List E: other Chinese cherry cultivars found incidentally (leads only)
- **QianXi** (Chinese cherry tomato): an open Mendeley Data dataset measured ethylene production in 1-MCP- and yeast-antagonist-treated fruit. Contents and citation UNVERIFIED. — [Mendeley Data k87vpskjkn](https://data.mendeley.com/datasets/k87vpskjkn)
- **Huangfei** (Chinese cherry tomato): a storage-temperature study (Chinese journal) reported ethylene release and respiration that were higher at 16-20 C than at lower temperatures, and recommended 0-8 C. Citation, figures and units UNVERIFIED. — [Bohrium record](https://bohrium.dp.tech/paper/arxiv/648fc8e1d68f896efa0ef85f)

#### List F: Jinpeng, Dafen, Zuiken, Reiyo, Myoko, Chika: no ethylene dataset found
- Europe PMC full-text searches for each name returned no tomato ethylene papers. "Jinpeng" and "Dafen" hits were unrelated (wheat, citrus harvesting). "Zuiken" and "Chika" hits had no ethylene relevance. — [Europe PMC REST search](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=jinpeng%20tomato&format=json)
- In Crossref, "Reiyo" appears only in non-ethylene work: a ToCV yield paper (*Jpn J Phytopathol* 88:250, 2022) and a grafting/root study (*Am J Plant Sci* 6:2640, 2015). — [Crossref query](https://api.crossref.org/works?query.bibliographic=Reiyo%20tomato%20ethylene)
- Rei-getsu (a Japanese cultivar) appears only in the colour-only Sci Rep 2022 paper. — [PMC9114344](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML)

### Inferences
- M2, M3, M4 and M6 (and M7) are the best fit for a Gwanpua-type model. Each has mature-green Momotaro tracked fruit by fruit, with ethylene rate, cumulative ethylene and an instrumental colour value (a* or a*/b*), and M2 and M4 also report firmness. M4 and M6 cover 12-25 C, which would let temperature (Arrhenius) terms be tested rather than assumed.
- Their colour unit is a* or a*/b* from a colorimeter. That is not the HSV hue in degrees used in Connor's current dataset, so a conversion or a separate observation model would be needed. They must not be pooled with HSV hue directly.
- M1 and M1b give stage snapshots plus 1-MCP and propylene feedback experiments. They are suited to qualitative checks of the system-1 to system-2 switch, not to fitting a time course.
- The Unicon (U1) and Defunis (D1) data are cold-storage and CO2 studies (4-10 C). They test the low-temperature corner of the model and need a CO2-inhibition assumption for the treated arms. Only the air controls are a clean dataset.

### Gaps
- Figure numbers, ethylene units (nL g-1 h-1 vs µL kg-1 h-1), n and error type are still unverified for M1-M7, M9 and M10. The J-STAGE PDFs are free but in Japanese or scanned, so they need manual reading or OCR.
- Mathooko et al. 1995 (M5): the cultivar (Momotaro), the 25 C temperature and the figure contents come only from the mentor's list. Crossref has no abstract, and the paper is paywalled.
- Ciptaningtyas 2020 (M6): the temperature sets (15/25 C, 12/15/20 C) and n = 5 are from search snippets, not the paper itself.
- No House Momotaro or Momotaro 8 ethylene study was found. No Chinese-language (CNKI) source could be searched from here, so Jinpeng, Dafen and other Chinese cultivars may have Chinese-only studies that I could not reach.

## Key Question 2: Data accessibility (open repository, numeric table, or figure-only)

### Takeaway
No Momotaro or East Asian ethylene dataset I found sits in an open numeric repository, apart from the unverified QianXi Mendeley dataset. Everything else is figure-only and would need digitising. The open-access, English figure-only sources are Unicon (U1), Defunis (D1) and XinTaiyang (X1). The Japanese J-STAGE papers are free to download, but they are Japanese and figure-only.

### Cited Findings
- Sci Rep 2022 (colour only) has a CC BY licence and PMC lists "has-supplement: no", so even its a* values are figure-only. — [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML)
- D1 (Park et al. 2021, *Foods*) gives its data availability statement as "Not applicable". — [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8065853/fullTextXML)
- U1 (Unicon) is a free PDF on KoreaScience. Ethylene, colour and firmness appear only in figures (Figs. 1-3), as means ± SE. — [KoreaScience PDF](https://koreascience.kr/article/JAKO201719554996824.pdf)
- M2, M3 and M4 are free J-STAGE PDFs; the PDF link for M4 is 549 KB. — [J-STAGE M2](https://www.jstage.jst.go.jp/article/jafps/36/2/36_67/_article/-char/en); [J-STAGE M3](https://www.jstage.jst.go.jp/article/jafps/37/2/37_61/_article/-char/en); [J-STAGE M4](https://www.jstage.jst.go.jp/article/jafps/40/6/40_279/_article/-char/en)
- M1 is free in PMC (PMC34745), but the copy I could reach is a scanned PDF. — [Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%2210.1104/pp.118.4.1295%22&format=json&resultType=core)
- M5, M6 and M7 are paywalled (Elsevier, Elsevier, ISHS). — [Crossref M5](https://api.crossref.org/works/10.1016/0925-5214(94)00029-R); [Crossref M6](https://api.crossref.org/works/10.1016/j.jfoodeng.2020.109945)
- The QianXi ethylene dataset is on Mendeley Data (open), but its contents are UNVERIFIED. — [Mendeley Data](https://data.mendeley.com/datasets/k87vpskjkn)

### Inferences
- In practice, every Momotaro time course must be digitised from figures. The individual-fruit plots in M2 and M6 make digitising slower but more informative, because they show biological variation rather than only means.
- Writing to the corresponding authors (Shiina, Chiba Univ.; Ciptaningtyas, Univ. Padjadjaran; emails are on the Sci Rep 2022 paper) is the realistic way to get numeric individual-fruit Momotaro data.

### Gaps
- I did not check whether the *Horticulturae* 2019 Unicon paper (U2) or Mou et al. 2015 (X2) have supplementary numeric tables.

## Key Question 3: Independence (reuse of the same experiment)

### Takeaway
Most Momotaro data come from two labs: Okayama (Inaba/Kubo/Nakamura R.) and Chiba/NARO (Shiina/Nakamura N./Ciptaningtyas). Within each lab, papers share apparatus and possibly fruit lots, and at least one pair (M6 journal paper and M7 Acta Hort paper) very likely reports the same experiment. They should count as at most about five independent Momotaro experiments, not eleven.

### Cited Findings
- M6 (*J Food Eng* 2020) and M7 (*Acta Hortic* 2021) share the same first six authors and the same topic (a* vs cumulative ethylene at several storage temperatures). — [Crossref listing](https://api.crossref.org/works?query.bibliographic=Development%20of%20a%20prediction%20model%20for%20the%20pericarp%20CIE%20a*%20value)
- Sci Rep 2022 says its Momotaro York observations come from "the same study" as ref. 11 (= M6), and it reuses that group's earlier sigmoid-model work. — [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML)
- M2 and M3 share Nakamura N., Thammawong, Ito H., Kitagawa, Inakuma, Ito Y. and Shiina, and both use mature-green Momotaro at 25 C. M3 adds the PK lines. — [J-STAGE M2](https://www.jstage.jst.go.jp/article/jafps/36/2/36_67/_article/-char/en); [J-STAGE M3](https://www.jstage.jst.go.jp/article/jafps/37/2/37_61/_article/-char/en)
- M1 cites M1b (Nakatsuka et al. 1997) for its 1-MCP methods; both papers come from Inaba's Okayama lab. — [Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%2210.1104/pp.118.4.1295%22&format=json&resultType=core)
- M5, M10 and M11 all come from Okayama University (Kubo, Inaba, Nakamura R.) and study CO2 effects on tomato ethylene. — [J-STAGE M10](https://www.jstage.jst.go.jp/article/jjshs1925/65/2/65_2_403/_article/-char/en); [AGRIS M11](https://agris.fao.org/search/en/records/64722a6777fd37171a733918)
- X1 calls X2 "our previous study"; both use the same Zhejiang University group and the same cultivar. — [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4839774/fullTextXML)
- U1 and U2 both come from Jeong's Kangwon National University lab. — [KoreaScience PDF](https://koreascience.kr/article/JAKO201719554996824.pdf)

### Inferences
- Suggested independence groups for train/test splitting:
  - (a) Chiba 25 C single-temperature: M2, then M3 (possible shared Momotaro fruit, flag).
  - (b) Chiba multi-temperature: M4 is a separate experiment (15/20/25 C, different first author); M6 = M7 count as one experiment.
  - (c) Okayama stage/feedback: M1 (possibly overlapping M1b).
  - (d) Okayama CO2: M5 (M10 and M11 have the cultivar unconfirmed).
  - (e) Korea Supermomotaro 1-MCP: M8.
  - (f) Hokkaido MA: M9.
- A defensible design holds out a whole lab group, for example training on Chiba (a, b) and testing on M8 or M1. Splitting fruit within one paper is not a valid test.

### Gaps
- Without the full texts I could not confirm whether M2/M3, or M4/M6, reused the same harvest lots or the same individual-fruit traces.
