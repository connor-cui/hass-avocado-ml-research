# Momotaro arm, Phase 1: search protocol (written and committed before the search runs)

AI-written (Claude), 2026-12-08. Governs Phase 1 (metadata-only inventory). Written after the Phase 0 claim page was
approved (SHA-256 f1eea4d5...dedf789) and before any Phase 1 search was run.

## 1. Aim

Find every published dataset that could hold a detached, postharvest ethylene time series of Momotaro-series tomato
fruit, and record its metadata (never its values), so that Phase 2 can apply the protocol's rules and the go/no-go
check. Also record colour-only and stage-only Momotaro ethylene papers, as excluded rows, so the flow counts are
complete.

## 2. Order of work (each step committed before the next reports)

1. **Prior-exposure check (done 12-08, before this protocol was committed):** `data/experimental/
   Ethylene_Integrated_536_With_Hue.xlsx` (all 26 XML parts scanned for Momotaro labels and the candidate first
   authors), `data/experimental/ailsa_craig/`, `data/metadata/artifact_catalog.json` (both by text search) and
   `git log --all -- data/`: **no Momotaro series found.** Prior exposure is therefore only what section 7 of the
   claim page lists.
2. **Cultivar-group membership, from breeding and seed-source records only** (`docs/momotaro_cultivar_group.md`):
   which named F1 cultivars belong to the 'Momotaro' series, and their breeder and release, fixed and hashed before
   any metadata about a possible test paper is reported. The subagent doing this opens no ethylene or ripening paper.
3. **Database searches** (section 3), by subagents that follow the information rules in section 5.
4. **Metadata-only design checks** of every paper that could hold a test cluster (anything outside the development
   cluster NARO NFRI / Chiba / Iwate), including the go/no-go papers (Hokkaido, Korea, Okayama, Seoul Tech and any
   new one), by a separate subagent.
5. **Development cluster papers:** methods and figure captions only (no figure, no values); may be read by this
   session or by a subagent.
6. Inventory, screening table, duplicates table, cluster table, flow counts, then hash.

## 3. Sources and search strings

All years up to the search date (2026-12-08). Each query is logged with database, exact string, date and number of
hits in `data/inventory/momotaro_search_log.csv`.

| Source | Role | Notes |
|---|---|---|
| Europe PMC (REST, full text where available) | principal (English) | |
| Crossref (`query.bibliographic`) | principal (English); DOI checks | |
| J-STAGE (search API and site search, English and Japanese) | principal (Japanese journals) | |
| CiNii Research | principal (Japanese, including bulletins and theses) | |
| AGRIS (FAO) | principal (agricultural, includes Korean and Japanese records) | |
| KoreaScience and KCI (Korea Citation Index) | principal (Korean) | Korean terms |
| CNKI | attempted (Chinese) | record if inaccessible without login |
| HUSCAP and other Japanese university repositories found via CiNii | targeted | |
| Google Scholar | supplement only (not reproducible; Gusenbauer & Haddaway 2020) | |

**Cultivar terms** (OR): Momotaro, Momotarou, Momotarō, "Momotaro York", "Super Momotaro", Supermomotaro, "House
Momotaro", and any further member names fixed in step 2; Japanese 桃太郎, モモタロウ, ももたろう; Korean 모모타로,
도태랑 (Dotaerang, to be checked in step 2), 슈퍼도태랑; Chinese 桃太郎.

**Ethylene terms** (AND): ethylene; エチレン; 에틸렌; 乙烯. Optional narrowing terms (OR): postharvest, storage,
ripening, climacteric, respiration; 貯蔵, 追熟, 収穫後, 成熟; 저장, 수확후, 숙성; 贮藏, 采后, 成熟.

**Snowballing:** one round backward (reference lists) and forward (citing papers: Europe PMC citations, Crossref
`is-referenced-by-count` where listed, Google Scholar "cited by" as a supplement) from every included or possible
row, plus the reference list of the Chiba group's 2026 review (doi:10.1016/j.compag.2026.111519) via Crossref
metadata.

## 4. Screening (metadata only)

A record is **kept as a candidate row** if it reports ethylene production (rate or cumulative) of fruit of a
Momotaro-series cultivar (as fixed in step 2) or a cultivar whose identity is unclear but possibly Momotaro-series.
Each candidate row gets: DOI checked on Crossref (or the repository record, labelled "no DOI"), figure or table,
lab cluster, country, temperature, start stage, number of ethylene time points and span, units and unit basis
(fresh or dry weight), enclosure method, air control present, treatment arms, colour metric, access, licence,
detached or on-vine, untreated wild type available, and what any session has read, digitised or seen. A record is
**excluded** with a reason (not Momotaro-series; no ethylene; on-vine only; single time point; duplicate; review)
and counted in the flow. Labels never exclude; qualification for G and the go/no-go are decided in Phase 2 by the
protocol, not here.

**Clusters:** shared PI or institute, or at least 2 shared authors across papers, or shared germplasm or growth
chamber, make one cluster. A lab that also appears in the Micro-Tom arm is recorded as such (from author and
affiliation metadata only; the Micro-Tom arm's files are not opened).

## 5. Information rules (binding on every subagent and on this session)

- For any paper that could hold a test cluster (outside NARO NFRI / Chiba / Iwate), this session reads nothing,
  abstract included. Subagents report only bibliographic fields and the design fields in section 4. They never
  report or quote values, curve shapes, peak days, trends, statistical results, conclusions or abstract sentences,
  and never write words such as "rose", "peaked", "increased" or "no climacteric" about a series.
- If a subagent cannot tell a design fact without describing an outcome, it reports "unclear" instead.
- Development-cluster papers: methods and captions only.
- No PDF, figure image or publisher supplement is committed. PDFs fetched for design checks go to a scratch folder
  outside the repository.
- Nobody is contacted; no author email is sent (drafts only, with the student's approval).

## 6. Outputs

`cultivar_models/momotaro/data/inventory/`: `momotaro_search_log.csv`, `momotaro_inventory.csv`,
`momotaro_screening.csv`, `momotaro_duplicates.csv`, `momotaro_clusters.csv`; summary and flow counts in
`docs/momotaro_inventory.md`; hashes in `docs/momotaro_protocol_hashes.md`.
