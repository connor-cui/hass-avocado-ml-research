# CHY24 - Chen Y et al. (2024), Horticulture Research 11:uhae199

Chen Y, Tang X, Fei Z, Giovannoni JJ. *Very early harvest tomato fruits ripen but are compromised in
cuticle formation (SlCER1-2).* Hortic Res 11:uhae199 (2024). doi:10.1093/hr/uhae199, PMC11387008 (OUP,
open access; not in the PMC OA bulk subset).

Extracted: Fig 1f, ethylene of 'Ailsa Craig' fruit harvested at 30, 20 and 15 days post anthesis (30H,
20H, 15H) and ripened detached on a lab bench, at BR, BR+5, BR+10 and BR+15. 7H fruit: "N.D." (not
detected) at every stage - not written as values. All arms are WT genotype; 30H is the reference
(latest harvest) and 20H/15H are the "very early harvest" treatment arms, flagged as such.

| Dataset ID | Series | Time | n pts | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| CHY24-F1F-30H | harvested 30 DPA | 0, 5, 10, 15 d after breaker (detached) | 4 | 8.38 at BR |
| CHY24-F1F-20H | harvested 20 DPA (early-harvest arm) | same | 4 | 4.09 at BR+5 |
| CHY24-F1F-15H | harvested 15 DPA (early-harvest arm) | same | 4 | 4.64 at BR+5 |

Files: `digitised/CHY24.csv` (12 rows), `digitised/CHY24_overlay.png`,
`scripts/ailsa_craig/CHY24_digitise.py`, source `source_figures/CHY24/uhae199f1.jpg`.

## How the numbers were obtained

- Source: NCBI-CDN JPEG of Fig 1 (667 x 456 px; panel f ~210 x 120 px, 7.4 px per nl g-1 h-1). The PMC
  PDF route returns a proof-of-work page and academic.oup.com a Cloudflare challenge (not bypassed), so
  no higher-resolution copy was available.
- Y calibration: 8 tick marks (0-14 by 2) at the light-grey axis line (x = 457); v = -0.13494 py +
  38.811, max residual 0.03.
- Bars: colour masks (black 30H, red 20H, blue 15H) for columns contiguous with the x axis; bar top pass
  A = sub-pixel half-max of the colour score, pass B = first row >= 50 % coloured; |A - B| <= 0.05;
  tolerance 0.13 (1 px). Error = grey upper whisker arm above the bar.
- Fig 1d (anthesis-to-breaker time of the same harvest classes) was read the same way: 30H ~34.0 d,
  20H ~34.0 d, 15H ~36.5 d, so breaker occurred ~4, ~14 and ~21.5 d after harvest (approximate; used
  only in Notes).
- Text check: "Ethylene production was reduced in 20H and 15H fruits where peak ethylene was also
  reduced and the decline in ethylene associated with later ripening was also extended. Ethylene was
  not detected in 7H fruits" - consistent (30H peak 8.4 at BR; 15H still 2.6 at BR+15 vs 0.7 for 30H).

Extracted (uL kg-1 h-1, SE): 30H 8.38 (3.17), 7.71 (1.96), 2.73 (1.54), 0.71 (0.45); 20H 2.12 (0.52),
4.09 (1.25), 2.56 (0.22), 0.70 (0.20); 15H 2.18 (0.61), 4.64 (2.19), 3.78 (1.57), 2.56 (1.71).

## 1. Plant material

- AC seed from the Klee/Tieman lab (Univ. Florida) and/or TGRC (both named; which for AC is not stated).
  Plain cultivar (the CER1-2 CRISPR lines are separate and not used here).
- BTI greenhouses, 16 h light 26-29 C / 8 h dark 15-18 C. Flowers tagged at anthesis.

## 2. Harvest

- Harvested at 7, 15, 20 or 30 DPA (30 DPA AC is still immature/mature green: on-vine AC breaker ~35 DPA)
  and "left on the same lab bench for 42 days". Fig 1h: water-loss fruit "kept at room temperature for 4
  weeks". **Bench temperature and RH not given.**
- Ethylene stages BR ... BR+15 are defined on the detached fruit (days after each fruit reached breaker
  on the bench). Fruit mass not given; 20H/15H fruit are much smaller (Fig 1a).

## 3. Handling

- Detached at harvest, no treatments; held on an open bench (high water loss for the early arms: Fig 1h,
  e.g. 30H ~10 % by 28 DPH, 7H > 60 %).

## 4. Ethylene assay

- "Carotenoids, ethylene, and firmness measurements were performed as previously described [63]. For
  ethylene measurement, at least three VEH fruits were held together in a closed container counted as a
  single biological replicate. For all measurements, at least three biological replicates were
  performed." Container volume, incubation time, temperature and GC: not given in this paper (CHY25 SI
  gives Agilent 6850 GC for the same lab). Repeated vs destructive sampling: not stated.

## 5. Colour / other metrics

- No colorimeter data; carotenoids at BR+5 (Fig S3), firmness at BR+5 (Fig 1g), water loss (Fig 1h),
  toluidine-blue cuticle staining (Fig 1i). Fig 1a photos at 42 d (not at ethylene stages).

## 6. Statistics

- Legend (after panel h): "Values represent means +/- SE (n >= 6)"; it is unclear whether this applies
  to panel f. Methods: >= 3 biological replicates of >= 3 pooled fruits. Recorded as SE with the
  Methods n. Asterisks vs 30H (t-test).

## 7. Issues

| Issue | Severity |
|---|---|
| Bench temperature unknown; assay protocol only by reference. | Moderate |
| 30H = harvested at 30 DPA, several days before normal MG; ripening off the vine from an immature state. | Moderate (informative for initial-state tests) |
| 20H/15H are extreme early harvests (treatment arms), small fruit with heavy water loss. | Moderate (for those arms) |
| Only 4 coarse stages (0, 5, 10, 15 d after breaker); 30H already at its maximum at BR. | Moderate |
| Low panel resolution (7.4 px/unit), pooled-fruit replicates; error type/n ambiguous. | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** - the only detached-and-held AC design in this batch; 30H gives a
  post-breaker decline (8.4 -> 0.7 over 15 d) at an unstated room temperature. 20H/15H: Support (treatment
  arms) for testing how initial maturity changes peak height and decline (flatter, prolonged).
- **(b) Colour module**: no.
- **(c) Test only**: qualitative; BTI cluster (with CHY25, VRE09, BAR05).
- Reuse check vs CHY25: different design (bench-ripened, BR-aligned) and different values; no shared
  control detected.

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/3f4f/11387008/4e20957aa692/uhae199f1.jpg | uhae199f1.jpg | 67,731 | saved earlier this session; md5 4e20957aa692b08ad3a07133096b14d2 (matches the CDN blob id), sha256 bbf6d1dc705ce980b582488fa503633c6661ab93779e732d5ed7077b4762d168 |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/ | (scratch only) | 196,945 | 200; full text read (efetch returns front matter only) |

Supplement (Figs S1-S4: anthesis-to-breaker of on-vine fruit, 7H desiccation photos, carotenoids at
BR+5, parthenocarpic fruit; Supplemental Data S1-S4: gene lists) could not be downloaded (PMC supplement
links return the proof-of-work page; OUP behind Cloudflare). From the text, none of these contains
ethylene rates.
