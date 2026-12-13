AI-written (Claude), 13 Dec 2026. Fact-check of the proposed abstract "H v6" in `docs/hass_abstracts_v6_DRAFT.md`.
Read-only audit: nothing in the project was changed except this file. Numbers were recomputed from
`results/rows.csv`, `results/repair_harness.json`, `results/diag_threshold.json` and a fresh, independent T* /
tenfold calculation from the Gwanpua 2018 Table 2 values (Vmax 0.49, k_diff 1.36, k_clim 0.35, Ea 19000/59000 J/mol,
Tref 283 K, R0 0.24, half-saturation 0.016). The student decides the wording.

# H v6 fact-check

## Recomputations

- **T\*** (independent script, Tref 283.0 K): 3.934 °C, which matches `diag_threshold.json` (3.934). With Tref 283.15 K
  it would be 4.08 °C. The module uses 283.0 K, the paper's value.
- **Tenfold bounds for 28 d** (linearised, exp(lambda·28) = 10 or 0.1): 2.704 and 5.012 °C, which matches
  `threshold_practical.json`. The full nonlinear two-phase simulation (`diag_threshold.json` grid, gas at end over
  gas at start of storage) agrees: 0.031 at 2 °C and 0.169 at 3 °C, so the tenfold fall crosses about 2.7 °C; 9.74 at
  5 °C and 105 at 6 °C, so the tenfold rise crosses about 5.0 °C.
- **Storage bands** (`eval_full.py` line 334): `<=2.5`, `(2.5, 5]`, `(5, 7.5]`, `(7.5, 12]`. Means are taken over
  non-reference rows only (`subgroup`, lines 246-249). From `rows.csv`:
  - ≤ 2.5 °C band: 12 rows (10 non-reference). Storage temperatures present are **0 and 1 °C only**, from **3
    sources** (Chaplin 1984, Donadon 2009, Woolf 2003). Observed −0.996, M0 +0.146.
  - 8-12 °C band: 13 rows. Storage temperatures present are **8 and 10 °C only**, from **4 sources** (Chaplin
    1984, Donadon 2009, Lemmer 2005, Lemmer 2010). Observed −0.952, M0 −1.593.
  - Together the two bands draw on 5 of the 13 database sources.
- **Repair harness** (firm15, source-weighted contrast MAE, 98 contrasts): NESTED 0.6273, M0 **0.6347**, CTRL-EA 0.6995,
  BLIND 0.7287, E-AGE-LOSO 0.4137, FIT-LOSO 0.4106. Rounded to 2 dp, NESTED and M0 are **both 0.63**.
- **Database years** (`rows.csv`): 1984 to 2025 (Mena Chacón 2025 is the latest). Holdout 1 is Erickson & Yamashita 1964.
- **Word count** of the H v6 abstract body: 295 (limit 300). The fixes below add a few words, so something must be cut.

## Claims table

| # | Claim in H v6 | File checked | Value found | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | "calibrated at 5 to 20 °C" | SCORECARD.md H1-a caveat and "What the record supports"; `threshold_practical.json` calibration_range_C; holdout-1 README and audit B | 5-20 °C everywhere | OK | – |
| 2 | "unchanged on independent experiments from 1964 to 2025 under hash-locked rules" | SCORECARD.md H1-a (Erickson 1964), DB-S; `rows.csv` years | 1964 (holdout 1) to 2025 (Mena Chacón 2025, database). All frozen-M0 tests were hash-locked. DB-S is "preregistered out-of-sample (not fully blind)" | OK | Optional: the database is "not fully blind" (coordinator saw some sources); v5 says the same, so this is consistent |
| 3 | "Across temperature it transferred" | SCORECARD.md H3-a, "What the record supports" / "does not support" | H3-a verdict: **DOES NOT TRANSFER** (Hopkirk 1992). Under preregistered scoring M0 beat temperature-blind on 2 of 4 external temperature sets and lost on 2 (Hopkirk 1991, 1992). The SCORECARD lists "beats a temperature-blind forecast in general" as unsupported | UNSUPPORTED (overstated) | "Across ripening temperature it partly transferred: it beat ignoring temperature on two of four data sets (1964 series: ... 0.077 against 0.387) and overall matched ..." (this restores the v5 "two of four" wording) |
| 4 | 1964 series: log-ratio error 0.077 against 0.387 for ignoring temperature | SCORECARD.md H1-a; "What the record supports" | M0 0.077, BLIND 0.387 (mean log error, days to ≤ 15 N, 12-18 and 24 °C vs 21 °C) | OK | – |
| 5 | "overall it matched Q10 = 2 and fitted Arrhenius rules" | SCORECARD.md "What the record supports" (5th bullet); H1-e; TE-1 | "about as well as a simple Q10 = 2 or fitted Arrhenius rule, with no consistent winner" | OK | – |
| 6 | "After cold storage it never beat assuming no storage effect" | SCORECARD.md storage rows H3-b, H4-a, H4-b, DB-S, ST-1; `repair_harness.json` | No storage test gave a verdict that M0 beats BLIND. But on raw error M0 was **lower** than BLIND in DB-S (0.373 vs 0.407, 9/13 sources, inconclusive), ST-1 (0.172 vs 0.204, no difference), H4-b under the 0.1 d floor (0.691 vs 0.720) and in this draft's own repair harness (0.635 vs 0.729, 10W/3L, p 0.17) | UNSUPPORTED as worded (literally false on point errors) | "After cold storage it never did clearly better than assuming no storage effect" (or v5's "it did no better") |
| 7 | "13 sources" for the band means | `rows.csv`, `eval_full.json` S.by_storage_T | The ≤ 2.5 °C mean rests on 3 sources (10 rows) and the 8-12 °C mean on 4 sources (13 rows); 5 distinct sources in total. 13 is the size of the whole database | WRONG (misleading) | "(post hoc, 13-source database; 3 and 4 sources in these bands: ...)" or drop the source count |
| 8 | Band means −1.00 vs +0.15 and −0.95 vs −1.59 | `eval_full.json` S.by_storage_T; recomputed from `rows.csv` | −0.996 vs +0.146; −0.952 vs −1.593 | OK | – |
| 9 | Band labels "0 to 2.5 °C" and "8 to 12 °C" | `eval_full.py` line 334 | Code bands are ≤ 2.5 (no lower edge) and (7.5, 12]. The data in them are only 0-1 °C and 8-10 °C. v5 says "0 to 2 °C" and "from 8 °C" | WRONG (the labels claim a range the data do not cover; this also contradicts v5) | "at 0 to 1 °C" and "at 8 to 10 °C" (the storage temperatures actually present) |
| 10 | "its errors reversed with storage temperature" | `eval_full.json` (bias M0 −0.65 at ≤ 2.5 °C, +0.57 at 8-12 °C) | The sign does reverse between the extreme bands. The two middle bands (83 of 108 stored rows) are "too weak", not reversed: 3-5 °C −0.53 vs −0.11; 5.5-7.5 °C −1.08 vs −0.75 | OK (selective) | Optional: add "too weak in between" (v5 had "too weak at 4 to 7 °C") |
| 11 | "A linear stability analysis of the published equations accounts for this pattern" | SCORECARD.md "does not support" (last bullets); DIAGNOSIS section 2 | SCORECARD: the 3.9 °C explanation is "a post hoc, unaudited diagnosis on development data", not a tested finding. The threshold explains the 0-1 °C sign and the 8-10 °C overshoot; it does not obviously explain the too-weak response at 4-7.5 °C | OK if hedged | "offers a post hoc explanation for this pattern" |
| 12 | Activation energies 59 against 19 kJ/mol (climacteric switch vs skin escape) | threshold_novelty.md Q1 (Table 2 read from local PDF) | Ea_clim 59,000 (SD 7,800), Ea_diff 19,000 (SD 10,000) J/mol. 59 is for k_clim, the climacteric-switch rate, not biosynthesis: the wording is correct. k_diff is lumped (skin plus intercellular spaces) | OK | Optional: "escapes the fruit" rather than "through the skin" (k_diff is lumped) |
| 13 | Gain crosses one at 3.9 °C | `diag_threshold.json` T_star_central_C; independent recomputation | 3.934 °C (λ = 0 is the same condition as G = 1; G(Tref) = 1.4376) | OK | – |
| 14 | 90 % range −9.9 to 13.1 °C "over the published parameter uncertainty" | `diag_threshold.json` T_star_draws_C | q05 −9.92, q95 13.07 (n = 4000) | OK | The draws assume independent normal Table 2 marginals (no covariance published). The source table cites `threshold_rigour.json` for the range, but the range is in `diag_threshold.json` |
| 15 | "below the calibration range" | `threshold_practical.json` | The central T* of 3.9 °C is below 5 °C. P(T* > 5 °C) = 0.43 over the draws | OK | – (holds for the central value only, which the sentence implies) |
| 16 | Four-week store: internal ethylene falls tenfold below 2.7 °C, rises tenfold above 5.0 °C | `threshold_practical.json` 28d; independent recomputation; nonlinear grid in `diag_threshold.json` | 2.704 / 5.012 °C (linearised), confirmed by the full simulation | OK | Optional: "more than tenfold" |
| 17 | "whereas stored fruit show no ethylene loss" | cold_storage_ethylene_physiology.md sections 1, 4, 6, 7 | The note finds **no source showing** a fall towards zero, but it also says: no published internal-ethylene time series in Hass at 0-12 °C exists; all in-storage data are production rates; the 1 °C evidence is snippet-level ("significantly reduced", not collapse); and no respiration series exists at 1-3 °C, where the model predicts the loss. Absence of reports is not "show no loss" | UNSUPPORTED | "whereas no study we found reports ethylene collapsing in cold-stored fruit (production stays basal at 5 °C, then rises)" |
| 18 | "Measured skin permeance activation energies (0 to 16 kJ mol-1)" | threshold_novelty.md Q3 | The values are from **apple and pear**, not avocado: Cheng 1998 apple (×2 over 0-30 °C, about 16 kJ/mol, **derived by the researcher**), Andrich 1997 apple CO2 (14.9 kJ/mol, reported), and pear/apple "no temperature effect" (about 0). The note's takeaway says "0 to 15", its inference "0 to 16". "No measured Ea for ethylene permeance of avocado skin was found." | UNSUPPORTED as worded (reads as avocado) | "Skin permeance activation energies measured in apple and pear (0 to about 16 kJ mol-1; none exist for avocado) suggest ..." |
| 19 | "the mismatch is physical rather than a fitting accident" | threshold_novelty.md Q3 inferences | The note: "A low-Ea loss against a high-Ea production is the expected physical pattern, not a fitting artefact" | OK (interpretation, sourced) | Keep "suggest" |
| 20 | "To our knowledge, this is the first stability analysis of a calibrated fruit ethylene model" | threshold_novelty.md Q1-Q2, Q4 | Supported with a hedge: 37 OpenAlex citing works checked; no fruit-model stability analysis found; suggested wording "We are not aware of earlier stability or loop-gain analyses of calibrated postharvest ethylene models" | OK | – |
| 21 | "Neither moving the threshold ... improved cross-validated storage error" | `repair_harness.json` CTRL-EA; DIAGNOSIS section 12 | CTRL-EA LOSO 0.700 vs M0 0.635 (worse) | OK | – |
| 22 | "adding three declared storage-memory terms **outside the loop**" | `repair_candidates_DECLARED.json` (commit d397a1b) | A = softening-enzyme priming (outside the loop). **K = storage-only damping of k_clim**, and **C = chilling dose acting on post-storage k_clim** and the enzyme rates. k_clim is the loop's production gain, so K and C act **inside** the ethylene loop. DIAGNOSIS section 12 also says "outside the loop", so it carries the same error | WRONG | "adding three declared storage-memory terms (enzyme priming, cold damping of the climacteric switch, a chilling dose)", or "simple storage-memory terms" |
| 23 | "(development: 0.63 against 0.64 ...)" | `repair_harness.json` firm15 | NESTED 0.6273, M0 0.6347. M0 rounds to **0.63**; 0.64 comes from rounding twice (0.6347 → 0.635 → 0.64) | WRONG | "(development: 0.627 against 0.635; ...)" |
| 24 | "empirical storage-age rules 0.41" | `repair_harness.json` baselines | E-AGE-LOSO 0.414, FIT-LOSO 0.411. FIT-LOSO is a storage/temperature (dose) rule, not strictly "storage-age" | OK | Optional: "empirical storage rules 0.41" |
| 25 | "Cold-chain twins can use this model's temperature response, but need a storage memory acting outside the ethylene loop" | SCORECARD.md; ST-1; DIAGNOSIS section 12 | The temperature part inherits the claim 3 problem (2 of 4 vs blind; lost on Hopkirk 1992). The "need" is a recommendation: the only outside-loop term tested (A) did not help, and the empirical storage rule E-AGE did not pass its sealed blind test (ST-1) | OK as a recommendation, but overstated | "can use this model's temperature response with care (it matched simple rules), but should not use it after cold storage; empirical storage rules did better on development data" |
| 26 | Preference "Oral (Day 3, Modelling for post-harvest management and quality)" | research_notes/.../model_it_abstract_framing.md line 15 | The Day 3 session is "Modelling for post-harvest management & quality" | OK | – |

## Source table rows (bottom of the draft)

| Row | Verdict | Note |
|---|---|---|
| 0.077 vs 0.387 (1964): SCORECARD holdout 1 | OK | H1-a |
| ties Q10 = 2 and fitted Arrhenius overall: SCORECARD "What the record supports" | OK | – |
| never beat no storage effect: SCORECARD storage rows | UNSUPPORTED as worded | See claim 6: the storage rows show lower point error for M0 in DB-S and ST-1 |
| band means, 13 sources: `eval_full.json` S.by_storage_T; DIAGNOSIS section 1 | WRONG | The band table is in DIAGNOSIS **section 2** (section 1 is headline metrics). The bands use 3 and 4 sources, not 13 |
| 59 vs 19, T* 3.9, 90 % range: Table 2; `diag_threshold.json`; `threshold_rigour.json` | OK (minor) | The 90 % range is in `diag_threshold.json`; `threshold_rigour.json` holds the probabilities, T*(r) and Sobol indices |
| tenfold at 2.7 / 5.0 C (28 d): `threshold_practical.json` | OK | Recomputed |
| no ethylene loss: cold_storage_ethylene_physiology.md | UNSUPPORTED | The note shows absence of reports, with no internal-ethylene data at 0-12 °C (claim 17) |
| skin permeance Ea 0-16: threshold_novelty.md | OK as a pointer | The values are apple/pear, partly derived; the note's takeaway says 0-15 (claim 18) |
| first stability analysis (37 citing papers): threshold_novelty.md | OK | – |
| repair: NESTED 0.627, M0 0.635, E-AGE-LOSO 0.414, FIT-LOSO 0.411; DIAGNOSIS section 12; d397a1b | OK (values) | The values are right, but the abstract's "0.64" does not follow from 0.6347. Commit d397a1b exists and adds `repair_candidates_DECLARED.json` |

## Where H v6 changes a number or claim in the final H (v4/v5, `docs/model_it_2027_abstracts_DRAFT.md`)

1. **Storage-band labels.** The final H says "backwards at 0 to 2 °C and too strong from 8 °C"; H v6 says "0 to 2.5 °C"
   and "8 to 12 °C". The data are 0-1 °C and 8-10 °C. Pick one wording for both abstracts (suggested: 0 to 1 °C, 8 to
   10 °C, or keep v5's "0 to 2 °C").
2. **Temperature transfer.** The v5 body text (section "H. Hass") says the model beat ignoring temperature "in two of
   four data sets". H v6 says "Across temperature it transferred" and drops the count. The SCORECARD supports v5.
3. **M0 storage error on the same 13-source database.** v4/v5 quote 0.373 against 0.407 (BLIND) and 0.248 (FIT-LOSO),
   source-weighted MAE of block-centred log days, 136 rows. H v6 quotes 0.635 (M0) and 0.41 (empirical rules), within-block
   contrast MAE over 98 contrasts. These are different metrics on the same data. A reader of both abstracts sees two
   M0 errors and two "empirical rule" errors (0.248 vs 0.41). If both abstracts go in, name the metric in H v6 or use one
   metric. In the H v6 metric M0 also beats BLIND (0.635 vs 0.729), which sits badly with "never beat".
4. **"Did no better" vs "never beat".** The v4 final says "it did no better (0.373 against 0.407)", which is accurate.
   H v6's "never beat" is stronger than the record.
5. **The middle bands.** v5 included "too weak at 4 to 7 °C"; H v6 drops it and reports only the two extreme bands.
   This is not a number conflict, but it narrows the description.
6. **Unchanged and consistent:** 5-20 °C calibration, 1964-2025, hash-locked, 0.077 vs 0.387, 13-source database.

## Not checked

- E v6 bullets (outside this brief).
- Primary papers (Gwanpua 2018 PDF, physiology sources). Table 2 values were taken from threshold_novelty.md, which
  reports reading the local PDF.
