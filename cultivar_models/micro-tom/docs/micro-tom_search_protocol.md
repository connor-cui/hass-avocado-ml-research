# Micro-Tom arm: Phase 1 search and inventory protocol

AI-written (Claude), 2026-12-08. Written and committed **before** the Phase 1 searches are run. Changes after the
first search run are logged in `micro-tom_deviations_log.md` with the reason. It implements brief Phase 1 and the
pipeline notes (`research_notes/Next two tomato cultivars pipeline/research_grade_pipeline.md`, Phase 1). The
inventory is **metadata only**: nobody in this arm opens a Micro-Tom ethylene curve or value at this stage.

## 1. Who may read what (exposure control)

- **Seen clusters** (values already in the project's integrated workbook): USP Sao Paulo and Tsukuba/Okayama. They
  can only be development clusters. Their papers' Methods and figure captions may be read by the main session.
- **Every other paper is treated as one that could hold a test cluster**, including Toulouse and any paper found by
  the search. The main session reads **nothing** from these papers (no abstract, figure, results text or
  supplement). It sees only bibliographic fields (DOI, title, journal, year, authors, affiliations, licence) and the
  design facts reported by a metadata-only subagent.
- **Metadata-only subagents** may read Methods, figure legends and design text, and report only: cultivar and seed
  source, genotype (wild type or not), treatment and control type, detached or on-vine, harvest stage and its
  definition, storage temperature (stated value or "not stated"), time axis and day 0, number of time points,
  replicates and error type, enclosure and assay method, printed ethylene units and fresh/dry basis, colour metric,
  figure or table ID, data access and licence, author list and affiliations, statements of shared fruit or re-use.
  They never report values, curve shapes, peak days, whether a peak occurred, or any treatment effect or outcome.
  If they meet such a statement they write "outcome statement present: yes" without its content.
- Programmatic screening may scan open full text for keywords and return yes/no flags only (never text).
- Abstracts are never requested from the APIs (Europe PMC `resultType=lite`; OpenAlex `select` without the abstract
  field; Crossref output printed without its `abstract` field).

## 2. Sources and strings (run date recorded in the yield table)

Web of Science, Scopus and CAB Abstracts are not available to this project (no subscription); this is recorded as a
gap. Google Scholar is not used as a principal source because its results cannot be reproduced.

| # | Source | Query | Scope |
|---|---|---|---|
| S1 | Europe PMC REST (includes PubMed/MEDLINE, PMC full text, Agricola records) | `("Micro-Tom" OR "MicroTom" OR "Micro Tom") AND ethylene AND (fruit OR ripening) AND (postharvest OR "post-harvest" OR storage OR stored OR "after harvest" OR detached OR harvested)` | full text and records, 1995-2026 |
| S2 | Europe PMC REST | `TITLE_ABS:("Micro-Tom" OR "MicroTom" OR "Micro Tom") AND TITLE_ABS:(ethylene OR ripening)` | title/abstract field search, 1995-2026 (the main session does not see the abstracts) |
| S3 | OpenAlex API | `search=Micro-Tom ethylene` and `search=MicroTom ethylene ripening`, filter `publication_year:1995-2026` | all works |
| S4 | Crossref REST | `query.bibliographic=Micro-Tom tomato ethylene postharvest storage ripening`, first 200 by relevance | all works with DOI |
| S5 | Regional sources (supplementary): J-STAGE, SciELO, KoreaScience, AGRIS, CNKI | "Micro-Tom" with ethylene / ripening / storage (and native-language equivalents where the site supports them) | as available; failures recorded |
| S6 | Snowballing, one round each way (Wohlin 2014) | Backward: references of every included paper (OpenAlex `referenced_works`, Crossref `reference`). Forward: works citing them (OpenAlex `cites:`) | from every paper graded A, A- or B in the inventory |

Repositories (Zenodo, Dryad, figshare, Mendeley Data) were searched on 2026-12-08 by the inventory note; re-run here
with "Micro-Tom ethylene".

## 3. Screening (design facts only; never outcomes)

1. **Record screen** (main session, bibliographic fields only): keep any record that could involve Micro-Tom fruit
   and ethylene. Exclude only when the title or journal shows it is clearly not about tomato fruit (for example,
   roots, leaves, pathogens on leaves, non-tomato species) or is a duplicate record. Reason recorded per exclusion.
2. **Design screen** (programmatic flags where open full text exists, then a metadata-only subagent): a record
   becomes an inventory row if it reports ethylene production of **detached Micro-Tom fruit** that are wild type and
   untreated (or an air, mock or untreated control), at **two or more postharvest time points or stages**.
   On-vine stage series and sparse series are kept as rows with their grade (grades as in the starting inventory:
   A, A-, B, C, D); nothing is dropped for sparseness.
3. **Grades** describe design only. Final eligibility and quality weights are decided in the protocol (Phase 2).

## 4. Lab-cluster rule (fixed here, before the extended inventory exists)

Written now so that it cannot be tuned to the counts the inventory will show. The protocol (Phase 2) adopts it
unchanged; any change needs a logged deviation and the student's approval at the freeze.

Two papers belong to the **same cluster** if any of these holds (clusters are the connected groups that result,
so links chain):

- **(a) Same PI:** one person is a PI on both papers. "PI" = the last author or a corresponding author.
- **(b) Same institute of measurement:** the fruit were grown and ethylene measured at the same institute
  (university department or research centre; a whole university counts as one institute when the departments
  involved are not named), as stated in the Methods or the PI's affiliation.
- **(c) Two or more shared authors:** at least 2 people appear in both author lists (any position).
- **(d) Shared germplasm or growth chamber:** the papers state the same seed lot, plants, fruit batch or growth
  chamber. Using seed from the same stock centre (for example TGRC, NBRP TOMJPF00001) or from another lab does **not**
  by itself link papers.

A single shared co-author who is not a PI on both papers does not link papers. **Named stricter sensitivity
("strict clusters"):** papers are also linked when a person who is a PI on one paper is an author of the other. Both
cluster structures are reported; the primary structure is the rule above. Cross-cultivar labs (a cluster that also
appears in another cultivar's inventory) are recorded, not merged across cultivars.

## 5. Prior-exposure record (per series)

For every series, record what any session has read, digitised or seen, from: the old integrated workbook
(`data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`), `data/experimental/ailsa_craig/`,
`data/metadata/artifact_catalog.json`, `git log --all -- data/`, and research notes or reports. The check reports
presence (which paper, which file) and, for notes, whether an outcome is stated (yes/no); a metadata-only subagent
reads notes for outcome statements so that the main session does not.

## 6. Outputs

- `data/micro-tom_inventory.csv`: one row per dataset (series), with the columns the brief requires: ID, DOI (Crossref
  checked, or repository record labelled "no DOI"), figure, lab cluster (primary and strict), temperature, start
  stage, number of points, units and basis (fresh/dry), enclosure, colour metric, access, licence, grade, exposure.
- `data/micro-tom_search_log.csv` (queries, dates, yields), `data/micro-tom_screening.csv` (every record with its
  screening decision and reason), `data/micro-tom_duplicates.csv` (linked pairs with the evidence),
  `data/micro-tom_clusters.csv` (cluster table with PIs, institutes, author links and a relatedness row).
- `docs/micro-tom_inventory.md`: PRISMA-style flow counts, search gaps, cluster counts, the claim-ceiling check.
- Acceptance check: flow counts add up; every series has a cluster ID; every duplicate pair is linked; the count of
  independent clusters is reported; the inventory files are hashed in `micro-tom_protocol_hashes.md`.
