# Reader A extraction log: Hopkirk, White, Beever & Forbes (1994) NZ J Crop Hort Sci 22:305-311

Source: `D:/holdout_sources/D2_Hopkirk_1994.pdf` (7-page scan, OCR text layer).
Tools: `D:/hass_ripening_db_sources/_readerA_venv` (pypdfium2 + Pillow), run with `-I`; nothing installed.
Not opened: `extraction_B/`, any `frozen*` or `score*` file.

## Images (all under `D:/holdout_sources/extract4_A/`)
- `p1.png`..`p7.png`: full pages rendered at scale 4 (~2000 x 2730 px); `h1..h7.png` half-size overviews. All 7 pages viewed.
- `t1_caption_header.png`: Table 1 caption and column header (p. 307).
- `t1_w2_w3.png`, `t1_w4_w5.png`: Table 1 body, all five columns, crops from the scale-4 render (read 1).
- `t1_shelf_col_top.png`, `t1_shelf_col_bot.png`: weeks / temperature / shelf-life columns re-rendered at scale 8 (read 2).
- `methods_shelflife.png`: Methods paragraph with the shelf-life definition (p. 306).
- `methods_storage.png`: Methods "Storage temperature" design paragraph (p. 306).
- `p4_1991text.png`: Results sentence on the 1991 storage series (p. 308).
- Scripts: `render.py`, `half.py`, `crop.py`, `zoom.py`, `ocr.py` in the same folder.

## What I read
Table 1 (1990 data, p. 307). Columns: Time in storage (weeks) | Storage temperature (C) | Shelf life (days) | Stem end rot (%) | Body rot (%).
Each storage-time block lists 0, 2, 4, 6, 10 C, then an ANOVA row.

| weeks | 0 C | 2 C | 4 C | 6 C | 10 C | ANOVA |
|---|---|---|---|---|---|---|
| 2 | 7.4a | 7.3a | 7.1a | 6.6b | 4.6c | P<0.001 |
| 3 | 6.4b | 7.5a | 6.0bc | 5.7c | 4.1d | P<0.001 |
| 4 | 6.4b | 7.4a | 6.7ab | 6.8ab | 3.2c | P<0.001 |
| 5 | 9.8a | 6.8b | 6.5bc | 6.0c | 0.1d | P<0.001 |

Read 1 (scale-4 crops, whole rows across all five columns) and read 2 (scale-8 crops of the
first three columns) agree on every value and letter. Row/column alignment check: each block has
exactly 6 rows (5 temperatures + ANOVA) in every column, the temperature column always reads
0, 2, 4, 6, 10, ANOVA, and each shelf-life value sits on the same baseline as its temperature.
The OCR layer, read column-wise, gives the same sequence (it renders 0.1d as "O.ld", 11a as "lla", 100d as "lOOd").
Because the OCR emits whole columns one after another, a row-wise parse of it would misalign; the image was the authority.

Endpoint: Methods p. 306 (verbatim in JSON). Shelf life = mean time at the ripening temperature
(20 C for the storage series) for all fruit in a treatment to reach "fully ripe" (usually 1-2 days
after optimum eating firmness), judged daily by gentle hand-squeezing by one trained assessor.
No SE/SD/LSD; only Duncan letters within each storage time and the ANOVA P.

## 1991 storage series
Methods: three harvests (early, mid, late season), four replicates of 21 fruit at 2, 4 or 6 C for 3 weeks, then 20 C.
The paper gives no shelf-life numbers for these cells. The only statement (p. 308) is that early-harvest
fruit took longer to reach fully ripe after storage than mid or late fruit, "(data not shown)". I searched all
pages (text, Tables 1-3, Figs 1-3); none reports these cells. `y1991` is left empty.

## Doubts / flags
- 10 C x 5 weeks = 0.1 d. Clear in the image at 8x; it is "0.1", not "6.1" or "9.1". Consistent with the text
  (shelf life after 10 C storage fell with storage length; 10 C fruit ripened faster). Treat as "ripe on removal".
- 0 and 2 C values (esp. 9.8 d at 0 C x 5 wk) are inflated by chilling-induced uneven ripening, per the text on p. 307.
  Users may want to flag 0/2 C cells as chilling-affected.
- Table 2 (1991, 6 C for 10 days then ripened at 15/20/25/30 C) and Table 3 (1992, 10-day storage) contain shelf lives
  but belong to different experiments; summarized in the JSON notes only, not entered as storage-series cells.
  Those side values were read from the half-size page images only, not double-checked at zoom.
