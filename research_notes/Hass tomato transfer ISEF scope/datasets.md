# Public datasets of climacteric fruit ripening time courses (tomato, avocado, other) for a cross-temperature / cross-species ripening-model study

Scope note: about 15 search/fetch calls, searched 2026-12-03. Each repository below was found through search, and most were opened directly. Where a page could not be opened (Mendeley Data returned a connection reset), this is marked. The project already has: a 536-observation integrated ethylene dataset compiled from papers; Xavier et al. 2024 Hass (478 fruit, photos); Cranfield 360 Hass fruit; 31 Ailsa Craig (AC) series digitised from figures (about 14 labs).

**Headline:** I found no public, downloadable dataset with tomato or avocado ripening tracked over storage time at more than one storage temperature that also includes measured ethylene. The deposited datasets that do exist mostly have colour, firmness and/or images at one or two temperatures. Ethylene time courses across temperatures still appear only in figures and tables inside papers, so the project's digitised compilation is probably still its main ethylene source.

## Tomato: public postharvest time series (multi-temperature; Ailsa Craig, Micro-Tom, M82, Moneymaker, commercial), and image datasets

### Takeaway
None of the repositories I searched has a downloadable tomato dataset that combines several storage temperatures with ethylene. The only deposited tomato storage time series I could check is a small cherry-tomato Zenodo set (colour hue/chroma plus Durofel firmness, 12 °C only, days 0/7/14). The best multi-temperature colour series (5 temperatures, daily a*) is in a Scientific Reports paper, and I could not confirm whether its raw data were deposited. I found no Ailsa Craig, Micro-Tom, M82 or Moneymaker postharvest dataset in any repository.

### Cited Findings
- **Zenodo 10.5281/zenodo.24034841, "Cherry tomato nitrogen-fertigation and storage dataset"** (Ferrón-Carrillo, Novas Castellano, Viciana Gamez; University of Almería, Spain). CC BY 4.0, 51.3 kB in total (data.zip 16.2 kB). Cultivars Xirenita and Pendragon. Storage at 12 °C, 85–90% RH, in the dark, assessed at 0, 7 and 14 days. Variables: colour (chroma, hue, redness ratio), firmness (mean of 2 Durofel readings per fruit; 240 fruit means = 20 fruit × cultivar × N regime × time), dry matter, cumulative weight loss. **Ethylene is not listed.** Published 2026-11-07. The README says "no DOI asserted", which conflicts with the DOI shown on the record page. Only one temperature, so it is of little use for cross-temperature work. — [Zenodo record](https://zenodo.org/records/24034841)
- **Ciptaningtyas et al. 2022, Sci. Rep. 12:8241, "Modeling the metachronous ripening pattern of mature green tomato as affected by cultivar and storage temperature"** (DOI 10.1038/s41598-022-12219-z). Cultivars Miracle, Rei-getsu and Momotaro York, stored at **12, 15, 20, 25 and 30 °C** in the dark. 75 fruit in total (5 per cultivar per temperature), mature-green at harvest. CIE a* measured at 7 spots per fruit every 24 h until fully ripe, plus photographs of each fruit's top and bottom. No firmness and no ethylene. The PMC text I saw had no data availability statement or raw-data link, so the publisher's supplementary files still need checking. — [PMC9114344](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
- **Zenodo "Longitudinal RGB and Ultraviolet-Excited Tomato Imaging Dataset During 18-Day Storage"**: one untreated red-stage tomato under ambient storage, with temperature, RH, eCO2 and TVOC logged as metadata. The file list shows one 47.5 kB spreadsheet, so it is probably derived features rather than raw images (this comes from a search summary; I did not open the record). n = 1 fruit, so it has very little value for modelling. — [Zenodo 21943147](https://zenodo.org/records/21943147)
- **Zenodo "Dataset (Tomato Peel Firmness)"**, v1, 2025-02-21: one spreadsheet, and the snippet does not give storage conditions. Not verified. — [Zenodo 14904534](https://zenodo.org/records/14904534)
- **Mendeley Data tkbkzdt5nr**: commercial greenhouse tomato microclimate dataset with firmness, colour, SSC and *ethylene emission rate*. This covers pre-harvest (greenhouse) conditions, not postharvest storage temperature, so it can at most give a background check on fruit ethylene levels. — [Mendeley Data tkbkzdt5nr v2](https://data.mendeley.com/datasets/tkbkzdt5nr/2)
- **Dryad doi:10.5061/dryad.p2ngf1vpp**: tomato fruit quality traits (firmness, colour, shelf life at 25 °C) from a breeding/heterosis study. Only one storage temperature. — [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.p2ngf1vpp)
- **Mendeley Data czz68d9fwj**, "Multi-Parameter Dataset for ML-Based Fruit Spoilage Prediction in an IoT-Enabled Cold Storage System": includes tomato, banana, orange and pineapple, with temperature and spoilage labels. The snippet does not mention firmness, colour or ethylene, and it looks sensor/IoT-oriented. Not verified. — [Mendeley Data czz68d9fwj](https://data.mendeley.com/datasets/czz68d9fwj/1)
- **Image datasets.** LaboroTomato (804 images, 10,610 labelled objects) is an on-vine ripeness detection/segmentation set with no time series and no storage temperature. — [Dataset Ninja: LaboroTomato](https://datasetninja.com/laboro-tomato). A 2023 Sci. Rep. tomato maturity recognition paper uses ripeness-stage images but has no storage-temperature design. — [Sci. Rep. 2023](https://www.nature.com/articles/s41598-023-50129-w)

### Inferences
- For tomato, the cross-temperature evidence will still come from digitised figures. Ciptaningtyas 2022 is the strongest new candidate to add: 5 temperatures, daily a*, per-fruit resolution, and a Japanese lab independent of the AC labs. If there is no supplement, emailing the authors for the per-fruit a* series is a realistic request.
- No public dataset I found would add an Ailsa Craig, Micro-Tom, M82 or Moneymaker storage-temperature series. The project's 31 digitised AC series are probably already more than any repository offers.

### Gaps
- I could not confirm whether Ciptaningtyas 2022 has a supplementary data file (the PMC page did not show one).
- I did not search USDA Ag Data Commons, PANGAEA, Figshare or Google Dataset Search directly for tomato because of the call budget, and they may have hits I did not find.
- I did not check the data availability statements of individual 2018–2026 tomato ethylene/temperature papers (e.g. chilling studies at 4 vs 20 °C) for "available on request" wording.
- I found no tomato image time-lapse dataset with logged storage temperature and a reasonable number of fruit.

## Avocado: Hass datasets beyond Xavier et al. 2024 (Cranfield, image sets, cold-storage trials, hyperspectral/firmness)

### Takeaway
There are three openly downloadable avocado resources: (1) the Mendeley "'Hass' Avocado Ripening Photographic Dataset" (14,710 photos, which appears to be the Xavier et al. 2024 dataset already in the project); (2) Cranfield CORD "Images of 'Hass' avocados from Spain and Chile" (LDV/firmness study, CC BY 4.0); and (3) DeepHS-Fruit v2 from Tübingen (hyperspectral avocado/kiwi/mango/papaya/persimmon with destructive firmness labels). None of them includes ethylene. I found no Chilean, Mexican, Australian or NZ cold-storage trial deposited as open data.

### Cited Findings
- **Mendeley Data 3xd9n945v8, "'Hass' Avocado Ripening Photographic Dataset"**: 14,710 labelled photos at 800 × 800 px (.jpg), labelled by ripening stage from unripe (yellowish-green, very firm) to ripe, for deep-learning shelf-life prediction. The landing page did not load for me (connection reset), so licence and size are not confirmed. — [Mendeley Data](https://data.mendeley.com/datasets/3xd9n945v8/1)
  - A 2026 arXiv paper describes this dataset as tracking individual fruit under three storage regimes (cold at 10 °C "T10", "T20", and ambient), with daily photos and a per-fruit ripening index. It uses 426 specimens and 8,834 image–remaining-shelf-life pairs, and reports that specimen-disjoint 5-fold CV gives RMSE 3.12 d (R² 0.553) versus 2.37 d with observation-level random splits. — [arXiv 2610.09726](https://arxiv.org/abs/2610.09726)
  - The fruit count (426 in the arXiv paper vs 478 in the project's notes) may differ because of filtering. This should be reconciled, but the dataset itself is almost certainly the Xavier et al. 2024 set the project already holds.
- **Cranfield CORD 10.17862/cranfield.rd.11764188, "Images of 'Hass' avocados form [sic] Spain and Chile"** (Landahl & Terry). CC BY 4.0, funded by Defra FoodLINK AFM235. Data for the paper "Non-destructive discrimination of avocado fruit ripeness using laser Doppler vibrometry". The associated paper reports firmness falling from 253 N to 2 N during ripening. One file is "avocado LDV.zip" (70.98 MB). I could not confirm whether colour is included. — [Cranfield DSpace record](https://dspace.lib.cranfield.ac.uk/handle/1826/22300); [CORD file](https://cord.cranfield.ac.uk/articles/original_data_and_photos/11764188)
  - This may be the source of, or overlap with, the project's "Cranfield 360 Hass fruit". Check this before counting it as new.
- **DeepHS-Fruit v1/v2** (Varga, Makowski & Zell, Univ. Tübingen; arXiv 2104.09808). This is hyperspectral imaging of ripening fruit. v2 covers avocado, kiwi, persimmon, papaya and mango, recorded with Specim FX10, INNO-SPEC Redeye 1.7 and Corning microHSI 410 cameras in four measurement series. Labels are destructive measurements of flesh firmness, sugar content and overall ripeness. The download comes from the cogsys.cs.uni-tuebingen.de site or by torrent, with no registration shown. Licence, storage temperature and time-series structure are **not stated** on the GitHub page. — [GitHub deephs_fruit](https://www.github.com/cogsys-tuebingen/deephs_fruit); [arXiv 2104.09808](https://arxiv.org/pdf/2104.09808)
  - Reported sizes conflict. One paper gives 2,706 labelled HSI images (461 avocado, 568 kiwi), and another gives about 5,000 recordings. Firmness labels are categorical (too firm / perfect / too soft), not newtons. — [Hyperspectral Benchmark arXiv 2309.11122](https://arxiv.org/pdf/2309.11122); [deephs fruit v2 (PapersWithCode)](https://astro.paperswithcode.com/dataset/deephs-fruit-v2)
- **Kaggle "Avocado Ripeness Classification Dataset"** (amldvvs) is described as a *synthetic* dataset simulating lab measurements, so it should not be used as empirical data. — [Kaggle](https://www.kaggle.com/datasets/amldvvs/avocado-ripeness-classification-dataset)

### Inferences
- Beyond Xavier 2024 and Cranfield, the avocado option that adds a new lab is DeepHS-Fruit (Germany). However, its categorical firmness labels and unclear storage temperatures make it weak for kinetic models across temperatures. It is better suited to an image/spectral side-analysis.
- An open avocado ethylene time course does not seem to exist. Avocado ethylene would have to come from digitised papers, as for tomato.

### Gaps
- I could not open the Mendeley Hass page, so the licence (Mendeley defaults are usually CC BY 4.0, but this is unverified), exact size and fruit count are unconfirmed.
- I did not open the Cranfield CORD file list to check variables (colour, per-day firmness, storage temperature).
- I found no deposited Chilean, Mexican, Australian or NZ (e.g. Plant & Food Research) cold-storage datasets. Those trials are generally reported only in papers or industry reports.
- I did not run a separate search for "avocado hyperspectral firmness time series" datasets other than DeepHS.

## Other climacteric fruit as a third test species (banana, mango, apple, pear, kiwifruit)

### Takeaway
Mango has the best-documented open dataset: Cranfield CORD 10.17862/cranfield.rd.25381456, with firmness, colour (L*, chroma, hue) and Vis/NIR spectra during ripening, under CC BY 4.0. It comes from the same Cranfield group as the avocado data, so it is not fully independent. Banana has daily image time series on Mendeley Data, but at unrecorded or room temperature. I found no deposited kiwifruit, apple or pear time course across temperatures with ethylene.

### Cited Findings
- **Cranfield CORD 10.17862/cranfield.rd.25381456** (record dated 2024-03-12, CC BY 4.0): mango ripening with reference firmness, colour (lightness, chroma, hue angle), TSS, glucose/fructose/sucrose, and Vis-NIR spectra. Linked paper: Postharvest Biol. Technol. 212 (2024) 112878, which found LDV unsuitable for mango ripening. This comes from a search snippet; I did not open the landing page, so temperatures and fruit numbers are unverified. — [Cranfield DSpace 1826/22352](https://dspace.lib.cranfield.ac.uk/handle/1826/22352)
- **Mendeley Data d5tczj7fs7 (v2)**: daily banana images over 8 consecutive days (Day 0–7) under controlled conditions, labelled unripe (Day 0–2), semi-ripe (Day 3–5) and ripe (Day 6–7). No storage temperature is given in the listing. — [Mendeley Data d5tczj7fs7](https://data.mendeley.com/datasets/d5tczj7fs7/2)
- **"Ripen banana dataset"** (Data in Brief 2025): Sabri bananas, 1,404 phone photos at 2-h intervals, ripened at room temperature, aimed at detecting carbide ripening. — [PMC12151241](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12151241/)
- BananaImageBD and BananaID are variety/ripeness classification sets of single photos, not time series. — [PMC11742353](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11742353/); [Mendeley BananaID](https://data.mendeley.com/datasets/h6n5srjjyw)
- **Kiwifruit**: I found no deposited dataset. Temperature × ripening data exist only in papers and theses, e.g. Crisosto et al. 1999 (cold storage duration and maturity vs ripening at 20 °C; respiration and ethylene rise only after firmness drops below about 7 N) — [Crisosto 1999 PDF](https://crisosto.ucdavis.edu/sites/g/files/dgvnsk6166/files/inline-files/040-99-Kiwi-Temperature-length-of-cold-storage-maturity-influence-ripening.pdf); a BMC Plant Biol. 2018 transcriptome study showing cold-induced ripening without detectable ethylene — [BMC Plant Biol 2018](https://bmcplantbiol.biomedcentral.com/articles/10.1186/s12870-018-1264-y); and a Massey thesis with firmness tables at 0 °C for up to 180 d and then 20 °C — [Massey thesis](https://mro.massey.ac.nz/bitstreams/c4c75fc7-aa9f-4951-8063-edf021232c8d/download)
- DeepHS-Fruit (see the avocado section) also covers kiwi, mango, papaya and persimmon, with hyperspectral data and destructive firmness labels. — [GitHub deephs_fruit](https://www.github.com/cogsys-tuebingen/deephs_fruit)

### Inferences
- Of the third-species options, Cranfield mango (firmness plus hue) and the Crisosto kiwifruit tables (temperature plus ethylene, digitisable) look most usable. Kiwifruit is scientifically interesting as a contrast because its cold-induced ripening is ethylene-independent, but it would complicate an ethylene-driven model.
- Banana image sets lack a recorded temperature, so they cannot support cross-temperature fitting.

### Gaps
- I did not search apple or pear specifically. Large apple storage datasets (e.g. DCA/1-MCP trials) may exist on Zenodo or USDA Ag Data Commons but were not found within the budget.
- I did not verify mango storage temperature(s) or fruit count in the Cranfield record.
- I did not search Google Dataset Search, PANGAEA or Figshare systematically, so the "no dataset found" conclusions are limited to the searches run here.
