# Rules for Phase 1 search subagents (Momotaro arm)

Binding protocol: `cultivar_models/momotaro/docs/momotaro_search_protocol.md`. Cultivar names:
`cultivar_models/momotaro/docs/momotaro_cultivar_group.md` (use member names, Japanese spellings, registered names
TTM.../YE004 and the borderline names as search terms).

## Information rules (binding)
- Report only bibliographic fields and DESIGN facts: cultivar as given, seed source if stated, institution, country,
  ethylene measured (rate / cumulative), detached postharvest vs on-vine, treatment arm names, untreated or air
  control present, storage temperature(s), start stage, number of ethylene sampling times and span (count only),
  units, fresh/dry weight basis, enclosure, colour metric, figure/table numbers, access, licence.
- NEVER report or quote values, curve shapes, peak days, trends, increases/decreases, treatment comparisons,
  statistics, conclusions or abstract sentences; never write rose, peaked, increased, delayed, suppressed, "no
  climacteric" about any series. If a design fact cannot be stated without describing a result, write "unclear".
- Rewrite any result-stating title to its topic only and add "[title shortened]".
- Write nothing in the repository except your own output CSVs in this folder. Contact nobody. Do not bypass logins or
  bot checks; log them as "inaccessible".

## Known records (dedupe; mark known_id)
A1 doi:10.5891/jafps.36.67; A2 doi:10.5891/jafps.37.61; A3 doi:10.5891/jafps.40.279; A4 doi:10.1016/j.jfoodeng.2020.109945;
A5 doi:10.17660/ActaHortic.2021.1311.11; A6 doi:10.17660/actahortic.2021.1312.65; A7 doi:10.1038/s41598-022-12219-z;
B1 Suparlan, Himoto & Itoh 2001 hdl 2115/13159; B2 Suparlan 2000 conference abstract; C1 Choi & Bae 2007 Korean J
Hortic Sci Technol 25(1):6-11; D1 doi:10.1016/0925-5214(94)00029-R; D2 doi:10.1104/pp.118.4.1295;
E1 doi:10.1007/s13580-016-0130-9. Already excluded: Maezawa 1993, Ogura 1976, Koide 2008, Thammawong 2012, Sophea 2024,
Zhao 2021, Yokota 2019.

## Output format (UTF-8 CSV; write the header first, then APPEND rows after finishing each database)
- `search_log_<X>.csv`: database, query_string, date, hits_total, hits_screened, notes
- `candidates_<X>.csv`: rec_id, known_id, authors, year, title, journal, vol_pages, doi, doi_crossref_check,
  other_id_url, language, found_in, cultivar_as_given, seed_source_if_stated, institutions, country,
  ethylene_measured, ethylene_type, detached_postharvest, treatment_arms, untreated_control, temperatures_C,
  start_stage, n_ethylene_timepoints, span, units, weight_basis, enclosure, colour_metric, figure_ids, access,
  licence, screening_decision, exclusion_reason, what_you_opened
Keep each web request short; skip a source that hangs and log it. Stop after about 60 tool calls and report.
