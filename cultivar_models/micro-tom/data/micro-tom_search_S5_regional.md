# Micro-Tom arm: S5 regional sources and data repositories (Phase 1)

AI-written (Claude), 2026-12-08, from a metadata-only subagent's report (bibliographic and design facts only; the
subagent omitted every outcome statement it met). Searches run 2026-12-08.

## Search log

| Source | Query | Hits | Accessible |
|---|---|---|---|
| J-STAGE | Micro-Tom ethylene (unquoted) | 233,424 (any-word match; unusable) | yes |
| J-STAGE | "Micro-Tom" "ethylene production" | 11 | yes |
| J-STAGE | "Micro-Tom" "fruit ripening" ethylene | 23 (page 1 of 2 read) | yes |
| J-STAGE | "Micro-Tom" storage postharvest | 8 | yes |
| J-STAGE | マイクロトム エチレン | 24 (page 1 read; mostly society abstracts) | yes |
| SciELO (search.scielo.org) | Micro-Tom ethylene / etileno | — | no (HTTP 403); domain-limited web search instead (10 + 10 hits) |
| KoreaScience | Micro-Tom ethylene / Micro-Tom / 마이크로톰 에틸렌 / 마이크로톰 | 0 / 9 / 0 / 3 (unrelated) | partly |
| KoreaScience/KCI via web search | "Micro-Tom" OR 마이크로톰 에틸렌 숙성 | 6 | indirect |
| AGRIS search page | "Micro-Tom" ethylene | — | no (HTTP 403); record pages readable; domain-limited web search (10 + 10) |
| CNKI (oversea.cnki.net) | Micro-Tom 乙烯 | — | no (captcha); CNKI/CQVIP/Wanfang via web search: 10, none on Micro-Tom |
| Zenodo API | +"Micro-Tom" +ethylene / +MicroTom +ethylene / +"Micro-Tom" +ripening | 3 / 0 / 9 | yes |
| Dryad API | Micro-Tom ethylene / MicroTom ethylene | 1 / 0 | yes |
| figshare API | Micro-Tom ethylene / MicroTom ethylene | 13 / 5 | yes |
| Mendeley Data | API failed; domain-limited web search | 10, none relevant | partly |

## New candidates (Crossref checked)

| # | Record | Design facts | Use |
|---|---|---|---|
| S5-1 | Kokubo S, Tomiyasu M, Ma G, Fukazawa C, Motohashi R 2026, Plant Biotechnol 43:61-71, doi:10.5511/plantbiotechnology.25.1023b, CC BY 4.0 (PMC13170811) | Micro-Tom WT vs overexpression lines; fruit picked on the plant at 26/32/35/37/39 DPA; 5 detached fruit sealed 1 h at 25 C; nl g-1 FW h-1; Fig 7, n = 3, SD; legend says "flesh", Methods whole fruit | On-vine stage series: grade C |
| S5-2 | Kai W, Wang J, Liang B, Fu Y, Zheng Y, Zhang W, Li Q, Leng P 2019, J Exp Bot 70:6305-6319, doi:10.1093/jxb/erz396, CC BY-NC 4.0 | Micro-Tom WT vs SlPYL9 lines; fruit picked at 8 stages 20-42 DAFB; 3 fruit sealed 2 h at 20 C; Fig 6G; Dryad 10.5061/dryad.5q449h5 has RNA-seq only | On-vine stage series: grade C |
| S5-3 | Suzuki Y, Nagata Y 2019, Postharvest Biol Technol 152:118-126, doi:10.1016/j.postharvbio.2019.03.006, Elsevier, paywalled | 'Micro Tom'; detached fruit harvested at MG and breaker, held at 20 C in the dark with an ethanol-vapour pad; air control, time points, units and figure ID not verifiable from the record | **Possible new postharvest cluster if an untreated control exists**: metadata-only full-text check needed |
| S5-4 | Wang N, Liu D, Tanase K, Shikata M, ... Ezura H 2018, Plant Growth Regul 86:297-309, doi:10.1007/s10725-018-0429-x, paywalled | Micro-Tom EMS population (Tsukuba cluster); whether WT fruit ethylene was measured is unverified | Lead, Tsukuba (seen cluster) |
| S5-5 | Luengwilai K, Beckles DM, Saltveit ME 2012, Postharvest Biol Technol 63:123-128, doi:10.1016/j.postharvbio.2011.06.017 | Detached MG fruit, hot-water pre-treatments, 14 d chilling then 20 C; ethylene measurement unverified | Lead, UC Davis; chilling arms out of domain |

## Excluded (reason)

Hu 2023 SlGT31 Dryad (Ailsa Craig); Nakamura 2011 (Momotaro); Okabe 2012 (no fruit ethylene); Choi 2022 (attached
fruit, no ethylene gas); Huther 2018 (no ethylene); Orsi 2022 (carotenoids only); Chaves 1998 (cv. Kada); Anas 2022
(F1 crosses, no ethylene); Li 2019 Food Chem (metabolites); Luengwilai 2012 metabolite paper
(10.1016/j.postharvbio.2011.05.014; no ethylene in record); Konagaya 2020 (Micro-Tom not stated); Almeida 2015
(tocopherol); Tobaruela 2021 figshare and Mitalo 2023 (already known); KoreaScience, Mendeley and J-STAGE Japanese
hits (no Micro-Tom ethylene series).

## Gaps

SciELO, the AGRIS search page and CNKI could not be queried directly (domain-limited web searches used instead);
full texts of S5-3 to S5-5 not reached; page 2 of two J-STAGE queries not read.
