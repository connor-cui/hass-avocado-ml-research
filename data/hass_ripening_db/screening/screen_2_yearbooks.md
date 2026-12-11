# Screen 2 of 4: grower-industry yearbooks and congress proceedings

Screener: AI (Claude), 2026-12-11. Protocol: `data/hass_ripening_db/protocol_database.json`.
Rules followed: titles, design sentences and Materials and Methods only. No results, tables or
figures of measurements recorded. Where an abstract/summary states results: "has results: not recorded".

Status: COMPLETE for this pass (about 60 tool calls). 51 candidate entries + about 40 title-only flags. Grades marked ? are provisional (Methods excerpt incomplete or title only).

## Tables of contents scanned (titles only)
- NZAGA Annual Research Report TOCs 2001, 2002, 2003, 2004, 2005, 2006, 2007 (avocadosource.com/Journals/NZAGA/...)
- WAC VII (2011) TOC, postharvest sections 11-12 (avocadosource.com/wac7/wac7_toc.htm)

## Candidate log (appended as screened)

### Dixon2004_fruitage
- citation: Dixon J, Smith DB, Elmsly TA (2004) Fruit age, storage temperature and maturity effects on Hass avocado fruit quality and ripening. NZAGA Annual Research Report 4:47-53.
- URL: http://www.avocadosource.com/Journals/NZAGA/NZAGA_2004/NZAGA_2004_47.pdf ; access: open; country: New Zealand (Bay of Plenty)
- season/maturity: 3 orchards x 3 harvests (21-24 Oct 2003, 16-18 Dec 2003, 9-11 Feb 2004); dry matter measured per harvest (20 fruit)
- storage: 2 C or 5 C (85% RH) for 28 or 42 d; plus non-stored control
- ripening T: 19.5 C +/- 1, 60% RH
- arms: storage T (2, 5 C) x duration (28, 42 d) + no-storage control, x harvest, x orchard
- endpoint: eating ripe = hand squeeze equivalent to firmometer >= 85 (300 g weight); firmness assessed daily by hand squeeze
- sampling: daily; n = 100 fruit (5 trays of 20) per orchard per harvest per treatment
- same harvest across conditions: yes
- grade: A (>= 2 storage histories incl. none, same harvest); need to confirm days-to-ripe is reported (not checked: results not opened)
- sections opened: title, Materials and Methods (pdftotext). exposure: none
- PDF: D:/hass_ripening_db_sources/Dixon2004_fruitage/

### Lallu2004_waterloss
- citation: Lallu N, Punter M, Haynes G, Pidakala P, Burdon J (2004) Role of water loss in ripening of Hass avocados. NZAGA Annual Research Report 4:70-79.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2004/NZAGA_2004_70.pdf ; open; NZ (Katikati)
- season: single harvest 30 Jan 2004; count 23
- storage: none (held at 20 C from harvest)
- ripening T: 20 C; arms: high RH (>95%) control vs low RH (<20%) imposed during one of 4 ripening phases; ethylene absorbent in chambers
- endpoint: ripening phases by ethylene/respiration of 96 individual fruit; ripeness endpoint not seen in Methods section read (truncated)
- same harvest: yes; grade: B (one temperature, one storage history; control arm usable if days to ripe reported)
- sections opened: title, Methods (first ~2200 chars). exposure: none; note search snippet stated a general finding of this paper (results-level sentence, no numbers) -> logged
- PDF: D:/hass_ripening_db_sources/Lallu2004_waterloss/

### NZAGA 2003 PDFs with unreadable text layer (custom font encoding; need page-image OCR before methods can be screened)
Design inferred from title only; grade provisional.
- Dixon2003_storagetemp: Dixon J, Pak HA, Smith DB, Elmsly TA, Cutting JGM (2003) New Zealand avocado fruit quality: the impact of storage temperature and maturity. NZAGA ARR 3. http://www.avocadosource.com/Journals/NZAGA/NZAGA_2003/NZAGA_2003_06.pdf. Title implies >= 2 storage temperatures x maturity -> provisional A/B. Likely ripening ~20 C (NZ standard). Downloaded.
- Dixon2003_fruitage: Dixon J et al. (2003) Fruit age management: the key to successful long distance export of NZ avocados. NZAGA ARR 3. .../NZAGA_2003_08.pdf. Provisional B.
- Dixon2003_ethylene: Dixon J, Elmsly TA, Smith DB (2003) The effect of ethylene treatment on fruit quality and ripening for late season Hass avocados stored up to 6 weeks. .../NZAGA_2003_11.pdf. Storage durations up to 6 wk -> provisional A (storage histories); ethylene = treated arm.
- Lallu2003_prepack: Lallu N, Yearsley C, Punter M, Billing D, Francis K, Pidakala P (2003) Effects of prepacking holding temperatures on shelf life of Hass avocados. .../NZAGA_2003_15.pdf. Companion of Yearsley 2002 (NZAGA_2002_15, SEEN). Provisional A (holding temperatures). Seen-status: related to seen source; this report itself not in seen lists.

### Lemmer2009_softening
- citation: Lemmer D, Malumane TR, Kruger FJ (2009) Quantification of the respiration and softening rates of South African avocados of increasing maturity stored at different temperatures. SAAGA Yearbook 32:32-35.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2009/SAAGA_2009_32_PGS_32-35_Lemmer%20et%20al.pdf ; open; South Africa (Nelspruit packhouse)
- season/maturity: 2008 season; 3 maturity levels by moisture content 75, 70, 65%
- storage: 4, 5, 6, 7 C, firmness every 4 d over 50 d storage (softening DURING storage)
- ripening T: none stated in Methods read (measurements during cold storage)
- arms: 12 = 3 maturities x 4 storage T; untreated
- endpoint/firmness: Sinclair IQ desktop firmness meter, iQ units, 72 fruit/sample mean
- sampling: firmness every 4 d; respiration every 2nd day; n = 72 fruit (firmness), 2x10 boxes (respiration)
- same harvest across conditions: yes within maturity level
- grade: B (firmness time course at 4 constant temperatures, but cold-storage temperatures 4-7 C, not a ripening temperature; useful as low-T softening curves)
- sections opened: title, Methods. exposure: none (search snippet described the design only)

### Blakey2009_coldchain
- citation: Blakey RJ, Bower JP (2009) The importance of maintaining the cold chain for avocado ripening quality. SAAGA Yearbook 32:48-52.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2009/SAAGA_2009_32_PGS_48-52_Blakey%20Bower.pdf ; open; South Africa (Howick, KZN Midlands)
- season/maturity: picked 2 Jul, 22 Jul, 11 Aug; moisture contents given per harvest
- storage: 2 storage temperatures x 5 treatments (delayed cooling 1 d; cold-chain breaks at 5, 10, 20 d; control); cultivar statement in Methods read was "local grade fruit" (Hass assumed from series, CONFIRM)
- ripening T: not reached in Methods excerpt (truncated) - check
- endpoint: respiration, ethylene measured; ripening endpoint not seen in excerpt
- n: 10 fruit per treatment, each fruit a replicate
- same harvest: yes per harvest date
- grade: provisional A (2 storage temperatures, same harvest) if days to ripe reported; confirm cultivar
- sections opened: title, Methods (partial). exposure: none

### Kok2010_lowtemp
- citation: Kok RD, Bower JP, Bertling I (2010) Low temperature shipping and cold chain management of Hass avocados: an opportunity to reduce shipping costs. SAAGA Yearbook 33:33-37.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2010/SAAGA_2010_33_PG_33.pdf ; open; South Africa (Wartburg, KZN)
- storage: 28 d simulated shipping at 1 C or 5.5 C; cold-chain break treatments (delayed cooling 24 h; 8-h breaks at d 5, 10, 20); waxed vs unwaxed; 1-MCP vs untreated
- ripening T: not in excerpt (check)
- n: 10 fruit per treatment combination
- same harvest: yes
- grade: provisional A (2 storage temperatures, same harvest, untreated arms present)
- exposure: a search snippet (Q: Lemmer Kruger 2011) quoted a results sentence attributed to "a separate SAAGA 2010 study on Hass" about 2 C vs 1 C storage (likely this paper or Kok 2011): qualitative, no numbers. LOGGED.
- sections opened: title, Methods

### Kok2011_ultralow
- citation: Kok RD, Bower JP, Bertling I (2011) Ultra-low temperature shipping and cold chain management of Hass avocados: investigation into reducing shipping costs. SAAGA Yearbook 34:13-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2011/SAAGA_2011_34_PG_13.pdf ; open; South Africa (Wartburg)
- season/maturity: one block; harvests 28 Jul 2010 (MC 72%), 2 Sep 2010 (66%), 16 Sep 2010 (60%)
- storage: 28 d at 1 C or 5.5 C; cold chain breaks; waxed/unwaxed; 1-MCP/untreated
- ripening T: not in excerpt (check). n: 10 fruit replicates per combination (per Kok 2010 design)
- grade: provisional A (2 storage temperatures x 3 maturities, same harvest). Related to WAC7 KokRD2011 (likely duplicate/overlap: keep most complete)
- sections opened: title, Methods. exposure: see Kok2010 note

### Lemmer2010_coldchainbreaks
- citation: Lemmer D, Kruger FJ (2010) Effect of cold chain breaks on the ripening and quality of Hass avocados. SAAGA Yearbook 33:14-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2010/SAAGA_2010_33_PG_14.pdf ; open; South Africa
- season/maturity: 2009; moisture content 75, 70, 65%
- storage: 79 treatments; 5 storage temperatures (4,5,6,7,8 C); RA, SmartFresh, CA; 12 cold-chain-break permutations at 6 C (d 5 or 20; 5, 10, 20 h)
- ripening T: not seen; endpoint not seen in excerpt
- grade: provisional A (>= 2 storage temperatures RA, same harvest)
- sections opened: title, Methods. EXPOSURE: two-column text extraction interleaved Results text; respiration-rate statements (mg CO2/kg/h range, qualitative temperature dependence during storage) were seen. No ripening/firmness numbers seen. Source is therefore NOT blind for respiration; flag "partially exposed" for sealing decision.
- note: "Lemmer & Kruger 2015" and "Lemmer 2005" are in the seen lists; this 2010 paper is not, but is the same series.

### Kruger2012_soilmoisture
- citation: Kruger FJ, Magwaza LS (2012) Does orchard soil moisture content at the time of harvest influence the post-storage ripening pattern of Hass avocado fruit? SAAGA Yearbook 35:47-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2012/SAAGA_2012_35_PG_47.pdf ; open; South Africa (Tzaneen)
- season: 2007 trial orchards; SmartFresh hold-back samples 2008-2011 seasons
- storage: immediate ripening vs 30 d at 5 C, then ripening at room temperature
- arms: control vs SmartFresh (1-MCP); immediate vs stored
- endpoint: days to ripen (DTR) per fruit, mean (mDTR); ripening profiles (% ripe per day)
- ripening T: "room temperature" (not specified) -> temperature uncertain
- same harvest across conditions: yes (paired sets per application)
- grade: A-design (2 storage histories, same harvest) but ripening temperature not controlled/stated -> downgrade to B for temperature modelling
- sections opened: title, Methods. exposure: search snippet repeated design only

### Kruger2016_intraseasonal
- citation: Kruger FJ, Lemmer D (2016) Intra-seasonal variation in the ripening rates of South African avocados stored at different temperatures. SAAGA Yearbook 39:130-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2016/SAAGA_2016_39_PG_130.pdf ; open; South Africa
- design: SECONDARY re-analysis of earlier studies (Table 1 lists cultivars, sampling dates, temperature settings); ripening rates expressed as ratios (slowest = 100%); one source (Van Rooyen & Bezuidenhout 2010) digitised from bar charts
- grade: C as a source of absolute days (ratios only); USE AS A POINTER to the underlying Lemmer/Kruger primary datasets and Van Rooyen & Bezuidenhout 2010 (follow up)
- sections opened: title, Methods. exposure: none

### Lemmer2007_lateseason
- citation: Lemmer D, Malumane TR, Ntandane J, Kruger FJ (2007) Extending the storage life of late season Hass avocados ... SAAGA Yearbook 30:7-11.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2007/SAAGA_2007_V30_PGS_7-9,11_Lemmer.pdf ; open; South Africa (Twycross)
- maturity: MC 68%, late-maturing orchard
- storage: 4 months; 5 C month 1 then 4 C; RA vs CA 6:4 vs CA 10:3; fungicides; SmartFresh; sub-samples (monthly?) - not full factorial
- ripening T: not in excerpt; grade: provisional A (multiple storage durations, RA arm) if days-to-ripe reported per removal
- sections opened: title, Methods (partial). exposure: none

### Lemmer2006_extended
- citation: Lemmer D, Malumane RT, Ntandane J, Kruger FJ (2006) Extended storage trials with South African avocados. SAAGA Yearbook 29:10-13.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2006/SAAGA_2006_V29_PGS_10-13_Lemmer.pdf ; open; South Africa
- Hass: Twycross packhouse 25 Aug 2005, MC 68%; stepped storage 5 C (m1), 4 C (m2), 3 C (m3-5); RA vs CA 6/4; SmartFresh at 3 doses + untreated
- evaluations monthly; endpoint "number of days to ripen" (ripening T not in excerpt)
- grade: A (multiple storage durations, same harvest, untreated RA arm) pending ripening T
- sections opened: title, Methods. exposure: none

### Vorster1988_timetemp
- citation: Vorster LL, Toerien JC, Bezuidenhout JJ (1988) The influence of the time temperature interaction on the shelf-life and internal quality of avocados. SAAGA Yearbook 11:61-64.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_1988/SAAGA_1988_PG_61-64.pdf ; open; South Africa (Westfalia)
- Hass in Experiment IID only (Fuerte/Pinkerton elsewhere); storage/precooling regimes (21, 28 d); ripened at ambient/room temperature (not controlled)
- endpoint: inspection for disorders after ripening; shelf-life endpoint not clearly defined in Methods
- grade: B/C (ambient ripening, Hass one sub-experiment)
- sections opened: title, Methods. exposure: none

### Glowacz2018_UKexport
- citation: Glowacz M, Lemmer D, Sivakumar D (2018) Investigating the pre-harvest factors associated with the postharvest quality of Hass avocados exported to the UK. SAAGA Yearbook 41:118-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2018/SAAGA_2018_41_PG_118.pdf ; open; South Africa (10 orchards)
- maturity: 3 harvests (MC ~75, 70, 65%), 2017
- storage: 28 d at "recommended export temperature" (value not stated in excerpt); ripened at ~18 +/- 1 C
- arms: orchard (N level) x harvest time; one storage history
- grade: B (one storage history, one ripening T, multiple maturities/orchards)
- sections opened: title, Methods (two-column interleave showed intro text only). exposure: none

### Kruger2021_CO2
- citation: Kruger FJ, Volschenk GO, Volschenk E (2021) Further observations on the effects that artificial CO2 enrichment has on Hass avocado fruit storage potential. SAAGA Yearbook 44:84-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2021/SAAGA_2021_44_PG_84_11.pdf ; open; South Africa
- storage: 30 d at 5 C; RA vs CO2 0/4/8% on d 3-4 vs sealed balanced atmosphere; 30 mid-season fruit per treatment; ripening T 20 C (per search snippet)
- grade: B (one temperature; RA control arm, treated arms)
- EXPOSURE: search snippet stated a results-level sentence (effect of CO2 on ripening rates; qualitative). LOGGED.

### Mans1995_KZNregimes
- citation: Mans CC, Donkin DJ, Boshoff M (1995) Maturity and storage temperature regimes for KwaZulu/Natal avocados. SAAGA Yearbook 18:102-105.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_1995/SAAGA_1995_PG_102-105.pdf ; open; South Africa
- design: Hass in maturity part only (2 fruit/sample ripened at room temperature, firmometer reading 30 = ripe); storage-regime experiments used Fuerte only
- grade: C for Hass temperature work (room temperature, tiny n); B at best
- sections opened: title, Methods. exposure: none

### Seen / already-inventoried SAAGA items (listed, not re-screened)
- Lemmer & Kruger 2015, SAAGA 38:19 (Maluma vs Hass black cold damage & ripening uniformity; 3-6 C storage, 3 dates 2014): SEEN (in seen lists). Methods were opened in this screen; no results recorded.
- Lutge et al. 2010 SAAGA 33:39 (Fuerte): in seen list (cold_storage_history.md); Fuerte, not Hass.
- Lemmer et al. 2005 SAAGA 28:18-23: SEEN ("Lemmer 2005").
- SAAGA 2012 35:12 Kruger & Lemmer (Maluma & Ryan): not Hass -> exclude. EXPOSURE: Methods extraction interleaved a Discussion sentence comparing Maluma with Hass respiration; search snippet stated a CA/SF firmness result. Logged.

### Other SAAGA titles flagged for later methods screening (titles only, not yet opened)
| source_id | citation (SAAGA Yearbook) | why |
|---|---|---|
| Lemmer2002_1MCP | Lemmer D, Kruger FJ, Malumane TR, Nxudu KY (2002) 1-MCP: an alternative for CA storage of SA export avocados. 25:25-34 | storage x 1-MCP, untreated arms |
| Mare2002_CA | Maré L, Truter AB, Dodd MC, Holcroft DM (2002) CA storage, CO2 shock and/or 1-MCP on Fuerte and Hass. 25:35-44 | "Mare 2002" appears in external_data_sources.md -> SEEN |
| Lemmer2003_SmartFresh | Lemmer D et al. (2003) Semi-commercial evaluation of SmartFresh ... Westfalia 2002. 26:55-64 | commercial storage, days to ripen likely |
| Holcroft2001_filter | Holcroft DM, Kruger L (2001) Modification of ethylene-induced ripening of Hass by an ethylene absorbing filter. 24:45-48 | ripening-chamber trial |
| Oosthuyse2001_maturation | Oosthuyse SA, Donkin D (2001) Maximum maturation stage: post-storage quality of Fuerte and Hass. 24:17-23 | maturity x storage |
| Bower2005_coatings | Bower JP (2005) Coatings and packaging, Hass stored at low temperature for phytosanitary purposes. 28:28-31 | low-T storage |
| Kruger2016_minerals | Kruger FJ, Volschenk O, Lemmer D (2016) Pulp mineral composition and ripening profiles of SA Hass. 39:64 | ripening profiles (days) |
| Kruger2013_rainfall | Kruger FJ et al. (2013) Rainfall, irrigation, fertilizer and ripening. 36:9 | ripening profiles |
| Kruger2014_irrigation | Kruger FJ, Lemmer D (2014) Irrigation design and ripening patterns. 37:56 | ripening profiles |
| Kruger2017_2016season | Kruger FJ, Volschenk E, Volschenk GO (2017) Factors that influence ripening of SA avocados, 2016 season. 40:92 | ripening |
| Kruger2018_TSS | Kruger FJ, Volschenk GO, Volschenk L (2018) TSS-based maturity and ripening prediction. 41:115 | days to ripen vs maturity |
| Kruger2019_TSS | Kruger FJ et al. (2019) TSS-based ripening-efficacy tool. 42:82 | as above |
| Kruger2019_iBA | Kruger FJ et al. (2019) Intermittent balanced atmosphere for SA export avocados. 42:91 | storage atmosphere arms |
| Mathaba2016_colour | Mathaba N et al. (2016) 1-MCP, region, harvest time ... Hass colour during ripening. 39:100 | colour + likely days |
| Smith1984_storagetemp | Smith JHE (1984) Storage temperature studies. 7:36-37 | cultivar unclear |
| Weller1997_vapourheat | Weller PL et al. (1997) Vapour heat treatment of Hass and Fuerte. 20:6-11 | treated arms + controls |
| Woolf1996_heatNZ | Woolf AB et al. (1996) Post-harvest responses of Hass to high temperature treatments: NZ overview. 19:8-10 | review-like; check "Woolf 1995" seen |
| Kruger2011_WAC_holdback | see WAC7 KrugerFJ2011 | commercial 1-MCP hold-back ripening patterns |

## World Avocado Congress proceedings
TOCs scanned (titles only): WAC I (1987), II (1992), III (1995), IV (1999), V (2003), VII (2011), VIII (2015) on avocadosource. WAC VI (2007, Viña del Mar) TOC URL not found (WAC6_TOC.htm 404); WAC IX (Medellín 2019) and X (Auckland 2023) not on avocadosource (not searched further: time budget).

### Hofman1995_WAC3_location
- citation: Hofman PJ et al. (1995) Effects of production location in south-east Queensland on postharvest quality of Hass avocado fruit. Proc. World Avocado Congress III, pp. 316-320.
- URL: https://www.avocadosource.com/WAC3/wac3_p316.pdf ; open; Australia (SE Queensland, 5 orchards, 25-27.5 S)
- season/maturity: 1993; early/mid/late harvests at approx. 24, 29, 34% flesh DM; 5 trees per orchard; prochloraz dip
- storage: none (direct) vs 7 C for 3 weeks
- ripening T: 22 C, humidified ethylene-free air
- arms: 5 orchards x 3 maturities x 2 storage histories
- endpoint: days to eating soft by hand pressure; also respiration/ethylene, colour, CI, disease
- n: 2 fruit per tree x 5 trees = 10 fruit per orchard x harvest x storage
- same harvest across conditions: YES
- grade: A (2 storage histories, same harvest, untreated)
- not in seen lists ("Hofman et al. 2002" is listed but is a different paper)
- sections opened: title, Materials and Methods. exposure: none

### Faubion1992_WAC2_CA (SEEN)
- citation: Faubion DF, Mitchell FG, Mayer G, Arpaia ML (1992) Response of Hass avocado to postharvest storage in controlled atmosphere conditions. Proc. WAC II pp. 467-472.
- URL: https://www.avocadosource.com/WAC2/WAC2_p467.pdf ; California (Santa Paula); 3 harvests 1989-90 (9 Feb, 27 Apr, 2 Jul), same trees
- storage: 5 C air control vs CA combinations, CO2 shock; ripening T not in excerpt
- grade: provisional A (multiple storage durations / harvests) - SEEN: "Faubion et al. 1992" in external_data_sources.md -> not eligible for sealing
- sections opened: title, Methods. exposure: none new

### Lizana1992_WAC2 (exclude: Fuerte)
- WAC II pp. 435-442, "The influence of harvest maturity, type of packing and temperatures on avocado quality" (Lizana LA et al., Chile). Methods: cv. Fuerte only -> EXCLUDE (cultivar).

### Fuchs1995_WAC3_treatments
- citation: Fuchs Y, Zauberman G (1995) Effect of postharvest treatments and storage conditions on avocado fruit ripening and quality. Proc. WAC III pp. 323-330. https://www.avocadosource.com/WAC3/wac3_p323.pdf ; Israel (Volcani)
- methods heading not found by parser; cultivar(s) not confirmed (Israeli work often Fuerte/Ettinger) -> UNSCREENED; open the PDF page images to check if Hass included. Related: "Zauberman & Jobin-Decor 1995", "Zauberman et al. 1977" are in seen lists (different papers).

### Inoue1995_WAC3_Japan (exclude: Fuerte)
- WAC III pp. 366-369; cv. Fuerte; 5/10/25 C. EXCLUDE (cultivar). EXPOSURE: parser included first Results paragraph (respiration/ethylene, Fuerte) - irrelevant cultivar, logged.

### WAC4_p365_altitude (Revista Chapingo Serie Horticultura 5:365-371, 1999, reproduced in WAC IV)
- citation: [authors not captured] (1999) Comportamiento postcosecha de fruta de aguacate cv. Hass con base en la altitud de producción y tipo de floración. WAC IV / Rev. Chapingo Ser. Hortic. 5:365-371.
- URL: https://www.avocadosource.com/WAC4/WAC4_p365.pdf ; open; Mexico (Tacámbaro, Michoacán)
- season: 1996-97 and 1997-98 cycles; altitudes 1400/1700/2100 m; normal vs "aventurera" flowering
- storage / ripening T: not reached in excerpt (check)
- grade: B provisional (one ripening condition likely)
- sections opened: title, Materiales y Métodos (first part). exposure: none

### ObandoParedes2015_WAC8_CA
- citation: Obando Paredes G, Avalos Carranza C, Mendez Vilchez W (2015) Efecto de atmósfera controlada sobre la calidad post-cosecha y tiempo de vida útil de Persea americana var. Hass. Proc. WAC VIII (Lima).
- URL: https://www.avocadosource.com/WAC8/Section_05/ObandoParedes2015b.pdf ; open; Peru (Chao valley); mid-season harvest June 2014
- storage: 6 C, 85% RH, for 28 or 35 d; conventional atmosphere control + 3 CA (5/5, 10/10, 5/10 O2/CO2)
- ripening/shelf: shelf conditions at 20 C after removal
- endpoint: firmness, appearance; shelf-life ("tiempo de vida útil")
- n: 10 fruit x 3 replicates; factorial 4 x 2
- same harvest: yes; grade: A (2 storage durations, control arm, 20 C) if shelf-life days or firmness curve reported
- sections opened: title, Materiales y Métodos. exposure: none
- companion: ObandoParedes2015 (biofilm coating, same congress, https://www.avocadosource.com/WAC8/Section_05/ObandoParedes2015.pdf) - not opened; likely same design, B/A

### Hofman2011_WAC7_below5C
- Hofman P, Marques J, Dann E, Coates L, Stubbings B, Smith L, Dean J, Cooke A (2011) Storage of Hass avocado below 5 C. Proc. WAC VII. https://www.avocadosource.com/WAC7/Section_12/HofmanPeter2011.pdf ; Australia. ABSTRACT ONLY on avocadosource; has results: not recorded. Likely linked to Hort Innovation/HAL AV report (see Marques/Hofman AV projects). Grade: unknown (storage temperatures < 5 C, so potentially A).

### Kruger2011_WAC7_holdback
- citation: Kruger FJ, Volschenk GO (2011) Ripening patterns of South African export Hass avocado hold-back samples from commercial 1-MCP (SmartFresh) applications. Proc. WAC VII.
- URL: https://www.avocadosource.com/WAC7/Section_12/KrugerFJ2011.pdf ; open; South Africa (Tzaneen)
- design: 2008-2010 commercial hold-back cartons: control vs SmartFresh; 2008 all stored 30 d at 5 C; 2009/2010 directly ripened sets plus 30-d 5 C stored sets
- ripening T: "room temperature" (not controlled)
- endpoint: ripening patterns (days to ripen; profiles)
- grade: B (2 storage histories but uncontrolled ripening T); overlaps Kruger2012_soilmoisture (same hold-back programme) -> possible duplicate data
- sections opened: title, Methods. exposure: none

### Marques2011_WAC7_rootstock
- citation: Marques J, Hofman P, Campbell T, Stubbings B (2011) Rootstocks affect quality of Hass avocado fruit after storage. Proc. WAC VII.
- URL: https://www.avocadosource.com/WAC7/Section_12/MarquesJose2011.pdf ; open; Australia (Childers, Hampton QLD; Pemberton WA; Walkamin QLD) 2010/11
- storage/ripening: not reached in excerpt (title says "after storage"; Marques/Hofman standard is storage then ripening at 20-22 C - CHECK)
- arms: 6-10 rootstocks x 4 sites; 6-10 single-tree replicates; 20 fruit per tree
- grade: B provisional (one storage history; many groups)
- note: Marques 2011 "How to store partially ripened Hass" is SEEN; this rootstock paper is a different paper (not in seen lists, but same author/year -> check carefully before sealing)
- sections opened: title, Methods (partial). exposure: none

### WAC titles flagged (not opened; titles only)
| source_id | citation | note |
|---|---|---|
| Kok2011_WAC7 | Kok RD, Bower JP, Bertling I (2011) Enhancement of Hass shelf life using ultra-low temperature shipping or 1-MCP and cold chain management. WAC VII Section_12/KokRD2011.pdf | duplicate of Kok2011_ultralow (SAAGA) likely |
| Burdon2011_WAC7 | Burdon J et al. (2011) Fruit carbohydrate content and quality of NZ-grown Hass. WAC VII Section_11/BurdonJ2011.pdf | NZ, ripening at 20 C likely |
| Ferreyra2011_WAC7 | Ferreyra R et al. (2011) Predictive modeling of postharvest avocado quality (var. Hass). WAC VII Section_11/FerreyraRaul2011.pdf | Chile; storage then ripening |
| Yearsley2003_WAC5_DCA | Yearsley CW, Lallu N, Burmeister D, Burdon J, Billing D (2003) Can dynamic CA storage be used for Hass? WAC V Papers/WAC5_p659.pdf | same as NZAGA 2003_12 (duplicate) |
| Undurraga2003_WAC5 | Undurraga P, Olaeta JA, Opazo G (2003) Histological/biochemical disorders of Hass in cold storage at two maturity stages. WAC V presentation/abstract | related to Undurraga 2007 (SEEN) |
| OsunaGarcia2003_WAC5 (x4 abstracts) | Osuna-Garcia JA, Beltran JA (2003) 1-MCP / refrigeration temperature x 1-MCP to prolong storage of Hass, Nayarit. WAC V Abstracts A-92..A-95 | abstracts only; "Osuna-Garcia 2005/2017" SEEN; EXPOSURE: search snippet stated A-95 result (1-MCP extended shelf life by a stated number of days). Logged; not recorded here. |
| Ochoa2003_WAC5 (x4 abstracts) | Ochoa S, Beltran JA (2003) 1-MCP + ethylene/temperature in Hass, Michoacán; simulated storage/transport; Mexico-Europe shipping. WAC V A-54, A-56, A-57, A-101, A-106 | abstracts only |
| Zoffoli2003_WAC5 | Zoffoli JP, Callejas MJ, Beltran JA (2003) Harvest maturity and storage period of Hass influence 1-MCP effectiveness. WAC V A-110 | Chile; abstract only |
| White2003_WAC5 | White A, Cox K, Woolf A, Arpaia ML (2003) Uses of 1-MCP for improving Hass storage quality. WAC V A-130 | abstract; "Cox et al. 2004" SEEN (related) |
| Shachnai2003_WAC5 | Shachnai A (2003) MA/MH packaging for storage and ripening of Hass. WAC V A-185 | abstract |
| Mathaba2015_WAC8 | Mathaba N, Mlimi J, Ntandane MJ, Mafeo TP, Kruger FJ (2015) Effect of orchard slope, harvest time, ripening temperature on de-synchronization of Hass skin colour. WAC VIII Section_05 abstracts | RIPENING TEMPERATURE trial - HIGH PRIORITY; abstract only in proceedings; find full paper (likely SAAGA 2015/2016 Mathaba) |
| Escobedo2015_WAC8 | Escobedo V, Vasquez K, Billing D, Burdon J (2015) Peruvian Hass CA storage preliminary. WAC VIII abstract | |
| Burdon2015_WAC8 | Burdon J (2015) CA storage of NZ Hass. WAC VIII abstract only | |
| Mazhar2015_WAC8 | Mazhar M, Joyce D, Hofman P, Collins R, Thanh N (2015) Fruit holding temperature and bruise expression, Hass. WAC VIII abstract | ripening/holding temperatures; bruising focus |
| Parodi2015_WAC8 | Parodi G, Benavides L, Baltazar M (2015) Pedicel protection of Hass in cold storage. WAC VIII abstract | Peru |
| WAC1_p146 | (1987) A storage temperature regime for South African export avocados. WAC I | cultivar unknown (likely Fuerte) |
| WAC2_p494 | (1992) Effect of conditioning temperatures, intermittent warming and high CO2 on ripening and chilling injury control in Hass. WAC II abstract | |
| WAC3_p362 | (1995) N,O-carboxymethyl chitosan (Nutrasave) on Hass during cool storage. WAC III | coating, control arm |
| WAC3_p307 | (1995) Fruit mineral concentrations and postharvest quality of Hass. WAC III | likely Hofman/Australia |
| WAC4_p359 | (1999) Envase de cartón corrugado y embalaje ... aguacate cv. Hass. WAC IV | Mexico |

## SAAGA, second batch (ripening-temperature and treatment trials)

### Mathaba2015_colour  (RIPENING-TEMPERATURE TRIAL)
- citation: Mathaba N, Mafeo TP, Kruger FJ (2015) The skin colouring problem of Hass avocado fruit during ripening. SAAGA Yearbook 38:51-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2015/SAAGA_2015_38_PG_51.pdf ; open; South Africa (Kiepersol)
- season/maturity: early (May 2014), mid (Jun 2014), late (Jul 2014); two blocks (upper vs lower slope)
- storage: 5.5 C for up to 28 d
- ripening T: 16, 21 and 25 C
- arms: 3 harvests x 2 slopes x 3 ripening temperatures; untreated
- endpoint/firmness: firmness (instrument not in excerpt) + colour at 0, 2, 4, 6, 8 d of ripening
- same harvest across ripening temperatures: YES
- grade: A (>= 2 ripening temperatures, same harvest) - firmness time course (8 d window may be censored for 16 C)
- seen status: not in seen lists, BUT same ARC programme as Sibuyi 2018 thesis and Sibeko 2024 (both SEEN) - possible data overlap; check before sealing. WAC VIII abstract (Mathaba et al. 2015, orchard slope/harvest time/ripening temperature) is the congress version (duplicate).
- sections opened: title, Methods. exposure: none for this paper (search snippets exposed SAAGA 2017 and Ledwaba thesis, see below)

### Mathaba2017_colour
- citation: Mathaba N, Mathe S, Mafeo TP, Tesfay SZ, Mlimi J (2017) Complexities of Hass avocado skin colour change during ripening. SAAGA Yearbook 40:129-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2017/SAAGA_2017_40_PG_129.pdf ; open; South Africa (Kiepersol)
- Exp 1: harvest (Apr, Jun, Aug 2016) x 1-MCP (300 ppm, 16 h, 16 C) vs control; 28 d at 5.5 C; ripened 21 C; firmness + colour at 0, 2, 4, 6, 8, 10 d
- Exp 2: harvest (early/mid) x slope x girdling (Feb 2016) - ripening conditions beyond excerpt (search snippet implies ripening temperature was a factor somewhere in the paper)
- grade: B for Exp 1 (one storage, one ripening T, control arm); possibly A if Exp 2 uses >= 2 ripening temperatures (CHECK)
- EXPOSURE: search snippet stated a results-level sentence about the effect of ripening temperature on Hass skin colour (colour only, no firmness/time numbers). Logged; colour result not recorded.
- sections opened: title, Methods (partial)

### Mathaba2016_1MCPcolour
- citation: Mathaba N, Mathe S, Tesfay SZ, Mafeo TP, et al. (2016) Effect of 1-MCP, production region, harvest time, orchard slope and fruit canopy position on Hass colour development during ripening. SAAGA Yearbook 39:100-?.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2016/SAAGA_2016_39_PG_100.pdf ; open; South Africa (Tzaneen, Limpopo; Hazyview, Mpumalanga)
- Exp 1: mid (Jun 2015) and late (Aug 2015); 1-MCP vs control; 28 d at 5.5 C; ripened 21 C
- Exp 2: early/mid/late 2015 x 2 regions x slope; 28 d at 5.5 C; ripening T beyond excerpt
- grade: B (one storage history, one ripening T seen); many groups (harvest x region)
- sections opened: title, Methods (partial). exposure: none

### Lemmer2003_SmartFresh
- citation: Lemmer D et al. (2003) Semi-commercial evaluation of SmartFresh with South African export avocados in static containers at the Westfalia packhouse during 2002. SAAGA Yearbook 26:55-64.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2003/SAAGA_2003_PG_55-64.pdf ; open; South Africa (Westfalia)
- Hass counts 18 and 12; SmartFresh 300/500 ppb (16 h; one 8 h) vs untreated control (same batch) vs CA 6/4
- storage/ripening T: beyond excerpt (check); grade: B provisional (untreated control arm, likely one storage regime)
- sections opened: title, Methods (partial). exposure: none

### Lemmer2002_1MCP
- citation: Lemmer D, Kruger FJ, Malumane TR, Nxudu KY (2002) 1-MCP: an alternative for controlled atmosphere storage of South African export avocados. SAAGA Yearbook 25:25-34.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2002/SAAGA_2002_PG_25-34.pdf ; open; South Africa. Methods heading not detected by parser -> UNSCREENED (open page images). Provisional B.

### Holcroft2001_filter
- citation: Holcroft DM, Kruger L (2001) Modification of ethylene-induced ripening of Hass avocados by an ethylene absorbing filter. SAAGA Yearbook 24:45-48.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2001/SAAGA_2001_PG_45-48.pdf ; South Africa
- design: air vs air+filter vs 10 ppm C2H4 vs C2H4+filter; 6 reps x 10 fruit; flow-through at 4.5 C (per figure captions)
- grade: B/C (single storage temperature 4.5 C with ethylene; ripening endpoint unclear)
- exposure: figure captions (no values) seen.

### Oosthuyse2001_maturation
- citation: Oosthuyse SA, Donkin D (2001) Maximum maturation stage: factors affecting the post-storage quality of fruits taken from a Fuerte and Hass orchard. SAAGA Yearbook 24:17-23.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2001/SAAGA_2001_PG_17-23.pdf ; South Africa (Mooketsi)
- design: tree-level quality (GQP) vs fruit weight/moisture; post-storage quality, not ripening time
- grade: C (no ripening-time endpoint evident)
- EXPOSURE: text extraction showed a Hass model-fitting table (quality %, not ripening/firmness). Logged.

### Bower2005_coatings
- citation: Bower JP (2005) The effect of coatings and packaging on fruit quality in avocado cv Hass stored at low temperature for phytosanitary purposes. SAAGA Yearbook 28:28-31.
- URL: https://www.avocadosource.com/Journals/SAAGA/SAAGA_2005/SAAGA_2005_V28_PGS_28-31_Bower.pdf ; South Africa (Limpopo, KZN consignments)
- arms: control (brushed), waxed, polypropylene bags; counts 14-20; 5 single-fruit replicates; low-temperature (phytosanitary) storage - temperature beyond excerpt
- grade: B provisional (control arm, one storage regime)
- sections opened: title, Methods (partial). exposure: none

## CAS Yearbooks (California Avocado Society)
TOCs scanned (titles only): all 96 yearbook TOCs 1915-2010s on avocadosource (CAS_Yearbooks.htm).

### Erickson1964_humidity
- citation: Erickson LC, Kikuta Y (1964) Ripening Hass avocados in high and low humidities. CAS Yearbook 48:90-91.
- URL: https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_90-91.pdf ; open; California
- design: mature Hass picked 17 July; ripened at 18 C either in jars with humidified air or on open shelf; weighed at each sampling
- endpoint: softening (days) - details beyond design sentence not read
- grade: B (one ripening temperature, no storage, 2 humidity arms; same harvest)
- seen status: companion of Erickson & Yamashita 1964 (SEEN, CAS 48:92-95), same issue/lab -> treat as seen-adjacent; not itself in seen lists
- EXPOSURE: an earlier search snippet stated the softening-timing result qualitatively ("a few days sooner" in one humidity); design-sentence filter also passed one weight-loss/appearance sentence. Logged: NOT blind.

### Arpaia1990_CAS_CA
- citation: Arpaia ML, Faubion D, Mitchell FG, Mayer G (1990) The use of controlled atmosphere for long-term storage of Hass avocados (progress report). CAS Yearbook 74:43-48.
- URL: https://www.avocadosource.com/CAS_Yearbooks/CAS_74_1990/CAS_1990_PG_043-048.pdf ; open; California (Santa Paula)
- design: harvests 9 Feb, 27 Apr, 2 Jul 1990; 5 C storage, air vs CA; evaluated after 0, 3, 6, 9 weeks; ethylene 10-20 ppm then 5 d at 20 C
- grade: A-design (multiple storage durations incl. 0, same harvest, ripening 20 C) but endpoint is quality after fixed 5 d (not days-to-ripe) -> B
- seen status: same trial as Faubion 1992 WAC II (SEEN) -> duplicate; keep most complete
- EXPOSURE: one conclusion sentence (CO2 shock effect, qualitative) seen. Logged.

### Erickson1970_overmaturity
- citation: Erickson LC, Eaks IL, Porter GG (1970) Over-maturity in Hass avocados. CAS Yearbook 54:62-65. https://www.avocadosource.com/CAS_Yearbooks/CAS_54_1970/CAS_1970_PG_062-065.pdf
- design: late-season Ventura County fruit (1969 categories ripe/intermediate/green; 1970 fruit received 28 Sep, 4 Nov); oil, volatiles, taste
- grade: C (no clear ripening-time endpoint in design); Eaks co-author (Eaks papers SEEN but this one not listed)
- exposure: none

### Eaks1966_ethylene
- citation: Eaks IL (1966) The effect of ethylene upon ripening and respiratory rate of avocado fruit. CAS Yearbook 50:128-133. https://www.avocadosource.com/CAS_Yearbooks/CAS_50_1966/CAS_1966_PG_128_133.pdf
- design: fruit at 68 F (20 C) in respiration chambers, ethylene doses; cultivar not stated in excerpt (CHECK; Eaks often Fuerte/Hass)
- grade: B if Hass (one temperature, ethylene arms + air control); Eaks 1978/1980/1983 SEEN, this 1966 paper not listed
- exposure: none

### CAS titles flagged, not opened
- CAS 1975-76 59:73-76 "Low temperature storage of ripe avocado fruit" (download failed at guessed URL; cultivar unknown; post-ripe storage - likely C)
- CAS 1979 63:79-80 Young RE "Ripening avocado fruit" (extension article; no methods heading; likely C)
- CAS 1987 71:193-198 Nothnagel "How avocado fruits soften during ripening" (review-like; C)
- CAS 1993 77:79-88 "Studies in the postharvest handling of California avocados" = "Arpaia 1993" (SEEN)
- CAS 1964 48:92-95 Erickson & Yamashita (SEEN)
- CAS 1929/1941/1942 Fuerte studies: exclude (cultivar)

## Australia: Hort Innovation / HAL AV project final reports
- AV18000_bestpractice: Ainsworth N et al. (c. 2023) Implementing best practice of avocado fruit management and handling ... farm to ripening DC. Hort Innovation final report AV18000. https://era.dpi.qld.gov.au/id/eprint/14410/1/final-report--av18000.pdf ; open. Methodology: supply-chain benchmarking (>= 40 chains/yr, 90% Hass) Feb 2019-2023; duplicate samples stored extra 14 d at 5 C before ripening; quality at medium-soft ripe. Endpoint = quality, not days to ripe; ripening T commercial (uncontrolled). Grade C (possibly B if ripening days logged). exposure: none.
- AV15009_report: Joyce D et al. Supply chain quality improvement - technologies and practices to reduce bruising. Hort Innovation AV15009. https://era.daf.qld.gov.au/id/eprint/9394/1/av15009-final-report-complete.pdf ; open (216k chars). Bruising focus; appendices may contain holding-temperature x ripening experiments (Mazhar et al.). Grade C provisional; appendices not screened.
- AV03005: Harvest temperature effects on postharvest avocado quality (WA, c. 2008). URL https://www.horticulture.com.au/globalassets/hort-innovation/historic-reports/harvest-temperature-effects-on-postharvest-avocado-quality-av03005.pdf returned 404 / blocked to curl. Design per search snippet: harvest temperature, field-heat delays up to 24 h, 14 or 28 d cool storage, ethylene ripening. Provisional B/A. EXPOSURE: search snippet stated the main conclusion (qualitative). Logged.
- AV15010: Hort Innovation final report (supply chain/ripener guidance) - horticulture.com.au blocked to curl; snippet showed only ripener guidance (16-20 C). Not screened. Grade unknown.
- horticulture.com.au blocks automated download (Cloudflare/404) -> AV reports generally need manual download by the student. ERA (Queensland DAF) mirrors some reports and is reachable.

## NZAGA Annual Research Reports, second batch (TOC 2008 also scanned; 2009+ TOCs not on avocadosource)

### Dixon2008_lowtemplimits
- citation: Dixon J, Elmsly TA, et al. (2008) Low temperature limits of New Zealand Hass avocado fruit. NZAGA Annual Research Report 8:111-122.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2008/NZAGA_2008_11.pdf ; open; NZ (Te Puke, Bay of Plenty; 2 orchards)
- season: harvests 8-9 Feb 2007 and 26-27 Apr 2007; 1,100 fruit per orchard per harvest
- storage: 1, 2, 3, 4 or 5 C (+/-0.5), 85% RH, for 14 or 28 d; plus non-stored control
- ripening T: 19.5 +/- 1 C, 65% RH
- arms: 5 storage T x 2 durations + control, x 2 orchards x 2 harvests
- endpoint: (by analogy with Dixon 2004 protocol: hand squeeze ~ firmometer >= 85) - confirm in rest of Methods
- n: 100 fruit (5 trays x 20) per orchard x harvest x treatment
- same harvest: YES
- grade: A (11 storage histories, same harvest) - HIGH VALUE
- sections opened: title, Methods (first ~800 chars). exposure: none

### Dixon2004_PEbags
- citation: Dixon J, Smith DB, Elmsly TA (2004) Quality of Hass avocado fruit after high humidity storage in polyethylene bags. NZAGA ARR 4:54-60.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2004/NZAGA_2004_54.pdf ; NZ (Bay of Plenty, one orchard), harvest 19 Dec 2003
- arms: 4 x 100 fruit: trays/trays control; bagged during storage; (bagged during ripening; both) - storage T/duration and ripening T beyond excerpt (NZ standard ~5 C then ~20 C)
- grade: B (one storage history; control arm)
- exposure: none

### Lallu2005_lateseason
- citation: Lallu N, Burdon J, Haynes G, et al. (2005) Is the poor quality of late season NZ Hass fruit related to fruit characteristics at harvest? NZAGA ARR 5:57-66.
- URL: https://www.avocadosource.com/Journals/NZAGA/nzaga_2005/NZAGA_2005_P57-66.pdf (case of folder may vary) ; NZ (Opotiki; Far North)
- design: repeated harvests Dec 2004-Mar 2005 (2 orchards); 100 fruit per harvest to AIC for storage and quality assessment; storage/ripening conditions beyond excerpt
- grade: B provisional (one storage regime, many harvests)
- exposure: none

### Burdon2007_carbohydrate
- citation: Burdon J, Lallu N, Haynes G, et al. (2007) Carbohydrate status of late season Hass avocado fruit. NZAGA ARR 7:97-102.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2007/NZAGA_2007_11.pdf ; NZ (Te Puke, Katikati; 3 orchards)
- design: fortnightly harvests 20 Dec 2005-1 May 2006; weekly 7 Feb-11 Apr 2007; carbohydrate analyses at harvest (excerpt); ripening assessment unclear
- grade: C provisional (carbohydrate focus) - check whether days to ripe after storage were recorded. "Burdon et al. 2017" SEEN is a different paper.
- exposure: none

### Yearsley2002_airflow
- citation: Yearsley C, Lallu N, Burdon J, Billing D, Punter M, Osman S (2002) Effects of airflows during storage or shipping on shelf life quality of Hass avocados. NZAGA ARR 2:16.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2002/NZAGA_2002_16.pdf ; NZ (4 orchards, packed 18 Jan 2002)
- storage: 4 weeks at 5 C under 4 airflows (0.2-2.0 m/s); then ripening (T beyond excerpt; HortResearch standard 20 C)
- grade: B (one storage temperature/duration; airflow arms); companion of Yearsley 2002 NZAGA_2002_15 (SEEN) -> same authors/season: treat as seen-adjacent
- exposure: none

### NZAGA2008_12_DCA
- citation: [Burdon/Lallu et al.] (2008) Dynamic controlled atmosphere storage of avocados: technology for managing exports? NZAGA ARR 8:123-126.
- URL: https://www.avocadosource.com/Journals/NZAGA/NZAGA_2008/NZAGA_2008_12.pdf ; NZ (4 orchards, harvest 4 Dec 2006, DM 30-36%)
- storage: 6 weeks at 5 C: DCA (<3% O2/0.5% CO2) vs static CA (5/5) vs air (50-60 fruit/orchard)
- ripening T: beyond excerpt; grade: B (one storage duration; air arm)
- exposure: none

### NZAGA2008_08_longterm
- citation: [Everett et al.] (2008) Postharvest fungicide treatments and their effect on long-term storage of avocados from three NZ growing regions. NZAGA ARR 8:85-92. https://www.avocadosource.com/Journals/NZAGA/NZAGA_2008/NZAGA_2008_08.pdf
- design: 3 regions (harvest 3, 10, 18 Dec 2008); fungicide dips; long-term storage; rot focus. Grade C/B (rots endpoint). exposure: none

### NZAGA titles flagged (not opened)
| source_id | citation | note |
|---|---|---|
| Yearsley2003_DCA | Yearsley CW et al. (2003) Can DCA storage be used for Hass? NZAGA ARR 3:12 (also WAC V p659) | duplicate pair |
| Dixon2003_humidity | Dixon J et al. (2003) Quality after high humidity storage and/or exogenous ethylene removal. NZAGA ARR 3:14 | text layer may be garbled like other 2003 PDFs |
| Dixon2004_Freshaway | Dixon J et al. (2004) Quality after storage in MA Freshaway bags. NZAGA ARR 4:80 | control arm |
| Dixon2005_coating | Dixon J et al. (2005) Alobua FC-12 coating, late season Hass shelf-life. NZAGA ARR 5:51 | shelf-life endpoint |
| Dixon2005_picktopack | Dixon J et al. (2005) Increasing pick to pack times increases ripe rots. NZAGA ARR 5:43 | delay arms; EXPOSURE: search snippet stated conclusion (qualitative). Logged |
| Dixon2007_rootstock | Dixon J et al. (2007) Effect of rootstock cultivar on ripe fruit quality. NZAGA ARR 7:09 | |
| Elmsly2007_timeofday | Elmsly TA et al. (2007) Time of day of harvest and ripe fruit quality. NZAGA ARR 7:10 | snippet showed design only (28 d at 4 C, ripen 20 C) -> B |
| Elmsly2007_Biocoat | Elmsly TA et al. (2007) Biocoat coating and ripe rots. NZAGA ARR 7:12 | |
| Pak2001_earlyseason | Pak HA, Dawes HM (2001) Ripe fruit quality of early season fruit and factors influencing maturity. NZAGA ARR 1:06 | |
| Pak2003_rainfall / Pak2003_earlymaturity | NZAGA ARR 3:03, 3:07 | standard 5 C/20 C protocol likely |
| Mandemaker2006_drop | Mandemaker AJ et al. (2006) Drop heights/harvest methods and quality. NZAGA ARR 6:97-104 | |
| Dixon2001_outturn | Dixon J (2001) Fruit quality disorders at out-turn in USA. NZAGA ARR 1:07 | snippet: reference protocol 5 d at 7 C then 20 C to firmometer >= 85 |

## Chile / Mexico / Latin America (English or Spanish proceedings and avocadosource Chile_Papers_A-Z)
Note: avocadosource "Chile_Papers_A-Z" is mostly university theses (memorias de título) - overlaps the theses screener; listed here because found via this collection.

### Quezada2005_CA
- citation: Quezada Tobar DS (2005) Efecto de la atmósfera controlada y manejo de temperatura en la calidad de palta Hass. Memoria de Título, Universidad de Chile.
- URL: https://www.avocadosource.com/papers/Chile_Papers_A-Z/P-Q-R/QuezadaDiana2005.pdf ; open; Chile (Pomaire orchard; INIA La Platina)
- maturity: single harvest 28 Oct 2003, 24.5% DM (= 9.9% oil)
- storage: 4 and 6 C, air vs CA (O2/CO2 combinations), 20/30/45 d (storage design per search snippet; confirm in thesis)
- ripening: "período de exposición y venta (PEV)" after storage, 20 fruit with ethylene + 20 without; PEV temperature beyond excerpt
- n: 10 fruit per removal; 40 for PEV
- same harvest: YES; grade: A provisional (2 storage temperatures x 3 durations, air arm)
- sections opened: title, index, Materiales y Método (first ~900 chars). exposure: none
- not in seen lists

### Chile items already SEEN (listed, not re-screened)
- Canessa thesis (CanessaPietro0000.pdf): SEEN (design-screened before). Search snippet repeated its design (2 maturities, 20/25/30 d cold storage, softening at room temperature) - no results.
- Mondaca 2003, Bravo 1997, Gomez 2000, Angulo 1999, Ceroni 2004: in external_data_sources.md -> SEEN. Search snippet repeated Ceroni design (5 C for 6, 21, 35 d, ripen 20 C) and an Angulo general conclusion (qualitative). Logged.
- Undurraga 2007: SEEN (design-screened before); WAC V Undurraga et al. 2003 abstract is related.

### Chile items excluded or abstract-only
- Echeverria1988_thesis (cv. Fuerte) - EXCLUDE (cultivar)
- Maibee1993_thesis (cv. Fuerte) - EXCLUDE (cultivar)
- Frias1995_abs: Frías M (1995) Evaluación de distintas modificaciones atmosféricas en la conservación de paltas cv. Hass. Abstract only on avocadosource (https://www.avocadosource.com/papers/Chile_Papers_A-Z/D-E-F/FriasMarcia1995_ABS.pdf); has results: not recorded. Grade unknown (MA storage).
- Berger1982_abs: Berger H et al. (1982) Almacenamiento de paltas cv. Fuerte y Hass en atmósfera controlada, modificada y refrigeración común. Abstract only (https://www.avocadosource.com/papers/Chile_Papers_A-Z/A-B-C/BergerHorst1982_ABS.pdf); has results: not recorded. Grade unknown; Hass arm present.

### Mexico
- WAC V (2003) Osuna-Garcia & Beltran and Ochoa & Beltran abstracts (listed in WAC table). Full papers are journal articles (Osuna-Garcia 2005 SEEN).
- WAC4_p365_altitude (Rev. Chapingo 1999), listed above.
- Mexican congress proceedings in English (e.g., Congreso Nacional/Latinoamericano del Aguacate) not found online in the time budget.

## Florida State Horticultural Society Proceedings
- Searched (titles/snippets only). No Hass ripening study found; FSHS avocado postharvest papers use Florida West-Indian/hybrid cultivars (e.g., 'Monroe', 'Lula', 'Taylor', 'Booth') -> EXCLUDE (cultivar). Example: Sargent et al. 2010 FSHS 123 ('Monroe'); Hatton 1963 FSHS 76:370-374 ('Lula','Taylor'). EXPOSURE (irrelevant cultivars): snippets stated 1-MCP delay values for 'Monroe' and storage-temperature findings of a USDA Florida report (Hatton, Reeder & Campbell, AgEcon mrr697). Logged.

## Israel (Alon Hanotea)
- Not searched online in depth: Alon Hanotea is a Hebrew grower journal; no English full texts surfaced on avocadosource or in searches. GAP: needs a Hebrew-language search or library request. Israeli WAC papers (Fuchs & Zauberman 1995 WAC III) listed above.

## Other pointers found during screening (outside this screener's scope; pass to journal/thesis screeners)
- ASHS 2016 abstract 25135 "The influence of ripening temperature on Hass fruit quality" (https://ashs.confex.com/ashs/2016/webprogram/Paper25135.html) - precursor of Arpaia et al. 2018 (SEEN).
- Ledwaba (2025, Univ. Limpopo dissertation; ulspace.ul.ac.za) - Hass, Maluma-Hass, Carmen-Hass x harvest time x ripening temperature (16/21/25 C type design). EXPOSURE: search snippet stated a colour result at 25 C (colour only). Logged.
- Mathe et al. (ISHS Acta Hort, 1-MCP x harvest season, Hass colour/ripening) - EXPOSURE: snippet stated a qualitative 1-MCP result. Logged.
- Van Rooyen & Bezuidenhout (2010) - original data behind Kruger2016_intraseasonal (bar charts, ripening at different temperatures?) - locate.
- Horticulturae 6:11 (2020), ERA Qld eprint 7419 - Australian Hass paper (not opened).
- WUR edepot 503785 (GreenCHAINge ripening 18-22 C report) - "Westra & Paillart 2018"/"Woltering & Paillart 2019" are SEEN; this report likely the same programme. EXPOSURE: snippet stated a shelf-life extension range. Logged.

## Sites blocked / slow / not reached
- horticulture.com.au: curl blocked; WebFetch 404 for AV03005 PDF; AV15010 not retrieved. Manual download needed.
- avocadosource WAC6 (2007) TOC: URL not found; WAC IX (2019) and X (2023) proceedings not on avocadosource.
- avocadosource NZAGA TOCs after 2008: not found (404).
- NZAGA 2003 PDFs (03_06, 03_08, 03_11, 03_15 at least): text layer uses an unreadable custom font encoding; need page-image OCR to screen Methods.
- Some short CAS articles and Lemmer 2002, Fuchs 1995: no detectable Methods heading -> unscreened beyond title.

## Exposure log (accidental results exposure; per source)
| source_id | what was seen | how |
|---|---|---|
| Lemmer2010_coldchainbreaks | respiration-rate statements during storage (range in mg CO2/kg/h, qualitative T dependence) | two-column PDF text interleaved Results into Methods extract |
| SAAGA2012_p12 (Maluma/Ryan; not Hass) | Discussion sentence comparing respiration vs Hass; CA/SF firmness-loss conclusion | text interleave + search snippet |
| Kok2010_lowtemp / Kok2011_ultralow (attribution uncertain) | qualitative sentence on 2 C vs 1 C storage outcome | search snippet |
| Kruger2021_CO2 | qualitative CO2-on-ripening-rate sentence | search snippet |
| Erickson1964_humidity | qualitative softening timing by humidity; weight-loss sentence | search snippet + design filter |
| Arpaia1990_CAS_CA | qualitative CO2-shock conclusion | design filter |
| Mathaba2017_colour | qualitative ripening-temperature effect on colour | search snippet |
| Oosthuyse2001_maturation | Hass model-fit table (quality %) | text extract |
| Holcroft2001_filter | figure captions (no values) | text extract |
| Inoue1995_WAC3_Japan (Fuerte) | first Results paragraph | parser overrun |
| OsunaGarcia2003_WAC5 A-95 | 1-MCP shelf-life extension (days) | search snippet |
| Lallu2004_waterloss | qualitative water-loss/ripening conclusion | search snippet |
| Dixon2005_picktopack | qualitative conclusion (pick-to-pack delay and rots) | search snippet |
| AV03005 | qualitative main conclusion | search snippet |
| Ledwaba 2025, Mathe ISHS, WUR 503785, Sargent 2010, Hatton mrr697 | qualitative/colour/1-MCP or shelf-life statements | search snippets |
| Already-seen sources in snippets (Arpaia 2018, Sibeko 2024, Marques 2011b, Yearsley 2002, Canessa, Ceroni, Angulo) | results statements | search snippets (no change: already seen) |
No ripening-day or firmness numbers from any not-yet-seen Hass source were recorded in this file.

## Summary table (all candidates; grade provisional where marked ?)
| source_id | collection | country | storage histories | ripening T | grade | seen? | exposure |
|---|---|---|---|---|---|---|---|
| Dixon2008_lowtemplimits | NZAGA 2008 | NZ | none; 1-5 C x 14/28 d | 19.5 C | A | no | none |
| Dixon2004_fruitage | NZAGA 2004 | NZ | none; 2/5 C x 28/42 d | 19.5 C | A | no | none |
| Hofman1995_WAC3_location | WAC III | AU | none; 7 C 3 wk | 22 C | A | no | none |
| Mathaba2015_colour | SAAGA 2015 | ZA | 5.5 C 28 d | 16/21/25 C | A | no (overlap risk Sibuyi/Sibeko) | none |
| Lemmer2006_extended | SAAGA 2006 | ZA | stepped 5-3 C, monthly removals, RA/CA | ? | A? | no | none |
| Lemmer2010_coldchainbreaks | SAAGA 2010 | ZA | 4-8 C, RA/SF/CA, breaks | ? | A? | no | partial (respiration) |
| Kok2010_lowtemp | SAAGA 2010 | ZA | 1 vs 5.5 C 28 d, breaks | ? | A? | no | qualitative? |
| Kok2011_ultralow | SAAGA 2011 (+WAC VII) | ZA | 1 vs 5.5 C 28 d x 3 maturities | ? | A? | no | qualitative? |
| Blakey2009_coldchain | SAAGA 2009 | ZA | 2 storage T x breaks | ? | A? (cultivar to confirm) | no | none |
| Quezada2005_CA | Chile thesis | CL | 4/6 C x 20/30/45 d, air/CA | ? | A? | no | none |
| ObandoParedes2015_WAC8_CA | WAC VIII | PE | 6 C 28/35 d, air/CA | 20 C | A? | no | none |
| Dixon2003_storagetemp | NZAGA 2003 | NZ | storage T x maturity | ~20 C? | A? (title only) | no | none |
| Dixon2003_ethylene | NZAGA 2003 | NZ | up to 6 wk | ? | A? (title only) | no | none |
| Lallu2003_prepack | NZAGA 2003 | NZ | prepack holding T | ? | A? (title only) | seen-adjacent (Yearsley 2002) | none |
| Lemmer2007_lateseason | SAAGA 2007 | ZA | 4 months 5/4 C RA/CA | ? | A? | no | none |
| Faubion1992_WAC2_CA | WAC II | US | 5 C air/CA, 3 harvests | ? | A? | SEEN | - |
| Arpaia1990_CAS_CA | CAS 1990 | US | 5 C 0/3/6/9 wk | 20 C (5 d fixed) | B | dup of Faubion (SEEN) | qualitative |
| Kruger2012_soilmoisture | SAAGA 2012 | ZA | none vs 5 C 30 d | room T | B | no | none |
| Kruger2011_WAC7_holdback | WAC VII | ZA | none vs 5 C 30 d | room T | B | no | none |
| Lemmer2009_softening | SAAGA 2009 | ZA | 4/5/6/7 C x 3 maturities (softening in storage) | n/a | B | no | none |
| Mathaba2017_colour | SAAGA 2017 | ZA | 5.5 C 28 d | 21 C (+?) | B/A? | no | qualitative colour |
| Mathaba2016_1MCPcolour | SAAGA 2016 | ZA | 5.5 C 28 d | 21 C | B | no | none |
| Glowacz2018_UKexport | SAAGA 2018 | ZA | 28 d export T | 18 C | B | no | none |
| Kruger2021_CO2 | SAAGA 2021 | ZA | 5 C 30 d, RA/CO2 | 20 C | B | no | qualitative |
| Lallu2004_waterloss | NZAGA 2004 | NZ | none | 20 C | B | no | qualitative |
| Dixon2004_PEbags | NZAGA 2004 | NZ | 1 regime | ~20 C | B | no | none |
| Lallu2005_lateseason | NZAGA 2005 | NZ | 1 regime, many harvests | ? | B | no | none |
| Yearsley2002_airflow | NZAGA 2002 | NZ | 5 C 4 wk, airflows | ? | B | seen-adjacent | none |
| NZAGA2008_12_DCA | NZAGA 2008 | NZ | 5 C 6 wk air/CA | ? | B | no | none |
| Marques2011_WAC7_rootstock | WAC VII | AU | 1 regime | ? | B | no (Marques 2011b SEEN) | none |
| Lemmer2003_SmartFresh | SAAGA 2003 | ZA | 1 regime + SF/CA | ? | B | no | none |
| Bower2005_coatings | SAAGA 2005 | ZA | low-T phytosanitary | ? | B | no | none |
| Erickson1964_humidity | CAS 1964 | US | none | 18 C | B | seen-adjacent | NOT blind |
| Eaks1966_ethylene | CAS 1966 | US | none | 20 C | B (cultivar?) | no | none |
| WAC4_p365_altitude | WAC IV | MX | ? | ? | B? | no | none |
| Vorster1988_timetemp | SAAGA 1988 | ZA | 21/28 d regimes | ambient | B/C | no | none |
| Mans1995_KZNregimes | SAAGA 1995 | ZA | none (Hass part) | room T | C | no | none |
| Holcroft2001_filter | SAAGA 2001 | ZA | 4.5 C + ethylene | n/a | B/C | no | captions |
| Oosthuyse2001_maturation | SAAGA 2001 | ZA | post-storage quality | - | C | no | table |
| Burdon2007_carbohydrate | NZAGA 2007 | NZ | - | - | C? | no | none |
| NZAGA2008_08_longterm | NZAGA 2008 | NZ | long-term + fungicides | ? | C/B | no | none |
| Erickson1970_overmaturity | CAS 1970 | US | - | - | C | no | none |
| Kruger2016_intraseasonal | SAAGA 2016 | ZA | secondary (ratios) | several | C (pointer) | no | none |
| AV18000_bestpractice | Hort Innovation | AU | supply chain | commercial | C | no | none |
| AV15009_report | Hort Innovation | AU | bruising | ? | C? | no | none |
| AV03005 | Hort Innovation | AU | 14/28 d + delays | ethylene ripening | B/A? (not opened) | no | qualitative |
| Hofman2011_WAC7_below5C | WAC VII | AU | < 5 C | ? | ? (abstract only) | no | none |
| Fuchs1995_WAC3_treatments | WAC III | IL | ? | ? | unscreened | no | none |
| Lemmer2002_1MCP | SAAGA 2002 | ZA | ? | ? | unscreened | no | none |
| Frias1995_abs / Berger1982_abs | Chile abstracts | CL | MA/CA | ? | abstract only | no | none |
Plus about 40 title-only flags in the NZAGA, SAAGA and WAC tables above.
Excluded (cultivar): Lizana1992 (Fuerte), Inoue1995 (Fuerte), Echeverria1988 (Fuerte), Maibee1993 (Fuerte), SAAGA2012_p12 (Maluma/Ryan), FSHS papers (Florida cultivars).
Seen-list sources in this collection (listed, not eligible for sealing): Erickson & Yamashita 1964 (CAS 48:92-95), Arpaia 1993 (CAS 77), Faubion 1992 (WAC II), Yearsley 2002 (NZAGA 2002_15), Marques 2011b (WAC VII), Lemmer 2005 (SAAGA 28), Lemmer & Kruger 2015 (SAAGA 38:19), Lutge 2010 (SAAGA 33:39, Fuerte), Mare 2002 (SAAGA 25:35), Canessa thesis, Undurraga 2007, Mondaca 2003, Bravo 1997, Gomez 2000, Angulo 1999, Ceroni 2004, Osuna-Garcia 2005/2017, Cox 2004, Woolf 1995. Also from the brief: Hopkirk 1994, Eaks 1978/1980/1983, Nthai 2017, Gwanpua 2018, Xavier 2024, Arpaia 2018, Sibeko 2024, Sibuyi 2018 (none of these are yearbook/proceedings items except as noted).

All downloaded PDFs and text extracts: D:/hass_ripening_db_sources/<source_id>/ (source.pdf, text.txt). Nothing else saved in the repo.
