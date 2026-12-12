# Micro-Tom arm: prior-exposure audit (Phase 1, search protocol section 5)

AI-written (Claude), 2026-12-08. Produced by a metadata-only subagent that searched `data/experimental/` (including
the integrated workbook dump and `ailsa_craig/`), `data/metadata/*.json`, `git log --all`, `research_notes/`,
`reports/` and `docs/` of the worktree at tag `cultivar-pipeline-v1` + this arm's commits. It reports where each paper
appears, whether its Micro-Tom series was digitised, whether a figure image is stored, whether any note states an
outcome of the Micro-Tom series (yes/no only, never the content) and whether a session recorded viewing the figure.
The subagent itself unavoidably saw some values and outcome text; it reported none. The main session also saw
values of MT-01, MT-02 and MT-12 during its own workbook check (deviations log, 2026-12-08 incident row).

Abbreviations: INV = `research_notes/Next two tomato cultivars pipeline/micro_tom_inventory.md`; MTN =
`research_notes/Tomato cultivar ethylene datasets/micro_tom.md`; RIV = `research_notes/Tomato dataset usability
audit/rival_cultivars.md` (its lines 4-5 say figure axes were read by viewing PMC figure images); WB = the old
integrated workbook; MAIN-IMG = git-ignored `data/images/wt_research/source_figures/` in the main checkout.

| ID | Paper | Micro-Tom WT series digitised | Image stored | Outcome stated in a note | Figure viewed by a session | Exposure class |
|---|---|---|---|---|---|---|
| MT-01 | Mitalo 2023 | yes (WB, Fig 1D 20 C control; other arms pixel-read in `WT_synthetic_data_Claude/`) | MAIN-IMG | (seen) | yes (RIV:66) | **Seen** |
| MT-02 | Tobaruela 2021 | yes, Fig 1C (WB); Fig 6 not digitised | MAIN-IMG (Fig 1) | (seen) | yes (RIV:80) | **Seen** (Fig 6 series: same paper, figure viewed) |
| MT-03 | Cruz 2018 | no | no | — | yes (RIV:86) | Figure viewed (USP, development-only anyway) |
| MT-04 | Bianchetti 2017 | no | no | — | yes (RIV:108) | Figure viewed (USP) |
| MT-05 | Tobaruela 2024 | no | no | no | no | Not opened |
| MT-06 | Su 2015 (Toulouse) | no | no | **yes** (RIV:94-95) | yes (RIV:94) | **Partly exposed** |
| MT-07 | Hao 2015 (Toulouse) | no | no | **yes** (RIV:81, 101, 104; INV:180) | yes (RIV:101) | **Partly exposed** |
| MT-08 | Chen 2019 (Toulouse) | no | no | no | no | Not exposed |
| MT-09 | Chen 2020 (Toulouse) | no | no | no | no | Not exposed |
| MT-10 | Chirinos 2023 (Toulouse) | no | no | no | no | Not exposed |
| MT-11 | He 2025 (Sichuan/Toulouse) | no | no | no | no | Not exposed |
| MT-12 | Huang 2022 (SUSTech) | yes (WB, WT + Nr + slein2-1) | no (text only) | yes (RIV:119) | yes | **Seen** |
| MT-13 | Feng 2023 (Tianjin) | no | no | **yes** (MTN:153; RIV:112) | no | **Partly exposed** |
| MT-14 | Alegre 2020 (La Plata) | no | no | no | PDF opened, axis unit read (MTN:165) | Not exposed (design only) |
| MT-15 | Muller 2013 (Rosario) | no | no | **yes**, abstract level (MTN:175; RIV:123) | no | **Partly exposed** |
| MT-16 | Zhou 2024 (UC Davis) | no (ZHO24 in `ailsa_craig/` is a different paper, uhae234) | no | **yes, 12.5 C arm only** (INV:46, 82, 173; pipeline report:54; brief:245) | no (INV:86) | 12.5 C arm partly exposed; 20 C arm not exposed (claim page rule) |
| MT-17 | Ustun 2025 (Akdeniz) | no | no | no | no record of the figure; `ac_better_sources.md:123` records the full text as read by an earlier session, without mentioning the figure | Not exposed (full text read earlier; no outcome recorded) |
| MT-18 | Shiriaev 2023 (Pisa) | no | no | no | no | Not exposed |
| MT-19 | Kumaran 2025 (Volcani) | no | no | no (a report lists it among the "best time courses", a design label) | no | Not exposed |
| MT-20 | Albornoz 2024 (UC Davis) | no | no | no | no | Not exposed (chilling; out of domain) |
| MT-21 | Ezquerro 2023 (Valencia) | no | no | **yes** (INV:51) | no | **Partly exposed** |
| — | Ustun 2023 (doi:10.1002/jsfa.12129, Akdeniz group) | 5 Turkish cultivars only; Micro-Tom not among its 12 cultivars | no | n/a | no (closed access) | Not a Micro-Tom paper; Akdeniz cluster has prior project contact |
| — | APR25 = Aprilyanto 2025 (doi:10.1093/plphys/kiaf291) | WT digitised in WB, but the WT is **Moneyberg** (nor in Ailsa Craig), not Micro-Tom | yes | n/a | yes | Not Micro-Tom |
| — | Luengwilai 2012 | no (LUE10 in `ailsa_craig/` is a different 2010 paper) | no | no | no | Not opened |
| — | Mubarok 2016 | no | no | no | no | Not opened |

## Consequences for the split (to be applied by rule in the protocol)

- **Seen or partly exposed clusters cannot hold a primary test:** USP (MT-02/03/04), Tsukuba (MT-01), Toulouse
  (MT-06, MT-07 partly exposed), SUSTech (MT-12), Tianjin (MT-13), Rosario (MT-15), Valencia (MT-21).
- **Clusters with no recorded exposure of a Micro-Tom series:** UC Davis (20 C arm), Akdeniz, Pisa, Volcani, and any
  new cluster found by the Phase 1 search.
- The brief's Micro-Tom block placed Toulouse in development; this audit gives a design-independent reason: its
  series have stated outcomes in a project note.

## Addendum 2026-12-10: open checks closed

- **Akdeniz (MT-17 = C300), claim page section 7:** a metadata-only subagent read only the Springer abstract/keywords
  and the Crossref abstract. Both state nothing about the Micro-Tom air control's ethylene; they do mention ethylene
  of a treatment (content not reported). The control series stays **not exposed**.
- **Volcani (MT-19 = C153):** an earlier inventory session read the full text for design facts (claim page section 7);
  no outcome of the control series is recorded in any note. Class: not exposed (full text read for design).
- **Design-screen subagents (Phase 1):** they read methods and captions of many papers, including possible test
  papers, and met some result sentences. They recorded none. This is screener exposure, not main-session exposure;
  the main session's classes above are unchanged.

## Addendum 2026-12-11: specific screener exposure in batch 7

- The batch 7 design screener reported that its Methods-heading filter also printed two **Results** subsections:
  C316 (SlBRI1 overexpression, Northwest A&F University; on-vine stage series, grade C, outside the claim-page
  domain) and C329 (no Micro-Tom; excluded). It recorded nothing from them. The main session has not seen that
  text, so the main-session class of the Northwest A&F cluster is unchanged. Northwest A&F is a candidate test
  cluster, so this screener contact is listed here openly. The Phase 1 check must say whether it affects the
  split. C316's own series is on-vine and cannot be a claim-page test series.
- Batch 8 screener: the same kind of filter briefly printed one Results paragraph each from C342 and C349. Both
  are excluded (no claim-page series); nothing was recorded.

## Addendum 2026-12-11 (b): exposure check of every non-starting inventory row (second-check item S1)

Method (search protocol section 5): a presence scan by DOI and PMCID of the old workbook, `data/experimental/`,
`data/metadata/`, `docs/`, `reports/`, `research_notes/` and `git log --all -- data/`; then a repository-wide scan
(11,362 text files, excluding `cultivar_models/` and `.git`), and a map of earlier internal IDs (QUEUExx, LEADxx)
to DOIs from `data/metadata/wt_image_sources.json` and `results/dataset_audit/20261029_final/cached_source_index.json`.
The main session saw file names only. Three metadata-only subagents classified each hit (true match; Micro-Tom
series mentioned; digitised; outcome stated yes/no; full text read). Raw article texts were not opened.

| Key | Classification |
|---|---|
| C017 (Northwest A&F, test candidate) | full text downloaded and hashed 2026-10-25 for a WT image queue (QUEUE12); no note on its content; not digitised; no outcome anywhere -> **not exposed** (caveat recorded) |
| C022 (Northwest A&F), C301 (Meijo) | found nowhere (earlier author-name hits were false matches) -> **not exposed** |
| C300 (Akdeniz) | earlier notes quote its Methods and abstract; Fig 2 marked "not inspected"; air-control outcome not stated -> **not exposed** (unchanged) |
| C176 (Gansu, on-vine C) | one subagent found a treatment-effect conclusion in `research_notes/.../micro_tom_inventory.md` and `reports/Next two tomato cultivars pipeline.md`; a second, keyword-only screen did not. Cautious reading -> **partly exposed** |
| C156 | article HTML downloaded (QUEUE01); design noted only -> not exposed |
| C038, C094, C116, C133, C138, C150, C151, C177, C350 | full text screened for design in earlier sessions; no outcome in any note; not digitised -> not exposed (design read) |
| C224 | lead only, not opened -> not exposed |
| C009, C159, C289 | false matches (shared surnames; C289's hits are a different 2025 PNAS paper) -> no hit |

The starting rows agree with the classes above: C106 (MT-01), C064 (MT-02) and C299 (MT-12) were digitised;
C018, C020, C035, C115 and C132 have outcomes stated in notes. An earlier exposure subagent attributed LEAD03/QUEUE02
to C040; the ID map shows they are C106 (MT-01, already seen). Limits: outcome checks outside the named files were
keyword screens; PDFs and the xlsx content were not searched for wording.

## Addendum 2026-12-11 (c): screener contact in design-screen batches 9-12 (C371-C499)

- All four screeners worked from Methods, captions, affiliations and abstracts only, and recorded no results.
  Three of them (batches 10, 11, 12) reported that web-search summaries sometimes showed result sentences
  despite cultivar- or design-only queries. Batch 12 also saw the PubMed abstract of C479, which states results.
  Nothing from these was recorded, and the main session has not seen it.
- This is screener contact, not main-session exposure. It is listed so that Phase 2 can rule on it.
  - Of these rows, only C442 was included at screening.
  - The rows whose include is unclear are rechecked for cultivar in `results/inventory/design_screen/cultivar_check_output.csv`.
  - Any of these rows that becomes a test candidate will carry this flag into the Phase 2 exposure reading.
- **Cultivar-only recheck** (36 rows: unclear rows plus exclusions based on lab habit). It confirmed Micro-Tom for 2 rows
  (C390, C391), excluded none, and left 34 unverified. Its rule was fixed before the output was seen:
  - confirmed Micro-Tom: kept;
  - confirmed other cultivar: excluded;
  - unverified: listed in `data/micro-tom_cultivar_unverified.csv` and not counted in clusters.

  The checker saw result text about 14 times in search summaries and abstract snippets. It recorded none of it.
- **Presence check for new rows.**
  - C442 (Severo 2015; DOI and first author): no hit in the repository text files, the git history, or the
    xlsx/docx files outside `cultivar_models/` -> **not exposed**. It joins the Toulouse development cluster.
  - C390 and C391 (USP theses): the DOI hits are in `research_notes/Next two tomato cultivars pipeline/micro_tom_inventory.md`.
    A metadata-only subagent classified them: listed from Crossref metadata only; no outcome; content not opened;
    not digitised -> **not exposed**.

## Addendum 2026-12-11 (d): pre-freeze metadata checks (Phase 2)

One metadata-only subagent checked the cultivar of the Volcani wild type (C153; Methods only, no Results read), the
x-axis type of C035, C301a and C301b (label text only), and the cultivar release record. It recorded no value, shape or
outcome. Its screener contact, listed openly:
- C301 (Meijo; secondary class, stage axis): fragments of Results sections 3.1-3.2 surfaced in a heading search of
  the extracted PDF text, and a thin strip of plotted symbols was visible in a crop of the Fig. 1 axis. Nothing was
  recorded or passed on.
- C035 (USP; development, already "figure viewed"): the figure captions contain outcome-style headline sentences,
  which were read. Nothing was recorded.
- C153: Methods only.
The main session saw only the subagent's report: design facts and the axis-label text. Under protocol draft section 4
(screener contact), no main-session exposure class changes. The screener-strict sensitivity adds C301 (Meijo); that
affects no primary test count, because Meijo is secondary.

## Addendum 2026-12-12 (e): screener contact in design-screen batches 13-14 and the second cultivar recheck

- Batch 13 (33 records, all excluded): a section-title match printed one Results subsection of C502 (a VIGS study;
  colour and H2S). It contained no ethylene content. Nothing was recorded. C502 has no claim-page series.
- Batch 14 (15 records: 3 unclear, 12 excluded): no Results section was read. The abstracts of C538, C540, C541 and
  C543 contained outcome sentences, met while checking the cultivar. Nothing was recorded. C541 and C543 are not
  Micro-Tom (cv. Neang Pich).
- The main session saw only the screeners' design rows and final reports, so no main-session exposure class changes.
- The cultivar recheck of C539, C540 and C547 (`cultivar_check_2`) runs under the same rule as the batch 9-12
  recheck. Its result-text count is added when it reports.
