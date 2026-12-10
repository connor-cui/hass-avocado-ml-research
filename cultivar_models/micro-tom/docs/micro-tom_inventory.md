# Micro-Tom arm: Phase 1 inventory (metadata only)

AI-written (Claude), 2026-12-10. Built under `docs/micro-tom_search_protocol.md`. It holds design facts only: no
Micro-Tom ethylene value, curve shape or outcome was read by the main session while building it. Files:
`data/micro-tom_inventory.csv` (one row per included or unclear paper), `data/micro-tom_duplicates.csv`,
`data/micro-tom_clusters.csv` (every link and its reason, under both cluster structures),
`data/micro-tom_screening.csv` (all 1,438 records and their route), `data/micro-tom_search_log.csv`,
`data/micro-tom_search_S5_regional.md`, `data/micro-tom_exposure_audit.md`, and the design-screen inputs and outputs in
`results/inventory/design_screen/`. Scripts: `micro_tom/inventory_search.py`, `inventory_snowball.py`,
`inventory_screen.py`, `inventory_record_screen.py`, `inventory_build.py`.

## 1. Flow (PRISMA-style)

| Step | Records |
|---|---|
| Identified: Europe PMC S1 (467), S2 (101); Crossref S4 (200, top by relevance); snowballing S6 backward (502) and forward (402) from 9 seed papers | 1,672 |
| OpenAlex S3a/S3b | **failed** (HTTP 401, anonymous rate limit; no API key without the student's OK) |
| S5 regional and repository search (J-STAGE, KoreaScience, Zenodo, Dryad, figshare; SciELO, AGRIS and CNKI only indirectly) | 5 new candidates |
| Unique records after de-duplication (DOI, PMID, normalised title + year) | 1,438 |
| Excluded, R1: S4/S6-only record whose title does not name tomato | 500 |
| Excluded, open full text read by script lacks a Micro-Tom, ethylene or postharvest term | 278 |
| Excluded, R2: no open full text and the title names no fruit, quality or ethylene term | 37 |
| Excluded, R3: no open full text and neither title nor abstract names Micro-Tom (use not verifiable) | 326 |
| To the design screen: 198 flagged full texts + 99 records + 5 added by hand (MT-05, MT-12, MT-17, S5-3, S5-4) | 302 |
| Design screen by 6 metadata-only subagents: excluded / unclear / included | 237 / 21 / 44 |
| Inventory rows (included + unclear) | 65 |
| Less duplicates (C267 = preprint of C114; C272 = second record of C266) | **63 papers** |

All 21 starting-inventory papers were re-found and are in the inventory. The S5 leads map to C038 (Kai 2019), C179
(Kokubo 2026), C301 (Suzuki & Nagata 2019) and C302 (Wang 2018); Luengwilai 2012 is C224.

## 2. What the 63 papers hold (design grades from the starting-inventory key)

| Grade | Papers | Meaning |
|---|---|---|
| A | 3 (C017, C022, C300) | detached postharvest series from mature green, >= 4 points, constant stated temperature, ethylene and colour on the same fruit |
| A- | 3 (C020, C035, C064) | as A with one weakness (mock-injected control or stage axis) |
| B | 8 | postharvest, >= 4 points, but temperature not stated or the figure not inspected |
| C | 26 | on-vine stage series (each point a different fruit) or 2-3 points |
| D | 23 | support only: chilling or step temperature, abstract only, or design not verifiable |

The screeners could not open figure images, so `n_points` is "unv." for many rows, and three B rows (C106, C132,
C138) may be A or A- once the point count is confirmed. That check needs a figure view and belongs in Phase 4
(sealed for any test cluster).

## 3. Lab clusters (rule fixed in the search protocol before the inventory existed)

Links: (a) shared PI, (b) same institute of measurement, (c) >= 2 shared authors; (d) shared seed lot or chamber
was never stated. Authors are matched on full given names from Crossref, so common surname-plus-initial forms do not
create false links (for example, Ning Wang of Tsukuba and Nan Wang of Shandong stay apart). Institute keys were
assigned by hand from the screeners' cells (`micro_tom/inventory_build.py`, INSTITUTE).

- **Primary:** 31 clusters; **strict:** 26 clusters.
- Links with consequences:
  - The Toulouse cluster absorbs **Pisa** (C111 shares Djari, Maza and Pirrello with C117), **Sichuan University**
    (Mingchun Liu and Bouzayen) and **South China Agricultural University** (Hao, Hu and Bouzayen with C018).
  - **USP's** two institutes join through Freschi and Purgatto.
  - **Chongqing** joins **SUSTech** (Li Zhengguo and Hu Nan).
  - Under the strict rule, **Toulouse and USP merge** (Purgatto is a co-author of C020), and **La Plata joins
    Tsukuba** (Ezura).

### Clusters with a postharvest A/A-/B series (the usable core for a postharvest ODE)

| Primary (strict) | Institutes | Papers (grade) | Prior exposure of the cluster |
|---|---|---|---|
| P03 (S03) | Northwest A&F Univ., Yangling | C017 (A), C022 (A); also C054 (C) | none: new in this search |
| P04 (S02) | Toulouse GBF/LRSV, Pisa Sant'Anna, Sichuan Univ., SCAU | C020 (A-), C018, C111, C117, C138 (B); 8 C/D rows | **partly exposed** (MT-06, MT-07 outcomes in a note) |
| P05 (S02) | USP (IB Botanica, FCF) | C035 (A-), C064 (A-); C027 (C), C298 (D) | **seen** (MT-02 digitised; figures viewed) |
| P10 (S05) | Univ. of Tsukuba | C106 (B); C151 (C), C302 (D) | **seen** (MT-01 digitised) |
| P11 (S06) | IBMCP Valencia | C114 (B) (= C267) | **partly exposed** (MT-21) |
| P14 (S09) | UC Davis Plant Sciences | C132 (B; 20 C arm); C131, C224, C225, C231 (D) | 20 C arm not exposed; 12.5 C arm partly exposed |
| P18 (S13) | ARO Volcani, Postharvest | C153 (B) | none recorded |
| P30 (S25) | Akdeniz Univ., Antalya | C300 (A) | none recorded for Micro-Tom (earlier full-text read without a figure record; prior contact with the group) |

8 primary clusters (7 strict) hold a postharvest A/A-/B series. **Four have no recorded exposure: Northwest A&F,
UC Davis (20 C), Volcani and Akdeniz.** They are the same 4 under the strict rule.

## 4. Claim-ceiling check (claim page section 4)

- If the Phase 2 protocol keeps the postharvest A/A-/B definition, the unexposed test pool is **G = 4 clusters**.
- That is below the target G >= 6 and inside the **estimation tier (G 3-5)**. The claim is then a 90 % t interval
  for the mean shape-score difference.
- The exact one-sided sign-flip p-value cannot go below 2^-4 = 0.0625, so no significance claim is possible.
- This is a design count, decided before any test value is seen. It is not a result.
- How to widen the pool is a Phase 2 protocol decision for the student. Data must not be chosen by its effect on
  the model. Options that do not depend on results:
  - **Get paywalled full texts through a library.** C301 (Suzuki & Nagata 2019, detached fruit at 20 C; its
    institute is not yet verified) could add a cluster.
  - **Let on-vine stage series (grade C) into a secondary analysis.**
  - **Accept the estimation tier.**
- Prior-exposure caveat for the screeners: the design-screen subagents met some result sentences while reading
  methods. They recorded none of them. The main session's exposure is unchanged.

## 5. Gaps

- OpenAlex unavailable (rate limit). Web of Science, Scopus and CAB Abstracts are not accessible.
- SciELO, the AGRIS search page and CNKI were blocked, so only domain-limited web searches were used for them.
- Paywalled full texts (ScienceDirect, Taylor & Francis, PNAS, Springer) could not be read, so many rows are
  abstract-only D.
- Figure images were not fetched, so `n_points` and units are often "unv.".
- R3 excluded 326 closed records whose title and abstract do not name Micro-Tom. Some could use Micro-Tom in their
  Methods.
- Crossref S4 was capped at the top 200 by relevance.
