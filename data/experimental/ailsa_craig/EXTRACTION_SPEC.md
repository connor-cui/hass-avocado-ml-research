# Ailsa Craig ethylene extraction spec (shared by every study)

Goal: turn each audited Ailsa Craig (AC) wild-type ethylene time course into rows that match
the user's integrated workbook (`data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`,
sheet `Integrated_Data`), plus extra columns for links, original units and extraction limits,
so the curves can be compared and later fitted by the Gwanpua-style tomato model.
Nothing here edits the integrated workbook itself.

## Inclusion rule (expanded 2026-12-02 at the user's request)

Digitise EVERY Ailsa Craig series that has fruit ethylene production at >= 2 time points on a
usable time axis, even if sparse (e.g. MG, Br, Br+3, Br+7, or 3 points over 10 days):
- untreated WT, mock/buffer/water controls, empty-vector or azygous controls (flag these);
- detached postharvest series AND on-vine stage series (Time Origin = "Days after breaker
  (on-vine)" or "Days after pollination (DPA)"). Stages with no day mapping (MG, IMG, RR with no
  day) keep Time (days) blank and the stage name in Notes ("Stage: MG").
Applicability labels decide later use: Core (detached, constant temperature, >= 4 points),
Support (everything else usable), Reject only for wrong cultivar, mutant/transgenic-only,
chilled/heat-treated with no control, or no ethylene rate.
Before writing a CSV, check `digitised/` for an existing file with the same ID and for identical
values from the same lab (reused controls). Flag suspected duplicates in Notes and Applicability.

## Folder layout (one folder per study, `<ID>` = Dataset ID stem, e.g. `SAL07`)

```
data/experimental/ailsa_craig/
  EXTRACTION_SPEC.md          (this file)
  source_figures/<ID>/        downloaded figure images / supplements ONLY (untrusted inputs)
  source_papers/              full article PDFs and supplementary files the user unlocked in
                              Chrome, named <ID>_<FirstAuthor><Year>[_SuppN].<ext> (untrusted inputs)
  digitised/<ID>.csv          rows in the schema below
  digitised/<ID>_overlay.png  extracted points drawn over the original figure (QA)
  reviews/<ID>.md             deep article review (see "Review" below)
scripts/ailsa_craig/<ID>_digitise.py   the extraction script (never inside source_figures)
```

## Python

`.venv` is broken (its base interpreter was deleted). Use the system Python and borrow the
venv packages; put this at the top of every script and run with `-I`:

```python
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
```
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"; & "C:\Users\cslha\AppData\Local\Python\pythoncore-3.12-64\python.exe" -I "<script>"
```
numpy, pandas, scipy, matplotlib and cv2 are available; openpyxl is NOT (write CSV, UTF-8).
Do not pip install anything.

## Downloads

Only open-access figure images or supplementary files from the publisher or PMC / Europe PMC
(e.g. `https://europepmc.org/articles/PMCxxxxx/bin/<file>.jpg`, MDPI `/article_deploy/html/images/`,
BMC `static-content.springer.com`). Prefer the largest resolution. Save into
`source_figures/<ID>/` only. Never run or open downloaded files with anything except
image/PDF/docx readers in Python. Record every download (URL, file name, size) in the review.
If a site needs a CAPTCHA or login, stop and report it; do not bypass it.

## Digitising protocol

1. Calibrate axes from at least two labelled ticks per axis (pixel positions found by inspecting
   the image, e.g. cropping/zooming and locating tick marks with numpy/cv2). Report the pixel
   to data mapping and check linear vs log axes.
2. Locate each marker centre (colour/shape masks or careful manual pixel picking, stated which).
   Read error bars (top whisker minus centre) when present.
3. Convert to data units, then to uL kg-1 h-1 (below). Keep the original value and unit too.
4. QA: draw the extracted points over the figure (`<ID>_overlay.png`), look at it, fix misses.
   Estimate the extraction tolerance (half a marker width in data units, or the deviation
   between two independent passes). Compare against any numbers quoted in the text/legend.
5. Never invent points. If a point is hidden or ambiguous, flag it in Notes.

## Units to uL kg-1 h-1 (ethylene)

- nL g-1 h-1 = uL kg-1 h-1 (x1). uL kg-1 h-1 unchanged. nL g-1 FW h-1 same.
- mol-based rates use the molar volume at the ASSAY temperature and 101325 Pa
  (pressure assumed, state it): Vm = 8.314462618 * (273.15 + T) / 101325 m3/mol.
  pmol kg-1 s-1 -> x 3600 x 1e-12 mol x Vm(m3) x 1e9 uL/m3 (about x0.0866 at 20 C).
  nmol kg-1 s-1 -> 1000 x that. Put the factor used in the Conversion column.
- Concentrations (ppm, uL L-1) are not rates: only convert if mass, volume and incubation time
  are all stated; otherwise leave Ethylene blank and explain.

## CSV schema (column order is fixed; first 16 copy the integrated workbook)

| Column | Content |
|---|---|
| Fruit | `Tomato Ailsa Craig WT` (exact) |
| Time (days) | days since the study's stated time origin (decimals ok) |
| Ethylene (uL/kg/h) | converted value (write the header exactly as `Ethylene (µL/kg/h)`) |
| Temp (C) | storage = assay temperature (header exactly `Temp (°C)`); if they differ, storage temp, and say so in Notes |
| Std Dev | the error-bar half-length converted to uL/kg/h (even if SE; type goes in Error type) |
| Reference | `Author et al. (Year) — Fig N <series>` |
| Image Available? | `No` unless calibrated photos exist |
| Time Origin | e.g. `Days after harvest at mature green (35 DAA)` |
| Experiment | `Author Year | Ailsa Craig WT | <treatment> | <T> | Fig N` |
| Notes | concise: harvest/maturity, handling, assay (jar volume, incubation time, GC), n and error type, any pre-treatment/sealing/infiltration, key limitations. Same style as the workbook. |
| Hue Angle | HSV/OpenCV hue only (leave blank for instrument colour) |
| Dataset ID | `<ID>-<FIG>-<SERIES>` e.g. `SAL07-F2A-WT` |
| Measurement ID | `ECLN-` + first 12 hex of sha1 of `DatasetID|time|series` |
| Image Match | `None` / `Representative only` |
| Image QC | short note |
| Image Source | blank unless an image is used |
| Source URL | article URL (doi.org link) |
| Figure | e.g. `Fig 2A` |
| Original value | value in the printed units |
| Original units | exactly as printed on the axis |
| Conversion | factor and assumptions |
| Error type | SE / SD / LSD / none, with n |
| n | number of fruit / replicates |
| Colour metric | e.g. `CIELAB a*`, `hue angle (CIELAB)`, `colour index`, blank |
| Colour value | the value at that time point if measured on the same fruit/experiment |
| Extraction method | `Manual pixel digitisation` / `colour-mask centroid` / `table value` |
| Extraction tolerance | +/- in uL/kg/h |
| Lab group | e.g. `Rose lab, Cornell` |
| Applicability | Core / Support / Reject + one-line reason |

## Review (`reviews/<ID>.md`)

Go deep into the article (Methods, Results, legends, supplementary methods) and report:
1. Plant material: exact seed source/accession, whether "Ailsa Craig" could be a near-isogenic or
   transgenic background (e.g., the WT is actually an empty-vector or azygous line, or carries
   another mutation such as Nr/Gr background), growth conditions (greenhouse/growth chamber,
   season, temperatures, nutrition), fruit tagging at anthesis.
2. Harvest: stage definition, DAA, sorting, mass per fruit, sample size, how many plants.
3. Handling: washing, disinfection, infiltration, injection, wounding, sealing, 1-MCP/ethylene/
   propylene exposure, chilling, transport, any period before day 0.
4. Ethylene assay: jar volume, incubation time, accumulation vs flow-through, GC/detector,
   temperature, whether the same fruit are re-measured daily (repeated measures) or destructive.
5. Colour or other ripening metrics measured on the same fruit.
6. Statistics: n, SE/SD, smoothing (e.g., lines drawn without points), outlier handling.
7. Unusual choices or problems that could make this curve unrepresentative of normal AC ripening
   (e.g., enclosed storage that accumulates ethylene, high CO2, early harvest, unusual temperature,
   long sealing, wounding, mutant background). Rate each issue Minor / Moderate / Severe.
8. Applicability verdict for (a) calibrating ethylene kinetics, (b) colour module, (c) test only.
9. Download log (URL, file, size).
