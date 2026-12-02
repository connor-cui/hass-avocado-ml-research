# BAR12 - Barry CS et al. (2012), Plant Physiol 159:1086-1098

Barry CS, Aldridge GM, Herzog G, Ma Q, McQuinn RP, Hirschberg J, Giovannoni JJ. *Altered chloroplast
development and delayed fruit ripening caused by mutations in a zinc metalloprotease at the lutescent2
locus of tomato.* doi:10.1104/pp.112.197483, PMC3387696.

| Dataset ID | Source | Points | n, error | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| BAR12-F4B-AC | Fig 4B, solid "AC" line | days 1-10 after harvest (10) | 3 replicates, SE | 18.51 +/- 1.94 at d9 |

Values d1-d10: 0.24, 0.18, 0.53, 2.23, 6.86, 11.58, 14.70, 17.09, 18.51, 17.34.

- **Plant material**: AC parental cultivar (originally from Glasshouse Crops Research Institute) = recurrent
  parent of TGRC l1 (LA3717) and l2 (LA3581). Not transgenic. Greenhouses with heating/cooling and
  supplemental light at Cornell or Michigan State (which site for Fig 4 not stated); temperatures not given.
  AC anthesis-to-ripening onset ~33 d (Fig 4A, n = 71, SE).
- **Harvest**: "mature green" fruit; DPA and sorting criteria not stated; fruit mass not given.
- **Handling**: held at **room temperature** (value not given) for 24 h before measurements; no washing,
  ethylene or 1-MCP for these fruit.
- **Assay**: sealed daily for 2 h in glass jars (volume not given), 1 mL headspace, Carle AGC 100 GC-FID.
  Same fruit presumably re-measured daily (not stated). Storage = assay temperature (room temperature).
- **Colour**: none measured on these fruit (carotenoids in Suppl. Fig S1 on other material).
- **Statistics**: mean of 3 replicates +/- SE (replicate unit not stated); line without markers.
- **Issues**
  - Room temperature unstated. **Moderate** (Temp column blank).
  - MG maturity undefined; AC onset at d3-4 after harvest suggests advanced MG. **Moderate**.
  - n = 3; SE hidden in the line at d3-6, and d1-3 bars overlap with l1/l2. **Minor**.
  - Days 1-3: AC, l1, l2 traces overlap on the x axis (values ~0 within +/-0.2). **Minor**.
  - Curve stops at d10 just after the peak (decline only one point). **Minor**.
- **Applicability**: (a) kinetics: best new detached AC series of this search (daily, full rise to peak,
  direct units) - **Support**, upgrade to Core only if the room temperature can be confirmed (e.g., from the
  authors); (b) colour: no; (c) test: good held-out check of onset timing (rise d3->d6) and peak (~18.5 at d9).
- **Digitising** (`scripts/ailsa_craig/BAR12_digitise.py`): y from 5 tick stubs (17.31 px/unit, max residual
  0.020); x = Excel category centres. Pass A: straight-line fits to the AC trace 8-22 px either side of each
  day, evaluated at the day centre. Pass B: midpoint of the symmetric SE caps found by walking the 2-px stem.
  A and B agree within 0.08 at d7-10; tolerance 0.06-0.20 (d1-3 0.20). Overlay
  `digitised/BAR12_overlay.png` checked: points sit on the solid line at all 10 days.
- **Download log**: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/fd4d/3387696/dd69a9fd7bee/PP_197483_gs_f4.jpg
  -> `source_figures/BAR12/PP_197483_gs_f4.jpg`, 118,027 bytes, 697 x 1095 px, HTTP 200. Methods read from the
  PMC article page (curl, single slow request; no challenge).
