# LUE10 - Luengwilai & Beckles (2010), J Stored Prod Postharvest Res 1(1):1-8

Luengwilai K, Beckles DM. *Climacteric ethylene is not essential for initiating chilling injury in
tomato (Solanum lycopersicum) cv. Ailsa Craig.* J Stored Prod Postharvest Res 1(1):1-8 (May 2010),
Academic Journals (open access). DOI not printed on the PDF; source URL used:
https://academicjournals.org/journal/JSPPR/article-full-text-pdf/4E630D18394

Access: full open-access PDF, read inline in Chrome (8 pages; page text not extractable by the
extension, read from screenshots).

**Key finding: there is NO unchilled AC ethylene series.** Fig 1 legend: "Data for Ailsa Craig under
control conditions is not available." The only AC ethylene curve is after 28 d at 5 C.

| Dataset ID | Source | Days | n | Peak (uL kg-1 h-1) |
|---|---|---|---|---|
| LUE10-F1A-5C | Fig 1A, AC "5 C" (28 d 5 C, then 20 C) | D0-D8 (9 rows) | 6, SE | 8.24 +/- 2.19 at D8 (still rising) |

Files: `digitised/LUE10.csv`, `digitised/LUE10_overlay.png`, `scripts/ailsa_craig/LUE10_digitise.py`,
`source_figures/LUE10/LUE10_Fig1AB_viewer_zoom.png` (browser zoom capture, 525x621 px).

## Extraction
- Y calibrated from 7 labelled ticks (0-12 by 2): value = -0.04649*row + 12.984, 21.5 px/unit, max
  tick residual 0.04. Linear axis. X is an Excel category axis (D0-D8); markers centred between the
  10 detected category boundaries.
- Hollow squares found by edge detection (top/bottom edge + sides); SE = whisker top - centre.
  D0-D4 whiskers are hidden inside the marker (written 0.00 = smaller than ~0.25 units).
- Values: D0-D3 0.43, D4 0.76, D5 4.60 (SE 1.22), D6 4.92 (1.70), D7 7.86 (2.01), D8 8.24 (2.19).
- Tolerance +/-0.09 uL/kg/h (1 px + calibration residual). Overlay checked: all 9 markers hit.

## 1. Plant material
- cv. Ailsa Craig plus near-isogenic *rin* and *nor* from the Tomato Genetic Resource Center (TGRC),
  UC Davis. Plain AC accession (not transgenic/azygous). Growth "as described previously" (Luengwilai
  & Beckles 2009a) - conditions not restated here.
## 2. Harvest
- AC harvested at 42 DPA (~USDA Mature Green 1); mutants at the same chronological age. Fruit mass and
  plant number not stated. ~6-12 fruit per treatment.
## 3. Handling
- Cold storage 5 C for 28 d, then "reconditioning" at 20 C for 8 d (Fig 1). A parallel "temperature
  control" set was held at 20 C for 36 d (28+8), but ethylene of AC control fruit was not reported.
- A second experiment: 2.5 C (text says 14 d in the abstract, 21 d in Results) then 20 C for 3 weeks -
  visual CI only.
## 4. Ethylene assay
- 3 fruit per replicate sealed 1 h in a 275 mL glass container; 10 mL headspace each for CO2
  (Horiba PIR-2000 IR) and ethylene (Carle 211 GC-FID). Units ul C2H4/kg/hr (x1).
- Repeated measures vs destructive sampling not stated.
## 5. Colour
- Minolta CR-200 L*, a*, b*, hue angle on 6-12 fruit per treatment (Fig 2). Fig 2A shows a* for AC 5 C
  AND AC 20 C (control) at 4 time points (~-12 rising to ~27 for AC 20 C at the last point) - an
  instrument colour on a different (unchilled) set; not digitised (time axis not checked; CIELAB, not
  HSV hue).
## 6. Statistics
- Mean +/- SE, n = 6 fruit (Fig 1 legend). Points joined by straight lines.
## 7. Issues
| Issue | Severity |
|---|---|
| Fruit chilled 28 d at 5 C before day 0 (chilling-injury study) - not an untreated control | Severe |
| No unchilled AC ethylene series exists in the paper | Severe (for this extraction goal) |
| Curve still rising at D8 (peak not reached); only 9 points | Moderate |
| 3 fruit per jar per replicate; repeated vs destructive sampling unclear | Minor |
| Captured from on-screen PDF at 100 % (raster), not vector | Minor |
## 8. Verdict
- (a) Kinetics calibration: **Reject** (chilled). (b) Colour: Reject for hue (CIELAB a* only, no
  matching control ethylene). (c) Test only: possible chilling/reconditioning test case.
## 9. Download log
- No files downloaded. Figure captured by browser zoom (save_to_disk) from the inline PDF.
- The full PDF is open access at the URL above; worth saving to `source_papers/` (vector figures) if
  the user approves the download.
