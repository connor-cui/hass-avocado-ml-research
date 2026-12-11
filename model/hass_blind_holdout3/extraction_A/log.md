# Extraction A log: Hopkirk et al. 1994, 1992 storage x ripening shelf life

1. Made a scratch folder `D:/holdout_sources/extract3_A/` and ran
   `pdftotext -layout "D:/holdout_sources/D2_Hopkirk_1994.pdf"` into `hopkirk.txt`.
   The PDF is a 7-page scan with an OCR text layer.
2. Read the whole text. The 1992 experiment is described in Methods (p. 306),
   discussed in Results (p. 308), and reported in **Table 3** (p. 309, PDF page 5).
   Tables 1 (1990) and 2 (1991) are other experiments and were not used.
3. The OCR layer misaligns the ANOVA rows at the bottom of Table 3, so I checked
   against the page image. No PDF renderer was installed (no pdftoppm, mutool or
   PyMuPDF). I used pypdf (system Python 3.15) to dump the page-5 CCITT G4 image
   stream raw, wrapped it in a TIFF header, and decoded it with Pillow from the
   project `.venv` (script `g4tiff.py`, kept in the scratch folder). Then I cropped
   the table and caption at full resolution (`table3_left.png`, `table3_caption.png`).
4. Re-read each row's storage and ripening headers in the image. All 10 shelf-life
   values match the OCR. The shelf-life column's ANOVA cells were read from the image:
   15 C storage group P < 0.05; across storage at ripening 20 and 25 C P < 0.001;
   everything else blank. No SE or LSD is printed.
5. Set storage 25 / ripening 20 to null: the Methods wording could imply this
   cell, but the table has no such row.
6. Wrote `extracted_A.json`. No other project files were changed. Model predictions
   were not looked at.
