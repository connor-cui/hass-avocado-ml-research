# Reader instructions (Hass ripening database v1). AI-written (Claude).

You are ONE of two independent readers. Never look at the other reader's folder, at any `merged` file, or at model
predictions. Read `../protocol_database.json` (tables, agreement rules) first.

For every source row in your batch CSV:
1. **Get the full text.** Check `D:/hass_ripening_db_sources/<local_folder>/` first. If the source is not there and is open
   access, download it into `D:/hass_ripening_db_sources/<source_id>/`. Never save PDFs inside `D:/Connor's_Drive`.
   **Never open these sealed groups:**
   - `DG_Dixon2008_lowtemplimits`
   - `DG_RodriguezAlarcon2021_UVG`
   - `DG_VazquezLopez2022_Agrociencia`

   Never open Hopkirk 1994's 1990/1991 storage tables (reserved for blind holdout 4).
2. **Record every Hass group** (untreated controls first; treated arms with the `treatment` field filled in):
   - **`ripening_times` rows:** days to ripe / shelf life as reported, with storage T/days/atmosphere, ripening T,
     endpoint definition copied verbatim (translate in brackets if Spanish/Portuguese), `days_counted_from`, error and
     type, n, data form, location (page and table/figure), confidence.
   - **`firmness_curves` rows:** day and firmness value with unit and instrument, for each group, when a time course is
     shown.
3. **Figures.** Render the page image (pypdf and Pillow are available in `D:/Connor's_Drive/Codex_Editing/.venv`;
   pdftotext may lack a renderer). Calibrate both axes from at least two labelled ticks each, read points carefully,
   and record the calibration in notes. For scanned PDFs, the page image is the authority over the OCR text.
4. **Missing values.** If a source turns out to have no usable Hass ripening numbers, record `status: no usable data`
   and the reason.

**Output:** one JSON file per source at `extraction/reader_<A|B>/<source_id>.json`, with this structure:

```
{"source_id", "sections_read", "ripening_times": [...], "firmness_curves": [...], "status", "notes"}
```

Also append one line per source to `extraction/reader_<A|B>/log.md`.

**Limits:** use at most about 8 tool calls per source; skip slow or blocked sites and note them.
