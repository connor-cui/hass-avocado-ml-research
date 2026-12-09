# Momotaro arm: Phase 1 inventory (metadata only)

AI-written (Claude), 2026-12-08, under `momotaro_search_protocol.md` (committed before searching). **Student: write
`momotaro_hypothesis_STUDENT.md` before reading this file.**

## What was done

1. Prior-exposure check and cultivar membership (`momotaro_cultivar_group.md`), both before any test metadata.
2. Four search subagents: A1 Europe PMC + Crossref, A2 J-STAGE + CiNii, B1 KoreaScience + KCI, B2 citation
   snowballing. Raw output: `data/inventory/search_log_*.csv`, `candidates_*.csv`.
3. Design checks by subagents under `data/inventory/DESIGN_CHECK_RULES.md`: D1 Japanese labs outside development,
   D2 Korean labs, D3 the development cluster (methods and captions). Then an independent recheck of Hokkaido and
   Korea (`verify_hokkaido_korea.csv`) and figure point counts (`pointcounts.csv`).
4. Merge: `momotaro_inventory.csv` (all 85 rows found), `momotaro_screening.csv` (decisions, duplicates grouped),
   `momotaro_duplicates.csv`, `momotaro_clusters.csv`.

The main session read only bibliographic and design columns; titles containing result words were masked by script.
No ethylene value, curve shape or result was reported to or viewed by the main session. Subagents saw result text
or figures in passing while reading methods; none of it was written down (their reports say so).

## Flow (PRISMA-style)

| Step | Count |
|---|---|
| Rows found by the four searches | 85 |
| Rows that were known records or within-search duplicates | 29 |
| Screening groups after cross-search de-duplication | 44 (some groups hold 2-4 record IDs) |
| Excluded on design (no ethylene, wrong cultivar, tissue, not a time series, treated only) | 19 groups |
| Not assessable (paywalled, scanned without text, print only, site blocked) | 18 groups |
| Development series included | 2 papers (A1, A3), 4 temperature/fruit series groups |
| Sensitivity-only series (cultivar outside the primary group) | 2 papers (B1-01, A1-002) |
| Possible primary test series | 3 (A2-005 Gifu, A2-003 Mie; A2-004 Mie later excluded: normal air only after low-O2 storage, X2) |

## Clusters

See `data/inventory/momotaro_clusters.csv`. Qualifying by metadata: DEV (development), GIF (Gifu), MIE (Mie).
Not qualifying or not shown: HOK (0 plotted points), KOR (partly exposed; full text not found), SNT (paywalled;
Dotaerang), OKA (not readable).

## Exposure record per series

| Series | What this session knows | Exposure |
|---|---|---|
| DEV A1, A3 | design and point counts; development data (values will be digitised openly) | development |
| GIF A2-005 control | design, unit label, point count | none (metadata only) |
| MIE A2-003 normal air | design, unit label, point count | none (metadata only) |
| KOR C1 control | the inventory note's qualitative statement (claim page section 7) | partly exposed |
| HOK B1 air control | design only; no plotted series exists | none |

## Access gaps

AGRIS, CNKI, RISS, Baidu Scholar, Google Scholar (bot checks or connection failures); J-STAGE reference lists
(maintenance); paywalls for Elsevier, Wiley, Springer, OUP and ISHS papers (A4-A6, D1, E1 and others); the Suparlan
dissertation (print only, NDL). A library or interlibrary-loan copy could change the status of HOK (dissertation),
KOR (C1), SNT (E1) and OKA (D1).

## Result

Go/no-go: **NO-GO** (protocol draft section 12). Condition (2) Hokkaido and (3) Korea fail; (0), (1) and (4) are
met.
