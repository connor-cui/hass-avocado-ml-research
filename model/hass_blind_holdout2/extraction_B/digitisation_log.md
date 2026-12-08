# Digitiser B log: Nthai (2017), days to 50% ripe

Date: 2026-12-08. Digitiser B worked independently. It did not open `extraction_A/`, any `extracted*.json` other than its own, `score*.py` or `frozen*`.

## Source
- Nthai ZM (2017), MSc dissertation, University of Limpopo, hdl:10386/3955.
- Downloaded from the ulspace bitstream URL to `D:/holdout_sources/Nthai_2017_B.pdf` (1,042,433 bytes, 55 pages, Word 2010 PDF dated 2017-03-22).
- SHA-256: `a74115221411f2ccc277a2cc003255f2178749a842fa0bc4a7c032effce4a00f`.

## Tools
- The system Python has pypdf 7.2.0. Text from all pages went to `text_B.txt` using `extract_text.py`.
- Image extraction through pypdf needs Pillow, and the system Python does not have it. The `pages/` folder is therefore empty.
- Listing the image XObjects showed that pages 26-27 (Tables 4.1 and 4.2) hold no images; the tables are text objects. Images appear only on PDF pages 20-21 (photos of the colour chart and instruments) and pages 28-29 (fruit-colour photos for Figures 4.1 and 4.2). Figure 4.3 (chilling injury) is a vector object. No figure reports ripening %, so no figure needed digitising.
- `compute_B.py` holds the transcribed values and does the interpolation. Nothing was installed.

## Design (confirmed from Methods, pp. 8-10)
- Factorial design: 2 seasons (2014, 2015) x 3 harvest times (early/mid/late = May/June/July) x 3 ripening temperatures (16/21/25 C) x 5 ripening days (0, 2, 4, 6, 8).
- Fruit were stored 28 d at 5.5 C before ripening.
- Firmness was measured with a Sinclair IQ; fruit counted as ripe at 25 SU.
- Ripening % = ripe fruit / fruit evaluated x 100 (Section 3.3.3).

## Data objects
- Ripening % is tabulated directly in the "Ripening %" column of Table 4.1 (2014, printed p. 15) and Table 4.2 (2015, printed p. 16).
- Cells marked `*` mean the experiment was terminated: days 6 and 8 at 25 C, and day 8 at 21 C.

## Transcribed ripening % (Table 4.2, 2015)

| harvest | T (C) | d0 | d2 | d4 | d6 | d8 |
|---|---|---|---|---|---|---|
| early | 25 | 0 | 0 | 67.00 | * | * |
| early | 21 | 0 | 7.00 | 50.00 | 100 | * |
| early | 16 | 0 | 0 | 3.00 | 13.33 | 83.33 |
| mid | 25 | 0 | 37.33 | 97.00 | * | * |
| mid | 21 | 0 | 3.33 | 77.00 | 100 | * |
| mid | 16 | 0 | 0 | 33.00 | 70.00 | 100 |
| late | 25 | 0 | 0 | 70.00 | * | * |
| late | 21 | 0 | 0 | 7.00 | 53.00 | * |
| late | 16 | 0 | 0 | 33.00 | 70.00 | 100 |

I checked every value a second time against the text dump.

## Days to 50% ripe (linear interpolation between sampled days)

| batch | 16 C | 21 C | 25 C |
|---|---|---|---|
| 2015_early | 7.048 | 4.000 (exactly 50% on d4) | 3.493 |
| 2015_mid | 4.919 | 3.267 | 2.425 |
| 2015_late | 4.919 | 5.870 | 3.429 |
| 2014_early / mid / late | null | null | null |

Every series reaches 50% before its last sampled day, so no `>L` values were needed.

## Problem: Table 4.1 (2014) duplicates Table 4.2 (2015)

A line-by-line diff found all 45 data rows identical across every column. The only difference is the C* P-value in the footnote (0.809 vs 0.815). Three pieces of evidence show that the printed numbers are the 2015 data and that the real 2014 table is missing from the thesis:

1. **The 2014 values quoted in the Results text are not in Table 4.1.**

   | variable | cell | text says | table shows |
   |---|---|---|---|
   | firmness | mid, 21 C, d6 | 14.76 | 24.30 |
   | firmness | late, 16 C, d8 | 27.06 | 24.16 |
   | C* | late, 25 C, d4 | 18.12 | 10.12 |
   | h | late, 25 C, d4 | 111.85 | 100.13 |

2. **The 2015 values quoted in the text do match the table.** Firmness is 25.00 (early, 25 C, d4) and 18.06 (late, 25 C, d4). Hue is 75.00 (late, 16 C); the text says day 6 but the table has this value at day 8.
3. **The two seasons' ripening-% ANOVAs differ.** Appendices 11 and 12 give different treatment sums of squares: harvest 15418.0 vs 15986.9, temperature 6766.8 vs 9570.6, days 124881.4 vs 141592.8.

Decision: the 2014 batches are set to null in `batches`. The as-printed 2014 values are kept only under keys marked `*_as_printed_suspect_duplicate` and must not be counted as independent batches. The 2014 ripening-% statements in the text are consistent with the duplicated table, but they are too coarse to reconstruct 2014 values:
- mid harvest at 21/16 C reaches 100% by day 6/8;
- early and late harvest at 25 C are 0% on day 2.

## Other remarks
- The firmness column is labelled "(N)", but Methods report Sinclair units.
- The footnote says each value is the mean of 30 fruit +- SE, while Methods say there were three replicates.
- The 25 C runs stopped after day 4 even though early and late fruit were only 67% and 70% ripe at that point. This does not affect the 50% crossings.
