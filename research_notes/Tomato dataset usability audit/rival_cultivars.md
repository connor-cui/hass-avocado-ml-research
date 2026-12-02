# Rival cultivars: dataset usability audit (Micro-Tom, Momotaro, Moneymaker/M82, Savior)

Audit date: 2 Dec 2026. Rubric: `00_rubric.md` (C1-C10, 0/1/2 each, max 20).
Method: full texts were read through Europe PMC full-text XML, PMC HTML and NCBI pages. Figure axes were
read by viewing the PMC figure images in the built-in browser. Nothing was saved to disk except this note.
Figure values were NOT digitised. "Unverified" means I could not read it. A "?" in a score means the item
could not be checked, and the total is given as a range.

## Summary table

Verdict key: Core = calibration-grade; Support = validation/test or one module only; Reject = do not use.
"Req" = meets the head-to-head requirement: ethylene AND colour over time, same experiment, at a known constant temperature.

| ID | Dataset | Temp | Time points | Ethylene units (as printed) | Colour | n / error | Lab cluster | Total | Verdict | Req |
|---|---|---|---|---|---|---|---|---|---|---|
| MT1 | Mitalo 2023 Fig 1C-D, 20 C non-treated (INTEGRATED) | 20 C storage = assay | 0, 7, 14, 21, 28 d after MG harvest | nl g-1 h-1 | CIELAB a* only (CR-10) | eth n=10 SE; a* n=6 SE | Tsukuba (Ezura) | 17 | Core | Yes |
| MT1b | Mitalo 2023 Fig 1C-D, 5 C 14 d then 20 C, non-treated | 5 C then 20 C (step) | 0, 7, 14 d at 5 C; then 1, 7, 14, 21 d at 20 C | nl g-1 h-1 | a* only | as MT1 | Tsukuba, same experiment as MT1 | 15 | Core by arithmetic, downgraded to Support (chilling-injured fruit; same experiment) | No (temperature not constant) |
| MT2 | Tobaruela 2021 Fig 6A-B, CTRL (3rd Micro-Tom experiment) | 22 C ripening; ethylene assay 1 h at 25 C | daily, 0-21 DAH (Br at 8, red at 19 DAH) | nL C2H4 Kg-1 h-1 (magnitude doubtful, see below) | hue angle, HunterLab ColorQuest XE | n=3, SD | USP (Purgatto/Freschi) | 16 | Core | Yes |
| MT3a | Cruz 2018, WT, dark | 25 +/- 1 C | MG (2 d after harvest), Bk, Bk1, Bk3, Bk6, Bk12 | nmol g-1 DW h-1 | hue from CIELAB (CR-400) | >=3 bio reps, SE | USP (Freschi) | 16 | Support (fails C2 gate: stage days, not days after harvest) | Yes (weak time axis) |
| MT3b | Cruz 2018, WT, continuous light | 25 +/- 1 C | as MT3a | as MT3a | as MT3a | as MT3a | USP, same experiment as MT3a | 13 | Support | Same experiment as MT3a |
| MT4 | Su 2015 Fig 2A + Fig 8, buffer control | 26 C | 6, 48, 96, ~192 h | printed "umoles.g-1.h-1" (implausible) | hue from CIELAB (CR-400) | n=3 eth / n=6 hue; LSD bars | Toulouse (Chervin) | 14 | Support | Yes (weak) |
| MT5 | Hao 2015 Fig 7B (+ Fig 10A hue) | "room temperature", no value | daily 1-19 d after MG harvest | nL/g*h | hue, but on a separate Br-harvested batch, Br to Br+41 | eth >=10 fruit SD; hue 20 fruit | Toulouse (Bouzayen/Zouine) | 15 | Core by arithmetic, but fails the temperature requirement | No |
| MT6 | Bianchetti 2017 Fig 1a, 1d | on-vine, growth chamber 27/22 C | ~16 points, 8-64 DPA (IG1 to Bk21) | nmol h-1 gDW-1 | hue angle (CR-400) | 4 x >=5 fruit, SE | USP (Freschi) | 14 | Support | No (on-vine) |
| MT7 | Feng 2023 Fig 3b + Supp Fig S1 | greenhouse 23-25 C; assay 20 +/- 1 C | MG, B, B+3, B+6, B+9, B+12 | unverified (supplement zip not opened) | hue angle (instrument not stated) | 3 reps, SD | Tianjin (Feng) | 13-15 | Support | No (on-vine harvests) |
| MT8 | Huang 2022 Fig 3B | greenhouse 25/20 C; assay temp not stated | Br+0, +1, +3, +5, +7, +10 | nl/h/g | none (photos; carotenoids at Br+10) | n=12, SD | Guo lab (SUSTech/China) | 14 | Support (ethylene only) | No |
| MT9 | Mueller 2013 (Funct Plant Biol) | 4, 15, 20 C for 7 d, then 2 d at 20 C (abstract) | unverified | unverified | unverified | unverified | Rosario (Lara) | - | Not opened | Unknown |
| MO1 | Nakamura 2010 (Food Preserv Sci 36:67) | 25 C | individual-fruit time courses (interval unverified) | unverified | "pericarp color" (metric unverified) + firmness | unverified | Chiba/NARO (Shiina) | provisional 11-17 | Unscored (PDF not readable here) | Probably yes |
| MO2 | Nakamura 2011 (37:61), Momotaro arm | 25 C | unverified | unverified | a* | unverified | Chiba/NARO, same lab as MO1 | provisional 10-16 | Unscored | Probably yes |
| MO3 | Suga 2014 (40:279) | 15, 20, 25 C | unverified | cumulative ethylene (rate unverified) | a*/b* and a* | unverified | Chiba/NARO | provisional 10-16 | Unscored | Probably yes |
| MO4 | Ciptaningtyas 2020 (J Food Eng 278:109945) | 15 and 25 C (same 5 fruit); 12, 15, 20 C (114 fruit) | unverified | unverified | CIE a* | quintuplet / triplet | Chiba/NARO | - | Not opened (paywall + captcha) | Probably yes |
| MO5 | Nakatsuka 1998 Fig 2 | ethylene measured at 22 C | IM, MG, T, P, R, FR stages only | unverified (axis not checked) | none (visual staging) | n=3, SE | Okayama (Inaba/Kubo) | 6-7 | Reject | No |
| MM1 | Alba 2000 Fig 3B, Moneymaker | 23 C | ~every 12 h, 0-144 h only | uL L-1 kg-1 h-1 | none (lycopene endpoint; Fig 2 is UC-82B) | n=16, SE | Georgia (Pratt) | 13 | Support (ethylene only, rise only) | No |
| M82-1 | Breitel 2016 Fig 5C, WT | "room temperature", no value | 3-13 and 16 days post-harvest (12 points) | "C2H2 ul X kg-1 hr-1" (C2H4 meant) | none (visual) | SE; n not stated | Weizmann (Aharoni) | 12 | Reject (C1 = 0: WT cultivar not named) | No |
| SV1 | Nguyen 2023 Fig 1, winter crop | field-grown (18-24 C monthly means); assay 18 C; RR+6/+12 stored 18 C | IMG, MG, BR, TRN, ORG, LR, RR, RR+6, RR+12 | nmol kg-1 s-1 | hue angle (CM-2500d), Supp Fig 1 | n=5 pools of 4 fruit, SE | KU Leuven / VNUA | 15-16 | Support (stage axis; field temperature) | No |
| SV2 | Nguyen 2023 Fig 1, summer crop | field (21-32 C) | as SV1 | as SV1 | as SV1 | as SV1 | same lab and protocol as SV1 | 13-14 | Support | No |
| SV3 | KU Leuven RDR doi 10.48804/CRRW03 | not stated in README | stage-to-day transform; validation Day 0 = MG | ethylene column not named in README | none named in README | - | same as SV1/SV2 | - | Reject as an independent ethylene+colour set (calibration Exp 1-2 = SV1/SV2) | No |

### Head-to-head (independent lab groups, by cultivar)

| Cultivar | Core datasets (distinct labs) | Support datasets (distinct labs) | Labs meeting "ethylene + colour over time, known constant T" | Beats AC? |
|---|---|---|---|---|
| **Ailsa Craig (PLACEHOLDER from `ailsa_craig.md`, not re-audited here)** | earlier note names Saladie 2007 (20 C, daily, a*) as the clear one | Lu 2001 (25 C, colour index on other fruit), Cigliano 2022 (colour index, stage series), Li S 2018 (colour, unverified), Gamrasni 2020 (20 C, visual colour only), Yokotani 2009 (integrated, 24 C, colour unverified) | 1 confirmed + 2-3 probable, from Cornell (Rose), Nottingham, CNR Italy, CAU China | reference |
| **Micro-Tom** | 2 labs: Tsukuba (MT1), USP (MT2). MT5 Toulouse is Core by arithmetic only | Toulouse (MT4), USP (MT3a/b, MT6), Tianjin (MT7), Guo lab (MT8) | **3 labs**: Tsukuba (MT1, a*, 20 C), USP (MT2 hue 22 C; MT3a hue 25 C), Toulouse (MT4 hue 26 C, weak) | Possibly ties or beats AC (see below) |
| **Momotaro** | 0 confirmed (none could be read) | 0 confirmed | at most **1 lab** (Chiba/NARO); the only other lab (Okayama, MO5) is rejected | No |
| **Moneymaker / M82** | 0 | 1 (Alba 2000, Moneymaker, ethylene only) | **0** (no instrumental colour in either) | No |
| **Savior** | 0 | 1 lab (KU Leuven/VNUA: SV1, SV2) | **0** (on-vine field temperature; only RR+6/RR+12 at 18 C) | No |

## Why (short)
- **Micro-Tom is the only rival that can reach 3.** Three different lab groups have ethylene plus colour on the same experiment at a stated constant temperature: Tsukuba (Mitalo, 20 C, a* only), USP (Tobaruela Fig 6, 22 C, hue; Cruz, 25 C, hue) and Toulouse (Su 2015, 26 C, hue).
  - Only two of those labs give Core datasets. The Toulouse one (Su) is weak: 4 time points, a buffer-injected control, LSD bars and an implausible printed unit.
  - Two of the three Micro-Tom anchors are already integrated (Mitalo 20 C; Tobaruela Fig 1C, the same lab as Fig 6B). Micro-Tom therefore adds about one new Core curve (Tobaruela Fig 6B) and one new Support lab (Toulouse, via Su). It does not add three new independent sets.
  - Micro-Tom carries the dwarf (d, brassinosteroid) mutation. Its fruit size is closer to a cherry tomato than AC is, but its ripening timing is cultivar-specific.
- **Momotaro** has a near-ideal design (individual fruit, 15-25 C, ethylene rate + a*). But every usable paper is from one Chiba/NARO group, and none could be read here. It cannot provide 3 independent labs.
- **Moneymaker/M82** have no instrumental colour in their best time courses. Alba 2000 covers only the rise (0-144 h). This corrects the earlier note, which said about 16 d.
- **Savior** is one lab, field-grown, with a stage axis. The RDR set reuses the same two seasons.
- **Verdict:** none of Momotaro, Moneymaker/M82 or Savior beats AC. Micro-Tom matches or beats AC only if the parallel AC audit confirms fewer than 2 Core AC datasets from distinct labs. The earlier notes suggest AC has 1 clear dataset (Saladie) plus 2-3 probable ones. On this evidence Micro-Tom is a genuine co-contender, not a clear winner. The decision should wait for the AC audit.

---

## Per-dataset evidence

### Micro-Tom

**MT1. Mitalo OW et al. 2023, Front Plant Sci 14:1227349, doi 10.3389/fpls.2023.1227349 (PMC10416649). Fig 1C-D, 20 C non-treated. ALREADY INTEGRATED.**
- Methods quote: "'Micro-Tom' (TOMJPF00001) ... harvested at the mature green stage ... two groups of 50 fruits ... at 20°C; the first group were treated ... with 2 µLL-1 1-MCP ... the second group were a non-treated control."
- Ethylene: "Individual fruits were incubated at the respective storage temperatures for 1 h", GC-FID, "mean of 10 replicate fruits". The axis reads "Ethylene production (nl g-1 h-1)", plotted against "Storage duration (d)" at 0, 7, 14, 21 and 28 d for the non-treated fruit (1-MCP fruit to 35 d). The rise is at 7 d, the peak at 14 d and the decline at 21-28 d.
- Colour: "Hunter lab parameter a* ... mean of six replicate fruits" (CR-10). The legend calls it the "CIELAB color parameter a*". There is no hue angle.
- **2024 correction (doi 10.3389/fpls.2024.1421564, PMC11095123):** it fixes only an author's name ("Seung Wong Kang" to "Seung Won Kang") and "does not change the scientific conclusions". No data changed.
- Scores: C1 2 (untreated WT); C2 2; C3 1 (5 points); C4 2; C5 2 (20 C storage = assay); C6 1 (a* only); C7 2 (nl g-1 h-1 = uL kg-1 h-1); C8 2; C9 1; C10 2. **Total 17, Core.** The paper also says "Three separate storage trials were carried out" but does not say which trial is plotted.

**MT1b. Mitalo 2023, 5 C then 20 C non-treated series.**
- Plotted as "Storage (d)" 0, 7, 14 at 5 C, then "Post-cold storage (d at 20°C)" 1, 7, 14, 21. The rise is at +7 d, the peak at +14 d and the decline at +21 d.
- Text: "The rewarmed fruits, however, failed to ripen normally, developed pitted surfaces and showed decay symptoms."
- Scores: C1 2, C2 2, C3 2, C4 2, C5 1 (stated step, not constant), C6 1, C7 2, C8 2, C9 1, C10 0 (same experiment and harvest as MT1). **Total 15.** The rubric would give Core, but I recommend **Support, temperature-response test only**: the fruit were chilling-injured, which violates the model's normal-ripening assumption, and the temperature is stepped.

**MT2. Tobaruela EC et al. 2021, Front Plant Sci 12:765897, doi 10.3389/fpls.2021.765897 (PMC8702562). Fig 6A-B CTRL, the third Micro-Tom experiment. NOT YET INTEGRATED (Fig 1C is).**
- Text: "A third experiment was performed with Micro-Tom fruits ... The peel color shift and ethylene emission were analyzed daily (Figures 6A,B) ... the CTRL fruits took on average 5 more days to reach the red stage (19 DAH) ... The breaker stage was identified on the 8th DAH in CTRL fruits."
- Conditions: "fruits were left to ripen spontaneously in a 323 L chamber at 22°C, for a 16-h-day/8-h-night cycle at 80% relative humidity". Ethylene: "Five fruits from each group were individually placed in airtight glass containers and left at 25°C. After 1 h ...", GC-FID.
- Control: the Methods say both "CTRL (without treatment)" and "Fruits from the ETHY and CTRL groups were injected with a buffer solution only". The CTRL fruit were therefore buffer-injected.
- Axes: the x-axis is "DAYS AFTER HARVEST", 0-21, with daily points. Ethylene is printed as "(nL C2H4.Kg-1.h-1)" on a 0-90 scale; hue is printed as "°HUE" on a 20-120 scale. Colour: HunterLab ColorQuest XE, hue "as described by Fabi et al. (2007)", at least five measurements. Error: "standard deviation of three replicates (n = 3)".
- **Unit flag:** a peak of roughly 50-75 nL kg-1 h-1 equals about 0.05-0.075 uL kg-1 h-1. That is about 100 times below Mitalo (about 8 nl g-1 h-1) and Hao (about 5.5 nL g-1 h-1) for the same cultivar. The printed unit may be wrong (for example, uL kg-1 h-1 was meant). The integrated Fig 1C uses the same method, so **check its unit and scale in the workbook too**. Do not convert silently.
- Scores: C1 1 (buffer-injected control); C2 2; C3 2; C4 2 (low until about 6 d, peak about 12-14 d, decline to 21 d); C5 1 (storage 22 C, assay 25 C); C6 2; C7 2 as printed (with the magnitude flag); C8 2; C9 1; C10 1 (same paper and lab as integrated Fig 1C, but a separate experiment). **Total 16, Core.**

**MT3a / MT3b. Cruz AB et al. 2018, Front Plant Sci 9:1370, doi 10.3389/fpls.2018.01370 (PMC6153336). Fig 2A hue, Fig 3A ethylene.**
- Methods: "Fruits at mature green (MG) stage were harvested about 30 days after anthesis ... transferred to continuous white light or maintained under absolute darkness ... growth chamber maintained at 25 ± 1°C ... continuously flushed with ethylene-free, humidified air". Sampled at "MG (... 2 days after harvesting), Bk ... Bk1, Bk3, Bk6, and Bk12". "Fruits at distinct treatments achieved each ripening stage at a different number of days of treatment." Day-after-harvest is therefore not given for Bk onward.
- Ethylene: "Intact tomato fruits (typically 4 individuals) were enclosed in a sealed transparent tube for 1 h under specific experimental conditions", GC-FID. The axis reads "Ethylene emission (nmol g-1 DW h-1)", read from a low-resolution figure. It is a bar chart by stage. The peak is at Bk to Bk1 in the dark.
- Colour: CR-400, D65, L*a*b*, "hue = tan-1(b*/a*) if a > 0 and 180 + tan-1(b*/a*) if a < 0". This is CIELAB hue, not the model's HSV hue.
- Error: "means (±SE) of at least three biological replicates". Sampling: "Four biological samples composed of at least five fruits each".
- MT3a (dark) scores: C1 2, C2 1, C3 2, C4 2, C5 2, C6 2, C7 1 (dry weight basis), C8 2, C9 1, C10 1 (USP cluster). **Total 16, but C2 = 1 fails the Core gate, so Support.**
- MT3b (light): C1 1 (light treatment), C10 0 (same experiment as MT3a), otherwise as MT3a. **Total 14, Support.**

**MT4. Su L et al. 2015, BMC Plant Biol 15:114, doi 10.1186/s12870-015-0495-4 (PMC4424491). Fig 2A hue, Fig 8 ethylene.**
- Methods: "harvested at the mature green stage and injected with a buffer solution ... Controls were treated with buffer only. After the treatment, fruits were incubated in a culture room at 26°C, under 16 h light/8 h dark". Colour and ethylene were "measured after 6 h, 48 h, 96 h and some fruit were kept up to 8 days".
- Fig 8 axis: "Ethylene (µmoles.g-1.h-1)" against "Time after treatments (hours)", with 4 points: about 6, 48, 96 and 192 h. The control rises to about 96 h, then falls slightly.
- **Unit flag:** umol g-1 h-1 would be about 10^5 uL kg-1 h-1, which is impossible for tomato. The printed unit is almost certainly wrong.
- Colour: CR400 L*a*b*, hue from atan(b*/a*); n = 6, LSD bars. Ethylene: n = 3, "error bars are LSD at the 0.05 level".
- Scores: C1 1, C2 2, C3 1, C4 2, C5 2, C6 2, C7 1 (unit needs an assumption), C8 1 (n given, but LSD rather than SE/SD), C9 1, C10 1 (Toulouse cluster). **Total 14, Support.**

**MT5. Hao Y et al. 2015, PLoS Genet 11:e1005649, doi 10.1371/journal.pgen.1005649 (PMC4696797). Fig 7B ethylene; Fig 10A hue.**
- Fig 7B legend: "fruits picked at MG stage and left on the bench. Ethylene was measured at different days post mature green stage. Values represent means of at least 10 individual fruits. Vertical bars represent SD."
- Axes: x is "days", 1-19 daily; y is "nL/g*h". The WT rises from day 3, peaks at day 5 and declines to a basal level by about day 15.
- Method: "incubated in opened 125-ml jars for 3 hours ... sealed and incubated at room temperature for 2 hours ... normalized for fruit weight." No temperature value is given. The plants were grown at 25/20 C.
- Hue: "Twenty fruits ... harvested at the Br stage ... kept at room temperature and were measured day by day until fruits got fully red". Fig 10A runs from Br to Br+41. This is a **different batch with a different time origin** from Fig 7B. Fig 7A (stage-harvested, MG to Br+9, daily) is a second ethylene series.
- Scores: C1 2, C2 2, C3 2, C4 2, C5 0, C6 1, C7 2, C8 2, C9 1, C10 1. **Total 15 (Core by arithmetic), but it fails the head-to-head requirement because the temperature is unstated.** It is the best ethylene-only Micro-Tom climacteric shape (19 daily points).

**MT6. Bianchetti RE et al. 2017, Sci Rep 7:7822, doi 10.1038/s41598-017-08448-2 (PMC5552807). Fig 1a hue, 1d ethylene.**
- Growth: "air temperature of 27 °C day/22 °C night". IG1-IG5 at "5, 8, 10, 15 and 22 days after anthesis", MG at about 30 dpa, Bk at about 34 dpa, then Bk1-Bk21. Ethylene was measured on "intact tomato fruits detached and enclosed ... incubated for 60 minutes under specific experimental conditions" immediately after harvest.
- Axes: x is "Days post anthesis (dpa)"; ethylene is "nmol h-1 gDW-1"; colour is "Fruit Color - Hue angle (°)". Error: "mean ± SE". The off-vine light/dark ripening is in Supp Fig 2 (not opened; reported as colour timing).
- Scores: C1 2, C2 1, C3 2, C4 2, C5 0 (on-vine), C6 2, C7 1 (dry weight), C8 2, C9 1, C10 1. **Total 14, Support** (on-vine module test only).

**MT7. Feng Y et al. 2023, Hortic Res 10:uhad019, doi 10.1093/hr/uhad019 (PMC10076210).**
- Methods: "grown in a greenhouse at 23 to 25°C ... Fruits ... gathered at various stages of ripeness (MG, B, B + 3, B + 6, B + 9, and B + 12)". Ethylene: "exposed fruit to air at 20 ± 1°C for three h ... sealed them at 20 ± 1°C for three h ... Three parallel experiments". Results: "The ethylene peak of WT fruits appeared at the B + 3 stage ... (Supplementary Fig. S1)".
- Fig 3b is hue angle (n = 3, SD); the colour instrument is not named in the text read.
- The supplement is a single zip (web_material_uhad019.zip). I did not open it (no downloads), so the ethylene axis, units and points are unverified.
- Scores: C1 2, C2 1, C3 2, C4 1 (peak stated; decline unverified), C5 1, C6 2, C7 ?, C8 2, C9 0 (ethylene not opened), C10 2. **Total 13 + C7 (13-15), Support.**

**MT8. Huang W et al. 2022, Plant Cell 34:3280, doi 10.1093/plcell/koac146 (PMC9421474; not in Europe PMC full text, read on PMC).**
- Methods: "cv. MT is used as WT ... obtained from Professor Mondher Bouzayen's laboratory" (seed only, so the fruit are independent). Grown in a greenhouse at "25°C day: 20°C night". Fruit were harvested at stages. Ethylene: "ETD-300 laser-based photo-acoustic spectrophotometer". The assay temperature is not stated.
- Fig 3B axis: "Ethylene production (nl/h/g)" at Br+0, +1, +3, +5, +7 and +10. Peak at Br+3. "Error bars indicate sd (n = 12)". Colour: photos only; carotenoids only at Br+10.
- Scores: C1 2, C2 1, C3 2, C4 2, C5 0, C6 0, C7 2, C8 2, C9 1, C10 2. **Total 14, Support (ethylene only).**

**MT9. Mueller GL, Budde CO, Lauxmann MA, Triassi A, Andreo CS, Drincovich MF, Lara MV 2013, Funct Plant Biol 40(5):449, doi 10.1071/FP12272.**
- Only the abstract was read (via Crossref and Europe PMC): "Micro-Tom tomatoes stored at 20°C ... compared with those stored at 15°C or 4°C ... for 7 days ... Ethylene evolution was similar in fruits kept at 15°C and 20°C."
- **Not opened.** doi.org and the connectsci.au full text returned 403, the INTA repository handle returned an empty page, a CONICET repository search found nothing, and there is no PMC copy. It is not scored. It is the only multi-temperature Micro-Tom postharvest set, so request it via library access.

### Momotaro

The J-STAGE PDF links force a file download, so the built-in browser refused them. I did not save them to disk. Only the English J-STAGE abstract pages were read. Figure axes, n and error are therefore **unverified** for MO1-MO3. The abstract pages list "Figures (0)", so there are no HTML figures.

**MO1. Nakamura N, Xu B, Thammawong M, Ito H, Kitagawa M, Inakuma T, Ito Y, Shiina T 2010, Food Preserv Sci 36(2):67-74, doi 10.5891/jafps.36.67.**
- Abstract: "The time courses of the changes in CO2 output rate, cumulative CO2 output, ethylene production rate, cumulative ethylene production, pericarp color and firmness of individual tomatoes harvested at the mature green stage were determined during storage at 25℃."
- Scores from the abstract: C1 2, C2 2, C3 ?, C4 ? (the abstract says colour coincides with "the period of high ethylene production"), C5 2, C6 ? (metric not given), C7 ?, C8 ?, C9 1 (free J-STAGE PDF, not read here), C10 2. **Provisional 9 + unknowns (about 11-17), unscored.**

**MO2. Nakamura N et al. 2011, Food Preserv Sci 37(2):61-67, doi 10.5891/jafps.37.61.**
- Abstract: "the CO2 output rate, C2H4 production rate, and pericarp color (a* value) of four tomato varieties (Momotaro, PK331, PK353 and KGM011) were investigated during the storage of tomato at 25°C."
- Momotaro arm: C1 2, C2 2, C5 2, C6 1 (a*), C10 1 (same lab and design as MO1; possibly shared fruit). **Provisional, unscored.**

**MO3. Suga et al. 2014, Food Preserv Sci 40(6):279-283, doi 10.5891/jafps.40.279.**
- Abstract: "changes in pericarp color and cumulative ethylene production of mature green tomato fruits (cv. Momotaro) during postharvest ripening at different storage temperatures (15, 20, and 25oC)". Colour is a*/b* and a*.
- The ethylene variable named is cumulative production. Whether rates are plotted is unverified, which matters for C7. **Provisional, unscored.**

**MO4. Ciptaningtyas D, Kagoshima W, Iida R, Umehara H, Johkan M, Nakamura N, Orikasa T, Thammawong M, Shiina T 2020, J Food Eng 278:109945, doi 10.1016/j.jfoodeng.2020.109945.**
- Europe PMC abstract: "the same quintuplet samples were stored at 15 and 25 °C ... 114 tomatoes were stored at 12, 15, and 20 °C, and different triplet samples were used every time." The colour is CIE a*, modelled as a sigmoid of cumulative ethylene.
- Cultivar: Sci Rep 2022 (PMC9114344) describes "the same study" as using "mature-green stage harvested tomatoes (Momotaro York)".
- **Not opened.** ScienceDirect served a CAPTCHA, which I did not attempt. Not scored.

**MO5. Nakatsuka A et al. 1998, Plant Physiol 118:1295, doi 10.1104/pp.118.4.1295 (PMC34745; OUP returned 403; read on the PMC HTML).**
- Methods: "Greenhouse-grown ... cv Momotaro fruit were harvested from a commercial farm at the following stages: immature green ..., mature green ..., turning ..., pink ..., red ..., and full ripe ... Ethylene production by the fruit was measured at 22°C." Stages were defined visually by colour coverage.
- Fig 2: ethylene by stage (IM, MG, T, P, R, FR) plus MCP-treated fruit; "Vertical bars are the se of three replications". The axis unit was not checked.
- Scores: C1 2, C2 0, C3 2, C4 2, C5 1, C6 0, C7 ?, C8 2, C9 1, C10 2. **About 12 + C7 on arithmetic, but C2 = 0 and C6 = 0 make it a stage-only check. Reject for the time-course model** (keep it as a qualitative System 1 to System 2 check).

### Moneymaker / M82

**MM1. Alba R, Cordonnier-Pratt MM, Pratt LH 2000, Plant Physiol 123:363, doi 10.1104/pp.123.1.363 (PMC59010). Fig 3B (MoneyMaker).**
- Methods: "fruits were allowed to develop synchronously for 39 d (cv MoneyMaker) ... harvested ... treated with far-red light for 30 min ... ripened in the absence of light and exogenous ethylene (23°C, 100% relative humidity)". The Fig 3 legend says 80% RH (a conflict). "individual fruits into sealed mason jars (0.946 L) for 1 h ... collected approximately every 12 h".
- **Correction to the earlier note:** Fig 3B's x-axis is "Running Time (h)", 0-144 h only, about 10-12 points. The curve is still rising at 144 h. The note's "about 16 d" is the ripening duration from the Methods, not the plotted window. There is no peak and no decline.
- Units printed: "C2H4 Production (µL·L-1·kg-1·h-1)". Converting needs the jar free volume (0.946 L minus fruit volume). Error: "se bars ... (n = 16)". All three arms had daily mock or real light pulses. Colour: none for MoneyMaker (Fig 2 lycopene is UC-82B).
- Scores: C1 1, C2 2, C3 2, C4 0, C5 2, C6 0, C7 1, C8 2, C9 1, C10 2. **Total 13, Support (ethylene onset only).**

**M82-1. Breitel DA et al. 2016, PLoS Genet 12:e1005903, doi 10.1371/journal.pgen.1005903 (PMC4784954). Fig 5C.**
- Legend: "Ethylene emission was measured from WT and ARF2-OX fruit harvested at the MG stage, every 1-3 days for 16 days ... Error bars represent SE." The WT cultivar is **not named** in the legend or the ethylene Methods. ARF2-OX lines were "transformed to tomato plants, cv. M82", so M82 is an inference only.
- Method: "kept ... in 250 ml flasks at room temperature, flasks were sealed for 4 hours ... C2H4 = [ethylene (ppm) X free volume (ml)] / [fruit weight (g) X 4 (hours)]". Greenhouse 24/18 C.
- Axis: "C2H2 ul X kg-1 hr-1" (a typo for C2H4) against "Days post harvest (dph)" at 3-13 and 16 d. WT breaker is at 9 dph and the peak at 10 dph, with a decline to 16 dph. Colour: none.
- Scores: C1 0 (cultivar unconfirmed), C2 2, C3 2, C4 2, C5 0, C6 0, C7 2, C8 1, C9 1, C10 2. **Total 12, Reject on the C1 gate.** If the authors confirm M82, it becomes 14, Support (ethylene only).

### Savior

**SV1 / SV2. Nguyen TMV, Hertog MLATM, Van de Poel B, Tran DT, Nicolai B 2023, Front Plant Sci 14:1195020, doi 10.3389/fpls.2023.1195020 (PMC10348052).**
- Methods: "grown in Bac Ninh, Vietnam from mid-November 2018 to March 2019 (winter), and from mid-February to June 2020 (summer) ... harvested at the immature green (IMG), mature green (MG), breaker (BR), turning (TRN), orange (ORG), light red (LR) and red ripe (RR) stages ... Harvested red ripe tomatoes were stored at 18°C and 80% RH and sampled after 6 d (RR + 6) or 12 d (RR + 12)".
- Ethylene: "ethylene production rate (nmol kg-1 s-1) ... a pool of four fruit was incubated in an airtight container for 2 h at 18°C". Fig 1 shows SE with n = 5. Colour: "hue angle was measured using a Minolta CM 2500d" (Supp Fig 1, not opened).
- Data: "The data presented in the study are included in the supplementary material". The supplement is DataSheet_1.docx, DataSheet_2.docx and Table_1.xlsx; their contents were not opened.
- Peaks: winter peaks at TRN and returns to basal by RR+12; summer peaks at RR and "remained relatively high".
- SV1 (winter) scores: C1 2, C2 1 (a stage-to-day transform exists per the RDR README, "Supplementary table 1"), C3 2, C4 2, C5 0 (field-grown on-vine stages), C6 2, C7 2 (1 nmol kg-1 s-1 is about 81-88 uL kg-1 h-1, depending on the gas temperature assumed), C8 2, C9 1 (numeric supplement unverified), C10 2. **Total 16, but C2 = 1 fails the Core gate, so Support.**
- SV2 (summer): C4 1 (no decline) and C10 1 (same lab and protocol). **Total 14, Support.**

**SV3. KU Leuven RDR, doi 10.48804/CRRW03.** I read the metadata API and README.txt as text; the xlsx was not downloaded.
- README: "Calibration_data ... Exp 1 and 2 refer to winter and summer seasons ... Time (d) refers to the maturity stages transformed into continuous time scale. Day 0 stands for IMG stage." It lists "measured concentrations of intermediates, the enzyme activity of ACOs and ACSs, and protein abundance". It does **not** list ethylene production rate or hue.
- README: "Validation_data ... Exp 1, 2, 3 refer to control, 1-MCP, and ethylene experiments in winter season; Exp 4, 5, 6 ... summer ... Day 0 stands for MG stage." This is a postharvest MG-start design. Its temperature, cultivar and source paper are not given in the README.
- Licence CC-BY-SA-4.0; files: Database_kinetic modeling_RDR.xlsx (63,996 bytes) and README.txt.
- **Verdict:** the calibration part is the same experiment as SV1/SV2 (C10 = 0). Ethylene and colour columns are not confirmed, so it is **Reject as an ethylene + colour dataset**. The validation control (MG start) is a lead worth one look at the xlsx headers, but only if the user downloads the file.

## Corrections to earlier notes (`Tomato cultivar ethylene datasets/`)
1. `moneymaker_m82.md`: Alba 2000 Fig 3B covers 0-144 h (rise only), not about 16 d.
2. `micro_tom.md` D6b: Hao Fig 7B units are nL/g*h, with daily days 1-19. The hue (Fig 10A) is a separate Br-harvested batch.
3. `micro_tom.md` D4: Cruz units are nmol g-1 DW h-1 (dry weight). The x-axis is stage (Bk-relative), not days after harvest.
4. `micro_tom.md` D5: Su Fig 8 prints "umoles.g-1.h-1" (implausible), with 4 time points only.
5. `micro_tom.md` D1: Mitalo units are nl g-1 h-1. The 2024 correction is an author-name fix only.
6. `micro_tom.md` D2b: Tobaruela Fig 6 is daily, 0-21 DAH, printed nL C2H4 Kg-1 h-1. The magnitude is about 100 times below the other Micro-Tom sets, so check the integrated Fig 1C scaling.
7. `micro_tom.md` D11: Huang Fig 3B has 6 points (Br+0, +1, +3, +5, +7, +10), units nl/h/g, measured with an ETD-300 photoacoustic sensor. WT seed came from the Bouzayen lab.
8. `moneymaker_m82.md` K2: Breitel Fig 5C units are "ul kg-1 hr-1" at days 3-16 post-harvest. The WT cultivar is not named in the legend.
9. `rutgers_classic.md` / `open_repositories.md`: the RDR README confirms that the calibration data are the same winter/summer experiments as Nguyen 2023. Ethylene rate and hue are not listed in its contents.
10. `momotaro_asian.md` M1: Nakatsuka is stage-only, measured at 22 C, SE of 3 replications, with no instrumental colour.

## Notes for the rubric's "also note" items
- Harvest maturity at start: MG for MT1, MT2, MT3, MT4, MT5 (7B), MM1 and M82-1. Breaker for MT5's hue batch. Stage-harvested on-vine for MT6, MT7, MT8, MO5, SV1 and SV2.
- 1-MCP, ethylene or propylene on the control: none on the controls listed. MM1 has light pulses; MT2 and MT4 are buffer-injected.
- Mass per fruit: not given in any text read.
- Duplicates with `Ethylene_Integrated_536_With_Hue.xlsx`: MT1 (Mitalo 20 C) and Tobaruela Fig 1C are integrated. MT2 (Fig 6) is not, and MT1b is not.
- Colour spaces: all hue values here are CIELAB/Hunter hue angles (atan2(b*, a*)), and Mitalo and the Momotaro papers give a* or a*/b*. None are on the model's OpenCV/HSV hue scale. Do not pool them with the user's HSV hue without a separate observation model.

## Gaps
- Not opened: Mueller 2013 (403), Ciptaningtyas 2020 (CAPTCHA), the Momotaro J-STAGE PDFs (forced download), the Feng 2023 supplement zip, the Nguyen 2023 Table_1.xlsx and the CRRW03 xlsx.
- AC figures in the head-to-head are placeholders from `ailsa_craig.md` and must be replaced with the parallel AC audit's scores.
- Figure axes were read from PMC's low-resolution images. Recheck units on the publisher's high-resolution figures before digitising.
