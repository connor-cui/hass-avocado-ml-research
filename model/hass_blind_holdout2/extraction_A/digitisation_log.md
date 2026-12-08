# Digitiser A log: Nthai (2017), Hass ripening %

Source: `D:/holdout_sources/Nthai_2017.pdf` (1,042,433 bytes, 55 pages), placed there by the main session.
Blindness: I did not open `extraction_B/`, any `extracted*.json` other than my own output, `score*.py` or `frozen*`.

## Tools
- System Python with pypdf, run with `-I`. Scripts are in this folder:
  - `extract_text.py` writes the text layer to `nthai_text.txt`.
  - `extract_images.py` lists embedded images.
  - `build_A.py` holds the transcription and the interpolation, and writes `extracted_A.json`.
- No packages were installed.

## Source objects
- Methods 3.2 (pdf page 19) describes the design:
  - 2 seasons x 3 harvests x 3 ripening temperatures x 5 sampling days (0, 2, 4, 6, 8).
  - Fruit were stored 28 d at 5.5 C before ripening.
- Methods 3.3.3 (pdf page 21) defines Ripening % = fully ripe fruit / fruit evaluated x 100.
  - Ripe means 25 Sinclair units (3.3.2).
- Ripening % is **tabulated directly**:
  - Table 4.1 (2014 season): pdf page 26, printed page 15.
  - Table 4.2 (2015 season): pdf page 27, printed page 16.
  - Values are the mean of 30 fruit +/- SE.
- The tables are part of the PDF text layer, not images.
  - Embedded images exist only on pdf pages 20, 21, 28 and 29: the methods equipment photos and the Fig 4.1/4.2 skin-colour photo plates.
  - None of those images holds ripening data. They were not saved, because pypdf image export needs Pillow in the same interpreter.
- So there was no pixel digitisation and no axis calibration points. Every value is a transcribed printed number.

## Column check
Each table row has the columns: day, eye colour, L*, C*, h°, Ripening %, Firmness. Example row, early harvest at 25 C, day 4:
`4 3.05±0.24 27.01±0.14 8.20±0.15 92.01±0.35 67.00±5.13 25.00±0.13`
In this row, ripening % = 67.00 and firmness = 25.00. That is consistent: on average the fruit are at the 25-unit ripe threshold.

## Transcribed ripening % (days 0/2/4/6/8; `*` = experiment terminated)
| Harvest | T (C) | d0 | d2 | d4 | d6 | d8 | Days to 50% |
|---|---|---|---|---|---|---|---|
| Early | 25 | 0 | 0 | 67.00 | * | * | 2+2(50/67) = **3.493** |
| Early | 21 | 0 | 7.00 | 50.00 | 100 | * | exactly 50 at d4 = **4.0** |
| Early | 16 | 0 | 0 | 3.00 | 13.33 | 83.33 | 6+2(36.67/70) = **7.048** |
| Mid | 25 | 0 | 37.33 | 97.00 | * | * | 2+2(12.67/59.67) = **2.425** |
| Mid | 21 | 0 | 3.33 | 77.00 | 100 | * | 2+2(46.67/73.67) = **3.267** |
| Mid | 16 | 0 | 0 | 33.00 | 70.00 | 100 | 4+2(17/37) = **4.919** |
| Late | 25 | 0 | 0 | 70.00 | * | * | 2+2(50/70) = **3.429** |
| Late | 21 | 0 | 0 | 7.00 | 53.00 | * | 4+2(43/46) = **5.870** |
| Late | 16 | 0 | 0 | 33.00 | 70.00 | 100 | 4+2(17/37) = **4.919** |

- Every series reaches 50% before its last sampled day, so there are no ">L" values.
- Mid-harvest and late-harvest at 16 C have identical printed series. That is how they are printed.

## Major judgement call: the 2014 and 2015 tables are identical
- The body rows of Table 4.1 (2014) and Table 4.2 (2015) are character-for-character identical. I checked this with a `diff` of the extracted text.
- Only one footnote differs: the C* P-value is 0.809 in Table 4.1 and 0.815 in Table 4.2.
- I recorded both seasons, `2014_*` and `2015_*`, as printed. The values are therefore identical, and the `flags` field in the JSON says so.
- Only 3 of the 6 batches are distinct. One table is very likely a copy-paste error in the thesis. Evidence:
  - **The underlying season data differ.** The ripening-% ANOVAs in Appendix 11 (2014) and Appendix 12 (2015) have different sums of squares. For example, ripening days SS is 124881.4 in 2014 and 141592.8 in 2015, and harvest time SS is 15418.0 versus 15986.9.
  - **The 2014 Results text cites values that are not in the shared table.** It reports firmness 14.76±0.13 for mid-harvest at 21 C on day 6, where the table has 24.30. It reports 27.06±1.01 for late-harvest at 16 C on day 8, where the table has 24.16. It reports hue 111.85±1.01 for late-harvest at 25 C on day 4, where the table has 100.13.
  - **The 2015 firmness text matches the table.** It reports 25.00±0.13 for early-harvest and 18.06±0.49 for late-harvest, both at 25 C on day 4. This points to the shared table being the 2015 data.
  - **But the ripening-% text points the other way.** The 2015 text says early- and mid-harvest fruit at 21/16 C reached 100% at day 6/8. The table shows early-harvest at 16 C on day 8 = 83.33. The 2014 text (mid-harvest at 21/16 C: 100% at day 6/8) does match the table.
  - Conclusion: which season the printed numbers belong to cannot be settled from the thesis.
- Downstream scoring should treat these as 3 harvest batches, with the season label uncertain. Scoring both seasons as independent batches would double-count.

## Other notes
- The firmness column is labelled "(N)", but Methods report Sinclair units. The values near ripeness (about 21-25) fit the Sinclair scale. Firmness was not used, because ripening % is reported directly.
- Discussion (pdf page 33) says fruit were fully ripe within 4, 6 and 8 days at 25, 21 and 16 C. That agrees with the table.
