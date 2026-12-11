# Third read (protocol: "third read decides by median"). AI-written (Claude).

You are reader C. The two earlier readers (A and B) either disagreed on these items or recorded them in different shapes. Your job is to read the SOURCE yourself and record the value for every listed item.

**What you may and may not open**
- Never open `extraction/reader_A/`, `extraction/reader_B/`, or any `merged/*.csv` except your task list.
- Your task list (`merged/third_read_tasks/<source_id>.csv`) gives each item's conditions (storage T, storage days, ripening T, treatment class) and the group labels both readers used. It has no values.

**What to do**
1. Read `../../extraction_batches/READER_INSTRUCTIONS.md` and use exactly that schema.
2. Find the full text in `D:/hass_ripening_db_sources/<folder>/`. Any local copy counts: `src.pdf`, `A_*`, `rB_*` or similar. Do not use the other readers' page images or notes (`A_*.png`, `rB_*.png`, `img_readerB/`, `readerA_png/`). Render your own pages into `D:/hass_ripening_db_sources/<folder>/C_pages/`, using `D:/hass_ripening_db_sources/_readerA_venv` (pypdfium2 + Pillow). Install nothing.
3. Record every listed item in a canonical shape:
   - One row per group × condition.
   - `storage_T_C` is null and `storage_days` is 0 for unstored fruit.
   - Put atmosphere and chemical treatments in `treatment`. Use "control" only for the untreated, air-stored arm.
   - Give the ripening temperature as one number (the midpoint of any range).
   - Give days from removal from storage, unless the paper clearly counts from harvest; say which in `days_counted_from`.
   - Rows reporting % ripe by day get `days`: null and the percentages in `pct_ripe_by_day` / `pct_firm_by_day` / `pct_changing_by_day`.
   - Firmness points go in `firmness_curves`, with `day` and `firmness_value`.
4. **Output:** write `extraction/reader_C/<source_id>.json` as UTF-8, in the same structure as the A/B files, and add one line per source to `extraction/reader_C/log.md` prefixed with your batch name.
