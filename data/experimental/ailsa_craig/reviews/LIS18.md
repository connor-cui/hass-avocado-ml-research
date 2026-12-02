# LIS18 - Li S et al. (2018), Plant Physiol 176:891-909

Li S, Xu H, Ju Z, Cao D, Zhu H, Fu D, Grierson D, Qin G, Luo Y, Zhu B. *The RIN-MC fusion of MADS-box
transcription factors has transcriptional activity and modulates expression of many ripening genes.* Plant
Physiol 176(1):891-909 (2018). doi:10.1104/pp.17.01449, PMC5761797 (free full text on PMC).

**Status: ethylene data inaccessible - no CSV written.** The WT AC ethylene series is only in
Supplemental Figure S5B ("Physiological traits of four kinds of tomato fruits at different ripening
stages"; text: "Only wild-type fruits showed a burst of ethylene synthesis"). The supplement could not be
obtained:
- journal supplement (`plantphysiol.org/cgi/content/full/pp.17.01449/DC1` -> academic.oup.com): HTTP 403
  Cloudflare challenge (not bypassed);
- PMC lists no supplementary file for this article (only the main PDF; PMC PDF links returned a proof-of-work page for the other
  papers in this batch, so it was not retried);
- Europe PMC `supplementaryFiles` REST endpoint: HTTP 500.
If the user downloads the Plant Physiology supplement in a browser into `source_papers/`
(`LIS18_LiS2018_Supp1.pdf`), S5B can be digitised.

## Colour (accessible part)

Fig 5B is a single-stage bar chart: a* at BK+10 only (the stage photos in Fig 5A cover IM, BK, BK+3, BK+5,
BK+10, but a* values are not plotted by stage in the main text; the text points to Supplemental Fig S5A for
the stage series, also inaccessible).
- AC (wild type, blue bar) a* at BK+10 = **12.56 +/- 2.81** (upper whisker arm; error type not stated in the
  legend; "At least nine replicates"). Tolerance +/-0.19. Read by `scripts/ailsa_craig/LIS18_digitise.py`
  (ticks 20/10/0/-10 at 5.40 px/unit, residual 0.00; sub-pixel half-max bar top, pass A 12.56 vs pass B
  12.50); overlay `digitised/LIS18_overlay.png`.
- Same fruit as ethylene? The colour (CR-10 Plus, CIE L*a*b, >= 9 biological replicates, independent
  sampling) and ethylene measurements are described separately; not stated to be the same fruit.
- Not written to a CSV because there is no ethylene value to attach it to. Single point; of limited use.

## 1. Plant material

- "Wild-type tomato (Solanum lycopersicum AC) and rin mutant (AC background) seedlings were grown in a
  greenhouse under long-day conditions (16 h of light and 8 h of dark) at a temperature of 26 C." WT =
  untransformed AC (control for AC 35S::RIN RNAi and rin 35S::RIN-MC RNAi).

## 2. Harvest

- Fig 5: "fruits were picked at IM, BK, BK+3, BK+5, and BK+10 stages" (on-vine ripening, harvested at each
  stage).

## 3. Handling

- None reported for these fruit.

## 4. Ethylene assay (Methods)

- "each fruit was placed in a gas-tight 300-mL container at 25 C for 1 h, and a 1-mL headspace gas sample
  was analyzed using a gas chromatograph equipped with a flame ionization detector (Ma et al., 2016)" -
  the same 300 mL / 25 C / 1 h protocol as MA16 (also CAU). Units and n of S5B unknown.

## 5. Colour

- Hand-held colorimeter CR-10 Plus, CIE L*a*b*; >= 9 biological replicates. Only a* reported (no L*, b*, so
  hue cannot be derived).

## 6. Statistics

- Fig 5B: letters (significance); error type not stated.

## 7. Issues

| Issue | Severity |
|---|---|
| Ethylene series in an inaccessible supplement. | Severe (blocks use) |
| a* only at one stage in the accessible figure. | Moderate |
| On-vine stage harvests (greenhouse 26 C, constant per text). | Moderate |
| CAU cluster (with GAO18, GAO20, MA16 protocol). | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **not available** (supplement inaccessible). Would be Support (stage series)
  if obtained.
- **(b) Colour module**: one a* value at BK+10 (12.6) - a weak endpoint check only.
- **(c) Test only**: n/a.

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/426c/5761797/c3f98d0ad9bb/PP_PP2017RA01449DR1_f5.jpg | PP_PP2017RA01449DR1_f5.jpg | 94,886 | 200; 793 x 417; md5 c3f98d0ad9bb45c7780aaa24e795de49 |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC5761797/ | (scratch only) | 325,057 | 200; full text read |
| http://www.plantphysiol.org/cgi/content/full/pp.17.01449/DC1 | none | 5,513 | 403 Cloudflare challenge at academic.oup.com; stopped |
| https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5761797/supplementaryFiles | none | 19,606 | HTTP 500 (error page); nothing kept |
