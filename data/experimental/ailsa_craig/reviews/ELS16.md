# ELS16 - El-Sharkawy I et al. (2016), BMC Plant Biology 16:56

El-Sharkawy I, Sherif S, El Kayal W, Jones B, Li Z, Sullivan AJ, Jayasankar S. *Overexpression of plum
auxin receptor PslTIR1 in tomato alters plant growth, fruit development and fruit shelf-life
characteristics.* doi:10.1186/s12870-016-0746-z, PMC4772300, CC BY 4.0.

Extracted: Fig 4a, WT Ailsa Craig (filled circles, solid line). PslTIR1 (open circles) not extracted.

| Dataset ID | Stages (no day mapping) | Values (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|
| ELS16-F4A-WT | EIM, IMG, MG, BR, OR, ER, R, RR | 0.76*, 1.58*, 3.23*, 5.99, 7.90, **9.63 (ER)**, 3.83, 1.75 |

`*` WT marker hidden under the transgenic open circle (value = open-circle centre, +/-0.41).
SE read for BR..RR: 0.61, 0.77, 0.81, 0.67, 0.61.

Files: `digitised/ELS16.csv` (8 rows, Time blank, stage in Notes), `digitised/ELS16_overlay.png`,
`scripts/ailsa_craig/ELS16_digitise.py`.

## Extraction
- Only a 472x440 greyscale image exists (Springer full-size = same pixels). Y: 5 major ticks
  (0-16 by 4), 9.75 px/unit, residual 0.004. X: 8 category ticks.
- Filled circles BR..RR: opened dark mask (5x5 pass A vs 4x4 pass B, ~1 px apart); tolerance
  +/-0.10-0.11.
- EIM, IMG, MG: WT circle drawn under the white-filled PslTIR1 circle; only its lower rim shows at
  IMG/MG. Values = open-circle centre from pixel dumps; tolerance half a marker (0.41). The text
  says WT and transgenic did not differ, consistent with overlap.
- SE from the whisker arm away from the transgenic marker; low resolution (+/-1 px = 0.1).
- Curve is a smoothed spline; only marker positions were used.

## 1. Plant material
- cv. Ailsa Craig WT (non-transformed; PslTIR1 lines made in AC). Controlled conditions
  14 h/10 h light/dark, 300 umol m-2 s-1, 25/20 C, 80 % RH. Seed source not stated.

## 2. Harvest
- On-vine stages EIM, IMG, MG, BR, OR, ER, R, RR; DPA not given. Destructive.
- 5 fruit per replicate, 3 biological replicates.

## 3. Handling
- None stated (no rest period after picking reported).

## 4. Ethylene assay
- "Quantified ... using gas chromatography"; jar, incubation time and temperature not given.

## 5. Colour
- None quantitative for these fruit.

## 6. Statistics
- SE (Fig 1 legend applies, "Other details as in Fig. 1"), n = 3 biological replicates.

## 7. Issues
- No day axis (stages only) - Moderate.
- Assay method undescribed - Moderate.
- Three early points hidden under the transgenic markers - Minor (values small).
- Low-resolution image - Minor.
- Peak at ER then sharp fall to 1.75 at RR - plausible on-vine pattern.

## 8. Applicability
- (a) Kinetics: Support only (stage-shape check: rise MG->ER, decline R->RR).
- (b) Colour: no. (c) Test: weak qualitative.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/b25b/4772300/00978435e176/12870_2016_746_Fig4_HTML.jpg ->
  `source_figures/ELS16/12870_2016_746_Fig4_HTML.jpg`, 37,947 bytes (used).
- https://media.springernature.com/full/springer-static/image/art%3A10.1186%2Fs12870-016-0746-z/MediaObjects/12870_2016_746_Fig4_HTML.gif ->
  `source_figures/ELS16/12870_2016_746_Fig4_HTML_springer.png`, 32,466 bytes (same 472x440; unused).
  The .png/.jpg variants returned 404 pages (deleted).
