# GAO18 - Gao Y et al. (2018), Horticulture Research 5:75

Gao Y, Wei W, Zhao X, Tan X, Fan Z, Zhang Y, Jing Y, Meng L, Zhu B, Zhu H, Chen J, Jiang C-Z, Grierson D,
Luo Y, Fu D-Q. *A NAC transcription factor, NOR-like1, is a new positive regulator of tomato fruit
ripening.* Hortic Res 5:75 (2018). doi:10.1038/s41438-018-0111-5, PMC6303401, CC BY 4.0.

Extracted: the wild-type AC ("WT", blue diamonds) series of Fig 5a. nor-like1 CRISPR lines not extracted.

| Dataset ID | Source | Stages (time) | n | Peak (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| GAO18-F5A-WT | Fig 5a | MG (time blank), Br (0), B+3, B+6, B+9 - 5 rows | >= 3, bar type not stated | 13.79 at B+3 |

Files: `digitised/GAO18.csv` (5 rows), `digitised/GAO18_overlay.png`,
`scripts/ailsa_craig/GAO18_digitise.py`, sources in `source_figures/GAO18/`.

## How the numbers were obtained

- Source: Springer full-size PNG (1991 x 2495 px; same figure as the PMC OA JPEG at 796 x 997).
- Y calibration: 9 inward tick marks (0-16 by 2; 0 = axis line row 419) right of the axis at x = 135:
  v = -0.04037 py + 16.915 (24.8 px/unit, max residual 0.013). Linear.
- WT points: pass A = centroid of the light-blue diamond fill (the WT line itself is navy, so the fill is
  separable) around manual seeds; pass B = intersection of straight-line fits to the blue line on the
  adjacent segments. |A - B| <= 0.03. Tolerance 0.08 (2 px).
- MG: the WT diamond is hidden under the red/green mutant markers; value = WT line extrapolated to the MG
  position (BR x minus mean category spacing) = 0.59 (the mutant markers there sit at ~0.4-0.5).
- Error bars (dark grey): caps traced up/down the diamond column; half-length = (bottom - top)/2 (0.40-0.77).
- Text check: mutant ethylene "approximately halved" / "about 40%" of WT - consistent (B+3: WT 13.8 vs
  mutants ~5-6).

Extracted (uL kg-1 h-1, error half-length): MG 0.59 (-), Br 6.48 (0.40), B+3 13.79 (0.77), B+6 7.76 (0.46),
B+9 3.73 (0.40).

## 1. Plant material

- "Wild-type tomato (Solanum lycopersicum) cultivars Ailsa Craig (AC) and transgenic lines were grown in the
  greenhouse." Untransformed AC is the control for CRISPR nor-like1 lines (also used for VIGS controls in
  Fig 1). Seed source, greenhouse temperatures, season not stated. Flowers tagged at anthesis.

## 2. Harvest

- Fruit "collected at different ripening stages (MG, Br, B+3, B+6, and B+9)" - on-vine ripening, harvested
  at each stage (destructive). DPA of MG/breaker not given.

## 3. Handling

- After harvest, fruit weighed and "placed at room temperature for 2 h to avoid measuring wound ethylene".
  No other treatments for WT in Fig 5a (the ethrel test in Fig 5c is separate).

## 4. Ethylene assay

- "transferred into 300 ml gastight jars, sealed, and incubated at room temperature for 1 h. Then 1 ml gas
  samples were withdrawn and analyzed by a gas chromatograph equipped with a flame ionization detector ...
  normalized for fruit weight. At least three replicates." Room temperature value not given. Axis unit
  "nL g-1 hr-1" -> x1.

## 5. Colour / other metrics

- Carotenoid/chlorophyll data and photos (Figs 3-4) are on separate fruit; no colorimeter values.

## 6. Statistics

- Bars shown; error type not stated for Fig 5a. Student's t-test asterisks vs WT.

## 7. Issues

| Issue | Severity |
|---|---|
| On-vine stage harvests; room temperature without value; greenhouse conditions unknown. | Moderate |
| MG point hidden (line extrapolation); MG has no day mapping. | Minor |
| 1 h jar after a 2 h open hold: standard, short assay. | Minor |
| Same CAU lab and stage scheme as GAO20 (and LIS18); WT series here (peak 13.8 at B+3) differs from GAO20 (peak 6.7 at B+6), so no reused control - but one lab cluster. | Minor (clustering) |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** (stage series) - clear rise from Br, peak at B+3 and decline to
  ~27 % of peak by B+9; shape check aligned at breaker.
- **(b) Colour module**: no.
- **(c) Test only**: qualitative; CAU (Fu/Luo/Zhu) cluster with GAO20 and LIS18.

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41438-018-0111-5/MediaObjects/41438_2018_111_Fig5_HTML.png | 41438_2018_111_Fig5_HTML_springer.png | 1,180,453 | 200; 1991 x 2495 (used); md5 58fbb2c377784a5797e5598a255fe7ca |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC6303401.1/41438_2018_111_Fig5_HTML.jpg | 41438_2018_111_Fig5_HTML.jpg | 182,537 | 200; 796 x 997; md5 a724780a... (= OA manifest) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC6303401.1/41438_2018_111_MOESM1_ESM.docx | 41438_2018_111_MOESM1_ESM.docx | 6,496,086 | 200; md5 cd851697... (= manifest); read with Python zipfile (legends only) |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6303401 | (scratch only) | 148,814 | 200; full-text XML |

Supplement check: Supplemental Figures S1-S10 (NAC phylogeny, alignment, T0 editing, T0 ripening delay,
NOR/SlNAC1/SlNAC4 sequencing, seeds, RNA-seq QC/correlation) and Tables S1-S9 (primers, off-targets,
probes): no ethylene rates. MOESM2 (xlsx, DEG list per the manifest) was not downloaded.
