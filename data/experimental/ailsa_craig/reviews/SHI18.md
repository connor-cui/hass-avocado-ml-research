# SHI18 - Shinozaki Y et al. (2018), Nature Communications 9:364

Shinozaki Y, Nicolas P, Fernandez-Pozo N, Ma Q, Evanich DJ, Shi Y, Xu Y, Zheng Y, Snyder SI, Martin
LBB, Ruiz-May E, Thannhauser TW, Chen K, Domozych DS, Catala C, Fei Z, Mueller LA, Giovannoni JJ,
Rose JKC. *High-resolution spatiotemporal transcriptome mapping of tomato fruit development and
ripening.* doi:10.1038/s41467-017-02782-9, PMC5785480, CC BY 4.0.

Extracted: Fig 5e, WT (blue bars) = cv. Ailsa Craig, control for SlGRAS38-RNAi.

| Dataset ID | Stage (day after Br) | Value (nl gFW-1 h-1 = uL kg-1 h-1) | SEM |
|---|---|---|---|
| SHI18-F5E-WT | Br (0) | 4.03 | 0.75 |
| | Pk (~2) | 10.46 | 0.68 |
| | RR (~7) | 3.07 | 0.27 |

Files: `digitised/SHI18.csv` (3 rows), `digitised/SHI18_overlay.png`, `scripts/ailsa_craig/SHI18_digitise.py`.

## Extraction
- Clean vector-rendered JPEG 749x654. Y: ticks 5/10/15 + axis line as 0; 7.31 px/unit, residual 0.05.
- Bar value = 1-px outline row above the blue fill (+/-0.07). SEM from upper/lower caps (+/-0.07).

## 1. Plant material
- AC = transformation background of SlGRAS38-RNAi (6 lines; gras-13/-20 shown). The atlas part of
  the paper used M82; Fig 5 used AC. The WT is presumably non-transgenic AC (not stated as azygous).
- Greenhouse at Cornell, 16/8 h; temperatures, season not stated.

## 2. Harvest
- On-vine Br, Pk, RR (destructive). Stage key: Br ~42 DPA, Pk ~Br+2, RR ~Br+8; Fig 5c uses RR = Br+7
  for these lines -> CSV days 0, 2, 7 (approximate).

## 3. Handling
- Not stated.

## 4. Ethylene assay
- HP 5890 II GC, standard curve, normalised to fruit mass (ref 14); jar/incubation/temperature not
  given. n = 7 fruit.

## 5. Colour
- RR carotenoids (Fig 5c), photos (Fig 5d, B+4). No hue.

## 6. Statistics
- Mean +/- s.e.m., n = 7.

## 7. Issues
- Three stages, approximate day mapping - Moderate.
- Assay temperature/procedure not given - Moderate.
- WT status (non-transgenic vs azygous) not explicit - Minor.

## 8. Applicability
- (a) Kinetics: Support only (peak at Pk ~Br+2, then decline). (b) Colour: no. (c) Test: weak.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d69a/5785480/838d735914eb/41467_2017_2782_Fig5_HTML.jpg ->
  `source_figures/SHI18/41467_2017_2782_Fig5_HTML.jpg`, 338,471 bytes.
