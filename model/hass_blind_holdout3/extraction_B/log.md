# Extraction B log: Hopkirk et al. 1994, 1992 storage x ripening shelf life

- Source: `D:/holdout_sources/D2_Hopkirk_1994.pdf` (7 pages, scanned; each page is one CCITT G4 bilevel image with an OCR text layer).
- poppler (`pdftoppm`) was not installed and the Read tool could not render the PDF. Used system Python `pypdf` (run with `-I`) to dump the OCR text layer and to wrap each page's raw CCITT stream in a TIFF header; converted pages 4-5 to PNG with Windows System.Drawing. Temp files are in `D:/holdout_sources/extract3_B/`.
- Read the full text layer, then viewed page 5 (printed p.309) as an image and cropped Table 3 and its caption at full resolution (about 2100 px page width).
- The 1992 results are in Table 3 (a table, so no digitising). The OCR text layer has the same numbers but drops blank cells, so the page image was the authority for row and column positions. Each shelf-life value was checked against its Storage and Ripening temperature cells.
- Result: 6 C storage: 11.3 / 11.8 / 10.0 / 10.4 days (ripened at 15 / 18 / 20 / 25 C). 15 C storage: 10.3a / 6.9b / 9.1a (ripened at 15 / 20 / 25). 20 C storage: 5.0 / 5.0 (ripened at 20 / 25). 25 C storage: 6.1 (ripened at 25).
- No SE or LSD is printed. There are ANOVA P-values and Duncan letters only.
- Methods list a 25 C storage, 20 C ripening treatment, but it does not appear in Table 3 (recorded as null).
- No model predictions were consulted.
