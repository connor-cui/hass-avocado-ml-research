# ZHA18B - Zhang L et al. (2018), Journal of Experimental Botany 69:2897-2909

Zhang L, Zhu M, Ren L, Li A, Chen G, Hu Z. *The SlFSR gene controls fruit shelf-life in tomato.*
doi:10.1093/jxb/ery116, PMC5972576 (OA). ID ZHA18B because ZHA18 = Zhang J et al. 2018 (same lab).

Extracted: Fig 6C, WT Ailsa Craig (light-grey bars). rin and SlFSR-OE-in-rin not extracted.

| Dataset ID | Stage (days after B) | Value (nl g-1 h-1 = uL kg-1 h-1) | Error bar |
|---|---|---|---|
| ZHA18B-F6C-WT | B (0) | 4.68 | 0.29 |
| | B+4 (4) | **11.86** | 0.57 |
| | B+7 (7) | 10.80 | 0.38 |

Files: `digitised/ZHA18B.csv` (3 rows), `digitised/ZHA18B_overlay.png`, `scripts/ailsa_craig/ZHA18B_digitise.py`.

## Extraction
- JPEG 729x566; panel C clean. Y: 15 ticks (0-14 by 1), 10.45 px/unit, residual 0.02.
- Bar value = 1-px outline row on the bar top; tolerance +/-0.05 (0.5 px). Error-bar cap = topmost
  3-px row above the outline (+/-0.1).
- Text: "WT fruits showed a rapid and considerable increase in ethylene production at the B+4
  stage" - consistent.
- Same-lab duplicates checked: ZHA18 (5.13/10.90/7.10), DON14, YIN18, GUO17 all differ -> not a
  reused control, but the same lab protocol.

## 1. Plant material
- cv. Ailsa Craig WT (plain), with rin, Nr, SlFSR-RNAi (in AC) and SlFSR-OE (in rin).
- Greenhouse 16 h 27 C / 8 h 19 C, 80 % RH.

## 2. Harvest
- On-vine B, B+4, B+7; destructive. n and error type not stated in the panel-C legend (other
  panels: mean +/- SE of three replicates).

## 3. Handling
- 3 h at room temperature after harvest to let wound ethylene subside.

## 4. Ethylene assay
- 235 mL glass jars sealed with a plastic membrane, 24 h at room temperature (not given), 1 mL
  headspace, GC (Chung et al. 2010). Long sealed accumulation.

## 5. Colour
- Photos (Fig 6A) and total carotenoids (Fig 6D) at MG/B/B+4; no hue.

## 6. Statistics
- Error type for panel C unstated (likely SE, n = 3) - recorded as "not stated".

## 7. Issues
- 24 h sealed jar, room temperature unknown - Moderate.
- On-vine, three stages - Moderate.
- Error type unstated - Minor.

## 8. Applicability
- (a) Kinetics: Support (stage shape; slow decline B+4 -> B+7). (b) Colour: no. (c) Test: weak.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/482d/5972576/6390d3f93ffa/ery11606.jpg ->
  `source_figures/ZHA18B/ery11606.jpg`, 167,307 bytes.
