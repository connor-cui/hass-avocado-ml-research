# CHY25 - Chen Y et al. (2025), PNAS 122:e2405894122

Chen Y, ..., Fei Z, Giovannoni JJ. *Ethylene response factor SlERF.D6 promotes ripening in part through
transcription factors SlDEAR2 and SlTCP12.* PNAS 122(7):e2405894122 (2025). doi:10.1073/pnas.2405894122,
PMC11848416, CC BY-NC-ND 4.0.

Extracted: the wild-type Ailsa Craig ("WT") series in all four ethylene panels (main text and SI Appendix).
Mutant/OE series were not extracted.

| Dataset ID | Source | Time | n points | Peak (nl g-1 h-1 = uL kg-1 h-1) | Error |
|---|---|---|---|---|---|
| CHY25-F2D-WT | Fig 2D (vs SlERF.D6 CRISPR) | 33, 35, 37, 39, 42, 45, 50, 60 DPA | 8 | 15.44 at 39 DPA | SE, n not stated |
| CHY25-F3D-WT | Fig 3D (vs SlERF.D6-OE) | 33, 35, 38, 45 DPA | 4 | 12.66 at 38 DPA | SE, n not stated |
| CHY25-S18D-WT | SI Fig S18d (vs SlDEAR2 CRISPR) | Br, Br+3, Br+7 (0, 3, 7 d after breaker) | 3 | 10.40 at Br+3 | SE |
| CHY25-S20D-WT | SI Fig S20d (vs SlTCP12 CRISPR) | 32, 35, 37, 39, 41, 45, 50 DPA | 7 | 11.44 at 39 DPA | bars (type not stated), >= 6 fruit |

Files: `digitised/CHY25.csv` (22 rows), `digitised/CHY25_overlay.png` (four panels),
`scripts/ailsa_craig/CHY25_digitise.py`, sources in `source_figures/CHY25/`.

## How the numbers were obtained

- **Sources**: the OA JPEG of Fig 2 is only 754 x 982 px, so Fig 2 was taken from the raster embedded in
  the PMC OA article PDF (object 85, 1887 x 2458 px; same aspect ratio as the JPEG), saved as
  `CHY25_Fig2_articlePDF_obj85.png`. Fig 3: OA JPEG 4205 x 2984 px. SI Figs S18/S20: rasters embedded in
  the SI Appendix PDF (objects 96 and 102, 1319 px wide), saved as PNGs. All PDF content was read with a
  data-only parser (zlib + object regex; nothing executed). SI text was decoded with the fonts' ToUnicode
  maps.
- **Calibration** (automatic tick detection, linear): F2D 5 ticks 0-20, 17.53 px/unit, max residual
  0.01; F3D 6 ticks 0-25, 25.12 px/unit, 0.02; S18D 8 ticks 0-14, 10.20 px/unit, 0.04; S20D 10 ticks
  0-18, 11.43 px/unit, 0.09.
- **F2D** (WT black circles on a dashed line; the x axis is categorical with equal spacing for unequal
  DPA gaps): category x from tick marks below the axis; pass A = row of maximum width of the black blob
  around a seed (seeds read from a gridded crop); pass B = intersection of straight-line fits to the black
  dashed WT line. |A - B| <= 0.17 (tolerance 0.06-0.17). At 42/50/60 DPA the WT circle is overlapped by
  coloured mutant markers; only unsaturated black pixels were used and A agrees with B within 0.11.
  SE = mean of the two whisker arms where both are visible.
- **Bar panels**: WT = the black bar in each group (mutants coloured or light grey); bar top pass A =
  sub-pixel half-max of the darkness profile, pass B = first row with >= 50 % black; |A - B| <= 0.08.
  Error = upper whisker arm above the bar.
- Text checks: Results say the CRISPR peak was "reduced to 70%" of WT "occurring 3 d later" - WT peak
  15.4 at 39 DPA vs Cr lines ~10-11 at 42 DPA in Fig 2D (consistent). No numeric WT values are quoted.

Extracted WT values (uL kg-1 h-1, SE/error half-length):
- F2D: 33 DPA 0.01 (-), 35 5.54 (2.03), 37 12.92 (4.11), 39 15.44 (1.97), 42 9.85 (1.03), 45 4.06 (0.74),
  50 1.43 (0.71), 60 0.75 (0.57).
- F3D: 33 DPA 0.35 (0.39), 35 2.80 (2.84), 38 12.66 (4.92), 45 1.60 (0.62).
- S18D: Br 5.51 (2.20), Br+3 10.40 (2.21), Br+7 2.87 (2.19).
- S20D: 32 DPA 0.33 (0.11), 35 4.69 (1.18), 37 6.94 (0.33), 39 11.44 (2.05), 41 7.84 (1.97), 45 4.17
  (1.00), 50 2.85 (0.57).

**Duplicate / reuse check**: the four WT series are not copies of one another (e.g. at 35 DPA: 5.54, 2.80,
4.69; at 39 DPA 15.44 vs 11.44), nor of CHY24 (bench-ripened design, different axis). They are separate
WT plantings/measurements from the same lab, greenhouse and assay, so they are **one lab cluster** (with
CHY24, VRE09, BAR05) and must not be treated as independent labs. No identical values were found in
`digitised/`.

## 1. Plant material

- "WT (S. lycopersicum cv. Ailsa Craig) seeds were obtained from the Tomato Genetics Resource Center".
  CRISPR and OE lines were made in AC; WT is untransformed (not stated to be azygous or empty-vector).
- BTI greenhouses, Ithaca NY, 16 h light 27 C / 8 h dark 15 C. Season not stated.
- "Fruits were tagged upon reaching 1 cm in size" (~7 DPA, checked by tagging some flowers); DPA = tag date
  + 7 d.

## 2. Harvest

- "Fruits were collected on a series of dates defined as DPA" - **on-vine harvests**, destructive, a new set
  of fruit each date. In WT, 33 DPA = MG and 35 DPA = breaker (RNA-seq description); Fig 2C WT
  anthesis-to-breaker ~35 d (S18b ~36 d, S20c ~35.5 d, Fig 3B ~34 d).
- n: S20 legend "means of at least six individual fruits"; other panels n not stated. Fruit mass in Fig 3G
  (WT ~47 g at Br+7).

## 3. Handling

- None reported for WT fruit. (Separate SI experiments apply exogenous ethylene/1-MCP to MG fruit for
  gene expression; not these series.)

## 4. Ethylene assay

- SI Methods: "Fruit ethylene production was measured from accumulated headspace gas from WT and mutant
  fruits held in closed containers and using a gas chromatograph (Agilent 6850 GC System) as previously
  described" (ref. 4 in the SI = Shinozaki et al. 2018 atlas paper). Container volume, incubation time,
  temperature and detector not given in this paper.
- Units "nl g-1 h-1" on all four axes -> x1.

## 5. Colour / other metrics

- Lycopene and beta-carotene by UPC2 (Fig 2F/G) on pericarp at 35, 39, 42, 50 DPA; no colorimeter or hue.
  Photos (Fig 2B, 3C, S18c) uncalibrated.

## 6. Statistics

- Fig 2 and Fig 3 legends: "Error bars indicate SE" / "Vertical bars represent SE"; S18: "+/- SE"; S20: no
  error type, ">= 6 individual fruits". Student's t-tests vs WT.

## 7. Issues

| Issue | Severity |
|---|---|
| On-vine developmental harvests (DPA), not detached time courses; categorical x axes with unequal spacing. | Moderate |
| Assay incubation, container and temperature not reported (only "as previously described"). | Moderate |
| Four WT series from one lab with visibly different levels at the same DPA (e.g. 35 DPA 2.8-5.5; 39 DPA 11.4-15.4): plant-to-planting variability; treat as replicate plantings of one lab. | Moderate |
| S18 legend says "(d) Ethylene synthesis at the BR+3 stage" but the panel shows BR, B+3, B+7. | Minor |
| n not stated for three panels. | Minor |
| Greenhouse 27/15 C day/night (fluctuating) during on-vine ripening. | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** (stage series). F2D is the most informative (8 points spanning
  MG, rise, peak at ~4 d after breaker, decline to ~5 % by 60 DPA). Use for peak timing relative to
  breaker and post-peak decline shape, aligned at breaker ~35 DPA.
- **(b) Colour module**: no (carotenoid HPLC only, by DPA).
- **(c) Test only**: qualitative checks; BTI cluster (same as CHY24/VRE09/BAR05).

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/PMC11848416.1.pdf | CHY25_article_PMC11848416.pdf | 3,425,365 | saved earlier this session; md5 145a3a66421e35a3edac1e82c49eef3f (= OA manifest). Fig 2 raster extracted -> CHY25_Fig2_articlePDF_obj85.png (1,483,478) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/pnas.2405894122.sapp.pdf | pnas.2405894122.sapp.pdf | 7,306,104 | saved earlier this session; md5 e21cd8ed4021b04ded1524d5f93e037f (= manifest). S18/S20 rasters extracted -> CHY25_SIFigS18_sappPDF_obj96.png, CHY25_SIFigS20_sappPDF_obj102.png |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/pnas.2405894122fig02.jpg | pnas.2405894122fig02.jpg | 229,748 | md5 9eb0f4b7... (= manifest); 754 x 982 (low-res, not used for values) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/pnas.2405894122fig03.jpg | pnas.2405894122fig03.jpg | 1,080,020 | md5 7a9a4670... (= manifest); 4205 x 2984 |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/pnas.2405894122.sd09.xlsx | pnas.2405894122.sd09.xlsx | 15,859 | 200; CRISPR off-target table (no ethylene data) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC11848416.1/pnas.2405894122.sd10.xlsx | pnas.2405894122.sd10.xlsx | 13,075 | 200; gene ID list (no ethylene data) |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11848416 | (scratch only) | 174,344 | 200; full-text XML (first attempt 429 rate-limited, retried once) |

Datasets S1-S8 were not downloaded: the main text describes them as TF lists (S1), CRISPR targets (S2),
DEGs (S3), GO terms (S4), OE RNA-seq (S5), DAP-seq (S6-S7) and primers (S8); the Data Availability
statement says all other data are in the article/SI, so there is no numeric ethylene deposit. All 24
SI raster figures were viewed (contact sheet); only S18d and S20d contain WT fruit ethylene rates.
