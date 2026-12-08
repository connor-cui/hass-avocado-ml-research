# Blind design extraction notes (2026-12-08)

AI-written (Claude subagent). This file records what was opened when extracting the
study design for the blind Hass holdout. The design itself is in `blind_design.json`.

## Where the PDFs came from and where they are

| ID | Source URL | Local copy (outside the repo) | SHA-256 |
|----|-----------|-------------------------------|---------|
| D1 | https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf | `D:/holdout_sources/D1_Erickson_Yamashita_1964.pdf` (3 pages) | df05ac51...ead828 |
| D2 | https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf | `D:/holdout_sources/D2_Hopkirk_1994.pdf` (7 pages) | 010341be...f20e02 |

No PDF was saved inside `D:/Connor's_Drive`.

## How text was read

- The project `.venv` does not have `pypdf`. Nothing was installed into it. I used the
  system Python (3.15.2, which has `pypdf`) in isolated mode (`-I`) with small scripts
  kept in the session scratchpad.
- Step 1: a heading scan that printed only short heading-like lines for each page, to
  find where Methods starts and Results starts.
- Step 2: a "peek" that printed only line lengths and the first 7 characters of lines
  near the boundaries, to check the order of text in the two-column layout (D2) and to
  look for figure captions (D1).
- Step 3: full printing of Methods lines only, stopping at the RESULTS heading.

## What was opened

**D1 (Erickson & Yamashita 1964)**
- Full text: page 1, lines 0-25 (title, authors, short introduction, PROCEDURE).
- Heading scan: all pages (AVOCADOS, PROCEDURE, RESULTS, SUMMARY).
- Peek (first 7 characters only): page 1 lines 26-29, page 2 lines 0-8, page 3 lines 0-11.
  This was to look for figure captions. The text layer has no captions (the figures seem
  to be images), so the exact 12-temperature list was not found. Methods give only
  "12 constant temperatures covering the range from 6°C to 39°C".

**D2 (Hopkirk et al. 1994)**
- Full text: page 1 lines 0-14 (title block only; the abstract was not printed), page 2
  lines 32-99 and page 3 lines 1-5 (whole METHODS section; page 3 line 0 is the running head).
- Heading scan: all pages.
- Peek (first 7 characters only): page 2 lines 28-99, page 3 lines 0-6.

## Exposure (things seen that were not design)

- **D1:** The 7-character peek showed fragments from Results/Summary lines, including
  "32 days", "At 30° ", "rapidly", "4 and 6", "and 10 ". They have no context, but they are
  listed here in full in `blind_design.json`. Web-search summaries did not show any D1 findings.
- **D2:** Web-search summaries, returned while I was looking for the PDF link, paraphrased
  the abstract. They said fruit ripened at 30°C failed to ripen properly, disorders at 25°C
  were higher than at 20°C, the earliest-ripening fruit had the fewest disorders, and storage
  at 4-6°C before 20°C ripening reduced rots. No days-to-ripe, shelf-life, firmness or
  ethylene numbers were seen. The "failed to ripen properly at 30°C" point is qualitative,
  but it matters for a ripening-time test, so treat it as known to the extractor.
