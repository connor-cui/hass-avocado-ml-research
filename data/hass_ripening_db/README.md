# Open 'Hass' avocado ripening database (v0.1, 11 Dec 2026)

AI-written (Claude). This is extraction work by AI readers, and the student's hand check is still pending. The student writes any conclusions drawn from it.

## What is in it

| File | What | Rows used (primary) | Sources |
|---|---|---|---|
| `merged/ripening_times_final.csv` | Days to an endpoint (eating-ripe, climacteric peak, shelf life, % ripe by day) | 1,051 | 78 |
| `merged/firmness_curves_final.csv` | Firmness readings over time | 2,352 | 72 |

There are 117 distinct sources across both tables, all published Hass studies. 1,051 + 2,352 = 3,403 numbers are usable now.

Each row records:
- storage temperature and storage days (null and 0 for fruit that was not stored)
- ripening temperature (null where it was uncontrolled or multi-step)
- treatment ("control" means only the untreated, air-stored arm)
- the value and its unit
- the endpoint definition the paper used

Columns `A`, `B` and `C` hold each reader's value. `status` says how the row was agreed.

## How the numbers were collected

1. Every source was read twice, by two independent AI readers (A and B). Neither could see the other's work.
2. Rows where A and B agreed within tolerance are status `AB`. The tolerance was 10% or 0.3 d for days, and 5% or 2 units for firmness.
3. Where they disagreed, a third reader (C) re-read the source. C saw only *which* rows to read (conditions and labels), never A's or B's values.
4. Rows where C agreed with A or B are `agree2`. Rows with three different values use the median (`median3`).
5. `primary = True` rows are `AB`, `agree2` or `median3`. Use only these.
6. Rows read by only one reader (`C_only`) and unresolved two-way disagreements (`disagree2`) are kept but flagged `primary = False`.

The rules were fixed in `protocol_database.json` before extraction started. Deviations are logged in `deviations_database.json`.

Three groups of sources were drawn at random and sealed before extraction (`sealed.json`). No reader opened them. They are kept back as an unseen test.

## Limits (read before using)

- **Endpoints differ between papers.** "Eating-ripe" is defined by hand squeeze, firmometer, penetrometer or densimeter, and sometimes not defined at all. Climacteric peak and colour shelf life are different endpoints. Filter on `endpoint_type`; don't pool them blindly.
- **Firmness units cannot be compared across instruments.** Instruments include N, kgf, lbf, gf/cm², firmometer and densimeter readings, and hand scores.
- **Duplicates are flagged, not removed.** Several papers report the same fruit twice:
  - Russo 2012 thesis / Russo Energ. Agric. / Vieites 2014
  - Cabia 2013 article / thesis
  - Rosas-Flores 2020 / 2021
  - NZAGA 2008 / Burdon 2008
  - Kruger 2011 / 2012
  - Dixon 2003 / 2004 fruit-age
  - Donadon 2009 / 2012
  - the Kok papers
  - Mathaba 2015 / Nthai / Sibuyi
  - Langat 2022 = Ndirangu (counted once)
  - Chuene 2022 chapter 3 / chapter 4 control

  Count independent experiments, not rows.
- Many values were read off figures (`data_form`), which is less precise than table values. Readers recorded axis calibrations in their notes.
- Ripening temperature is mostly 18–22 °C, and storage mostly 4–7 °C. Only 94 ripening rows involve storage at or below 2 °C. Ripening far outside 20 °C is rare.
- 33 sources could not be fetched automatically (bot checks, paywalls, dead servers). They are listed in `MANUAL_DOWNLOADS.md`.

## Still to do (student)

1. **Hand check:** `human_check.csv` lists 510 rows, a random 15% of primary rows drawn with `default_rng(20261212)` as the protocol fixes. For each row:
   - find the value in the source
   - fill `student_value_found` and `student_ok_yes_no`

   The list is in random order, so if you stop early the rows you checked are still a random sample. Record any shortfall as a deviation. Any error you find triggers a re-read of that source.
2. Optional: download the sources in `MANUAL_DOWNLOADS.md` into `D:/hass_ripening_db_sources/<source_id>/manual.pdf` so they can be double-read.

## Where things are

- `extraction/reader_A|B|C/`: one JSON per source per reader, plus `log.md`.
- `merge_readers.py`: pairs A and B rows.
- `adjudicate.py`: applies the third reads.
- Source PDFs live outside the repo, under `D:/hass_ripening_db_sources/`. They are not committed (copyright).
