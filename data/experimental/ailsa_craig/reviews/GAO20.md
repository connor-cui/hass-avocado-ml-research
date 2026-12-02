# GAO20 - Gao Y et al. (2020), J Exp Bot 71:3560-3574

Gao Y, Wei W, Fan Z, Zhao X, Zhang Y, Jing Y, Zhu B, Zhu H, Shan W, Chen J, Grierson D, Luo Y, Jemric T,
Jiang C-Z, Fu D-Q. *Re-evaluation of the nor mutation and the role of the NAC-NOR transcription factor in
tomato fruit ripening.* J Exp Bot 71(12):3560-3574 (2020). doi:10.1093/jxb/eraa131, PMC7307841, CC BY 4.0.

Extracted: the wild-type AC ("WT", light-blue line without markers) series of Fig 3A. nor, nor#11 (CR-NOR)
and OE-NOR series not extracted.

| Dataset ID | Source | Stages (time) | n | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| GAO20-F3A-WT | Fig 3A | MG (time blank), Br (0), B+3, B+6, B+9 - 5 rows | >= 3 biological x 3 technical; bars, type not stated | 6.75 at B+6 |

Files: `digitised/GAO20.csv` (5 rows), `digitised/GAO20_overlay.png`,
`scripts/ailsa_craig/GAO20_digitise.py`, sources in `source_figures/GAO20/`.

## How the numbers were obtained

- Source: PMC OA JPEG (763 x 377 px; panel A ~330 x 160 px, 10.85 px per nl/g/h). The OA article PDF was
  checked for a larger raster: its six embedded images (all viewed) are other figures (expression,
  photos, localisation, model); Fig 3A is not embedded as a larger raster, so the JPEG was used.
- Y calibration: 8 inward tick marks (0-14 by 2; 0 = axis line) right of the axis at x = 46:
  v = -0.09218 py + 14.737, max residual 0.04. X: 3 inward category ticks found (x = 179, 246, 313); the
  first (x ~112) is covered by the purple nor line lying on the axis and was inferred from the spacing;
  category centres MG 79, Br 145.5, B+3 212.5, B+6 279.5, B+9 346.5.
- WT values: the line has no markers, so pass A = intersection of straight-line fits to the light-blue
  WT line on the adjacent segments (rows above 60 excluded because the legend contains a WT-coloured line);
  pass B = light-blue centroid in the 3 columns at the category centre. |A - B| <= 0.06; tolerance 0.09.
- Br: WT and nor#11 lines overlap (both ~1.35); value from the WT segment fits.
- Error bars: not reported. The whiskers are a few px long and merge with the significance letters printed
  just above/below each point (verified on the overlay); by eye < ~0.4 at B+3, B+6, B+9.

Extracted (uL kg-1 h-1): MG 0.11, Br 1.35, B+3 3.66, B+6 6.75, B+9 4.40.

## 1. Plant material

- "WT tomato (Solanum lycopersicum) cultivar Ailsa Craig (abbreviated as AC) and NAC-NOR gene transgenic lines
  were grown under controlled greenhouse condition with natural light." Untransformed AC; seed source,
  temperature, season not stated. Flowers tagged at anthesis.

## 2. Harvest

- Fruits "harvested and collected at different ripening stages: MG, Br, B+3, B+6, B+9" - on-vine ripening,
  destructive per stage.

## 3. Handling

- Weighed and held 2 h at room temperature "to avoid measuring wound ethylene". (Ethrel and 1-MCP treatments
  in the paper are for gene expression, not Fig 3A.)

## 4. Ethylene assay

- "each fruit was transferred into 300 ml gas-tight jars, tabbed, sealed, and incubated at room temperature.
  After 2 h, 1 ml gas samples were withdrawn immediately and then analysed by GC-2014 gas chromatography
  (Shimadzu, Japan). At least three biological replicates, each with three technical replicates ... Ethylene
  production (nl g-1 h-1) = [C x (300 - M)/M]/2". Room temperature value not given.

## 5. Colour / other metrics

- Carotenoids by HPLC at B+9 only (Fig 3B); firmness (Fig 3C) on separate fruit; photos uncalibrated.

## 6. Statistics

- Duncan letters per stage; error-bar type not stated.

## 7. Issues

| Issue | Severity |
|---|---|
| On-vine stage harvests; room temperature without value. | Moderate |
| Low-resolution line without markers; error bars not readable. | Moderate |
| WT peak at B+6 (6.75) whereas the same lab's GAO18 WT peaks at B+3 (13.8) with the same stages and jar (1 h vs 2 h incubation): plant-to-plant/planting variability within one lab. | Minor (informative) |
| Same CAU cluster as GAO18/LIS18; not an independent lab. | Minor (clustering) |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** (stage series) - slower climacteric (peak B+6). Shape check only.
- **(b) Colour module**: no.
- **(c) Test only**: qualitative; CAU cluster.
- Reuse check vs GAO18: values differ at every stage (e.g. B+3 3.66 vs 13.79); no shared control.

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://pmc-oa-opendata.s3.amazonaws.com/PMC7307841.1/eraa131f0003.jpg | eraa131f0003.jpg | 132,905 | 200; md5 d4ab2143c6384103c8df63d8b90608f3 (= OA manifest) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC7307841.1/eraa131_suppl_supplementary_file001.pdf | eraa131_suppl_supplementary_file001.pdf | 149,039 | 200; md5 4c77f906... (= manifest); text decoded with a data-only parser: primer tables only, no figures |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC7307841.1/PMC7307841.1.pdf | GAO20_article_PMC7307841.pdf | 4,656,768 | 200; md5 45a48b0e... (= manifest); checked for embedded rasters (none of Fig 3A) |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=7307841 | (scratch only) | 159,918 | 200; full-text XML |

The second supplement (eraa131_suppl_supplementary_file002.xlsx, listed in the OA manifest) was not
downloaded (its content was not checked); the main text cites no supplementary ethylene data.
