# Own tomato ethylene experiment and temperature / maturity effects

Scope note (6 Dec 2026): researched with web search and page fetches only. Nothing was purchased, requested, downloaded or sent. Several key pages (UC Davis produce-facts pages, DOAJ, ucanr PDFs) refused automated fetches (HTTP 403/404); where a number came only from a search-result snippet rather than a fetched page, that is stated. No price was found in any source consulted, so no prices are given.

## (A1) Which ethylene measurement methods can resolve tomato's 0.1-30 uL/kg/h range?

### Takeaway
Gas chromatography with FID (closed-jar headspace) and laser photoacoustic detectors are the defensible research methods; a handheld Felix F-950 (0.1 ppm resolution, 0.15-0.5 ppm lower detection limit depending on document revision) can resolve the climacteric rise and peak of tomato if jar size and incubation time are chosen correctly, but not the pre-climacteric 0.1 uL/kg/h baseline in short incubations. Low-cost MOS/electrochemical sensors are cross-sensitive to other fruit volatiles and are not yet defensible for absolute rates.

### Cited Findings
**Gas chromatography (GC-FID)**
- GC ethylene detection limits are generally cited at 10-100 nL/L (ppb), with response times of 200-1000 s per sample (citing Cristescu et al.) — [Gwanpua et al. 2018, Plant Methods 14:105](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- A banana ripening protocol specifies a GC with flame ionisation detector, a 2-3 L jar with a sampling septum, and a climate room held at 25 +/- 0.5 C — [Fruits (CIRAD) protocol](https://revues.cirad.fr/index.php/fruits/article/download/36020/34798/38063)

**Laser photoacoustic (e.g. Sensor Sense ETD-300)**
- ETD-300 measures real-time ethylene down to 0.3 nL/L (about 300 ppt); about 1 nL/L per Cristescu et al.; the authors treat 5 nL/L as the practical lower limit of meaningful readings; response time about 5 s — [Gwanpua et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- CO2 interferes (CO2 scrubber needed) and water vapour can damage the laser sensor (desiccant needed); linearity is limited to 0-5 uL/L; described as "more expensive than other ethylene detection systems" (no price given) — [Gwanpua et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- Note: this ETD-300 methods paper is by the same Gwanpua and East (Massey University) group as the avocado ODE the project transfers — [Gwanpua et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- Research photoacoustic set-ups report detection limits of about 6 pL/L (ppt) in continuous flow-through mode — [Radboud University thesis](https://core.ac.uk/download/16118141.pdf); a NOAA page lists a Sensor Sense instrument at 70-200 pptv with 4-20 s response — [NOAA CSL](https://csl.noaa.gov/groups/csl7/instruments/vocs/lpas.html)
- A quantum cascade laser system reached 50 ppb C2H4 and detected ethylene released from apples — [Scientific Reports 2021](https://www.nature.com/articles/s41598-021-00254-1)

**Handheld electrochemical analysers (Felix F-950; also sold through CID)**
- F-950 ethylene range 0-200 ppm, resolution 0.1 ppm; lower detection limit given as 0.5 ppm in current datasheet/distributor material and a 2015 manual, but 0.15 ppm or 0.2 ppm in older Felix literature; accuracy about +/-5% relative, with an absolute term such as +/-0.2 ppm (continuous mode) or +/-0.15 ppm (trigger mode) — [Felix F-950 datasheet (GasDetectorsUSA)](https://www.gasdetectorsusa.com/gdusa/download/Felix_F-950_Datasheet.pdf); [F-950 user manual](https://www.gasdetectorsusa.com/GDUSA/download/Felix_F-950_UserManual.pdf); [CID F-950 brochure](https://cid-inc.com/static/media/uploads/brochures/f950_print.pdf); [CID comparison chart](https://cid-inc.com/static/media/uploads/specdocs/f950-comparisonchart.pdf). Search-summary reading; the PDFs themselves were not opened in this session.
- Electrochemical ethylene sensors respond to other gases (e.g. ethanol, acetaldehyde, hexane) and are therefore prone to cross-sensitivity — [summary of laser/electrochemical comparison, search result](https://pmc.ncbi.nlm.nih.gov/articles/PMC8032784)

**Low-cost research sensors (microcontroller-based)**
- A 2016 Sensors paper built a low-cost portable system from a smart electrochemical sensor, microcontroller and micropump: sensitivity 0.3907 V/ppm, theoretical detection limit 0.413 ppm, range 0-10 ppm; tested on apples, pears and kiwifruit at concentrations under 0.8 ppm (not tomato) — [Sensors 16(4):501, doi:10.3390/s16040501](https://www.mdpi.com/1424-8220/16/4/501)
- TOMATO-NOSE pairs electrochemical sensors with commercial metal-oxide (MOX) sensors and was tested on tomatoes at different ripeness stages and Botrytis-infected fruit (classification, not calibrated ethylene rates) — [PubMed 37763924](https://pubmed.ncbi.nlm.nih.gov/37763924/); design paper notes about 40 of over 400 tomato volatiles are present above 1 ppb — [Micromachines, PMC10537342](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10537342/)
- A PtO2-decorated SnO2 ethylene sensor operating at 270 C reached a 60 ppb detection limit and tracked ripening/spoilage of several produce items — [New J. Chem. 2024](https://pubs.rsc.org/en/content/articlelanding/2024/nj/d4nj01578a)
- MOX ethylene sensors are described as promising for agriculture because of low cost and high sensitivity, but cross-sensitivity/selectivity is a known challenge — [Chemosensors 2024 review (DOAJ)](https://doaj.org/article/2ef3cdfad1f84d7e8cc717ca84638362); [Sensor Review 2024 review, doi:10.1108/sr-09-2023-0401](https://doi.org/10.1108/sr-09-2023-0401)
- Low-cost MOS e-noses classified fruit as unripe/ripe/over-ripe with at least 95% average accuracy — [J. Agric. Eng. 2022 (DOAJ)](https://doaj.org/article/fe46da3910804e318ecaa5958e7ac67d); an IoT MQ-series array was described as affordable for mango ripening — [arXiv 2512.08753](https://arxiv.org/html/2512.08753v1)
- MIT-linked sensor work detected ethylene down to 0.5 ppm and noted that ripening-relevant concentrations are usually 0.1-1 ppm — [MIT News 2012](https://news.mit.edu/index%2Ephp/2012/fruit-spoilage-sensor-0430)

**Expected tomato magnitudes (what the instrument must resolve)**
- Ripening tomatoes can exceed 20 uL/kg/h — [UF/IFAS HOS5085C fruit-vegetable notes](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2022_lectures/Notes-2%20per%20page%20-%20Fruit%20Vegetables.pdf)
- UC Davis tomato page (seen only as a search snippet; page returned 403): ethylene production 1.2-1.5 uL/kg/h at 10 C and 4.3-4.9 uL/kg/h at 20 C (stage not shown in snippet); respiration of mature-green fruit about 6-9 mL CO2/kg/h at 10 C and 14-20 at 20 C — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181)

### Inferences
- Order of preference for a defensible independent dataset: (1) GC-FID or photoacoustic via a university partner; (2) a Felix-type calibrated handheld analyser with a closed-jar protocol (borrowed or loaned); (3) a DIY MOS/electrochemical rig only as a secondary, explicitly uncalibrated signal (e.g. relative timing of the climacteric rise), cross-checked against a calibrated instrument or certified ethylene standard gas.
- Felix lower detection limit (0.15-0.5 ppm) means the jar must accumulate to at least ~1 ppm for reasonable precision. Worked example (arithmetic only): 150 g cherry tomatoes in a 1 L jar (~0.85 L free volume) at 1 uL/kg/h gives 0.15 x 1 / 0.85 = ~0.18 ppm after 1 h (not measurable), ~0.5 ppm after 3 h; at 10 uL/kg/h it gives ~1.8 ppm after 1 h (measurable); at 30 uL/kg/h ~5.3 ppm. So a handheld can resolve the climacteric peak but not the pre-climacteric baseline unless incubation is lengthened or fruit mass/volume ratio increased.
- Low-cost MOS (e.g. MQ-series) sensors respond broadly to reducing gases and alcohols; tomato emits hundreds of volatiles, so a MOS reading in a tomato jar cannot be interpreted as ethylene in uL/kg/h without a selective reference.

### Gaps
- No price for any instrument (Felix F-950, ETD-300, GC) or for low-cost sensors was found in a source; vendor quotes would be needed (not requested per constraints).
- No source found for CID, Bioconservacion or ICA56 handheld specifications, or for NDIR ethylene detection limits.
- No peer-reviewed 2018-2026 paper was found that combines an Arduino with a MOS sensor to produce calibrated tomato ethylene rates.
- Felix detection-limit numbers came from search summaries of the PDFs, not direct reading; check the manual for the specific unit revision.

## (A2) Standard closed-jar (static headspace) protocol and rate calculation

### Takeaway
Seal a weighed fruit sample in an airtight jar with a septum for a short, pre-calculated time, sample the headspace before and after, and convert concentration change to uL/kg/h using free headspace volume, fruit mass and time. Jar size and time are chosen so the accumulated concentration exceeds the instrument detection limit while CO2 stays below about 0.5-1%.

### Cited Findings
- Most fruit fit in jars of at least 500 mL; worked examples use 520 mL and 1000 mL jars; five ripe strawberries (~60 mL) in a 500 mL jar reach detectable levels in under 1 h — [Gwanpua et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- Minimum residence time t_res = C_limit x V_F / (m x phi), where V_F is free gas volume, m fruit mass (kg), phi production rate; rate = ethylene amount accumulated / (time x mass); use a CO2 scrubber or limit time if CO2 would exceed 0.5% — [Gwanpua et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)
- Banana protocol: 2-3 L jar for a ~200 g fruit; 1-2 h intervals to track ripening dynamics, 24 h interval for cumulative production; zero (blank) measurement before and after each reading because baseline drifts; expected 2-50 uL/kg/h in early banana ripening — [Fruits (CIRAD) protocol](https://revues.cirad.fr/index.php/fruits/article/download/36020/34798/38063)
- Rate from two headspace readings corrected with the ideal gas law, measuring jar pressure before sampling — [Bio-protocol e4636 (2023)](https://bio-protocol.org/e4636); [PMC3142538 method](https://pmc.ncbi.nlm.nih.gov/articles/PMC3142538)
- Any sealed vessel that does not absorb or emit hydrocarbons can be used — [Plant Methods 7:17](https://plantmethods.biomedcentral.com/track/pdf/10.1186/1746-4811-7-17)
- CO2 above 1% retards ethylene's ripening action in tomato — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181) (search snippet)

### Inferences
- Practical formula (consistent with the cited ones): rate (uL C2H4 kg-1 h-1) = [C_end - C_start] (uL/L = ppm) x V_free (L) / [m (kg) x t (h)], with V_free = jar volume - fruit volume (fruit volume ~ mass/density, density near 1 g/mL; or measure by water displacement). Optionally correct to standard temperature/pressure.
- CO2 check: mature-green tomatoes at 20 C respire 14-20 mL CO2/kg/h, so 150 g in 0.85 L free volume adds ~0.25-0.35% CO2 per hour; keep sealed time to about 1-3 h, then ventilate the fruit in air at the controlled temperature between measurements.
- Replicates: the project's own primary tomato source reports three repeats with SE (AGENTS.md); a reasonable design is >=3 independent jars per treatment (each jar a pooled sample of several cherry tomatoes), plus one empty-jar blank per session, measured daily (or every 12 h around the climacteric) for 14-20 days.
- Record jar temperature with a logger inside the incubator/room; this gives the "known temperature" the external test papers lacked.

### Gaps
- No tomato-specific closed-jar standard (jar size, time, replicates) was found; the details above are transferred from banana/strawberry/general protocols.
- No source on typical replicate numbers across tomato postharvest papers was located in this session.

## (A3) Partnering with a university or extension lab; school GC; student precedents

### Takeaway
No formal high-school-to-postharvest-lab programme was found; the realistic routes are a direct teacher-mediated request to a land-grant university horticulture/postharvest group (TGRC also supplies seed for "educational projects"), or a university-style banana-jar GC project as a model. Classroom-level projects (Science Buddies) observe ripening qualitatively and do not measure ethylene.

### Cited Findings
- University of Maine (2000): students and faculty tracked ethylene from bananas in sealed jars analysed by gas chromatography, as a pilot for a ripeness sensor (college-level) — [ScienceDaily 2000](https://www.sciencedaily.com/releases/2000/01/000126153757.htm)
- Science Buddies ethylene projects use proxies (iodine starch test, sealed-bag ripening, on/off-plant ripening with tomatoes suggested) rather than gas measurement — [Science Buddies PlantBio_p021](https://www.sciencebuddies.org/science-fair-projects/project-ideas/PlantBio_p021/plant-biology/fruit-ripening); [PlantBio_p009](https://www.sciencebuddies.org/mentoring/project_ideas/PlantBio_p009.shtml)
- University ethylene-sensor start-ups/research groups exist in the US (e.g. NC State biosensor; Penn I-Corps Strella Biotechnology) — [NC State](https://research.ncsu.edu/new-biosensor-could-be-key-to-timing-fruit-ripening/); [Penn PCI](https://pci.upenn.edu/i-corps-graduate-strella-biotechnology-featured-in-washington-post-story/)
- UC Davis Postharvest Technology Center and UF/IFAS (HOS 5085C postharvest course) are active US postharvest teaching groups whose materials are cited throughout — [UC Davis Postharvest](https://postharvest.ucdavis.edu/node/8181); [UF/IFAS HOS5085C](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2024_lectures/06%20Ethylene%20&%20Fruit%20Ripening/06_Ethylene_&_Fruit_Ripening_2024-2.pdf)

### Inferences
- A school chemistry GC is usually a thermal-conductivity (TCD) teaching unit; TCD sensitivity is far poorer than FID's ppb range, so it is unlikely to resolve headspace ethylene at 1-10 ppm reliably. (Not verified for any specific school instrument; check the detector type.)
- The strongest ask to a university lab is narrow: "run N headspace syringe samples per day on your GC-FID or loan a calibrated handheld analyser for 3 weeks", with the student preparing fruit, jars and temperature logs. Any contact must go through the user (and probably a teacher); none was made.

### Gaps
- No documented US high-school project that produced calibrated tomato ethylene rates was found.
- No extension-service programme offering ethylene measurement to the public was found.

## (A4) Ailsa Craig seed in the US, growing time, or store-bought cherry tomato

### Takeaway
Ailsa Craig is easy to buy from UK retailers but no US retailer appeared in searches; the TGRC (UC Davis) distributes accessions free under a Material Transfer Agreement for research and educational projects, and USDA GRIN lists an Ailsa Craig accession (PI 286251). Growing from seed takes roughly 55-70 days to maturity after transplanting per one secondary source (UK retailers quote 16-18 weeks), so store-bought cherry tomatoes are the fast option but would be a different, documented cultivar/cluster.

### Cited Findings
- TGRC seed request form: Material Transfer Agreement required; materials provided free of charge to support research, breeding and/or educational projects; commercial use needs a separate licence — [TGRC seed request form](https://tgrc.ucdavis.edu/form/seedrequest)
- TGRC tries to keep listed accessions in supply, but some stocks may be too low to distribute — [TGC stock list](https://tgc.ifas.ufl.edu/vol56/html/vol56stock.htm)
- USDA GRIN record for Ailsa Craig (PI 286251) describes indeterminate, vigorous, early-maturing plants with small fruit; seen on the GRIN test site, which warns not to order from it — [GRIN test-site record](https://npgstest.ars-grin.gov/gringlobal/accessiondetail?id=1214882)
- Ailsa Craig maturity listed as 55-70 days — [Wikipedia](https://en.wikipedia.org/wiki/Ailsa_Craig_tomato); UK retailer gives 16-18 weeks — [Suttons](https://suttons.co.uk/vegetable-seeds/popular-seeds/tomato-seeds-ailsa-craig_MH-1400); UK retailers include [Thompson & Morgan](https://www.thompson-morgan.com/p/tomato-ailsa-craig-seeds/283TM), [Kings Seeds](https://www.kingsseeds.com/14801-tomato-seed-ailsa-craig), [Plant World Seeds](https://www.plant-world-seeds.com/products/tomato-ailsa-craig-seeds)
- Commercial tomatoes are typically harvested mature-green, breaker or pink — [UF/IFAS EDIS VH079](https://ask.ifas.ufl.edu/publication/VH079)

### Inferences
- Home-grown Ailsa Craig gives control of harvest stage (tag flowers at anthesis, record days post-anthesis, harvest at mature green/breaker), which the external test papers did not report; it is the best route to a truly independent Ailsa Craig cluster but needs a full growing season (indoor or greenhouse in winter).
- Store-bought cherry tomatoes: unknown harvest stage, cold-chain history (possible chilling below 12 C) and possible prior ethylene treatment. They would be a separate cultivar cluster, not Ailsa Craig validation, and should be labelled that way.
- Importing UK seed into the US may be subject to USDA APHIS seed-import rules (not checked); TGRC/GRIN avoids that question.

### Gaps
- Could not confirm the TGRC accession number for Ailsa Craig (LA2838A was not found in search) or current stock status.
- No US commercial seed source for Ailsa Craig was found; a US extension source for days-to-maturity was not found.

## (B1) Temperature: Q10 / activation energy, high-temperature inhibition, chilling

### Takeaway
No published tomato-specific Q10 or Arrhenius activation energy for ethylene production across 10-30 C was found in this session. Qualitatively: ripening speeds up between 12.5 and 25 C (20 C is the quality optimum), ethylene production is stimulated up to ~30-35 C but colour (lycopene) is inhibited from ~30-32 C, high temperature (38-40 C) reversibly or permanently suppresses ethylene, and below ~12-13 C ripening slows and chilling injury risk rises, especially for mature-green fruit.

### Cited Findings
- Faster ripening at higher temperatures between 12.5-25 C; optimum ripening temperature for sensory/nutritive quality 20 C — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181) (search snippet)
- Ideal ripening 19-21 C, 90-95% RH; storage >27 C reduces red colour intensity; <13 C retards ripening and can cause chilling injury, especially at mature green — [UF/IFAS EDIS VH079](https://ask.ifas.ufl.edu/publication/VH079)
- UC Davis ethylene 1.2-1.5 uL/kg/h at 10 C vs 4.3-4.9 at 20 C (search snippet; stage not shown) — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181)
- Generic respiration Q10 typically 2.0-2.5 for 10-20 C and 1.5-2.0 for 20-30 C (not tomato-ethylene specific) — [UF/IFAS respiration lecture](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2022_lectures/08%20Respiration%20-%20Internal%20&%20Environmental%20Factors/08-Respiration-Internal%20&%20Environmental%20Factors.pdf); rule of thumb: respiration halves per 10 C drop, but Q10 varies by commodity — [Yahia 2019, Ch. 4](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/Reading%20Assignments/2019-PH_Phys_&_Biochem_of_Fruits_&_Vegs-Yahia/2019-Ch.04-Respiration-Yahia.pdf)
- Ethylene production stimulated in the order 35 > 30 > 25 C, but inhibited after 48 or 72 h at 40 C — [Masarirambi, University of Florida dissertation (1997)](https://www.archive.org/download/physiologicalres00masa/physiologicalres00masa.pdf)
- Lycopene biosynthesis is inhibited at 30 C or above — [Masarirambi dissertation](https://www.archive.org/download/physiologicalres00masa/physiologicalres00masa.pdf); lycopene and other carotenoids were significantly attenuated when ripening temperature was raised to 32 C — [Frontiers in Plant Science 2023, doi:10.3389/fpls.2023.1195020](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/pdf)
- Above 30 C, heat-sensitive tomato fruit fail to ripen normally: abnormal colour, less softening and decreased ethylene evolution — [Frontiers in Plant Science 2023](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/pdf)
- Lurie et al. (1996), cv. Daniella at 38 C: ethylene production, colour development and softening were inhibited during heating and recovered afterward; ACC oxidase, phytoene synthase and polygalacturonase mRNAs fell dramatically during heat and recovered — [Plant Physiology, PubMed 12226253](https://pubmed.ncbi.nlm.nih.gov/12226253); [PMC160909](https://pmc.ncbi.nlm.nih.gov/articles/PMC160909)
- Loayza et al. (2020, HortTechnology): ethylene exposure at 30 or 35 C stimulated ethylene biosynthesis and colour vs 20 C, but only visibly after transfer to 20 C air; 48-72 h at 40 C permanently impaired ethylene production (abstract via search summary; page returned 403) — [HortTechnology Oct 2020 (DOAJ)](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- A UF slide set reports tomato ethylene production peaks around 25 C and is inhibited above 30 C (secondary teaching source) — [UF/IFAS Ethylene & Fruit Ripening 2024](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2024_lectures/06%20Ethylene%20&%20Fruit%20Ripening/06_Ethylene_&_Fruit_Ripening_2024-6.pdf)
- Chilling: 2.5 and 5 C cause chilling injury, 12.5 C used as non-chilling control; injury expressed after return to warm conditions — [UC Davis-affiliated study (eScholarship)](https://escholarship.org/content/qt73c540fp/qt73c540fp.pdf); mature-green fruit can be held ~14 days at 12.5 C before ripening without major quality loss — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181) (search snippet)
- Cantwell (2015, UC Davis) slides compare ethylene, respiration and colour of mature-green fruit at 12.5, 20 and 30 C (numbers not readable in the search snippet; PDF returned 404) — [ucanr 234-2818](https://ucanr.edu/datastoreFiles/234-2818.pdf?)

### Inferences
- Crude empirical Q10 from the UC Davis snippet: (4.3-4.9)/(1.2-1.5) gives about 2.9-4.1 between 10 and 20 C. This is unreliable (stage unknown, 10 C is near the chilling range) but indicates ethylene may be more temperature-sensitive than respiration.
- Conversion for the model (arithmetic): Ea = R ln(Q10) T1 T2 / 10. Around 15-25 C (288-298 K), Q10 = 2.0 gives Ea of about 49 kJ/mol, Q10 = 2.5 about 65 kJ/mol, Q10 = 3.0 about 78 kJ/mol. These are generic respiration-derived, not measured tomato-ethylene values.
- Monotonic Arrhenius terms are defensible only roughly within ~12.5-27/30 C. Above ~30 C, ethylene can still rise while hue (lycopene) is inhibited, so ethylene and colour decouple; below ~12 C chilling distorts both. A temperature-transfer claim should be limited to ~15-27 C unless a high-temperature deactivation term is justified with data.
- Because hue in the model depends on ethylene-activated enzyme, a fixed avocado Ea applied across 19-25 C changes predicted timing by a factor of about exp(Ea/R x (1/292 - 1/298)); for Ea = 50-80 kJ/mol this is ~1.5-1.9x (arithmetic). The assumed 19-25 C uncertainty is therefore large relative to curve timing.

### Gaps
- No primary study reporting a fitted Q10 or Ea for tomato ethylene production (or colour change) over 10-30 C was retrieved. Leads not read: Cantwell 2015 UC Davis slides (12.5/20/30 C), the Masarirambi dissertation's tables, Biggs and Handa enzyme-temperature work (cited in that dissertation), and Saltveit's tomato chapter in USDA Handbook 66 (fetch returned no content).
- Full UC Davis tomato produce-facts page could not be fetched (403); the 10 C / 20 C ethylene figures rest on a search snippet.

## (B2) Harvest stage effects on timing and peak of tomato ethylene

### Takeaway
Quantitative stage-by-stage tables of days-to-ethylene-peak were not found; available evidence says mature-green fruit begin rising ethylene ~3-5 days after harvest, earlier/more advanced stages reach the climacteric sooner, ethylene treatment (24-72 h) brings peaks forward to ~1-4 days, and full colour follows the ethylene peak by ~3-5 days.

### Cited Findings
- Mature green was defined operationally as fruit that start increasing ethylene 3-5 days after harvest; in that (Gr mutant) study peak ethylene came 7-10 days before maximal respiration — [J. Amer. Soc. Hort. Sci. 109(5):712](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p712.pdf) (search summary; mutant, not a standard baseline)
- Watkins (1962): ethylene-treated fruit reached the respiratory climacteric in about 1-4 days, fastest at later green stages (stage 3 within 1-2 days); untreated controls reached it in 2-4 days in four samples — [Queensland J. Agric. Sci. 19(1):137-142](https://era.daf.qld.gov.au/id/eprint/13820/1/QJAS_19%281%29_1962_pp137-142_watkins.pdf) (search summary)
- Full colour attained 3-5 days after peak ethylene (wild tomato relatives; may not transfer) — [MSU thesis](https://d.lib.msu.edu/etd/42930/OBJ/download)
- For good eating quality, harvest at least stage MG3; fruit with internal colour ripen without ethylene treatment; ethylene treatment typically 24-72 h; 8-10 days shelf life after firm-ripe in the optimum range — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181) (search snippet)
- Harvest at breaker means ripening is already underway and no immature fruit are included — [UF/IFAS EDIS VH079](https://ask.ifas.ufl.edu/publication/VH079)
- A black-tomato study compared immature (40-50% maturity) and mature (70%) harvests stored at 8, 12 or 20 C for 20 days (cultivar may not transfer) — [PMC5775087](https://pmc.ncbi.nlm.nih.gov/articles/PMC5775087)

### Inferences
- Unknown harvest stage in the external test papers shifts the day of the ethylene peak by several days (mature green vs breaker), which is similar in size to the temperature uncertainty; in the model this maps onto the initial climacteric state (fclim_0). An own experiment should record days post-anthesis and USDA colour stage at harvest so fclim_0 is not confounded with temperature.
- Design suggestion: harvest a uniform stage (e.g. mature green MG3-4 by internal gel, or breaker), split across two controlled temperatures (e.g. 20 and 25 C) with >=3 jars each; this separates temperature from maturity directly.

### Gaps
- No Postharvest Biology and Technology / HortScience paper with a table of days-to-peak and peak height by harvest stage for a standard red cultivar was retrieved.

## (B3) Lab storage temperature conventions (what unstated temperatures likely were)

### Takeaway
20 C is the most commonly recommended tomato ripening temperature in US postharvest guidance (UC Davis; UF 19-21 C), while 25 C is common in some lab protocols (e.g. banana protocol at 25 C; UF data showing peak ethylene near 25 C). Evidence supports an assumed 20 C as the more likely default with 25 C as a plausible upper alternative; neither is proof for any specific paper.

### Cited Findings
- Optimum ripening temperature 20 C (68 F) — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181) (search snippet)
- Ideal ripening 19-21 C; >27 C reduces red colour — [UF/IFAS EDIS VH079](https://ask.ifas.ufl.edu/publication/VH079)
- Loayza et al. (2020) used 20 C as the control/recovery temperature — [HortTechnology 2020 (DOAJ)](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- Banana ethylene protocol uses a 25 C climate room — [Fruits (CIRAD)](https://revues.cirad.fr/index.php/fruits/article/download/36020/34798/38063)
- Black-tomato study used 20 C as its warm storage condition — [PMC5775087](https://pmc.ncbi.nlm.nih.gov/articles/PMC5775087)

### Inferences
- Postharvest-physiology groups tend to use 20 C; molecular/genetics groups working with Ailsa Craig often store at "room temperature" (likely 20-25 C). The project's 19-25 C assumed range brackets these conventions; a sensitivity check at 20 C and 25 C is better justified than a single midpoint.
- The real cherry-tomato data at 25 C (project data) and the guidance that ethylene peaks near 25 C are consistent with fast curves; slower external curves would be consistent with ~20 C.

### Gaps
- No survey of storage temperatures across Ailsa Craig ethylene papers was found; checking methods sections of the external test papers' sister publications (same lab) may reveal the lab's standard temperature.
