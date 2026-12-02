# CAN09 - Cantu D et al. (2009), Plant Physiol 150:1434-1449

Cantu D, Blanco-Ulate B, Yang L, Labavitch JM, Bennett AB, Powell ALT. *Ripening-regulated susceptibility of
tomato fruit to Botrytis cinerea requires NOR but not RIN or ethylene.* doi:10.1104/pp.109.138701, PMC2705034.

| Dataset ID | Source | Points | Values (nL g-1 h-1 = uL kg-1 h-1), d1/d2/d3 at 20 C |
|---|---|---|---|
| CAN09-T1-MGH | Table I, AC MG healthy | 3 | 0.86 / 1.47 / 2.39 |
| CAN09-T1-MGW | Table I, AC MG wounded (water mock) | 3 | 1.16 / 2.39 / 5.54 |
| CAN09-T1-RRH | Table I, AC RR healthy | 3 | 13.51 / 10.88 / 10.48 |
| CAN09-T1-RRW | Table I, AC RR wounded (water mock) | 3 | 7.59 / 11.05 / 9.84 |

- **Plant material**: AC "control line" for the TGRC rin, nor, Nr mutants (C.M. Rick TGRC). Grown in
  greenhouse and field at Davis CA in 2007 and 2008; conditions not given; which source supplied the
  ethylene fruit not stated.
- **Harvest**: tagged at 3 dpa; MG = 31 dpa, RR = 42 dpa; stage confirmed by colour, size, texture and ethylene.
- **Handling**: 10% bleach + 3 water rinses on harvest day; healthy fruit not wounded; wounded fruit had
  7 punctures (2 mm x 1 mm) with 10 uL water; all held at 20 C "in high humidity".
- **Assay**: daily, 3-5 fruit together in an air-tight 500 mL jar for 1 h at 20 C; 10 mL headspace,
  Carle GC; normalised to fruit weight and volume. Storage = assay temperature (20 C).
- **Colour**: none on these fruit.
- **Statistics**: 3 replicate sets of 3-5 fruit; means only, letters (no significant AC H/W change over
  1-3 dpi). Repeated vs destructive sampling not stated.
- **Issues**
  - Only 3 days (1-3 d after harvest); MG fruit are pre-climacteric (rising 0.9 -> 2.4) and RR fruit
    post-peak (13.5 -> 10.5), so neither captures the climacteric peak. **Moderate**.
  - No SE/SD; greenhouse/field pooling over two years. **Moderate**.
  - Bleach dip and high-humidity enclosure (ventilation not stated). **Minor**.
  - W series is a wounding mock and is ~2x the healthy MG value at d3. **Moderate** (use H as the WT curve).
  - MG at 31 dpa is early (AC breaker ~38-42 dpa). **Minor/informative**.
- **Applicability**: (a) kinetics: Support only - detached, constant 20 C and direct units, but short and
  sparse; useful as an early-onset (MG) and post-peak (RR) anchor at 20 C. (b) colour: no. (c) test: the
  RR H level (10-13.5 at 20 C) is a plausible held-out check of post-peak rate.
- **Extraction**: table values transcribed (rounding +/-0.005); `scripts/ailsa_craig/CAN09_digitise.py`.
  No overlay: nothing was digitised from an image.
- **Download log**: no files downloaded into the project. Table and Methods read from
  https://pmc.ncbi.nlm.nih.gov/articles/PMC2705034/ (curl, 200, saved to session scratch only).
