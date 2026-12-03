# ISEF precedents (2014–2026): fruit ripening, ethylene, postharvest storage, shelf life, spoilage prediction, food waste

Method note (applies to everything below): I queried the official Society for Science abstract database (https://abstracts.societyforscience.org) with a script that sent the site's own search form for ~50 keywords across all years 2014–2026. The keywords included ethylene, ripening, ripen, ripe, ripeness, climacteric, avocado, tomato, banana, mango, papaya, kiwi, strawberry, "shelf life", "shelf-life", postharvest, "post-harvest", spoilage, "food spoilage", 1-MCP, methylcyclopropene, "cold storage", "storage life", "food waste", freshness, senescence, perishable, "electronic nose", "e-nose", "gas sensor", Arrhenius, browning, expiration, "fresh produce", "edible coating", "potassium permanganate" and "ethylene scavenger". I also ran award-winners-only searches for fruit, fruits, ripe, mold, preservation, packaging, coating, storage and "machine learning". About 3,800 unique project hits came back. I downloaded the full abstract page for each one (`/Home/FullAbstract?projectId=…`) and filtered them by text for ripening, ethylene, postharvest, shelf-life and spoilage terms, then read the abstracts by hand.

Award text below is quoted from the "Awards Won" field on each project's abstract page. Grand Awards appear as "First/Second/Third/Fourth Award of $X"; everything else is a special award. A "T" at the end of a booth ID means a team project. **Caveat:** the database's "Category" field is unreliable for 2014. For example, booth PS310, a cocoa project, is labelled "Physics and Astronomy", and BI004 is labelled "Plant Sciences". The field is blank for many 2015–2016 projects, so category is inferred from the booth prefix where needed. "Unplaced" means the Awards Won field was empty.

## Q1. Which ISEF abstracts mention ethylene, ripening, climacteric, avocado, tomato shelf life, postharvest, spoilage, 1-MCP, cold storage?

### Takeaway
Across 13 ISEF years I found about 35 finalist projects that really deal with fruit ripening, postharvest shelf life, or food spoilage and waste. Most are wet-lab or materials projects that test a coating or packaging. Only a handful measure ethylene directly. None uses 1-MCP on fruit, and none builds a kinetic or mechanistic model of ripening.

### Cited Findings

**A. Ripening, ethylene and climacteric fruit (core topic)**

| Year | Booth / category | Title (short) | One-line method | Data | Awards (exact text) |
|---|---|---|---|---|---|
| 2017 | MATS022T / Materials Science | Multifunctional Shockproof Packaging for Longer Shelf Life of Climacteric Fruits | Cellulose packaging (bamboo pulp, rubber latex, activated carbon to absorb ethylene, long-pepper antifungal). Mango shelf life tested at 13 °C and 90% RH, extended to 18–21 days | Self-collected wet lab | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=5340) |
| 2019 | CHEM013 / Chemistry | Efficacy of Smoke-Water towards the Ripening of Banana | Smoke-water extracts compared with calcium carbide as banana ripening agents. Sugars, TTA, vitamin C, moisture and heavy metals measured | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=16900) |
| 2022 | PLNT013T / Plant Sciences | Zein Extract Tea Solution: Delayed Ripening Solution for Bananas | Zein plus tea-waste dip coating at 5–40% on 75 bananas, scored with a self-made "3D banana ripening color chart" over 18 days at room temperature. The 30% coating gave about 4 extra days | Self-collected | "Sigma Xi, The Scientific Research Honor Society: Second Life Science Award of $1,000" (special award only) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21814) |
| 2022 | BCHM017 / Biochemistry | At What Stage Bananas and Pineapples Contain the Highest Amylolytic and Proteolytic Activity | Iodine-starch and casein-plate assays at the unripe, ripe and overripe stages | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22492) |
| 2022 | EBED011 / Embedded Systems | Finding Perfect Watermelons: Non-Destructive Ripeness Detection via Photoacoustics – A Pilot Study | Laser-pulse photoacoustics: signal strength tracks flesh redness and travel time tracks rind thickness. The abstract explicitly frames this as avoiding "complex modeling and classification" | Self-collected hardware | "Third Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22036) |
| 2023 | CHEM060T / Chemistry | Ethylene Scavenging Polyurethane Foam Packaging That Delays Ripening of Climacteric Produce | Zeolite-KMnO4 mixed into PU foam at 2.5% and 5%. **Ethylene ppm measured daily for 9–10 days with an ethylene gas detector** on Cavendish bananas and Envy apples. Analysed with t-tests and timing of the ethylene peak | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24004) |
| 2023 | EBED021T / Embedded Systems | Classification of Watermelon's Inner State Based on Hitting Sound Using ML | Acoustic features classified as unripe, ripe or overripe. Rind thickness linked to sound duration through a **physical damped-oscillation model**, and the ML classifier reached ">95% test accuracy" | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23312) |
| 2023 | MATS043 / Materials Science | Bio-Nanocomposite Coating to Reduce Post-Harvest Agriculture Losses | Mango-seed starch plus cellulose nanocrystal coating tested on **bananas, strawberries and avocados**. Measured weight loss, stiffness and water vapour transmission | Self-collected | "University of Texas at Dallas: Back-up scholarship recipients" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24168) |
| 2024 | PLNT046 / Plant Sciences | RCMC – Natural Edible Coating Based on Carnauba Wax and Mandacaru | Coating for **tomatoes** compared with paraffin and aloe. Five test cycles plus a sensory panel. Coated tomatoes lasted 21 days, against 6 days for paraffin and 9 for aloe | Self-collected | "Second Award of $2,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25555) |
| 2024 | PLNT014T / Plant Sciences | RHIZOBIOTIC: fertiliser allowing control of ethylene in plants | Fertiliser and ethylene control in growing plants, not postharvest fruit | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24834) |
| 2025 | ENEV026 / Environmental Engineering | Edible Active Coating From Agro-Waste for Produce Preservation | Orange-peel pectin coating with pomegranate or green tea extract. On bananas, the time to freckling went from 2.5 days to 4.7–4.9 days, giving about 4 extra days of shelf life | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26538) |
| 2025 | PLNT008 / Plant Sciences | Boosting Food Security With Multispectral Drones | Multispectral drones combined with ethylene-gas detection for monitoring crops in the field (pre-harvest) | Mixed and unclear | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26383) |
| 2026 | MATS072 / Materials Science | Waste-Derived Nanocomposite Film for Postharvest Fruit Preservation | Film made from cellulose, CMC and chitosan oligosaccharide with ZnO, **KMnO4 (to adsorb ethylene)** and activated carbon. Under real storage it delayed ripening compared with plastic | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28524) |

**B. Postharvest shelf life, coatings and storage (non-climacteric or general produce)**

| Year | Booth / category | Title (short) | One-line method | Data | Awards |
|---|---|---|---|---|---|
| 2015 | PLNT012T / Plant Sciences (inferred) | Stabilizing Quality of Harvested Produce through Light/Dark Cycles, Year Two | Postharvest produce given 12-hour light/dark cycles in a refrigerator for 11 days. Measured Brix, pH and weight | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=12206) |
| 2016 | EGPH004T / (DB category blank) | CONSERVAA | Off-grid food preservation box: traditional Sardinian water cooling plus vacuum plus UV-C, solar-powered, about 1 W/day | Self-built hardware | "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=10426) |
| 2017 | PLNT037T / Plant Sciences | Spondias pinnata Gum Coating on Longan Fruits | Gum coating on longan stored at **5 °C** for 6 weeks. Measured browning, weight loss, phenolics and PPO/POD enzyme activity | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=6688) |
| 2018 | EAEV050T / Earth & Environmental Sciences | Chitosan as an Eco-Friendly Biopack | Chitosan films of different molecular weights on grapes over 30 days | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=15657) |
| 2019 | PLNT045 / Plant Sciences | Edible Coatings in Post Harvest of Oranges | Chitosan and beeswax coatings, 6 treatments × 5 replicates × 5 fruit (150 oranges), measured every 10 days over 50 days. ANOVA and Tukey test | Self-collected | "Third Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=18136) |
| 2021 | PLNT042 / Plant Sciences | Minimizing Food Waste Using a Nature-Derived Coating | Crosslinked chitosan gel compared with wax. Phytotoxicity tested on mung beans; strawberry colour, weight, hardness and rot counted | Self-collected | "Third Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21471) |
| 2021 | MCRO036 / Microbiology | Efficacy of Antimicrobial PLA Food Storage Films | PLA films with propolis, elderberry, garlic and other additives. Food quality and microbial counts, with ImageJ | Self-collected | "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21121) |
| 2021 | CHEM002 / Chemistry | Do Oranges Gain or Lose Vitamin C After Being Picked? | Iodine titration from day 0 to day 14 | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=20088) |
| 2023 | CHEM038 / Chemistry | Natural-Based Post-Harvest Elongation | Baobab and clove spray on lettuce and strawberry, with spread-plate counts | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23486) |
| 2023 | MCRO006 / Microbiology | Preventing Food Waste by Testing Preservatives | Preservatives applied to apple slices, followed by colony counts | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23323) |
| 2023 | EGSD030T / Energy: Sustainable Materials & Design | Affordable Solar Dehydrator | Low-cost solar food dryer for Haiti, reaching 55 °C | Self-built | "U.S. Agency for International Development: Third Award Agriculture and Food Security" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24289) |
| 2026 | MATS031 / Materials Science | Chitosan-Coated Biodegradable Containers for Extending Food Shelf Life | 3D-printed PLA containers with chitosan coating. On strawberries, mould appeared on day 12 rather than day 9 | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27964) |
| 2026 | PLNT034 / Plant Sciences | AnisGuard: Fennel-Seed Biofungicide for Penicillium in Postharvest Coffee Beans | Extract tested at 5%, 10% and 15% in real farm storage, with CFU counts (83.8% inhibition) and a cost analysis | Self-collected | "Fourth Award of $600" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28443) |

**C. Spoilage and freshness detection or prediction (sensors, ML, indicators)**

| Year | Booth / category | Title (short) | One-line method | Data | Awards |
|---|---|---|---|---|---|
| 2016 | EBED042 / Embedded Systems (inferred) | Portable Optoelectronic Spectral Analysis System … Using Machine Learning | Low-cost smartphone NIR-type spectrometer with a cloud spectral database and ML. Claims prediction of "ripeness, age, calories, sugar" | Self-collected and built | "International Council on Systems Engineering - INCOSE: First Award of $1,000" (special only) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=11725) |
| 2021 | CBIO091 / Computational Biology & Bioinformatics | SLED (Shelf Life Expiration Date) Tracking System … Using Machine Learning | Sensory observations of bananas, bread, milk, eggs and leafy greens over time. ML model predicts spoiled or not and days until spoilage, delivered as an app plus test kit | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21572) |
| 2021 | ENBM058T / Biomedical Engineering | SFAD: Spoiled Food and Allergy Detector | Light sensor plus CH4/CO2 gas sensor plus UV laser | Self-built | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=20631) |
| 2022 | ETSD081 / Engineering Technology: Statics & Dynamics | Measure Time With an Apple | Enzymatic browning of a polyphenol solution used as a visual "timer" for food expiry, calibrated by UV-Vis | Self-collected | "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22689) |
| 2022 | MATS047 / Materials Science | "Sotong"-Nidin: Squid Freshness Using Red Cabbage Extract | Anthocyanin-agar pH sticker | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22922) |
| 2023 | CHEM027T / Chemistry | Anthocyanin-Based Matrices to Detect Shrimp Freshness | Colorimeter ΔE readings | Self-collected | "University of Arizona: Renewal Tuition Scholarship" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23771) |
| 2024 | MATS017 / Materials Science | Colorimetric Smart Packaging … Detecting Food Spoilage | Guar-chitosan film with anthocyanin and bromocresol green, tested on fish | Self-collected | "The University of Texas at Dallas: Scholarship awards of $5,000 per year, renewable for up to four years" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25003) |
| 2025 | MATS002 / Materials Science | pH-sensitive Smart Bio-Packing From Hazelnut Husk, Licorice, Onion Peel | Agar and halloysite film with quercetin indicator, tested on poultry | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26060) |
| 2026 | CHEM009T / Chemistry | ChromaVer: Computer-Vision Colorimetric Sensing … Packaged Meat Freshness | Anthocyanin and curcumin films read by a webcam with OpenCV | Self-collected | "Fourth Award of $600" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27527) |
| 2026 | MATS018 / Materials Science | Ammonia-Responsive Agarose–Anthocyanin Hydrogel … Universal Multi-Food Spoilage Detector | A600/A520 ratio readout, validated at **25 °C and 4 °C** on eggs, beef, cheese and fish | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27634) |
| 2026 | MATS080 / Materials Science | Basella alba Biopolymer Film to Detect Food Spoilage | Betacyanin with bismuth molybdate film responding to ammonia | Self-collected | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28561) |

**D. Food waste systems (no ripening biology)**

| Year | Booth / category | Title (short) | Method | Data | Awards |
|---|---|---|---|---|---|
| 2021 | ENEV074 / Environmental Engineering | Rethinking Food Waste: Optimizing the Food Bank Supply Chain | QGIS plus Python location optimisation using 1,526 demand points and 4,152 food-waste supply points | **Public databases** | "Second Award of $2,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21458) |
| 2025 | SOFT003T / Systems Software | Last Chance Groceries | Mobile app for groceries near their expiry date (Malaysia) | App | Unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26202) |

Many other food-waste projects turn waste into bioplastic, biofuel, compost or adsorbents. Examples are 2026 MATS040, a paper towel made from food-waste cellulose that won "First Award of $6,000" ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28166)), and 2023 ENEV059, which won "Fourth Award of $500" ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24137)). These upcycle waste and do not deal with spoilage or ripening, so I left them out of the analysis.

**Keyword-specific results**
- **1-MCP / 1-methylcyclopropene:** the search for "1-MCP" returned 0 hits. The only 1-methylcyclopropene hit is 2015 PLNT023I, *The Role of Ethylene in Cotyledon Curling of Japanese Radish*. It used 1-MCP on sprouts, not fruit, and was unplaced ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=12385)).
- **"cold storage":** 2 hits, neither about fruit ripening. The only fruit studies at a controlled low temperature are 2017 PLNT037T (5 °C) and 2017 MATS022T (13 °C), plus MATS018 (4 °C and 25 °C, on protein foods).
- **"climacteric":** 3 hits. They are 2017 MATS022T, 2023 CHEM060T and 2024 PLNT046, which names "other climacteric fruits" as future work.
- **Avocado:** appears as a test fruit only in 2023 MATS043, a coating tested on banana, strawberry and avocado ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24168)). I found no ISEF project centred on avocado ripening.
- **Tomato shelf life:** only 2024 PLNT046 RCMC, which won "Second Award of $2,000" ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25555)).
- **Ethylene measured directly:** only 2023 CHEM060T, which logged daily ppm with an ethylene detector ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24004)). The other "ethylene" projects only add an absorber such as activated carbon or KMnO4 without measuring the gas (2017 MATS022T, 2026 MATS072), or propose ethylene sensing without reporting data (2025 PLNT008).
- **Search coverage check:** I also ran a general web search for ISEF ethylene ripening sensor projects. It surfaced only non-ISEF work, such as Strella Biotechnology's ethylene biosensor startup ([ASU news](https://news.asu.edu/20190203-entrepreneurship-asu-innovation-open-finals); [Penn Engineering](https://www.engineering.upenn.edu/stories/strella-biotechnology-s-biosensors-minimize-food-waste-one-apple-at-a-time-bce17ce821ef/)).

### Inferences
- This topic is a small niche at ISEF: about 1–4 relevant projects a year out of roughly 1,600–1,800 finalists.
- Climacteric ripening as such (ethylene, banana, apple, mango, tomato) appears in only about 8 projects over 13 years. Most of them test an intervention such as a coating, scavenger or ripening agent. None treats ripening as a dynamic system to be modelled.

### Gaps
- The site's keyword search seems to match whole words in the abstract text. Projects that only use unusual wording, such as "senescence of harvested", "respiration rate" or "storability", may have been missed. A "senescence" search returned 29 hits; none survived the fruit and food filter except projects already listed.
- Abstracts are capped at about 250 words, so a project's actual modelling depth may exceed what its abstract shows.
- I did not cross-check each award against the Society for Science yearly press releases or award PDFs. All award text comes from the abstract database's "Awards Won" field.

## Q2. Which categories were they in?

### Takeaway
Projects are spread across Plant Sciences, Materials Science, Chemistry, Embedded Systems, Environmental Engineering, Microbiology, Biochemistry, Earth & Environmental Sciences, CBIO, Biomedical Engineering, Engineering Technology: Statics & Dynamics, Energy: Sustainable Materials & Design, and Systems Software. Plant Sciences holds most of the Grand-Award coating projects, while Materials Science has many projects but few Grand Awards.

### Cited Findings
- Plant Sciences (PLNT): 2015 PLNT012T, 2017 PLNT037T, 2019 PLNT045 (Third), 2021 PLNT042 (Third), 2022 PLNT013T (special only), 2024 PLNT014T, 2024 PLNT046 (Second), 2025 PLNT008, 2026 PLNT034 (Fourth). See the abstract links in the Q1 tables, e.g. [PLNT046](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25555).
- Materials Science (MATS): 2017 MATS022T, 2022 MATS047, 2023 MATS043 (UTD scholarship), 2024 MATS017 (UTD scholarship), 2025 MATS002, 2026 MATS018/MATS031/MATS072/MATS080. All of these had **no Grand Awards** — [e.g. MATS072](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28524).
- Chemistry (CHEM): 2019 CHEM013, 2021 CHEM002, 2023 CHEM027T (special), 2023 CHEM038, 2023 CHEM060T, 2026 CHEM009T (Fourth) — [CHEM009T](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27527).
- Embedded Systems (EBED): 2016 EBED042 (INCOSE special), 2022 EBED011 (Third), 2023 EBED021T (unplaced) — [EBED011](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22036).
- Computational Biology & Bioinformatics: only 2021 CBIO091 SLED (unplaced) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21572).
- Systems Software: only 2025 SOFT003T, a grocery-expiry app (unplaced) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26202).
- Biochemistry: 2022 BCHM017 (unplaced) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22492).
- Environmental Engineering: 2021 ENEV074 (Second), 2025 ENEV026 (unplaced) — [ENEV074](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21458).
- Microbiology: 2021 MCRO036 (Fourth), 2023 MCRO006 — [MCRO036](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21121).
- Earth & Environmental Sciences: 2018 EAEV050T (unplaced) — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=15657).

### Inferences
- A computational or ML ripening project would most naturally sit in CBIO or Systems Software. Those categories hold just two loosely related, unplaced precedents in this domain, so there is very little direct competition there. There is also no category track record to point to.
- Plant Sciences is the category where postharvest work has repeatedly won Grand Awards.

### Gaps
- The 2014 database category labels are wrong for several booths (e.g. PS310 labelled "Physics and Astronomy"), and many 2015–2016 categories are blank. Booth prefixes are the better guide for those years.

## Q3. Which won Grand Awards (1st–4th) or special awards? What did the winners have?

### Takeaway
No project in this domain won a First Award or Best of Category. The top results are **Second Awards**: 2024 PLNT046, a tomato coating, and 2021 ENEV074, a food-bank optimisation using public data. Winners were mostly careful, replicated wet-lab coating trials or new physical sensing hardware. The ML-only spoilage predictor (CBIO091) and the ethylene-measuring scavenger project (CHEM060T) did not place.

### Cited Findings
**Grand Award winners (exact text):**
- Second: 2024 PLNT046 RCMC tomato coating, "Second Award of $2,000". It used five test cycles, a larger-scale run with 10 fruit per group, comparison against paraffin and aloe, a sensory panel and a cost per litre — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25555).
- Second: 2021 ENEV074 food-bank supply chain, "Second Award of $2,000". It used public geodata, QGIS and Python, with a cost and emissions trade-off — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21458).
- Third: 2019 PLNT045 orange coatings, "Third Award of $1,000". It had 150 fruit, a replicated design and ANOVA with Tukey — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=18136).
- Third: 2021 PLNT042 chitosan gel, "Third Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21471).
- Third: 2022 EBED011 photoacoustic watermelon ripeness, "Third Award of $1,000". This was new physics hardware linking the signal directly to ripeness traits — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22036).
- Fourth: 2016 EGPH004T CONSERVAA (hardware), "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=10426).
- Fourth: 2021 MCRO036 antimicrobial PLA films, "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21121).
- Fourth: 2022 ETSD081 apple browning timer, "Fourth Award of $500" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22689).
- Fourth: 2026 CHEM009T ChromaVer (sensor film plus computer vision), "Fourth Award of $600" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27527).
- Fourth: 2026 PLNT034 AnisGuard postharvest coffee, "Fourth Award of $600" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28443).

**Special awards only (no Grand Award):**
- 2016 EBED042 spectrometer with ML (ripeness among its outputs): "International Council on Systems Engineering - INCOSE: First Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=11725)
- 2022 PLNT013T ZETS banana coating: "Sigma Xi, The Scientific Research Honor Society: Second Life Science Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21814)
- 2023 EGSD030T solar dehydrator: "U.S. Agency for International Development: Third Award Agriculture and Food Security" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24289)
- 2023 MATS043: "University of Texas at Dallas: Back-up scholarship recipients" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24168)
- 2023 CHEM027T: "University of Arizona: Renewal Tuition Scholarship" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23771)
- 2024 MATS017: "The University of Texas at Dallas: Scholarship awards of $5,000 per year, renewable for up to four years" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=25003)
- I found **no USDA award and no American Statistical Association award** on any project in this set.

**Unplaced but closest to a modelling approach:**
- 2021 CBIO091 SLED: ML predicting days to spoilage from self-collected sensory logs of 5 foods — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21572).
- 2023 EBED021T watermelon sound: a physics damped-oscillation model plus an ML classifier at ">95% test accuracy" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23312).
- 2023 CHEM060T: daily ethylene ppm time series showing shifts in the ethylene peak — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24004).

### Inferences
- **Second places (1st/2nd tier)** had a large, replicated set of self-collected experiments with a clear practical comparison, either against commercial wax and alternatives or as a quantified cost and emissions optimisation. There are no First Awards in this domain to compare against.
- **Third and Fourth places** split between careful but simple coating trials (PLNT045, PLNT042, MCRO036) and new sensing devices (photoacoustics, browning timer, CV colorimetric film, CONSERVAA).
- **Unplaced** projects tended to be single-material demos with thin quantification, such as most MATS films and the 2026 spoilage films. ML-on-observations without strong validation (CBIO091) also went unplaced. Even direct ethylene measurement alone (CHEM060T) did not place. Judges seem to reward rigour, scale and novelty of insight over the topic itself.
- One counter-signal is that the watermelon acoustic project combined physics with ML and did not place, while the photoacoustic watermelon project with new hardware won Third. Pairing physics structure with ML is therefore not enough by itself to place.

### Gaps
- Abstracts don't show the judging interview or the quality of the board, so these placement patterns are only correlations from about 10 placed projects.
- I did not check Society for Science's full-awards press releases (2022–2026) separately. Project pages on isef.net were not consulted because the abstract database already covers 2024–2026, including the 2026 award text.

## Q4. Is there any prior ISEF project close to a "physics-structured ML model of ripening that transfers across temperature and species"?

### Takeaway
No. I found no ISEF finalist from 2014 to 2026 that modelled ethylene or ripening kinetics mechanistically (e.g. autocatalytic ethylene, Arrhenius or Q10 temperature dependence, respiration models). None trained a ripening model and tested its transfer to a different fruit species or storage temperature. The nearest precedents each cover only one piece of that idea.

### Cited Findings
- **Ethylene time-series data but no model:** 2023 CHEM060T measured ethylene ppm daily on bananas and apples and compared the timing of the ethylene peak across treatments using t-tests. It fitted no kinetics and did not place — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24004).
- **Physics model plus ML, for a ripeness state rather than a trajectory:** 2023 EBED021T used a damped-oscillation model linking rind thickness to sound duration, then an ML classifier for a single fruit (watermelon). There was no temperature or species transfer, and it was unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=23312).
- **Physics sensing that deliberately avoids modelling:** 2022 EBED011 photoacoustics, which says it avoids "complex modeling and classification". It won "Third Award of $1,000" — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=22036).
- **ML for time to spoilage, purely data-driven:** 2021 CBIO091 SLED covered 5 food types but had no mechanism, no temperature variable and no transfer test. It was unplaced — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=21572).
- **Multiple fruits but no model:** 2023 MATS043 tested its coating on banana, strawberry and avocado ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=24168)). 2023 CHEM060T used banana and apple. 2021 CBIO091 used bananas plus non-fruit foods.
- **Multiple temperatures but no model:** 2026 MATS018 validated a spoilage sensor at 25 °C and 4 °C on protein foods, not fruit ripening ([abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=27634)). 2017 MATS022T and 2017 PLNT037T each used a single cold temperature (13 °C and 5 °C).
- **Arrhenius search:** the 4 hits are on unrelated topics (enzyme dynamics of dispersin B, a glucose-monitor implant, polymer electrolytes and a photoreaction nanoreactor). None involves fruit or food — see e.g. 2017 booth with Dispersin B ([search result project 5222](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=5222)).
- **Spectroscopy with ML that mentions ripeness:** 2016 EBED042 claims ripeness prediction among many outputs, with no mechanism or transfer test. It won only the INCOSE special award — [abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=11725).

### Inferences
- A physics-structured ripening model that is shown to transfer across temperatures and species (for example Hass avocado to tomato) would be new at ISEF. In 13 years, no finalist has done the kinetic and mechanistic modelling, and none has done the cross-condition generalisation test.
- Based on what placed, a project like this would probably need to pair the model with self-collected, replicated fruit data. Examples would be the user's own ripening time series at two or more temperatures, or ethylene readings like CHEM060T's. Purely computational or public-data projects in this domain have placed only once (ENEV074, an operations-research problem, not biology), and the pure-ML spoilage predictor did not place.

### Gaps
- I can't rule out a relevant project whose ~250-word abstract left out its modelling. Abstracts are the only full-text source available for all years.
- Regional and affiliated fairs were out of scope by instruction, so close precedents at those levels may exist and were not checked.
