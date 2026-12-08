# Blind screen: 'Hass' ripening at two or more constant temperatures (candidate external test data)

Screen date: 8 Dec 2026. Screener: Claude (subagent). Scope: 'Hass' sources (1964-2026) that follow ripening over time
(firmness, days to ripe, colour, ripening stage) at two or more constant temperatures in one study and harvest.
Excluded as already seen: everything in the brief plus every source in
`research_notes/Research-ready Hass cold storage/external_data_sources.md` (I read that file only for its source list).

## Blindness protocol and honest breach log

Rule: read only title/authors/venue, design sentences and Materials and Methods. No Results, Discussion, figures,
data tables or outcome numbers. PDFs were saved locally and only the Methods block was printed, cut at the first
"Results"/"Table"/"Figure" marker. Methods printouts for each source are listed under "Sections opened".

Breaches. Each is something I saw that I should not have, recorded so the project can decide eligibility:

| Source | What was exposed | Severity |
|---|---|---|
| Sibeko et al. 2024 (Hort. Sci. Prague) | A two-column layout made my first extraction run past the Results heading. I saw qualitative statements on firmness and visual colour after 2 and 4 d at 16/21/25 C, some colour-score levels, and the Table 1 caption. | **High. Treat as NOT blind.** |
| Sibuyi 2018 (UL MSc) | A broad grep printed the abstract and sentences from the Results chapter: qualitative firmness, % ripe, colour and chilling-injury statements by temperature, harvest and girdling. | **High. Treat as NOT blind.** |
| Arpaia et al. 2018 (PBT 140:76) | Several web-search summaries quoted a UC ANR extension summary: the direction of the effect of ripening temperature on time to ripen, colour and disorders. No numbers were given. | Medium (qualitative) |
| Nthai 2017 (UL MSc) | A search snippet quoted one qualitative skin-colour result (late harvest at 25 C). Firmness and days to ripe were not seen. | Low |
| Hopkirk et al. 1994 | A search snippet said rots and disorders were greater at 25 C than at 20 C. Ripening time and firmness were not seen. | Low (disorders only) |
| Cox et al. 2004 | Search snippets and a citing paper gave the direction of the temperature effect on anthocyanin and colour. No firmness was seen. | Low-medium for colour; none for firmness |
| Arpaia 1993 (CAS Yearbook 77:79) | My design-sentence filter let through one qualitative sentence on firmness after storage at 1.1 vs 5 C. | Low |
| Marques et al. 2011 (WAC VII) | The heading extractor printed a few unlabelled table numbers (not interpretable). A search summary gave the direction of days-to-ripe vs holding temperature. | Low |
| Castellanos et al. 2016 | I saw the abstract's respiration and ethylene rates at 24 C. The project had already seen this paper at abstract level. | None new |
| Osuna-Garcia et al. (Redalyc, storage at 4/6/8 C; not opened) | A search summary stated the storage temperature the authors judged best. | Medium; not a candidate |
| Woltering & Paillart 2019 (WUR) | A search summary gave a generic statement that ripening speed depends on initial firmness and on temperature. | Low |

Nothing on ripening time, firmness values, softening rates, ethylene or respiration from the sources below is recorded
in this file, except for initial (day-0) fruit descriptors that appear inside Methods.

## Ranked candidates

Score key: A = a firmness or days-to-ripe time course at two or more constant temperatures, same harvest.
B = partial. C = ethylene or respiration only.

### A-grade, blind (best holdout candidates)

**1. Erickson LC, Yamashita T (1964). Effect of temperature on the ripening of Hass avocados. *California Avocado Society Yearbook* 48:92-95.**
URL: http://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf (open, avocadosource)
- Temperatures: **12 constant temperatures from 6 C to 39 C**. The exact set was not read (it is probably in the Results or figure).
- Design: mature 'Hass' picked on **24 July** (one harvest). Eight lots of 8 fruit per temperature. One lot per temperature was destructively sampled "at intervals". Fruit were weighed at the start.
- Variables: flesh firmness as the force (grams) to sink a 1.143 mm (0.045 in) plunger into a skinned flesh cylinder. The Methods give an eating-ripe criterion of about 10 g or less. Weight was also recorded.
- n: 8 fruit per sampling point. Same harvest across temperatures: yes. No treatments.
- Sections opened: title block and the PROCEDURE section only (the paper has PROCEDURE, RESULTS and SUMMARY headings).
- Caveats: 1960s California fruit; an unusual firmness unit (g on a 1.1 mm plunger); the sampling interval is not stated in Methods; probably figure-only data that would need digitising. It does cover a constant-temperature series under 20 C, which the project lacks.
- **Score: A**

**2. Nthai ZM (2017). Effect of harvest season and time, ripening temperature and days on de-synchronisation of 'Hass' avocado fruit skin colour change with softening during ripening. MSc (Agric) dissertation, University of Limpopo. hdl:10386/3955**
PDF: https://ulspace.ul.ac.za/bitstreams/27ef7956-ec46-41ff-bbf3-1b2550f5c4bd/download (open)
- Temperatures: ripening at **16, 21 and 25 C** after 28 d at 5.5 C.
- Design: 2 x 3 x 3 x 5 factorial. Seasons 2014 and 2015; harvest times May, June and July (early, mid, late); 3 ripening temperatures; ripening days 0, 2, 4, 6 and 8. Three replicates; cartons of 30 fruit. Farm: Nico Swart Estate, Kiepersol, Mpumalanga. Lab: ARC-ITSC Nelspruit.
- Variables: non-destructive Sinclair IQ firmness (Sinclair units, 4 readings per fruit), measured on the same fruit every other day until ripe (ripe = 25 SU). Ripening % (fraction of fruit at or below 25 SU). Eye colour score 1-5. Chromameter L*, a*, b*, C* and hue. External chilling injury %.
- Same harvest across temperatures: yes, within each harvest time (6 harvest batches in total).
- Sections opened: title page, table-of-contents headings, Chapter 3 (Research methodology) only.
- Caveats: cold storage before ripening; Sinclair units are not newtons; data are likely in figures or appendix ANOVA tables. Same research group and farm as Sibeko 2024 and Sibuyi 2018 (different years).
- **Score: A**

**3. Hopkirk G, White A, Beever DJ, Forbes SK (1994). Influence of postharvest temperatures and the rate of fruit ripening on internal postharvest rots and disorders of New Zealand 'Hass' avocado fruit. *NZ J. Crop Hort. Sci.* 22:305-311. doi:10.1080/01140671.1994.9513839**
PDF: https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf (open copy)
- Temperatures:
  - 1991: 6 C for 10 d, then ripened at **15, 20, 25 or 30 C** (3 replicates x 22 fruit).
  - 1992: held at 6, 15, 20 or 25 C for 10 d, then ripened at 15 (after 6 and 15 C only), 18 (after 6 C only), 20 or 25 C (4 x 22 fruit).
  - Also 1990: storage at 0, 2, 4, 6 or 10 C for 2-5 wk, then 20 C (4 x 11 fruit).
  - Also 1991 (three harvests): storage at 2, 4 or 6 C for 3 wk, then 20 C.
- Variables: daily hand-squeeze ripeness by one trained assessor. "Shelf life" is defined in Methods as the mean time at the ripening temperature for all fruit in a treatment to reach fully ripe. Rots and disorders were scored at ripe.
- Same harvest across temperatures: yes, within each experiment year. Bay of Plenty export fruit, dipped in prochloraz.
- Sections opened: title block and METHODS only (lines up to the RESULTS heading).
- Caveats: the outcome is days to ripe (a summary per treatment), not a firmness curve; hand-firmness only. Whether shelf life is tabulated per ripening temperature was not checked, because that would mean reading Results.
- **Score: A (days to ripe)**

**4. Espinosa-Cruz CC, Valle-Guadarrama S, Ybarra-Moncada MC, Martinez-Damian MT (2014). Comportamiento postcosecha de frutos de aguacate 'Hass' afectado por temperatura y atmosfera modificada con microperforado. *Rev. Fitotec. Mex.* 37(3):235-242. doi:10.35196/rfm.2014.3.235**
PDF: https://www.redalyc.org/pdf/610/61031767008.pdf (open)
- Temperatures: **18 +/- 2 C (76 % RH) and 5 +/- 1 C (89 % RH)**, held constant for 21 d and 28 d respectively.
- Design: harvest in March 2012, Uruapan, Michoacan. 96 lots of 3 fruit: 48 in microperforated PET jars (MA) and 48 in natural air (the air arm is the clean control). Three experimental units per treatment were sampled on day 0 and then every 3-4 d.
- Variables: firmness (N; TA-XT2i, 5 mm spherical probe, 2.5 mm deformation, 3 mm/s, mean of 3), peel hue angle (HunterLab), weight loss, O2 and CO2, acetaldehyde and ethanol.
- Initial descriptors given in Methods: 22.2 % DM.
- n: 3 units x 3 fruit = 9 fruit per sampling point.
- Same harvest across temperatures: yes.
- Sections opened: title block and MATERIALES Y METODOS only.
- Caveats: one of the two temperatures is a cold-storage temperature, not a ripening temperature; 18 C is a lab-ambient +/-2 C; destructive sampling; short Nota Cientifica format.
- **Score: A- (firmness time course at 2 constant temperatures, same harvest; air control usable)**

### A-grade by design but NOT blind (exposed during screening; use only as secondary or training data)

**5. Sibeko DS, Shikwambana K, Mathaba N (2024). Effect of ripening temperature on early-season 'Hass' avocado fruit exocarp colour development and pigmentation during ripening. *Hort. Sci. (Prague)* 51(2):152-159. doi:10.17221/72/2023-HORTSCI** (open, CC BY-NC)
- Design (from Methods): harvested May 2022 at Kiepersol; 5.5 C for 28 d; ripened at **16, 21 and 25 C** until ripe. Measurements every 2 d. CRD with 3 replicates; 3 fruit per sampling were frozen for pigments.
- Variables: Bareiss HP-FFF non-destructive firmness (N), visual colour 1-5, CR-400 L*, C* and hue, chlorophyll, carotenoids, anthocyanins.
- Sections opened: Methods. **Results partly seen by accident (see breach log).** Score A by design, **not blind**.

**6. Sibuyi H (2018). Effect of tree girdling, harvest time and ripening temperature on 'Hass' avocado fruit skin colour development during ripening. MSc mini-dissertation, University of Limpopo.**
- PDF: https://ulspace.ul.ac.za/server/api/core/bitstreams/10140a6b-8dd6-4993-93b5-f0236f122a83/content (open)
- Design: 2 (girdled or not) x 3 harvests (May, June, July 2016) x **16, 21 and 25 C** for 8, 6 and 4 d. Ripening followed 28 d at 5.5 C. Cartons of 30 fruit x 3 replicates.
- Variables: Sinclair IQ firmness (ripe = 25 SU), ripening %, colour every other day, chilling injury.
- **Results partly seen (abstract and Results sentences). Not blind.**

### Likely A, but not opened (paywalled or blocked). Methods still to be checked by the user.

These were seen only as bibliographic records or abstract design sentences. Per the brief they are not cited as opened.

- **Sierra NM, Londono A, Gomez JM, Herrera AO, Castellanos DA (2019).** Evaluation and modeling of changes in shelf life, firmness and color of 'Hass' avocado depending on storage temperature. *Food Sci. Technol. Int.* doi:10.1177/1082013219826825.
  - I read two filtered design sentences from the OpenAlex abstract. They describe logistic models for firmness and a*, first-order models for L* and b*, and Arrhenius temperature terms.
  - The abstract names a 12 C validation run. The calibration temperatures were not obtained.
  - Paywalled. Potentially the strongest firmness-vs-temperature set; same group as Castellanos 2016.
- **Cox KA, McGhie TK, White A, Woolf AB (2004).** *Postharvest Biol. Technol.* 31:287-294. doi:10.1016/j.postharvbio.2003.09.008.
  - Design known from an abstract-level record: ripening at 15, 20 and 25 C, with firmness, colour and pigments.
  - Paywalled. Late-season NZ fruit. Partial colour-result exposure (see breach log).
- **Arpaia ML, Collin S, Sievert JR, Obenland D (2018).** *Postharvest Biol. Technol.* 140:76-84. doi:10.1016/j.postharvbio.2018.02.015.
  - Ripening-temperature series (a range of temperatures, about 15-25 C, over 3 seasons).
  - Paywalled. **Qualitative results exposed; probably not usable blind.**
- **Donetti M (2011).** Postharvest biochemical and physiological characterisation of imported avocado fruit. PhD thesis, Cranfield University. hdl:1826/7672.
  - Search-index text gives ripening at 18 and 23 C.
  - The repository returned HTTP 403. Imported fruit (unknown pre-import history).
  - Related: Donetti & Terry 2014, *J. Food Compos. Anal.*, doi:10.1016/j.jfca.2013.11.011 (paywalled).
- **Correa PC, Ruiz-Altisent M, de la Plaza JL (1992).** Aplicacion del impacto mecanico no destructivo para la evaluacion de la madurez de aguacate cv. 'Hass' durante la maduracion a +20 C y durante la conservacion a +6 C.
  - UPM archive: https://oa.upm.es/21812/1/05-037.pdf ; CORE: https://core.ac.uk/download/148666483.pdf (both returned 403 to my client).
  - Magness-Taylor firmness plus impact parameters at 20 C and 6 C. Possibly A.
- **Zauberman G, Schiffmann-Nadel M, Yanko U (1977).** The response of avocado fruits to different storage temperatures. *HortScience* 12:353-354. doi:10.21273/HORTSCI.12.4.353.
  - Temperatures span 0-25 C. **Cultivar not confirmed** (Israeli; could be Fuerte). ASHS blocked my client.
- **Woolf AB, Weksler A, Prusky D, Kobiler E, Lurie S (2000).** Direct sunlight influences postharvest temperature responses and ripening of five avocado cultivars. *JASHS* 125:370-376 (open at ASHS, but bot-blocked for me). Includes 'Hass'.
- **Burdon J, Billing D, Pidakala P (2017).** *HortScience* 52:1107-1110. CA storage at higher temperature, then ripening. ASHS bot-blocked. Probably B (storage temperatures).
- **Forero MP (2007).** Storage life enhancement of avocado fruits. MSc thesis, McGill. hdl:20.500.14905/116864.
  - A search snippet mentions 7 C storage and 15 C ripening. Repository 403. Cultivar 'Hass' per index.
- **Mukovhanama (2019).** Effect of partial root-zone drying, storage temperature and days to ripening on post-harvest quality of 'Hass' avocado fruit. University of Limpopo MSc. Index record only; not opened.
- **Bittencourt (2024).** Ripening manipulation of 'Hass' avocado with ethylene. UFV thesis, doi:10.47328/ufvbbt.2024.499. Bot-protection blocked it. Temperature range unknown.
- **Eliseeva et al. (2026).** Forecasting the shelf life and marketing duration of Hass avocados. doi:10.33979/2219-8466-2026-4-11. The PDF was downloaded, but its Cyrillic text could not be extracted (font encoding), so it was not screened.

### B-grade (partial)

7. **Woltering E, Paillart M (2019). Dynamics of ripening of avocado fruit. Wageningen Food & Biobased Research Public Report 1924. doi:10.18174/503785** (open)
   - Methods: 'Hass' from Chile and Peru after about 3 wk reefer transport (5-7 C, CA about 5 % O2 + 5 % CO2, ethylene removal).
   - Variables: Aweta acoustic firmness (Hz*g^(2/3)) and a ready-to-eat score from 1 to 5.
   - Results subsection 3.1 is titled "Dynamics of ripening in relation to temperature and initial firmness". The ripening temperatures are **not stated in Methods**, and I did not read 3.1.
   - Imported fruit with unknown history; the full set-up sits in internal WFBR reports.
   - Sections opened: title page, headings, Section 2 (Materials and methods).
   - Score **B** (a temperature series exists; design details are inside Results).
8. **Giuggioli NR, Chiaberto A, Silva (et al.) (2021). Quality evaluation of the ready-to-eat avocado cv. Hass. *Int. J. Food Sci.* 2021:6621449. doi:10.1155/2021/6621449** (open, PMC8464437)
   - Peru fruit, ethylene-triggered (100 ppm at 18 C for 24 h) and held at 5 C. Then **8 C vs 17 C** for 24, 48, 72 and 96 h, with 12 fruit per temperature and time.
   - Variables: TA.XT firmness and TPA, skin and pulp L*a*b*, weight loss, DM.
   - Sections opened: Methods (Section 2) only, via Europe PMC XML.
   - Score **B** (2 constant temperatures and a firmness time course, but ethylene-pretreated, imported, 4 d only).
9. **Lemmer D, Malumane RT, Nxundu Y, Kruger FJ (2005). Developing appropriate ripening protocols for the avocado 'ripe and ready' programmes. *SAAGA Yearbook* 28:14-17** (open)
   - Trial 1: RA, CA or SmartFresh storage at 6, 7 or 8 C for 21 d, then 20 C, recording days to ripen. Trial 2 includes 18 C ripening vs ethylene-forced ripening at 20-21 C.
   - Sections opened: Material and Methods.
   - Score **B** (several storage temperatures, one ripening temperature; days to ripen).
10. **Arpaia ML (1993). Studies in the postharvest handling of California avocados. *CAS Yearbook* 77:79-88** (open)
    - Quarantine-type study: 1.1 C vs 5 C storage for 0, 2 or 3 wk, then 20 C. Flesh firmness and days to ripeness; 60 fruit per lot, 25 ripened and 5 for firmness.
    - Sections opened: design sentences (filtered) only. One minor leak (see log).
    - Score **B**.
11. **Osuna-Garcia JA, Beltran JA, Vazquez-Valdivia V (2005). Efecto del 1-MCP sobre el comportamiento postcosecha del aguacate 'Hass'. *Rev. Fitotec. Mex.* 28(1):1-8. doi:10.35196/rfm.2005.1.1** (open)
    - Two regimes: constant 22 +/- 2 C for 12 d vs 6 C for 6 d then 9 d at ambient. +/- 1-MCP.
    - Variables: penetrometer firmness (N), % commercially ripe, weight loss; every 3 d from day 6; 5 replicates. Nayarit, 21.8 % DM.
    - Sections opened: Materiales y Metodos.
    - Score **B-** (only one constant ripening temperature).
12. **Ogawa A, Terakado M, Nakadate R, Chiba R, Yamamoto N (2026). A practical approach for predicting avocado ripeness using a portable Vis-NIR device and sensory-based indexing under various storage temperatures. *AgriEngineering* 8:130. doi:10.3390/agriengineering8040130** (open)
    - Experiment 2: 25 retail 'Hass' (imported from Mexico; mixed stages) in 5 groups of 5, at **15, 20, 25, 30 and 35 C** for 2 d, measured on days 0, 1 and 2.
    - The ripeness index is **predicted from spectra by a PLS model**, not measured. Firmness was measured (FHT-15, 3 mm plunger) only in Experiment 1.
    - Sections opened: Section 2 (Materials and Methods).
    - Score **B-/C**.
13. **Marques J, Hofman P, Campbell T, Stubbings B (2011). How to store partially ripened 'Hass' avocado fruit. *Proc. VII World Avocado Congress*, Cairns** (open)
    - Partly ripened fruit (by firmness stage) held at 2, 4, 6 or 8 C for 3-15 d (2009), or 2, 5 or 8 C for 7-14 d (2010), then 20 C. Days from removal to ripe; Firmometer.
    - Sections opened: Materials and methods. Score **B-** (holding temperatures applied to partly ripe fruit).
14. **Lemmer D, Kruger FJ (2015). [Maluma and Hass storage/ripening regimes]. *SAAGA Yearbook* 38:19** (open)
    - 'Hass' (one orchard, 3 dates) stored at 3/4/5/6 C or 2/3/4/5 C for 30 d, then ripened at room temperature. Sinclair firmness, daily photos, black cold damage.
    - Sections opened: Materials and Methods. Score **B-**.
15. **Yearsley C, Lallu N, Burdon J, Billing D, Punter M, Osman S (2002). Effects of prepacking holding temperatures on shelf life quality of Hass avocados. *NZAGA Annual Research Report* 2** (open)
    - Holding at 7, 16, 20 C or ambient for 24 or 48 h, then 5 C for 4 wk, then 20 C. Anderson firmometer, colour, respiration and ethylene; 3 orchards.
    - Sections opened: Material and Methods. Score **B-**.
16. **Rosas-Flores N, Saucedo-Veloz C, Lopez-Jimenez A, Saucedo-Reyes D, Valle-Guadarrama S, Loera-Alvarado G (2026). Firmness and antioxidant compound changes in avocado pulp during ripening at different storage temperatures. *Agro Productividad*. doi:10.32854/1jnde665** (open)
    - 'Hass' (35.2 % DM) plus 2 other genotypes. 20 C directly vs 2 C for 21 d then 20 C. Only 2 sampling points per regime. Chatillon firmness (N).
    - Sections opened: Materials and Methods. Score **B-/C**.

### C-grade

17. **Castellanos DA, Mendoza R, Gavara R, Herrera AO (2016). Respiration and ethylene generation modeling of "Hass" avocado and feijoa fruits and application in modified atmosphere packaging. *Int. J. Food Prop.* 20:333-349. doi:10.1080/10942912.2016.1160921**
    - Methods are **not accessible** (paywalled; publisher 403; no OA copy in OpenAlex).
    - From abstract design sentences: respiration and ethylene modelled with Michaelis-Menten and Arrhenius terms; MAP validation at 12 C for 8 d.
    - Firmness or ripening stage is **not indicated** at abstract level, so whether it measured firmness at 6, 10, 17 and 24 C is unresolved.
    - Score **C** (pending the Methods check).

### Checked and not usable

- Kassim & Workneh 2020, *Heliyon* (PMC7334236). Methods read: a stepped cold chain (5.5 then 5 then 4.5 C) vs uncontrolled ambient (about 25 C), weekly to 28 d. No firmness variable is listed (DM, TTA, TSS, pH, viscosity, subjective quality).
- Ledwaba KF (2025), UL MSc ('Hass', 'Maluma-Hass', 'Carmen-Hass'). Methods read: ripening at ambient only after 5.5 C for 28 d. One temperature only.
- Maftoonazad et al. 2007, *Carbohydr. Polym.* 68:341 (abstract page only). Pathogen-infection coating study; not a temperature series. Its companion paper (Maftoonazad & Ramaswamy 2008, coated avocados at 5, 10 and 20 C) was not opened, and the cultivar is unconfirmed.
- Ashton et al. 2006, *JAFC* (opened by mistake while looking for Cox 2004; headings only): 20 C only.
- Mans, Donkin & Boshoff 1995, *SAAGA Yearbook* 18:102: a maturity and moisture-content survey.
- Young & Kosiyachinda 1975-76, *CAS Yearbook* 59:73: storage of ripe fruit.
- Falla 2006, UVG thesis (Guatemala): harvest-maturity characterisation.
- Mendeley "'Hass' Avocado Ripening Photographic Dataset" (doi:10.17632/3xd9n945v8; 10 C, 20 C and ambient). The page did not load. It is very likely the Xavier, Rodrigues & Silva 2024 dataset (excluded); confirm before use.

## Suggested next steps (for the user)

1. Erickson & Yamashita 1964 and Nthai 2017 are open and blind. Ask someone outside the prediction loop to extract their data.
2. Get Sierra et al. 2019, Cox et al. 2004 and Donetti 2011 through library access, then do a Methods-only check.
3. Do not use Sibeko 2024 or Sibuyi 2018 as blind holdouts. Treat Arpaia 2018 as compromised for qualitative direction.
