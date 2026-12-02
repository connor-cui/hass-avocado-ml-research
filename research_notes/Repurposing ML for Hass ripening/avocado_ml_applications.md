# Evidence-backed ML applications for Hass avocado postharvest and ripening (beyond ethylene-efflux prediction)

Scope note: compiled 2026-11-16. Several publisher pages (ScienceDirect, MDPI, PMC) blocked direct fetching; numbers below come from Europe PMC abstract records, publisher abstract snippets returned by search, or the publisher landing pages that loaded. Where a number was only seen in a search snippet and not confirmed against the abstract, this is flagged. "Peer-reviewed" means a journal or Acta Horticulturae paper; company and trade-press material is marked as **[non-peer-reviewed / marketing]**.

## 1. Image-based ripeness, skin colour (hue), firmness and days-to-ripe prediction for Hass

### Takeaway
Image ML works well for Hass ripeness *stage* and firmness *within a single controlled study* (R² about 0.92 for firmness from smartphone images; about 0.9 to 1 day error on remaining shelf life), and one large open, CC BY 4.0 image time-series of Hass exists (Mendeley, 14,710 photos). However, Hass skin colour and firmness can decouple (early-season fruit stays green when soft), so hue alone is a weaker ripeness signal for Hass than for tomato. Hyperspectral imaging predicts days-to-ripe with about 1.0 to 1.5 days RMSE.

### Cited Findings
**Open dataset**
- 'Hass' Avocado Ripening Photographic Dataset (Mendeley Data, ID 3xd9n945v8 v1): 14,710 labelled photographs, five ripeness labels, daily photos following fruit to end of shelf life, CC BY 4.0 licence (per search-result summary of the landing page; direct fetch failed twice, so licence and counts should be re-checked on the page) — [Mendeley Data](https://data.mendeley.com/datasets/3xd9n945v8/1)
- The companion paper says the photos come from 478 individually tracked avocados in three storage environments (refrigerated, ambient, warm), labelled daily with a 5-stage Ripening Index — [Xavier, Rodrigues & Silva 2024, Foods 13(8):1150, doi:10.3390/foods13081150](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11049431/)
- Kaggle "Avocado Ripeness Classification Dataset" is a synthetic CSV simulating lab measurements, not images or real measurements; unsuitable as real evidence — [Kaggle](https://www.kaggle.com/datasets/amldvvs/avocado-ripeness-classification-dataset)
- A student GitHub project trained kNN on a 629-image subset of the Mendeley data and reports stages 4 and 5 are often confused (not peer-reviewed) — [GitHub ZOE-YO618/avocado-ripeness](https://github.com/ZOE-YO618/avocado-ripeness)

**Models and accuracy**
- Xavier et al. 2024: transfer-learned AlexNet and ResNet-18; ripening-stage accuracy 88.8% and 96.7% of predictions within half a stage when using the best side of each fruit; shelf-life estimates averaged 0.92 days from actual, model predictions 0.96-day deviation (Europe PMC abstract) — [Foods 2024, doi:10.3390/foods13081150](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11049431/). **Conflict:** a search snippet reported 76.90% (AlexNet) and 78.40% (ResNet-18); this is likely the per-image accuracy before the "best side" aggregation, but the full text could not be fetched to confirm — [ResearchGate copy](https://www.researchgate.net/publication/379748975_Shelf-Life_Management_and_Ripening_Assessment_of_'Hass'_Avocado_Persea_americana_Using_Deep_Learning_Approaches)
- Lee, Li & Ma 2025: 1,400 smartphone images over 8 days at room temperature; ground truth firmness by texture analyser; ResNet CNN regression R² = 0.919 vs random forest 0.860 and SVR 0.818; CNN and vision transformer fresh-vs-rotten classification >84% accuracy; LIME for explanation. Cultivar not stated in the abstract record — [Current Research in Food Science 11:101196, doi:10.1016/j.crfs.2025.101196](https://pmc.ncbi.nlm.nih.gov/articles/PMC12476098/)
- A 2026 IJFST paper reports image processing plus MLP, SVR and kNN for avocado ripeness (title only seen; metrics not retrieved) — [Int J Food Sci Technol 61(1) vvag005](https://academic.oup.com/ijfst/article/61/1/vvag005/8425003)
- UAV close-range imagery with YOLOv8 for in-orchard Hass ripeness detection; classifier trained on 20,231 cropped fruit images derived from 14,710 images across five stages (no public data link found) — [ScienceDirect S2772375526007720](https://www.sciencedirect.com/science/article/pii/S2772375526007720)
- A 2026 high-school journal article (NHSJS) re-uses the photographic dataset with ResNet-18 regression of days remaining and adds storage condition as input; NHSJS is a student journal, treat as weak evidence — [NHSJS 2026](https://nhsjs.com/2026/storage-conditions-improve-deep-learning-prediction-of-remaining-avocado-shelf-life/)
- Arzate-Vázquez et al. 2011 (computer vision, Hass): firmness fell from 75.43 to 2.63 N over 12 days, but skin colour stayed essentially unchanged for the first 6 days; a* was the most useful feature, giving >80% classification into three maturity stages — [Food Bioprocess Technol, doi:10.1007/s11947-011-0595-6](https://link.springer.com/doi/10.1007/s11947-011-0595-6)
- Cox et al. 2004: Hass skin goes green to purple to black with decreasing L*, chroma and hue, driven by cyanidin 3-O-glucoside, studied vs firmness at 15, 20 and 25 °C — [Postharvest Biol Technol (IIR record)](https://iifiir.org/en/fridoc/skin-colour-and-pigment-changes-during-ripening-of-hass-avocado-fruit-123854)

**Hyperspectral days-to-ripe**
- Han et al. 2023: HSI 388–1005 nm (462 bands) on 316 Hass and 160 Shepard mature unripe fruit. PLSR R² 0.76 / RMSE 1.20 d (Hass); DCNN regression R² 0.77 / RMSE 1.43 d (Hass); DCNN classification 67.28% accuracy, RMSE 1.52 d (Hass). PLS was as good as or better than the deep net — [Precision Agriculture, doi:10.1007/s11119-023-10022-y](https://link.springer.com/article/10.1007/s11119-023-10022-y)
- Same group, Horticulturae 2023 (Hass only, spectral-spatial residual CNN): mean error 1.17 days per fruit on test set — [Horticulturae 9(5):599](https://mdpi.com/2311-7524/9/5/599); [ResearchGate](https://www.researchgate.net/publication/370909525_Estimating_the_Ripeness_of_Hass_Avocado_Fruit_Using_Deep_Learning_with_Hyperspectral_Imaging)
- 2025 Postharvest Biology and Technology paper develops a method and AI algorithm for postharvest ripening-time prediction from HSI, aimed at reducing bands for cheaper multispectral packhouse sensors (metrics not retrieved; page returned 403) — [ScienceDirect S0925521425005411](https://www.sciencedirect.com/science/article/pii/S0925521425005411)
- DeepHS Fruit: about 5,000 hyperspectral recordings of avocado, kaki, kiwi, mango and papaya with ripeness and firmness category labels (avocado subset reported as 461 images in one summary) — [Varga et al., arXiv 2104.09808](https://arxiv.org/pdf/2104.09808); [Hyperspectral benchmark arXiv 2309.11122](https://arxiv.org/pdf/2309.11122)

### Inferences
- The tomato hue pipeline can be reused on the Mendeley Hass photos to produce hue (or better, a*/L*) time courses per fruit at three storage temperatures without new experiments, giving a far larger observation set than five tomato time points. Whether per-fruit identity is recoverable from file names must be checked.
- For Hass, a hue-only observation equation is risky in the first days of ripening (colour lags firmness; Arzate-Vázquez). The mechanistic model's hue output should be compared with image hue mainly in the later phase, or a* used as the observed variable.
- The firmness-from-image R² of 0.919 is within one study at one temperature; it is an instrument calibration, not a general model.

### Gaps
- Mendeley landing page could not be fetched: exact licence text, file structure, and whether firmness/colour measurements are included were not confirmed.
- Lee et al. 2025 cultivar (Hass or not) not confirmed in the abstract.
- Donetti & Terry (2012) reportedly found that origin and harvest season change the hue–firmness relationship in Hass; seen only in a secondary search summary, no primary URL verified.
- No study found that publishes per-fruit HSV hue time courses for Hass in a form directly comparable to the tomato pipeline's output.

## 2. Non-destructive sensing + ML: NIR/Vis-NIR dry matter, hyperspectral, acoustic firmness, e-nose/ethylene, other

### Takeaway
NIR prediction of Hass dry matter (DM) is the most mature application (PLS, R² about 0.75–0.88, RMSEP about 1.2–1.8% DM) and is the industry harvest-maturity standard; deep learning beats PLS only with several hundred or more samples. DM only weakly explains ripening time (R² = 0.25 across season), so it is a useful covariate for between-batch variation, not a strong predictor.

### Cited Findings
**NIR dry matter**
- Clark et al. 2003: Hass DM by NIR; interactance mode better than reflectance; PLS on all harvests combined (n = 239) R² 0.88, RMSEP 1.8% DM — [Postharvest Biol Technol 29:300–307, PDF on avocadosource](http://www.avocadosource.com/Journals/Elsevier/phbiotech_2003_29_300-307_Clark.pdf); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521403000462)
- Olarewaju et al. 2016: NIR + PLS predicted mesocarp DM and moisture accurately; multi-season training and cross-orchard robustness tested; oil content models weak (RPD < 1.0) — [Scientia Horticulturae 199:229, doi:10.1016/j.scienta.2015.12.047](https://www.sciencedirect.com/science/article/abs/pii/S0304423815303721)
- Rodríguez et al. 2023: NIRS scanning peduncle, equator, base; calibration and validation across orchards and two harvest cycles; DM means 24.47–24.79%; validation R² 0.75, SEP 1.62% — [Plants 12(17):3135, doi:10.3390/plants12173135](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10490472/)
- A stacked-ensemble NIR study (900–1,700 nm, 70 Hass and Fuerte samples) states earlier avocado NIR work typically reached R² about 0.70–0.80 for DM, firmness and lipids — [IJAI](https://ijai.iaescore.com/index.php/IJAI/article/download/30340/15204)
- Passos & Mishra ("Deep Tutti Frutti", multi-fruit NIR: apple, kiwi, mango, pear; no avocado): CNNs begin to outperform PLS at roughly 500 training samples — [WUR record](https://sidalc.net/search/Record/dig-wur-nl-wurpubs-621757); mango 1D-CNN benchmark RMSEP 0.77% FW with public dataset — [Mendeley mc9jshwb38](https://data.mendeley.com/datasets/mc9jshwb38)
- An avocado CNN DM result of R² 0.91 appeared in one search summary but no primary paper was located; do not cite it.

**DM as a ripening covariate**
- Burdon et al. 2015: 3 orchards × 3 harvests × 150 fruit (900 used for ripening), ripened at 20 °C without cold storage, DM by NIR. Higher DM associated with shorter ripening time across the season but R² = 0.25; within a harvest the relation was unclear; similar-DM fruit from different orchards ripened at different times — [Acta Hort 1091:291–296, doi:10.17660/ActaHortic.2015.1091.36](https://ishs.org/ishs-article/1091_36/)
- DM is the legal/commercial maturity standard in many producing countries; Colombian work proposed a 23.5% minimum for Hass; Mexican late-season fruit exceed 28% — [Antalya study (AGRIS)](https://agris.fao.org/search/en/records/68518650f5c6905d1ff24409); [Agronomía Colombiana](https://revistas.unal.edu.co/index.php/agrocol/article/view/46031); [Fruits, Mexico harvest-date study](https://resolve.cambridge.org/core/journals/fruits/article/effect-of-harvest-date-and-ripening-degree-on-quality-and-shelf-life-of-hass-avocado-in-mexico/7E44B84C645CA2AEEF38070E40BB95C6)

**Acoustic / firmness sensors**
- Peer-reviewed: acoustic firmness correlated less well with penetration force in avocado than in mango (Shmulevich et al.); acoustic measurement more suitable once ripening has begun; Vis-NIR + acoustic fusion reduced firmness prediction error by 21% (2021 Infrared Physics & Technology) — summarised from [Non-destructive fruit firmness sensors review, Span J Agric Res](https://sjar.revistas.csic.es/index.php/sjar/article/view/125) and [WUR edepot](https://edepot.wur.nl/554492) (individual primary papers not fetched)
- **[non-peer-reviewed / marketing]** Aweta Acoustic Firmness Sensor marketed as a "ready to eat" sensor for avocado, combined with impact measurement; no accuracy figures given — [ITFNet 2016](https://www.itfnet.org/v1/2016/03/spain-innovative-tropical-fruit-ripeness-testing-technology/)

**Other sensors with ML**
- Handheld Raman: 1,274 spectra with paired firmness/internal quality; two-layer 1D-CNN ROC-AUC 0.831; SVM/RF with SMOTE ≥ 0.786 — [Lee et al., Food Chemistry 505 (2026), doi:10.1016/j.foodchem.2026.148061](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1016/j.foodchem.2026.148061&format=json)
- Magnetic induction spectroscopy: 60 avocados, 100 kHz–3 MHz, 22-day ripening, three stages — [Lu et al., Sensors 25:4195 (2025), doi:10.3390/s25134195](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.3390/s25134195&format=json)
- E-nose / room ethylene sensing: only commercial evidence found (see Section 3).

### Inferences
- DM is the most realistic extra input for the Gwanpua model: it could be used as a covariate on the initial climacteric state (fclim_0) or on rate constants per batch, but with R² = 0.25 it will explain only a minority of batch variation. It should be tested as a hypothesis, not hard-coded.
- PLS remains the right baseline for small spectral datasets (< ~500 fruit); deep models are not justified at the scale of a student project.

### Gaps
- No open Hass NIR spectra + DM + ripening-time dataset was found.
- No peer-reviewed accuracy for Aweta, Sinclair or similar commercial acoustic/impact firmness testers on Hass was found.
- No peer-reviewed e-nose study specific to Hass ripening was retrieved.

## 3. Ripening-time / shelf-life decision support and commercial examples

### Takeaway
Commercial systems (Apeel/Impact Vision hyperspectral, OneThird spectral scanners, Strella ethylene/CO2 room sensors with ML, Hazel 1-MCP) exist, but none publishes peer-reviewed accuracy. The peer-reviewed analogues (Han et al. HSI; Xavier et al. images) report about 1–1.5 days error for days-to-ripe.

### Cited Findings
- **[marketing]** Apeel (via acquired Impact Vision): hyperspectral Vis-NIR imaging with a "global avocado ripeness model" trained on tens of thousands of avocados; RipeFinder consumer display ("ready in about 4 days") — [The Spoon](https://thespoon.tech/doing-avocado-eaters-a-solid-the-world-over-apeel-introduces-avocado-freshness-scanning-system/); [FreshPlaza](https://www.freshplaza.com/north-america/article/9471743/new-technology-non-destructively-determines-ripeness-of-avocados)
- **[marketing]** OneThird (NL): spectral scanners compare a fruit fingerprint with a database; in-store and QC lab versions shown at CES 2023 — [The Spoon](https://thespoon.tech/these-new-scanners-will-help-us-all-from-squeezing-and-damaging-the-avocadoes/)
- **[marketing]** Strella Biotechnology: ethylene sensors in storage/ripening rooms; banana and avocado ML algorithms to set ripening-agent dose; founder says ethylene and CO2 are key avocado signals; claimed use by half of US apple/pear packers — [Freethink](https://www.freethink.com/hard-tech/ethylene-gas-sensors)
- **[marketing]** Hazel Technologies: 1-MCP sachet releasing up to three weeks; Mission Produce "AvoLast" adds 2–4 days before ripening — [PackagingInsights 2019](https://packaginginsights.com/news/big-innovation-small-package-us-start-up-that-slows-avocado-ripening-secures-us13m-funding.html); [OEM Magazine](https://www.oemmagazine.org/home/article/21172324/insert-extends-avocado-shelf-life-by-two-to-four-days-for-mission-foods)
- Peer-reviewed: 1-MCP extended avocado shelf life by 12–20 days depending on variety (University of Florida) — [Proc Fla State Hort Soc](https://journals.flvc.org/fshs/article/download/133863/137841/246670)
- Peer-reviewed days-to-ripe benchmarks: Han et al. 2023 RMSE 1.20 d (PLSR, Hass) — [doi:10.1007/s11119-023-10022-y](https://link.springer.com/article/10.1007/s11119-023-10022-y); Xavier et al. 2024 about 0.92–0.96 d shelf-life error — [doi:10.3390/foods13081150](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11049431/)

### Inferences
- Strella's approach (room ethylene/CO2 + ML to set treatment) is the closest commercial analogue to a Gwanpua-type ethylene model; a mechanistic model could provide the physically constrained forecast that such systems approximate statistically.
- Any claim the project makes should use the peer-reviewed ~1-day error as the benchmark, not company claims.

### Gaps
- No independent validation of Apeel, OneThird or Strella accuracy on Hass was found; company status after 2023 was not checked.
- No peer-reviewed ripening-room control study using ML for avocado was found.

## 4. ML as a measurement instrument feeding a mechanistic model (data assimilation)

### Takeaway
No published study was found that couples ML-derived avocado measurements to a mechanistic ripening ODE through Kalman filtering or similar assimilation. The adjacent evidence supports a simpler route: use calibrated ML sensors (image hue/a*, image firmness, NIR DM) as extra observation channels with stated measurement error, and handle season/orchard drift by recalibration.

### Cited Findings
- Crop-model data assimilation reviews cover Kalman filter variants, stress uncertainty characterisation, and note assimilation can compensate for calibration errors (field crops / satellite, not fruit) — [SciELO preprint](https://preprints.scielo.org/index.php/scielo/preprint/download/8033/14999/15594)
- Pear NIR: adding about 10 samples from a new batch already improved predictions (recalibration vs filtering) — [phtnet re302](https://www.phtnet.org/research/download/pdf/re302.pdf); citrus: bias correction and spiking improved cross-orchard robustness — [Sapientia UAlg](https://sapientia.ualg.pt/bitstreams/5ca9b35c-de9a-47f1-bb9e-2bfadd52f4e2/download)
- Spectral calibration for fresh fruit usually needs multi-season data — [Massey kiwifruit thesis](https://mro.massey.ac.nz/server/api/core/bitstreams/ada4b28b-57ef-4ad8-8f77-fad3dcf9e9c7/content); multivariate calibration review covering transfer and validation — [phtnet re573](https://www.phtnet.org/research/download/pdf/re573.pdf)
- Measurement-error magnitudes available to use as observation noise: NIR DM RMSEP 1.2–1.8% DM ([Clark 2003](http://www.avocadosource.com/Journals/Elsevier/phbiotech_2003_29_300-307_Clark.pdf); [Rodríguez 2023](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10490472/)); image firmness R² 0.919 ([Lee 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12476098/)); HSI days-to-ripe RMSE 1.2–1.5 d ([Han 2023](https://link.springer.com/article/10.1007/s11119-023-10022-y))

### Inferences
- Practical pattern for this project: (1) calibrate the image-hue (or a*) and image-firmness instruments against destructive reference data; (2) carry their error (RMSE) into the mechanistic model's residual weights; (3) fit Gwanpua parameters to measured ethylene plus ML-derived hue/firmness series; (4) use NIR DM as a batch covariate on fclim_0. This matches the project rule that ML-generated values are measurements with error, never independent synthetic "data".
- Sequential assimilation (EnKF / particle filter) on per-fruit image series is novel for avocado but has no direct precedent; frame it as exploratory.
- Instrument outputs from models trained on one dataset (e.g., Mendeley photos) must not be treated as independent of that dataset when validating.

### Gaps
- No avocado or tomato example of Kalman / particle-filter assimilation into a ripening ODE found.
- No published per-fruit measurement-error distribution for HSV hue from photographs of Hass.

## 5. Open Hass datasets (images, spectra, firmness/hue time courses)

### Takeaway
Only one sizeable open Hass dataset was confirmed: the Mendeley photographic ripening set (14,710 images, 478 fruit, CC BY 4.0, per search summary). Hyperspectral data exist in the multi-fruit DeepHS set; no open Hass NIR/DM or ethylene time-course dataset was found.

### Cited Findings
- Mendeley 'Hass' Avocado Ripening Photographic Dataset: 14,710 images, 5 labels, daily, three storage conditions, CC BY 4.0 (licence from search summary; page fetch failed) — [Mendeley Data 3xd9n945v8](https://data.mendeley.com/datasets/3xd9n945v8/1); paper [doi:10.3390/foods13081150](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11049431/)
- DeepHS Fruit hyperspectral dataset: ~5,000 recordings across avocado, kaki, kiwi, mango, papaya, ripeness/firmness labels — [arXiv 2104.09808](https://arxiv.org/pdf/2104.09808); [arXiv 2309.11122](https://arxiv.org/pdf/2309.11122)
- Kaggle avocado ripeness CSV is synthetic — [Kaggle](https://www.kaggle.com/datasets/amldvvs/avocado-ripeness-classification-dataset)
- Mango NIR DM dataset (useful methodological template, not avocado) — [Mendeley mc9jshwb38](https://data.mendeley.com/datasets/mc9jshwb38)

### Inferences
- The Mendeley set is the only realistic way to test the reused hue pipeline on Hass at scale, and its three storage temperatures could test the Arrhenius part of the model qualitatively (stage timing vs temperature), but it has no ethylene measurements, so it cannot constrain the ethylene states directly.

### Gaps
- DeepHS licence and avocado-subset size (461 reported in one summary) not verified.
- No open Hass ethylene + firmness + hue time-course dataset found; the Gwanpua 2018 data themselves were not located in a repository.
- Licences for the UAV (2026) and Han et al. HSI data not found; likely not public.
