# Data recovery and missing records

**No original chamber or fruit-assay records were recovered.** The published paper, figure traces and audit ledger support the existing replay. I found no matched pre-dose measurements and later efflux series that would test a barrel-level starting-maturity model under the Hass protocol.

## What is available

| Source | What it contains | How it can be used |
| --- | --- | --- |
| [Gwanpua, Qian and East (2018)](https://doi.org/10.1016/j.postharvbio.2017.10.002), §§2–4, Tables 1–2, Figs. 2, 3 and 8 | The methods, one shared January 2017 harvest, plotted outlet readings, efflux means from five fruit, and fitted parameters. Figs. 6–8 also summarize firmness and hue. The initial quality plots include a 30-fruit group. Table 2 reports fitted starts, including treatment-averaged firmness and hue estimates. | Reference for the clock, assay, and equations. Published means and fitted starts lack the raw links between baseline fruit, barrel and later efflux. |
| [Chamber recovery](../chamber_ethylene/README.md), [coverage](../chamber_ethylene/coverage.csv), and [marker traces](../chamber_ethylene/reconciled_points.csv) | Two reads of graph markers and linear replay inputs. The existing verifier checked 122 marker rows, 12 barrels and 17 replay variants. | Five complete development replays. T01, T04 and T09 have named scenarios. T10 and T11 remain same-harvest cases already scored. |
| Frozen Hass audit in the local project mirror and [Step 3 primary table](../step_3/brief_audit/verified/primary_observations.csv) | The 140-row audit has 55 Figure 3 means in nine barrels, ten retained Figure 8B means in T10/T11, 69 Eaks rows and six Mena-Chacón means. The primary table joins 30 Figure 3 means to five checked gas histories. | Source links and model checks. The assay data come from figures. A source row ID does not identify a fruit or replicate. |
| [Workspace Hass reference export](../../../results/dataset_audit/20261029_final/hass_reference_ml.csv) and project spreadsheet compilations | Compiled values and derived units. The reference export marks graph-derived observations `digitized_real`. | Trace audit and study-specific checks. A row in the compiled sheets does not recover a lab reading or a missing clock. |
| [Eaks (1983)](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf) and [Mena-Chacón et al.](https://www.scielo.org.mx/scielo.php?lng=es&nrm=iso&pid=S1027-152X2025000100012&script=sci_arttext&tlng=en) | Separate studies with cold storage or maturity contrasts, different assay maps, and different time origins. The audited Mena table contains endpoint means. | Biological context or separate study checks. Neither audited set gives the linked starts, forcing and later curves needed for this V3 test. |

The source and workspace copies of the Gwanpua paper had the same SHA-256. The 11-page PDF contained no embedded attachment, associated file or file-attachment annotation. The simulated lines in the paper and the project's synthetic curves do not enter the recovery inventory as observations.

## Public search record

| Where I looked | Search and result |
| --- | --- |
| [Elsevier article preview](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075) | Exact title, DOI `10.1016/j.postharvbio.2017.10.002`, article ID `S0925521417306075`, and author names with `supplementary`, `dataset`, and `mmc`. The indexed preview identified the paper. A direct supplement-text check returned an access error. The accessible preview and local paper did not yield a data file. |
| [Massey Research Online](https://mro.massey.ac.nz/), [Mendeley Data](https://data.mendeley.com/), [Zenodo](https://zenodo.org/), [Figshare](https://figshare.com/) and [Dryad](https://datadryad.org/) | Exact-title, DOI and author searches, including a Qian thesis search and site-restricted searches. No indexed record linked raw measurements to this study. Some direct search and metadata endpoints, including DataCite and Crossref queries, were inaccessible. This search does not rule out a restricted or unindexed deposit. |
| [Hass photographic dataset](https://data.mendeley.com/datasets/3xd9n945v8/1), [Vis–NIR Zenodo record](https://zenodo.org/records/18606915) and [Hass physiology BioProject](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA754775/) | The first has fruit images and stage labels. The Zenodo record lists a paper PDF. The BioProject lists sequence reads. These sources can inform trait measurement. I did not find a joined chamber and efflux series for V3 in them. |
| [Dehydration and ripening study](https://www.tandfonline.com/doi/full/10.1080/01140671.2022.2054827) | Reports individual ethylene curves for 16 fruit and harvest MRI measures under two drying regimes. This is a lead for a separate fruit-level study if numerical curves, matched baselines and assay metadata are obtained. Its treatments differ from the two inlet doses, and it cannot restore T07 or supply the proposed blind-harvest test. |
| [Hernández et al. harvest-metabolite study](https://doi.org/10.1016/j.postharvbio.2020.111457) and [Arpaia et al. temperature and ethylene study](https://doi.org/10.1016/j.postharvbio.2018.02.015) | Related data on softening or postharvest treatment. The accessible records did not establish an outlet, pre-dose baseline and later efflux join for the V3 task. |

## Ask for these records in order

| Priority | Missing record | Acceptance check |
| --- | --- | --- |
| 1 | **T07** at 5 °C in air, nominal inlet below 0.05 µL/L. Measured outlet ethylene from barrel assignment through storage day 25, with original timestamps, concentration units and instrument flags. | Match the treatment and clock to Table 1 and the assay IDs. Check coverage from day zero through day 25. Review gaps and values below detection before fixing an interpolation rule. The partial marks at days 0, 4, 11 and 15 do not meet this gate. |
| 2 | Timestamped inlet and outlet records for the other Fig. 2 and 8A barrels, plus flow, free gas volume, fruit load, temperature, pressure and sampling or opening logs. | Match logged setpoints to each barrel. Verify outlet identity, time units, calibration and operating conditions. Use logs to replace or test trace assumptions only after that check. |
| 3 | Fig. 3 and 8B jar-assay readings, ideally one row per fruit and sample. Include start/end times, jar blank and headspace, fruit mass, assay temperature, calibration, low-range limits, exclusions and the meaning of any error bars. | Recompute efflux and mean/standard error on known sample groups. Map records to published points and retain all exclusions with reasons. |
| 4 | Pre-dose ethylene, firmness, color, dry matter, mass, harvest and transport records with IDs, time, sampling method and group assignment. | Verify the measurement predates exposure. Link it to the later barrel or to a documented matched companion sample. Record any treatment or fruit replacement before the first measurement. |
| 5 | Harvest and replicate keys, plus any comparable runs from other harvests. | Verify orchard or lot and pick event. Confirm independent barrels and independent harvests. Figure 8 fruit from the January 2017 batch remain in that harvest. |

## If files arrive

Keep the originals read-only. Record their source, access terms, date and SHA-256. Build separate tables for harvest, barrel, fruit, chamber samples, jar samples and baseline assays. Preserve source IDs and units. Keep original timestamps beside elapsed time since barrel assignment. Record below-limit values and gaps as flags. Check a joined sample with the lab before creating a new replay or analysis table.

A T07 outlet recovery alone could unlock a complete-input replay after these checks. A linked start and response from the 2017 harvest could support a within-harvest pilot for V3. A new-harvest test still needs comparable independent harvest records. If those records cannot be recovered, use the [new-experiment protocol](experiment_protocol.md). The [author request](author_request.txt) is ready to review.
