# Micro-Tom arm: Phase 1 inventory (metadata only)

AI-written (Claude), 2026-12-11, third version (after the second independent check and the C301 snowball).
Built under `docs/micro-tom_search_protocol.md`. It holds design facts only: the main session read no Micro-Tom
ethylene value, curve shape or outcome while building it.

**Files**
- **Data:**
  - `data/micro-tom_inventory.csv`: one row per series. Papers with two series, such as a 20 C arm and a chilled arm, have rows a/b/c.
  - `data/micro-tom_duplicates.csv`
  - `data/micro-tom_cluster_links.csv`: every link and its reason, under both cluster structures.
  - `data/micro-tom_clusters.csv`: one row per cluster, giving its PIs, institutes, grades, conditional series and exposure.
  - `data/micro-tom_cultivar_unverified.csv`: records held apart because Micro-Tom could not be confirmed (section 1).
  - `data/micro-tom_screening.csv`: all 1,765 unique records and their route.
  - `data/micro-tom_search_log.csv`
  - `data/micro-tom_search_S5_regional.md`
  - `data/micro-tom_exposure_audit.md`
- **Screening:**
  - The design-screen inputs and outputs (batches 1-12, the paywalled batch, and the cultivar recheck) are in `results/inventory/design_screen/`.
  - Merged near-duplicate titles are in `results/inventory/near_duplicates_merged.csv`.
  - Stored Crossref author lists are in `results/inventory/crossref_authors.json`.
- **Scripts:** `micro_tom/inventory_search.py`, `inventory_snowball.py`, `inventory_screen.py`,
  `inventory_record_screen.py`, `inventory_build.py`. Two consecutive rebuilds give byte-identical outputs.

## 1. Flow (PRISMA-style)

| Step | Records |
|---|---|
| **Identified:** Europe PMC S1 (467) and S2 (101); Crossref S4 (200, top by relevance); snowballing S6. Round 1: backward 502, forward 402, from 9 seeds. Round 2: 227 / 199, from 5 more A/A-/B seeds. Round 3: 27 / 0, from C301. | 2,125 |
| OpenAlex S3a/S3b | **failed** (HTTP 401, anonymous rate limit; no API key without the student's OK) |
| S5 regional and repository search (J-STAGE, KoreaScience, Zenodo, Dryad, figshare; SciELO, AGRIS and CNKI only indirectly) | leads, added by hand |
| Unique after de-duplication (DOI, PMID, normalised title + year; then near-duplicate titles with ratio >= 0.95 and year +-1) | 1,765 |
| **Excluded, R1:** S4/S6-only record whose title names neither tomato nor any fruit, ripening, quality or ethylene term | 337 |
| **Excluded:** the open full text read by script lacks a Micro-Tom term or an ethylene term | 387 |
| **Excluded, R3:** no open full text, and neither the title nor the abstract names Micro-Tom (112 of these had no abstract) | 560 |
| **Routed to the design screen:** 268 flagged open full texts; 84 S1/S2 hits or starting rows; 14 closed records whose abstract names Micro-Tom; 115 records under R3b | 481 |
| **R3b:** no abstract (or a fetch failure) but a tomato-fruit title. Added after the second check, so a closed record is not excluded only because no abstract was available. | (within the 481) |
| **Design-screen candidates:** 480 keys for the 481 routed records (two records share one key); plus 4 added by hand (C298 = MT-05, C299 = MT-12, C300 = MT-17, C302 = S5-4); plus 15 records routed by an earlier screen version and kept under their keys | 499 (C001-C499) |
| **Design screen:** 12 batches of metadata-only subagents, one on six paywalled full texts, and a cultivar-only recheck. Outcomes: excluded / unclear / included / cultivar unverified. | 399 / 19 / 47 / 34 |
| Inventory records (included + unclear), less C272, which drops with C266 (C266 was excluded after its full text was screened) | **65 records, 71 series rows** |
| Of which duplicate records that follow their paper: C267 (bioRxiv preprint of C114) and C390 (PhD thesis of C035) | 63 distinct studies |

**Notes on the flow**
- **Exclusion and design-routing totals.** The exclusion rows (337 + 387 + 560) and the routed row (481) add to the
  1,765 unique records. Fifteen candidates were routed to the design screen by an earlier version of the screen and
  are counted in the current exclusion rows. They were all design-screened, and all are excluded or held apart, so
  this changes no inventory count. They are listed in `candidates.csv` under keys C246-C479; see
  `docs/micro-tom_deviations_log.md`.
- **Recall check.** The searches re-found 18 of the 21 starting-inventory papers. MT-05, MT-12 and MT-17 were added by hand.
- **S5 leads.** They map to C038 (Kai 2019), C179 (Kokubo 2026), C301 (Suzuki & Nagata 2019) and C302 (Wang 2018).
  Luengwilai 2012 is C224.
- **Paywalled full texts.** Six were obtained through the student's NCSSM ScienceDirect access: C301, C234, C235,
  C266, C252 and C208. They are stored outside the repository and were read only by a metadata-only subagent
  (Methods and captions). Only C301 qualified.
- **Cultivar recheck.** The batch 9-12 screeners left 22 rows unclear, mostly because ScienceDirect blocked them.
  They excluded 11 more on what cultivar the lab usually uses, not on the paper itself. A cultivar-only recheck
  confirmed Micro-Tom for 2 (C390, C391), confirmed no other cultivar, and left 34 unverified. Its rule was fixed
  before its output was seen:
  - confirmed Micro-Tom: kept;
  - confirmed other cultivar: excluded;
  - still unverified: listed in `data/micro-tom_cultivar_unverified.csv` and **not counted** in any cluster.

  Most of the 34 are paywalled 2018-2027 postharvest papers from Chinese labs. Three of them (C477, C484, C489)
  come from labs that build transgenic lines in Micro-Tom.

## 2. What the 65 records hold (design grades from the starting-inventory key)

| Grade | Records | Meaning |
|---|---|---|
| A | 3 (C017, C022, C300) | detached postharvest series from mature green, >= 4 points, constant stated temperature, ethylene and colour on the same fruit |
| A- | 4 (C020, C035, C064, C301) | as A with one weakness (mock-injected control, or a ripening-stage axis instead of days) |
| B | 10 (includes the duplicate C267 and the new C442) | postharvest and >= 4 points, but the temperature is not stated or the figure was not inspected |
| C | 29 | on-vine stage series (each point a different fruit) or 2-3 points |
| D | 19 (includes the theses C390 and C391) | support only: chilling or step temperature only, abstract only, or design not verifiable |

**Point-count check (`grade_points_check`).** A and A- need at least 4 points. For C017, C022, C064a and C064b the
screeners could not verify this from Methods or captions, because it needs a figure view. Those rows read
"A -> B" (or "A- -> B") until Phase 4 confirms the count. For any test cluster, that check is sealed.

**Claim-page domain of each series row** (claim page section 3): detached, untreated or air control, constant stated 20-26 C.

| Domain | Series rows |
|---|---|
| In domain | 5 |
| In domain, mock-injected control (quality-labelled) | 3 |
| **Conditional (protocol rule):** the series would be in domain, but it starts at breaker or immature green, or its axis is ripening stages rather than days. The Phase 2 protocol rules on these by rule, before any test value is seen. | 5 (C035, C138, C301a, C301b, C442) |
| Temperature unstated: robustness only | 5 |
| 12.5 C: secondary extrapolation check | 1 |
| Out: chilling or step temperature | 4 |
| Out: on-vine stage series | 27 |
| Unverified design | 19 |
| Duplicate record | 2 |

**New columns.**
- `basis`: fresh-weight or other basis of the rate.
- `enclosure`: how the fruit were enclosed for sampling.
- `colour_metric`: hue, a*/b*, stage score, and so on.

These come from Methods, are "unv." where not stated, and feed the Phase 2 harmonisation rules.

## 3. Lab clusters (rule fixed in the search protocol before the inventory existed)

**Link rules**
- (a) A shared PI (last or corresponding author).
- (b) The same institute of measurement.
- (c) Two or more shared authors.
- (d) A shared seed lot or chamber. No paper stated one, so this rule linked nothing.
- **Strict sensitivity:** papers are also linked when a PI of one is an author of the other.

**Author matching.** Authors are matched on full given names from Crossref, which keeps many surname-plus-initial
look-alikes apart (for example, Ning Wang of Tsukuba and Nan Wang of Shandong). This lowers the false-link rate but
does not remove it: where Crossref gives only initials, the screeners' author cells are used. Two links in the
strict structure rest on name matches alone (Zhang Yang and Huang Tengbo). They are listed in
`micro-tom_cluster_links.csv` and should be read with that in mind. Two spelling variants are mapped by hand:
Zouine Mohammed/Mohamed and Ariizumi Toru/Tohru.

**Institute keys.** They were assigned by hand from the screeners' cells. Where several labs share one key, the
reason is written in `INSTITUTE_REASONS` in the build script.

**Seed sharing.** Relatedness that is not a link under (a)-(d) is listed in the `relatedness` column and does not
merge clusters.

**Cluster counts.** 30 clusters under the primary rule and 26 under the strict rule. Both counts include clusters
that hold only unverified or out-of-domain rows.

**Links with consequences**
- **Primary: the Toulouse cluster (P04) absorbs:**
  - Pisa;
  - Sichuan University;
  - South China Agricultural University;
  - Chongqing and SUSTech;
  - the new C442 (Pelotas, through Bouzayen and Regad).
- **Primary:** USP's two institutes join through Freschi and Purgatto, and the thesis C390 follows C035.
- **Strict:** Toulouse and USP merge; John Innes and Shenzhen join that merged cluster (S02).
- **Strict:** La Plata joins Tsukuba through Ezura (S05).

### Clusters with an in-domain or conditional series

The claim page fixes only one exposure case: the UC Davis 20 C arm is not exposed (claim page section 7). The two
readings below are this report's, and the more cautious one is shown so the test count is not overstated. Protocol
draft section 4 adopts the series rule as primary and the any-series rule as a sensitivity.
- **Series rule:** a cluster is exposed if its own in-domain series was seen or partly exposed.
- **Any-series rule:** a cluster is exposed if any Micro-Tom series of that cluster was seen or partly exposed.

| Primary (strict) | Institutes | In-domain series (grade) | Conditional series | Exposed, series rule | Exposed, any-series rule |
|---|---|---|---|---|---|
| P03 (S03) | Northwest A&F Univ., Yangling | C017, C022 (A; points unverified) | - | no | no |
| P04 (S02) | Toulouse GBF/LRSV, Pisa, Sichuan, SCAU, Chongqing, SUSTech, Pelotas | C020 (A-, mock) | C138 (B, mock), C442 (B) | yes | yes |
| P05 (S02) | USP (IB Botanica, FCF) | C064a, C064b (A-, mock) | C035 (A-) | yes | yes |
| P09 (S05) | Univ. of Tsukuba | C106a (B, 20 C arm) | - | yes | yes |
| P13 (S09) | UC Davis Plant Sciences | C132a (B, 20 C arm) | - | no | **yes** (the 12.5 C arm C132b is partly exposed) |
| P27 (S23) | Akdeniz Univ., Antalya | C300 (A) | - | no | no |
| P28 (S24) | Meijo Univ., Nagoya | - | C301a, C301b (A-, stage axis) | no | no |

Volcani (C153), Valencia (C114), Pisa (C111) and Toulouse (C117) hold postharvest series with an unstated
temperature. Those are robustness rows only.

## 4. Claim-ceiling check (claims page section 4)

**Test pool size** (unexposed clusters with an in-domain series, by rule; a design count, not a result):

| Exposure reading | Unexposed test clusters (4-point count pending) | G | If the protocol admits stage-axis series (adds Meijo) |
|---|---|---|---|
| Series rule | Northwest A&F, UC Davis 20 C, Akdeniz | 3 | 4 |
| Any-series rule | Northwest A&F, Akdeniz | 2 | 3 |

The strict structure gives the same clusters: S03, S09 and S23 (S24 conditional), or S03 and S23.

**Inference tier** (claims page section 4 and section 6 wording):
- **G = 3 or 4:** the estimation tier. The claim is a 90 % t interval for the mean shape-score difference. The exact
  one-sided sign-flip p cannot go below 2^-3 = 0.125 or 2^-4 = 0.0625, so no significance claim is possible.
- **G = 2:** the result is **descriptive only**. Each lab is reported once with its win, tie or loss and its d. There is
  no interval claim and no confirmatory verdict. The smallest attainable p is 0.25.

**Two points to note**
- **The test count may shrink.** The 4-point rule (brief, `<data_rules>`) is unconfirmed for two of the three
  clusters: C017 and C022 (Northwest A&F) and C132a (UC Davis 20 C) all have unverified point counts, and the
  `grade_points_check` column only covers A/A- rows. Akdeniz (C300, 5 points from Methods) is the only confirmed
  one. The sealed Phase 4 digitisers confirm the counts. C017 or C022 could be re-graded B there. Under the claim-page domain, a B series with at least 4
  points and a stated temperature is still in domain, so the cluster stays in the test pool unless the count turns
  out to be under 4.
- **Phase 2 decisions:** which exposure reading counts, whether stage-axis or non-mature-green series are admitted,
  and what to do about screener contact. Under the student's 2026-12-11 instruction, I (Claude) make these as method
  choices and log the reasons. They are fixed in the protocol before the Phase 3 freeze, which still needs the
  student's yes. **Data must not be chosen by their effect on the model.**

**Options that do not depend on results**
- Retrieve the four paywalled texts not yet obtained (C063, C201, C289, C293).
- Resolve the 34 cultivar-unverified records with institutional access.
- Let on-vine stage series into a secondary analysis.
- Accept the tier the counts give.

**Screener exposure**
- Design-screen subagents and the cultivar checker met result sentences in search summaries and abstracts, and
  recorded none of them.
- The batch 7 screener briefly printed Results text from C316, a Northwest A&F on-vine paper. See
  `data/micro-tom_exposure_audit.md`, addenda (2026-12-11) and (c).
- **Also in Northwest A&F (P03):** the full text of C017 was downloaded and hashed on 2026-10-25 for a wild-type
  image queue (exposure audit addendum b). No ethylene value from it was read or recorded, but the download is
  listed here beside the C316 contact, since both concern the same candidate test cluster.
- The main session's exposure classes are unchanged. Phase 2 must state whether screener contact affects the split.

**Exposure check of new rows** (four-source presence scan; metadata-only classification of any hit):
- C442: no hit.
- C390 and C391: listed in an earlier research note from Crossref metadata only, with no outcome; not exposed.
- Test candidates C017, C022, C300 and C301: not exposed.
- C176 (Gansu, on-vine): partly exposed, on the cautious reading.

## 5. Gaps

- **Databases.**
  - OpenAlex was unavailable (rate limit).
  - Web of Science, Scopus and CAB Abstracts are not accessible.
  - SciELO, the AGRIS search page and CNKI were blocked, so they were searched only through domain-limited web searches.
- **Paywalled full texts.**
  - Six were obtained, as listed in section 1.
  - Four were not: C201 (Wiley, HTTP 403), and C063, C289 and C293 (Springer, where the institution search froze).
    The student chose not to sign in by hand.
  - ScienceDirect blocked automated screening of most 1990-2027 *Postharvest Biology and Technology* records. That is the main source of the 34 cultivar-unverified records.
- **Figures.** Images were not fetched, so `n_points` and units are often "unv.".
- **R3.** 560 closed records whose title and abstract do not name Micro-Tom were excluded. 112 of them had no abstract and a title that is not about tomato fruit, which is the R3b boundary. Some may still use Micro-Tom in their Methods.
- **Crossref S4.** Capped at the top 200 by relevance.
- **C301.** Its institute of measurement is the corresponding author's address (Meijo University). The paper does not
  say outright where the fruit were grown.
- **C442.** The department at Pelotas is not verified. The cluster assignment rests on shared authors, not on the
  institute key.
