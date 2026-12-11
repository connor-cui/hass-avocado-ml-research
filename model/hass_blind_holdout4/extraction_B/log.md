# Reader B extraction log: Hopkirk, White, Beever & Forbes (1994) NZ J Crop Hort Sci 22:305-311

Source: `D:/holdout_sources/D2_Hopkirk_1994.pdf` (7-page scan with OCR layer).
Environment: `D:/hass_ripening_db_sources/_readerB_env` (PyMuPDF only; nothing installed).
Independence: did not open `extraction_A/` or any frozen*/score* file in hass_blind_holdout4.

## Renders and crops (all in `D:/holdout_sources/extract4_B/`)
- `p1.png`-`p7.png`: every page at 200 dpi; all seven pages viewed.
- `t1_caption_header.png` (p. 307, 400 dpi): Table 1 caption and column headers.
- `t1_rows_2_3wk.png`, `t1_rows_4_5wk.png` (400 dpi): all Table 1 rows, every column.
- `t1_col_shelflife.png` (450 dpi): weeks, temperature and shelf-life columns only, for checking alignment.
- `methods_endpoint.png`, `methods_storage.png`, `p308_1991_notshown.png`, `p307_10C_text.png` (300 dpi): text checks.
- Scripts: `render.py`, `crop.py`, `crop2.py`, `txt.py` in the same folder.

## What I read
- Endpoint definition: Methods, p. 306. Copied verbatim into the JSON; the image and OCR text agree word for word (apart from the dash in "1-2").
- 1990 storage series: Table 1, p. 307. Laid out as blocks by storage time (2, 3, 4, 5 weeks), each with rows 0, 2, 4, 6, 10 C plus an ANOVA row. Shelf life (days) is the 3rd column.
  - Read 1: full-page image. Read 2: row-block crops at 400 dpi. Read 3: shelf-life-column-only crop at 450 dpi. All three agree.
  - Alignment check: every block has exactly 5 temperature rows plus ANOVA. The shelf-life column sits under the "Shelf life (days)" header in all crops. The stem-end and body-rot columns are to its right and were not mixed in.
  - OCR comparison: the OCR text layer prints each column as a separate run, not row-wise. Its shelf-life sequence matches the image except that 0.1d is OCR'd as "O.ld".
- Errors: no SE, SD or LSD for shelf life. Only Duncan letters within each storage time (P<0.05) and ANOVA P (P<0.001 for all four storage times).
- 1991 storage series: the design is in Methods (early/mid/late season; 2, 4, 6 C; 3 weeks; four replicates of 21 fruit; ripened at 20 C). The Results (p. 308 top) give only a qualitative statement, with shelf life "data not shown". No table or figure holds these values; Tables 2 and 3 and Figs 1-3 are other experiments. `y1991` is left empty and `y1991_storage_weeks` = 3.

## Doubts / flags
1. 10 C x 5 weeks = 0.1 d (letter d). The image is unambiguous, but the value is biologically extreme: fruit were essentially ripe on removal. Keep it as printed; downstream users may want to treat it as an edge case.
2. Shelf life at 0 C and 2 C (e.g. 0 C x 5 wk = 9.8 d) is inflated by chilling-induced uneven ripening, per the authors (p. 307). It is not the same physiology as normal ripening.
3. The 1991 storage-series shelf life is not recoverable from this paper.
4. Table 2's 1991 ripening-temperature trial (6 C, 10 d, then 15/20/25/30 C: 15.8/9.2/8.6/9.8 d) is a different 1991 experiment. It is noted in the JSON but not entered as a storage-series cell.
