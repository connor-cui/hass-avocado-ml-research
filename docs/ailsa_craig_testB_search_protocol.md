# Ailsa Craig test B: sealed literature search protocol

AI-written (Claude), 2026-12-11. Written and committed **before any search below is run**. It implements source 1
of `docs/ailsa_craig_testB_protocol_DRAFT.md` section 1 ("new papers found by the sealed search"). It is adapted
from the Micro-Tom arm's Phase 1 search protocol (branch `claude/micro-tom-f6191f`,
`cultivar_models/micro-tom/docs/micro-tom_search_protocol.md`) and reuses its scripts, with the bugs that arm hit
fixed from the start (section 9). Any change after the first search run is logged, with its reason, in
`results/ailsa_craig_testB_search/search_deviations.md` (this search does not edit the main Ailsa Craig deviations
log, which another session maintains).

The aim is a list of **new** papers (not already in the project) that may hold an ethylene time course of
**detached** Ailsa Craig fruit, with design facts, eligibility per rule and a lab-cluster label, so that the test-B
protocol can be frozen before anyone sees a value. The search produces metadata and design facts only.

## 1. Exposure rules (hard)

### 1.0 Stricter rules from the coordinator (2026-12-11, after an independent review of test-B v4)

Added on 2026-12-11 **before any search was run** (the protocol was first committed as 55742bb; this amendment is
logged in `results/ailsa_craig_testB_search/search_deviations.md`). They override anything below that is looser:

1. **"Seen" also covers qualitative descriptions of the control curve**: peak day, fold change, timing or shape
   words in an abstract, Results or legend. **Any exposure excludes that lab, whatever was seen.** Each exposure is
   logged with its date in `exposure_log.md`.
2. **A script cuts out the Methods section before any agent or model reads it.** Agents (and this session) see
   only that extracted Methods text. Nobody opens whole pages or PDFs in an agent context. Figure legends are
   therefore **not** read in the design screen (the earlier plan to read captions for the time axis is withdrawn);
   design facts not stated in Methods are recorded as "unclear".
3. **Nobody reads or `head`s files in `data/experimental/ailsa_craig/reviews/` or `digitised/`**: their first lines
   hold digitised values. DOIs and titles are taken from them by a script that prints only IDs
   (`model/ailsa_craig/testB_search/known_inventory.py`).
4. Already exposed (full list in section 2.1): HU23 (its Dryad data), YOK09 and its supplement YOK09S, LIS18,
   LIL17 (its review holds an ethylene value; excluded). MUR93 stays admissible (no value or curve wording in its
   review).
5. This section states these rules exactly; the rules below apply in addition.

### 1.1 Rules for this search

A locked test is credible only if its values stay unseen until scoring. Therefore, for every paper found here:

1. No session prints, records or summarises any ethylene value, peak day, peak height, curve shape, treatment
   effect or any Results text. Nobody opens a figure image. Nothing is digitised (digitisation happens later,
   sealed, after the test-B protocol is frozen).
2. APIs are asked for bibliographic fields only: Europe PMC `resultType=lite`, OpenAlex with a `select` that omits
   the abstract, Crossref with a `select` that omits the abstract.
3. Programmatic screening may hold open full text **in memory only** (never saved, never printed) and returns
   yes/no flags only.
4. The record screen may hold an abstract in memory only, to set one yes/no flag (cultivar named); the abstract is
   never printed or saved.
5. The manual design screen reads **only the Methods section**, cut out by a script from the JATS XML (or the
   publisher's HTML) before this session reads anything. The extractor first checks that the section heading is a Methods heading (for example
   "Materials and methods", "Methods", "Experimental procedures") and that it does not contain "Result" or
   "Discussion"; otherwise it prints nothing. It prints Methods sentences that name design keywords (fruit,
   cultivar, harvest, detach, storage, temperature, ethylene assay, enclosure, time), and it **drops any sentence
   with outcome wording** (higher, lower, increase, decrease, reduce, delay, peak, significant, than, compared,
   similar, differ, enhance, inhibit, suppress, accelerate, promote, maximum, climacteric rise). Figure captions
   are not read (rule 1.0.2).
6. Only design facts are written to files: lab and institute of measurement, PI, detached yes/no, untreated
   wild-type Ailsa Craig arm yes/no, enclosure/sealing, storage temperature, time origin, number of time points,
   units, open access, licence. Never a raw paragraph.
7. If any value, curve description or Results sentence is seen by accident, the screen of that paper stops, the
   incident is written to `results/ailsa_craig_testB_search/exposure_log.md` (date, paper, kind of thing seen,
   never its content) and the paper is marked **exposed** in `candidates.csv`. An exposed paper cannot enter test
   B, and (rule 1.0.1) neither can any other paper in its lab cluster under either cluster rule.
8. Downloads or temporary files, if any are needed, go only to
   `D:\Connor's_Drive\Codex_Editing_downloads\ailsa-craig-testB\` (never C: temp, never the repository). No PDF is
   downloaded into the repository.

## 2. Already inventoried (not re-screened)

Before the search, every paper already in the project is listed as **already inventoried** in
`results/ailsa_craig_testB_search/already_inventoried.csv` (DOI and title; values are not read). Sources:
`data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv` (columns Reference and Source URL only),
the headers of `data/experimental/ailsa_craig/reviews/*.md`, and `data/experimental/ailsa_craig/duplicates.csv`
(dataset IDs, mapped to their papers). Records matching one of these by DOI, or by normalised title + year when no
DOI is present, are marked "already inventoried" and are not screened. They still take part in the cluster rule
(section 7), so a new paper from a lab the project already knows is labelled as such; under rule 1.0.1 such a lab
is excluded from test B.

### 2.1 Exposed and cleared list (fixed before the search)

**Cleared (admissible):** MUR93 doi:10.1016/0925-5214(93)90035-2.

**Exposed (values digitised or seen, or named by the coordinator):** ADA21 10.3389/fpls.2021.647035;
BAR05 10.1104/pp.104.057745; BAR12 10.1104/pp.112.197483; BOD16 10.3389/fpls.2016.01714;
CAN09 10.1104/pp.109.138701; CHH22 10.3390/ijms231810788; CHU20 10.1186/s12870-020-02489-y;
CHY24 10.1093/hr/uhae199; CHY25 10.1073/pnas.2405894122; CIG22 10.1093/hr/uhab042;
DON13 10.1104/pp.113.224436; DON14 10.1371/journal.pone.0095559; ELS16 10.1186/s12870-016-0746-z;
GAM20 10.3390/agronomy10111669; GAO18 10.1038/s41438-018-0111-5; GAO20 10.1093/jxb/eraa131;
GAR24 10.1038/s41598-024-71792-7; GUO17 10.1038/s41598-017-08512-x; HU20 10.1038/s41438-020-00383-0;
HU23 10.1093/jxb/erad300 (Dryad data); ITO21 10.1371/journal.pone.0249575; KEV07 10.1111/j.1365-313x.2007.03170.x
(cautious: review file exists, not digitised, content not checked); KIL13 10.1104/pp.112.212191;
KIL17 10.1093/jxb/erx288; LI20 10.1111/nph.16362; LIL17 10.1111/jfpp.12883; LIS18 10.1104/pp.17.01449;
LIU16 10.1038/srep31806; LU01 10.1105/tpc.010069; LUE10 (no DOI; Luengwilai & Beckles 2010, J Stored Prod
Postharvest Res 1:1-8); MA16 10.1186/s12870-015-0634-y; MCQ20 10.1111/pbi.13377; NIU25 10.1073/pnas.2422798122;
QIN16 10.1104/pp.16.01269; SAL07 10.1104/pp.107.097477; SHI18 10.1038/s41467-017-02782-9;
THO99 10.1104/pp.120.2.383; VRE09 10.1105/tpc.109.066936; WAN14 10.1093/jxb/eru137;
WAN17 10.1186/s13059-017-1178-2; WAN19 10.1038/s41438-018-0093-3; WAN21A 10.1038/s41438-021-00523-0;
WAN21B 10.1186/s43897-021-00011-y; WU26 10.1093/plcell/koag144; XIE14 10.1038/srep04367; XU25 10.1111/pbi.14548;
YIN18 10.3389/fpls.2018.00938; YOK09 and YOK09S 10.1093/jxb/erp185; ZHA18 10.1038/s41598-018-21672-8;
ZHA18B 10.1093/jxb/ery116; ZHO24 10.1093/hr/uhae234.

**Prior contact (not inventoried, treated as exposed, cautious):** doi:10.1111/tpj.70043 (Li et al. 2025), listed
in the `New_Source_Leads` sheet of the old workbook `data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`. Its
lab (Fu/Luo, China Agricultural University) is already exposed through GAO18, GAO20 and LIS18. (The other Ailsa
Craig leads in that sheet resolve to already-inventoried papers: YOK09, LU01, LIU16, GUO17, ZHA18.)

Every new paper found by the search also gets a presence check: its DOI and title are searched (file names only
printed) in `data/`, `docs/`, `reports/`, `research_notes/` and `results/` (excluding this search's own outputs);
a hit marks it "prior contact" and it is treated as exposed unless a check that reads no value clears it.

## 3. Sources and strings

Web of Science, Scopus and CAB Abstracts are not available to this project (no subscription): recorded as a gap.
Google Scholar is not used (not reproducible). Years 1980-2026 in every source.

| # | Source | Query |
|---|---|---|
| S1 | Europe PMC REST (MEDLINE, PMC full text, Agricola) | `("Ailsa Craig" OR "Alisa Craig" OR "Ailsa-Craig") AND ethylene AND (fruit OR ripening) AND (postharvest OR "post-harvest" OR storage OR stored OR "after harvest" OR detached OR harvested OR "shelf life") AND PUB_YEAR:[1980 TO 2026]` |
| S2 | Europe PMC REST, title/abstract fields | `TITLE_ABS:("Ailsa Craig" OR "Alisa Craig") AND TITLE_ABS:(ethylene OR ripening OR postharvest OR storage OR fruit)` with the same years (abstracts are not returned) |
| S3 | OpenAlex API | `search=Ailsa Craig ethylene` and `search=Ailsa Craig tomato postharvest storage`, filter `publication_year:1980-2026` |
| S4 | Crossref REST | `query.bibliographic=Ailsa Craig tomato ethylene postharvest storage ripening` and `query.bibliographic=Ailsa Craig tomato fruit ethylene production detached`, first 200 by relevance each |
| S6 | Snowballing, one round each way | Backward (references: Europe PMC `/references`, else Crossref `reference`) and forward (citing works: Europe PMC `/citations`) from every **new** candidate whose design-screen verdict is eligible or unclear |

S5 (regional databases: J-STAGE, SciELO, CNKI, KoreaScience, AGRIS) is **not run** in this round: recorded as a
gap. Older papers (1980-1999) that name Ailsa Craig only in their Methods are poorly covered by S2-S4 (title and
abstract indexes) and by S1 (Europe PMC full text is sparse before 2000): recorded as a gap.

Failures (HTTP 401/429/503) are retried with back-off (8 tries); a source that still fails is recorded in
`search_log.csv` as `FAILED` with the error, and the search goes on.

## 4. Merge and de-duplication

All raw CSVs are merged. Two records are the same paper when they share a DOI (lower-case), a PMID, or a normalised
title (letters and digits only, first 120 characters) + year. Near-duplicates (preprint and paper, two records of
one paper) are merged when titles agree with difflib ratio >= 0.95 and years differ by at most 1; merged pairs are
written to `near_duplicates_merged.csv` for audit.

## 5. Screening

### 5.1 Programmatic design screen (records with open full text in Europe PMC)

The JATS XML is fetched into memory (reference list removed; Unicode hyphens and non-breaking spaces normalised)
and these yes/no flags are set:

| Flag | Meaning |
|---|---|
| `f_ac` | "Ailsa Craig" (also "Alisa Craig", "Ailsa-Craig", "AilsaCraig", with any space, hyphen or non-breaking space) appears |
| `f_ethylene` | an ethylene assay or unit appears (gas chromatograph, GC-FID, GC model number, ETD-300, photoacoustic, laser-based, "ethylene production/emission/evolution/release/...", "ethylene was measured...", C2H4, nL/uL per g or kg) |
| `f_postharv` | postharvest or detached wording (after harvest, days of storage, stored at, storage at, kept at, held at, post-harvest, detached, DAH, days after harvest, shelf life, off the vine, harvested fruit) |
| `f_mg` | mature green or breaker named (recorded only) |

Routes: `design_screen` if `f_ac` and `f_ethylene` and `f_postharv`; `exclude_X1_programmatic` if `f_ac` and
`f_ethylene` but no postharvest or detached wording anywhere in the full text (rule X1 requires detached fruit, so a
paper with no such wording cannot hold an eligible series; the list is kept for audit); `exclude_no_design` if
`f_ac` or `f_ethylene` is missing; `title_screen` if no open full text could be read.

### 5.2 Record screen (records without open full text)

- **R0:** already inventoried (section 2): not screened.
- **R1:** a record found only by S4 or S6 whose title names neither tomato nor any fruit, ripening, postharvest,
  quality or ethylene term is excluded (title clearly not about tomato fruit).
- S1/S2 records (whose query already required Ailsa Craig and ethylene) go to `design_screen_record`.
- **R2:** other records whose title names no fruit, quality or ethylene term are excluded.
- **R3:** the abstract (Europe PMC, else Crossref) is held in memory for one flag: does it name Ailsa Craig? Yes:
  `design_screen_record`. No: `exclude_R3_closed` (cultivar not verifiable without full text; a recorded gap).
- **R3b:** if no abstract exists or the fetch fails after a retry, a title naming tomato and a fruit term goes to
  `design_screen_record` (never read as "no").

`design_screen_record` papers without open full text are attempted through an open copy listed by OpenAlex
(`best_oa_location`) or the publisher's open HTML; if none is open they are listed as **needs paywalled access**
(DOI recorded), verdict "unclear", with no design facts beyond the bibliographic ones.

### 5.3 Manual design screen (Methods only)

Done by the search session itself, under section 1 rule 5, for every `design_screen` record and every
`design_screen_record` with an open copy. Facts recorded per paper: lab and institute of measurement (from the
Methods or the affiliations), PI (last author and corresponding authors), detached yes/no/unclear, untreated
wild-type Ailsa Craig arm yes/no/unclear (an untreated, air, mock or control arm of a treatment experiment counts as
untreated if the control receives no ethylene-active treatment), enclosure/sealing during storage, storage
temperature (a design fact; **never** an exclusion reason here), time origin, number of time points, printed units,
open access, licence.

## 6. Eligibility (rules of `docs/ailsa_craig_protocol_screen.md`)

| Rule | Applied here as |
|---|---|
| X1 | fruit detached during the ethylene time course (not an on-vine stage series) |
| X2 | an untreated wild-type Ailsa Craig arm exists (a treated arm needs a clean control arm) |
| X3 | no storage enclosed without scrubbing for >= 12 h in every 24 h, outside short assay incubations |
| X5 | a convertible production rate (per mass and time, or convertible with stated fruit mass) with a defined time origin; at least 3 time points |
| X6 | not a duplicate of another series (already inventoried or another new record) |
| X7 | not assessable at this stage (no values are extracted); recorded as "n/a (no extraction)" |

X4 (stated constant temperature) is **not** applied: the test-B draft replaces it, so storage temperature is
recorded as a design fact only. Verdict per rule: pass / fail / unclear. Paper verdict: **eligible** (all pass),
**unclear** (none fail, at least one unclear) or **ineligible** (any fail). `candidates.csv` holds one row per new
paper whose verdict is eligible or unclear; ineligible papers stay in `design_screen.csv` with their reason.

## 7. Lab-cluster rule (fixed here, before any candidate is known)

Two papers belong to the **same cluster** if any of these holds (clusters are connected components, so links chain):

- **(a) Same PI:** one person is a PI on both papers. "PI" = the last author or a corresponding author.
- **(b) Same institute of measurement:** the fruit were grown and ethylene measured at the same institute
  (university department or research centre; a whole university counts as one institute when the departments are
  not named), as stated in the Methods or the PI's affiliation.
- **(c) Two or more shared authors:** at least 2 people appear in both author lists (any position).

A single shared co-author who is not a PI on both papers does not link. **Strict variant:** papers are also linked
when a person who is a PI on one paper is an author of the other. Both structures are reported. Clusters are
computed over the new candidates **together with** the already-inventoried project papers, so each new cluster is
labelled "new" (contains no already-inventoried paper) or "linked to a known project lab" (named). Seed or
germplasm from another lab or a stock centre does not link; it is recorded as relatedness. Person matching follows
the Micro-Tom build (`same_person`: same family name; full first names must match; initials match only initials).

## 8. Outputs (`results/ailsa_craig_testB_search/`)

`raw/*.csv` (per source), `search_log.csv` (queries, run times, yields, failures), `already_inventoried.csv`,
`near_duplicates_merged.csv`, `screening.csv` (every unique record, flags, route, reason), `design_screen.csv`
(every manually screened paper: design facts and rule verdicts), `candidates.csv` (eligible or unclear new papers:
design facts, verdict per rule, cluster under both rules, exposure status), `clusters.csv` and `cluster_links.csv`,
`exposure_log.md`, `search_deviations.md`. Scripts: `model/ailsa_craig/testB_search/`.

## 9. Lessons carried over from the Micro-Tom search (fixed before the run)

- Unicode hyphens (U+2010-U+2015, minus, soft hyphen, their XML entities) and non-breaking spaces are normalised
  before any name matching.
- Records with no abstract are not excluded for that reason (R3b).
- Europe PMC 503 outages and OpenAlex rate limits are retried with back-off; failures are logged, never read as
  "no result".
- The Methods extractor verifies the heading before printing and filters sentences; it never prints a Results or
  Discussion section, even when Methods follow Results in the article.
- A failed Crossref author lookup is retried and never cached as an empty list (cluster build is reproducible;
  successful lookups are stored in `crossref_authors.json`).
