# Micro-Tom arm: Phase 1 inventory (metadata only)

AI-written (Claude), 2026-12-11. Built under `docs/micro-tom_search_protocol.md`. It holds design facts only: the
main session read no Micro-Tom ethylene value, curve shape or outcome while building it.

**Files**
- **Data:**
  - `data/micro-tom_inventory.csv`: one row per series; papers with two series, such as a 20 C arm and a chilled arm, have rows a/b/c.
  - `data/micro-tom_duplicates.csv`
  - `data/micro-tom_cluster_links.csv`: every link and its reason, under both cluster structures.
  - `data/micro-tom_clusters.csv`: one row per cluster, giving its PIs, institutes, grades and exposure.
  - `data/micro-tom_screening.csv`: all 1,748 unique records and their route.
  - `data/micro-tom_search_log.csv`
  - `data/micro-tom_search_S5_regional.md`
  - `data/micro-tom_exposure_audit.md`
- **Screening and lookups:**
  - The design-screen inputs and outputs: `results/inventory/design_screen/`.
  - Merged near-duplicate titles: `results/inventory/near_duplicates_merged.csv`.
  - Stored Crossref author lists: `results/inventory/crossref_authors.json`. Storing them makes rebuilds byte-identical.
- **Scripts:** `micro_tom/inventory_search.py`, `inventory_snowball.py`, `inventory_screen.py`, `inventory_record_screen.py`, `inventory_build.py`.

## 1. Flow (PRISMA-style)

| Step | Records |
|---|---|
| Identified: Europe PMC S1 (467) and S2 (101); Crossref S4 (200, top by relevance); snowballing S6 round 1 (backward 502, forward 402, from 9 seeds) and round 2 (backward 227, forward 199, from 5 more A/A-/B seeds) | 2,098 |
| OpenAlex S3a/S3b | **failed** (HTTP 401, anonymous rate limit; no API key without the student's OK) |
| S5 regional and repository search (J-STAGE, KoreaScience, Zenodo, Dryad, figshare; SciELO, AGRIS and CNKI only indirectly) | leads, added by hand |
| Unique records after de-duplication (DOI, PMID, normalised title + year; then near-duplicate titles, ratio >= 0.95, year +-1) | 1,748 |
| Excluded, R1: S4/S6-only record whose title names neither tomato nor any fruit, ripening, quality or ethylene term | 334 |
| Excluded: open full text read by script lacks a Micro-Tom or an ethylene term | 436 |
| Excluded, R2: no open full text, and the title names no fruit term and not tomato | 1 |
| Excluded, R3: no open full text, and neither title nor abstract names Micro-Tom (229 of them had no abstract) | 617 |
| Routed to the design screen: 265 flagged full texts + 95 records (S1/S2 hits or starting rows) | 360 |
| Design-screen candidates: those 360 + 5 added by hand (MT-05, MT-12, MT-17, S5-3, S5-4) + 5 screened in the first run and kept under their keys (all 5 excluded) | 370 (C001-C370) |
| Design screen by 8 metadata-only subagents plus 1 on six paywalled full texts: excluded / unclear / included | 307 / 17 / 46 |
| Inventory records (included + unclear), less C272, which drops with C266 (C266 was excluded after its full text was screened) | 62 |
| Less C267 (bioRxiv preprint of C114) | **61 papers, 67 series rows** |

- **Recall check:** the searches re-found 18 of the 21 starting-inventory papers. MT-05, MT-12 and MT-17 were added by hand.
- **S5 leads:** they map to C038 (Kai 2019), C179 (Kokubo 2026), C301 (Suzuki & Nagata 2019) and C302 (Wang 2018). Luengwilai 2012 is C224.
- **Paywalled full texts:** six were obtained through the student's NCSSM ScienceDirect access (C301, C234, C235, C266, C252, C208). They are stored outside the repository and were read only by a metadata-only subagent (Methods and captions). Only C301 qualified.

## 2. What the 62 records hold (design grades from the starting-inventory key)

| Grade | Records | Meaning |
|---|---|---|
| A | 3 (C017, C022, C300) | detached postharvest series from mature green, >= 4 points, constant stated temperature, ethylene and colour on the same fruit |
| A- | 4 (C020, C035, C064, C301) | as A with one weakness (mock-injected control, or a ripening-stage axis instead of days) |
| B | 9 (includes the duplicate C267) | postharvest and >= 4 points, but the temperature is not stated or the figure was not inspected |
| C | 29 | on-vine stage series (each point a different fruit) or 2-3 points |
| D | 17 | support only: chilling or step temperature only, abstract only, or design not verifiable |

**Claim-page domain of each series row** (claim page section 3): detached, untreated or air control, constant stated 20-26 C:

| Domain | Series rows |
|---|---|
| In domain | 7 |
| In domain, mock-injected control (quality-labelled) | 4 |
| Temperature unstated: robustness only | 5 |
| 12.5 C: secondary extrapolation check | 1 |
| Out: chilling or step temperature | 4 |
| Out: on-vine stage series | 27 |
| Unverified design | 18 |
| Duplicate record | 1 |

The screeners could not open figure images, so `n_points` is "unv." for most B rows. Those rows may be A or A- once the point count is confirmed. That check needs a figure view, so it belongs in Phase 4 and is sealed for any test cluster.

## 3. Lab clusters (rule fixed in the search protocol before the inventory existed)

**Link rules**
- (a) A shared PI (last or corresponding author).
- (b) The same institute of measurement.
- (c) Two or more shared authors.
- (d) A shared seed lot or chamber. No paper stated one, so this rule linked nothing.
- **Strict sensitivity:** papers are also linked when a PI of one is an author of the other.

**Author matching:** authors are matched on full given names from Crossref. Common surname-plus-initial forms therefore do not create false links (for example, Ning Wang of Tsukuba and Nan Wang of Shandong stay apart). Two spelling variants are mapped by hand: Zouine Mohammed/Mohamed and Ariizumi Toru/Tohru.

**Institute keys:** they were assigned by hand from the screeners' cells. Where several labs share one key, the reason is written in `INSTITUTE_REASONS` in the build script (for example, GBF and LRSV on the Castanet-Tolosan campus, or NWAFU's College of Horticulture and its state key laboratory).

**Seed sharing:** relatedness that is not a link under (a)-(d) is listed in the `relatedness` column and does not merge clusters. Examples are seed from the Bouzayen or Peres labs, the WT-B line from USP, a Weiss-lab seed, and a single Toulouse-affiliated co-author on C300.

**Cluster counts:** 29 clusters under the primary rule; 25 under the strict rule.

**Links with consequences**
- **Primary:** the Toulouse cluster (P04) absorbs:
  - **Pisa** (C111 shares Djari, Maza and Pirrello with C117);
  - **Sichuan University** (Mingchun Liu and Bouzayen);
  - **South China Agricultural University** (Hao, Hu and Bouzayen with C018);
  - **Chongqing and SUSTech** (Li Zhengguo and Hu Nan).
- **Primary:** USP's two institutes join through Freschi and Purgatto.
- **Strict:** Toulouse and USP merge (Purgatto is a co-author of C020), and John Innes and Shenzhen join that merged cluster (S02).
- **Strict:** La Plata joins Tsukuba through Ezura (S05).

### Clusters with an in-domain series

The two exposure readings are fixed in the claim page:
- **Series rule:** a cluster is exposed if its own in-domain series was seen or partly exposed.
- **Any-series rule:** a cluster is exposed if any Micro-Tom series of that cluster was seen or partly exposed.

| Primary (strict) | Institutes | In-domain series (grade) | Exposed, series rule | Exposed, any-series rule |
|---|---|---|---|---|
| P03 (S03) | Northwest A&F Univ., Yangling | C017 (A), C022 (A) | no | no |
| P04 (S02) | Toulouse GBF/LRSV, Pisa, Sichuan, SCAU, Chongqing, SUSTech | C020 (A-, mock), C138 (B, mock) | yes (MT-06/07 partly exposed) | yes |
| P05 (S02) | USP (IB Botanica, FCF) | C035 (A-), C064a, C064b (A-, mock) | yes (seen / figure viewed) | yes |
| P09 (S06) | Univ. of Tsukuba | C106a (B, 20 C arm) | yes (seen) | yes |
| P13 (S09) | UC Davis Plant Sciences | C132a (B, 20 C arm) | no | **yes** (the 12.5 C arm C132b is partly exposed) |
| P27 (S23) | Akdeniz Univ., Antalya | C300 (A) | no | no |
| P28 (S24) | Meijo Univ., Nagoya | C301 (A-, stage axis) | no | no |

Volcani (C153), Valencia (C114), Pisa (C111) and Toulouse (C117) hold postharvest series with an unstated temperature. Those are robustness rows only.

## 4. Claim-ceiling check (claim page section 4)

- **Test pool size**, if the Phase 2 protocol keeps the claim-page domain:

  | Rule | Unexposed test clusters | G |
  |---|---|---|
  | Series rule | Northwest A&F, UC Davis 20 C, Akdeniz, Meijo | 4 |
  | Any-series rule | the same without UC Davis | 3 |

  The strict structure gives the same four clusters (S03, S09, S23, S24) and the same three.
- **Inference tier:** both counts are below the target G >= 6 and inside the **estimation tier (G 3-5)**. The claim is then a 90 % t interval for the mean shape-score difference.
- **Exact one-sided sign-flip p-value:** it cannot go below 2^-4 = 0.0625 (G = 4) or 2^-3 = 0.125 (G = 3). No significance claim is possible.
- **Status of these counts:** they are a design count, decided before any test value was seen, not a result.
- **The student's Phase 2 decisions:** which exposure reading counts, and whether to widen the pool. Data must not be chosen by its effect on the model.
- **Options that do not depend on results:**
  - retrieve the four paywalled texts not yet obtained (C063, C201, C289, C293);
  - let on-vine stage series into a secondary analysis;
  - accept the estimation tier.
- **Screener exposure:**
  - The design-screen subagents read Methods and captions and met some result sentences. They recorded none of them.
  - The batch 7 screener briefly printed Results text of C316, a Northwest A&F on-vine paper (`data/micro-tom_exposure_audit.md`, addendum 2026-12-11).
  - The main session's exposure classes are unchanged. Phase 2 must state whether screener contact affects the split.

## 5. Gaps

- **Databases:**
  - OpenAlex was unavailable (rate limit).
  - Web of Science, Scopus and CAB Abstracts are not accessible.
  - SciELO, the AGRIS search page and CNKI were blocked, so only domain-limited web searches were used for them.
- **Paywalled full texts:**
  - Six were obtained, as above.
  - Four were not: C201 (Wiley, HTTP 403), and C063, C289 and C293 (Springer, where the institution search froze). The student chose not to sign in by hand.
  - Other closed papers stay abstract-only and are mostly graded D or "unv.".
- **Figures:** images were not fetched, so `n_points` and units are often "unv.".
- **R3:** 617 closed records whose title and abstract do not name Micro-Tom were excluded; 229 of them had no abstract to check. Some could use Micro-Tom in their Methods.
- **Crossref S4:** capped at the top 200 by relevance.
- **C301:** its institute of measurement is the corresponding author's address (Meijo University). The paper does not say outright where the fruit were grown.
