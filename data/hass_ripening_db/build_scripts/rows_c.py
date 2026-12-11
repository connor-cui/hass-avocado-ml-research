# Rows part C: screen 2 (yearbooks / proceedings / reports).
from rows_a import r, S1, S2, S3, S4
AS = "https://www.avocadosource.com/"
DIX = "Seen per screen 1: its seen list names 'Dixon 2003/2005' without saying which NZAGA report; applied to every Dixon 2003 and 2005 report conservatively."

r("Dixon2004_fruitage", cit="Dixon J, Smith DB, Elmsly TA. 2004. Fruit age, storage temperature and maturity effects on Hass avocado fruit quality and ripening. NZAGA Annual Research Report 4:47-53",
  doi=AS + "Journals/NZAGA/NZAGA_2004/NZAGA_2004_47.pdf", acc="downloaded", fold="Dixon2004_fruitage", cty="New Zealand (Bay of Plenty; 3 orchards)", seas="3 harvests: 21-24 Oct 2003, 16-18 Dec 2003, 9-11 Feb 2004",
  mat="DM measured per harvest (20 fruit)", stor="2 C or 5 C (85% RH) for 28 or 42 d; plus non-stored control", ripT="19.5", arms="storage T x duration + control, x harvest x orchard",
  endp="eating ripe = hand squeeze ~ firmometer >= 85 (300 g)", samp="daily", n="100 fruit per orchard x harvest x treatment", same="yes", gr="A", seen="seen",
  expo="Consolidation: read in full earlier - research_notes/Research-ready Hass cold storage/storage_models_and_novelty.md records its ripening result (5 C fruit ripened faster than 2 C) and chilling results. Screen 2 marked it unseen.",
  scr=[S2])
r("Lallu2004_waterloss", cit="Lallu N, Punter M, Haynes G, Pidakala P, Burdon J. 2004. Role of water loss in ripening of Hass avocados. NZAGA Annual Research Report 4:70-79",
  doi=AS + "Journals/NZAGA/NZAGA_2004/NZAGA_2004_70.pdf", acc="downloaded", fold="Lallu2004_waterloss", cty="New Zealand (Katikati)", seas="single harvest 30 Jan 2004", mat="count 23",
  stor="none (held at 20 C from harvest)", ripT="20", arms="high RH control vs low RH imposed in one of 4 ripening phases", endp="ripening phases by ethylene/respiration (endpoint not seen)", n="96 individual fruit",
  same="yes", gr="B", seen="exposed", expo="Screen 2: a search snippet stated a general (qualitative) finding. Screen 4: a Zenodo 'book 99' record title states a ripening-time difference for dry air in the inhibition phase - very probably this study.",
  scr=[S2])
for sid, title, page, gr, extra in [
    ("Dixon2003_storagetemp", "Dixon J, Pak HA, Smith DB, Elmsly TA, Cutting JGM. 2003. New Zealand avocado fruit quality: the impact of storage temperature and maturity. NZAGA ARR 3", "06", "A?", "Title implies >= 2 storage temperatures x maturity."),
    ("Dixon2003_fruitage", "Dixon J, et al. 2003. Fruit age management: the key to successful long distance export of NZ avocados. NZAGA ARR 3", "08", "B", ""),
    ("Dixon2003_ethylene", "Dixon J, Elmsly TA, Smith DB. 2003. The effect of ethylene treatment on fruit quality and ripening for late season Hass avocados stored up to 6 weeks. NZAGA ARR 3", "11", "A?", "Storage durations up to 6 wk; ethylene = treated arm.")]:
    r(sid, cit=title, doi=AS + "Journals/NZAGA/NZAGA_2003/NZAGA_2003_%s.pdf" % page, acc="downloaded", fold=sid, cty="New Zealand", gr=gr, seen="seen", expo=DIX, scr=[S2],
      notes="Design from title only: the PDF text layer uses an unreadable font encoding (needs page-image OCR). " + extra +
            (" cold_storage_history.md says the Dixon 2003/2004 storage-temperature x maturity papers were not opened and that a prior note holds their chilling results." if sid == "Dixon2003_storagetemp" else ""))
r("Lallu2003_prepack", g="DG_NZ_prepack_holding", cit="Lallu N, Yearsley C, Punter M, Billing D, Francis K, Pidakala P. 2003. Effects of prepacking holding temperatures on shelf life of Hass avocados. NZAGA ARR 3",
  doi=AS + "Journals/NZAGA/NZAGA_2003/NZAGA_2003_15.pdf", acc="downloaded", fold="Lallu2003_prepack", cty="New Zealand", stor="prepack holding temperatures (title)", gr="A?", expo="none (title only; text layer unreadable)",
  scr=[S2], notes="Almost the same title and authors as Yearsley et al. 2002 (seen, NZAGA ARR 2) - possibly a continuation or re-report of the same trial; grouped conservatively. Confirm.")
r("Yearsley2002_prepack", g="DG_NZ_prepack_holding", cit="Yearsley C, Lallu N, Burdon J, Billing D, Punter M, Osman S. 2002. Effects of prepacking holding temperatures on shelf life quality of Hass avocados. NZAGA Annual Research Report 2",
  doi=AS + "Journals/NZAGA/NZAGA_2002/NZAGA_2002_15.pdf", acc="open", cty="New Zealand (3 Bay of Plenty orchards)", seas="harvest 21 Jan 2002", stor="hold at 7, ~16, 20 C or ambient for 24/48 h, then 5 C 4 wk",
  ripT="20", gr="B", seen="seen", expo="Seen list; abstract direction of the holding-temperature effect seen.", scr=[S1, S2])
r("Lemmer2009_softening", cit="Lemmer D, Malumane TR, Kruger FJ. 2009. Quantification of the respiration and softening rates of South African avocados of increasing maturity stored at different temperatures. SAAGA Yearbook 32:32-35",
  doi=AS + "Journals/SAAGA/SAAGA_2009/SAAGA_2009_32_PGS_32-35_Lemmer%20et%20al.pdf", acc="downloaded", fold="Lemmer2009_softening", cty="South Africa (Nelspruit)", seas="2008", mat="moisture 75, 70, 65%",
  stor="4, 5, 6, 7 C; firmness every 4 d over 50 d storage", ripT="none (softening during cold storage)", arms="3 maturities x 4 storage T", endp="Sinclair IQ firmness (iQ units)", samp="every 4 d",
  n="72 fruit per sample (firmness)", same="yes within maturity", gr="B", expo="none", scr=[S2], notes="Low-temperature softening curves; may be one of the primaries re-analysed in Kruger 2016.")
r("Blakey2009_coldchain", g="DG_Blakey_UKZN_thesis", cit="Blakey RJ, Bower JP. 2009. The importance of maintaining the cold chain for avocado ripening quality. SAAGA Yearbook 32:48-52",
  doi=AS + "Journals/SAAGA/SAAGA_2009/SAAGA_2009_32_PGS_48-52_Blakey%20Bower.pdf", acc="downloaded", fold="Blakey2009_coldchain", cty="South Africa (Howick)", seas="picked 2 Jul, 22 Jul, 11 Aug",
  mat="moisture per harvest", stor="2 storage temperatures x 5 treatments (delayed cooling; cold-chain breaks at 5, 10, 20 d; control)", arms="storage T x break treatment", n="10 fruit per treatment", same="yes per harvest",
  gr="A?", cv="unclear", seen="exposed",
  expo="Consolidation (conservative): probably part of Blakey's 2011 UKZN PhD thesis (cold-chain chapter), which the project read in full; the seen Blakey et al. 2011 Acta 911 is also a cold-chain paper. Not confirmed.",
  scr=[S2], notes="Methods said 'local grade fruit'; Hass assumed from the series.", likely_hass=True)
r("Kok2010_lowtemp", g="DG_Kok_ULT_UKZN", cit="Kok RD, Bower JP, Bertling I. 2010. Low temperature shipping and cold chain management of Hass avocados: an opportunity to reduce shipping costs. SAAGA Yearbook 33:33-37",
  doi=AS + "Journals/SAAGA/SAAGA_2010/SAAGA_2010_33_PG_33.pdf", acc="downloaded", fold="Kok2010_lowtemp", cty="South Africa (Wartburg)", stor="28 d at 1 or 5.5 C; cold-chain breaks; wax; 1-MCP",
  n="10 fruit per combination", same="yes", gr="A?", seen="seen", expo="Consolidation: read in full earlier (external_data_sources.md 'Kok, Bower & Bertling, SAAGA 2010 33:33 ... [full text]'). Screen 2 also logged a qualitative 2 vs 1 C snippet.",
  scr=[S2])
r("Kok2011_ultralow", g="DG_Kok_ULT_UKZN", cit="Kok RD, Bower JP, Bertling I. 2011. Ultra-low temperature shipping and cold chain management of Hass avocados: investigation into reducing shipping costs. SAAGA Yearbook 34:13",
  doi=AS + "Journals/SAAGA/SAAGA_2011/SAAGA_2011_34_PG_13.pdf", acc="downloaded", fold="Kok2011_ultralow", cty="South Africa (Wartburg)", seas="28 Jul, 2 Sep, 16 Sep 2010", mat="moisture 72, 66, 60%",
  stor="28 d at 1 or 5.5 C; breaks; wax; 1-MCP", gr="A?", seen="exposed",
  expo="Same data as Kok's 2011 MSc thesis and WAC VII paper (both read in full per external_data_sources.md); screen 2 also logged a qualitative snippet (attribution Kok 2010/2011 uncertain).", scr=[S2])
r("Kok2011_WAC7", g="DG_Kok_ULT_UKZN", cit="Kok RD, Bower JP, Bertling I. 2011. Enhancement of Hass shelf life using ultra-low temperature shipping or 1-MCP and cold chain management. Proc. WAC VII",
  doi=AS + "WAC7/Section_12/KokRD2011.pdf", acc="open", cty="South Africa", gr="A?", seen="seen", expo="Read in full earlier (external_data_sources.md 'WAC VII 2011 [full text]').", scr=[S2])
r("Lemmer2010_coldchainbreaks", cit="Lemmer D, Kruger FJ. 2010. Effect of cold chain breaks on the ripening and quality of Hass avocados. SAAGA Yearbook 33:14",
  doi=AS + "Journals/SAAGA/SAAGA_2010/SAAGA_2010_33_PG_14.pdf", acc="downloaded", fold="SAAGA2010_p14", cty="South Africa", seas="2009", mat="moisture 75, 70, 65%",
  stor="79 treatments: 4-8 C; RA, SmartFresh, CA; 12 cold-chain-break permutations at 6 C", gr="A?", seen="seen",
  expo="Consolidation: read in full earlier (external_data_sources.md 'Lemmer & Kruger, SAAGA 2010 33:14 [full text]: respiration and softening'). Screen 2 also logged partial respiration exposure.",
  scr=[S2], notes="May be one of the primaries re-analysed in Kruger 2016.")
r("Kruger2012_soilmoisture", g="DG_Kruger_SmartFresh_holdback", cit="Kruger FJ, Magwaza LS. 2012. Does orchard soil moisture content at the time of harvest influence the post-storage ripening pattern of Hass avocado fruit? SAAGA Yearbook 35:47",
  doi=AS + "Journals/SAAGA/SAAGA_2012/SAAGA_2012_35_PG_47.pdf", acc="downloaded", fold="SAAGA2012_p47", cty="South Africa (Tzaneen)", seas="2007 trial orchards; hold-back samples 2008-2011",
  stor="immediate ripening vs 30 d at 5 C", ripT="room temperature (not stated)", arms="control vs SmartFresh; immediate vs stored", endp="days to ripen per fruit (mDTR); % ripe per day", same="yes (paired sets)",
  gr="B", expo="none", scr=[S2], notes="A-design but uncontrolled ripening temperature -> B. Same hold-back programme as Kruger & Volschenk 2011 WAC VII (possible duplicate data).")
r("Kruger2011_WAC7_holdback", g="DG_Kruger_SmartFresh_holdback", cit="Kruger FJ, Volschenk GO. 2011. Ripening patterns of South African export Hass avocado hold-back samples from commercial 1-MCP (SmartFresh) applications. Proc. WAC VII",
  doi=AS + "WAC7/Section_12/KrugerFJ2011.pdf", acc="downloaded", fold="Kruger2011_WAC7_holdback", cty="South Africa (Tzaneen)", seas="2008-2010", stor="2008 all 30 d at 5 C; 2009/2010 direct and 30 d 5 C sets",
  ripT="room temperature", arms="control vs SmartFresh", endp="days to ripen; profiles", gr="B", expo="none", scr=[S2])
r("Kruger2016_intraseasonal", g="DG_Kruger2016_VanRooyen2010", cit="Kruger FJ, Lemmer D. 2016. Intra-seasonal variation in the ripening rates of South African avocados stored at different temperatures. SAAGA Yearbook 39:130",
  doi=AS + "Journals/SAAGA/SAAGA_2016/SAAGA_2016_39_PG_130.pdf", acc="downloaded", fold="Kruger2016_intraseasonal", cty="South Africa", ripT="several", gr="C", expo="none",
  scr=[S2], notes="Secondary re-analysis (ripening rates as ratios). Table 1 lists the underlying Lemmer/Kruger primaries (not identified by the screen) - some may be seen sources (Lemmer 2005, Lemmer & Kruger 2010). Use as a pointer.")
r("VanRooyen2010_pointer", g="DG_Kruger2016_VanRooyen2010", cit="Van Rooyen & Bezuidenhout 2010 (primary data re-analysed by Kruger 2016; not yet located)", acc="closed", ripT="different temperatures? (per pointer)", gr="A?", cv="unclear",
  expo="none", scr=[S2], notes="Not located; data were digitised from its bar charts by Kruger 2016. Grade from the pointer only.")
r("Lemmer2007_lateseason", cit="Lemmer D, Malumane TR, Ntandane J, Kruger FJ. 2007. Extending the storage life of late season Hass avocados ... SAAGA Yearbook 30:7-11",
  doi=AS + "Journals/SAAGA/SAAGA_2007/SAAGA_2007_V30_PGS_7-9,11_Lemmer.pdf", acc="downloaded", fold="Lemmer2007_lateseason", cty="South Africa (Twycross)", mat="moisture 68%, late orchard",
  stor="4 months: 5 C month 1 then 4 C; RA vs CA 6:4 vs CA 10:3; fungicides; SmartFresh; sub-samples", gr="A?", expo="none", scr=[S2], notes="A? if days to ripe are reported per removal; ripening T not in excerpt.")
r("Lemmer2006_extended", cit="Lemmer D, Malumane RT, Ntandane J, Kruger FJ. 2006. Extended storage trials with South African avocados. SAAGA Yearbook 29:10-13",
  doi=AS + "Journals/SAAGA/SAAGA_2006/SAAGA_2006_V29_PGS_10-13_Lemmer.pdf", acc="downloaded", fold="Lemmer2006_extended", cty="South Africa (Twycross)", seas="25 Aug 2005", mat="moisture 68%",
  stor="stepped 5 C (m1), 4 C (m2), 3 C (m3-5); RA vs CA 6/4; SmartFresh 3 doses + untreated", samp="monthly evaluations", endp="number of days to ripen", gr="A", expo="none", scr=[S2],
  notes="Screen grade 'A pending ripening T'.")
r("Vorster1988_timetemp", cit="Vorster LL, Toerien JC, Bezuidenhout JJ. 1988. The influence of the time temperature interaction on the shelf-life and internal quality of avocados. SAAGA Yearbook 11:61-64",
  doi=AS + "Journals/SAAGA/SAAGA_1988/SAAGA_1988_PG_61-64.pdf", acc="downloaded", fold="Vorster1988_timetemp", cty="South Africa (Westfalia)", stor="storage/precooling regimes (21, 28 d)", ripT="ambient",
  gr="B", expo="none", scr=[S2], notes="Screen grade B/C (composite; first kept). Hass in Experiment IID only (Fuerte/Pinkerton elsewhere).")
r("Glowacz2018_UKexport", cit="Glowacz M, Lemmer D, Sivakumar D. 2018. Investigating the pre-harvest factors associated with the postharvest quality of Hass avocados exported to the UK. SAAGA Yearbook 41:118",
  doi=AS + "Journals/SAAGA/SAAGA_2018/SAAGA_2018_41_PG_118.pdf", acc="downloaded", fold="SAAGA2018_p118", cty="South Africa (10 orchards)", seas="2017; 3 harvests", mat="moisture ~75, 70, 65%",
  stor="28 d at export temperature", ripT="~18", arms="orchard x harvest", gr="B", expo="none", scr=[S2])
r("Kruger2021_CO2", cit="Kruger FJ, Volschenk GO, Volschenk E. 2021. Further observations on the effects that artificial CO2 enrichment has on Hass avocado fruit storage potential. SAAGA Yearbook 44:84",
  doi=AS + "Journals/SAAGA/SAAGA_2021/SAAGA_2021_44_PG_84_11.pdf", acc="downloaded", fold="SAAGA2021_p84", cty="South Africa", stor="30 d at 5 C; RA vs CO2 0/4/8% vs sealed balanced atmosphere", ripT="20 (per snippet)",
  n="30 per treatment", gr="B", seen="exposed", expo="Screen 2: a search snippet stated a qualitative CO2-on-ripening-rate result.", scr=[S2])
r("Kruger2012_MalumaRyan_SAAGA35p12", cit="Kruger FJ, Lemmer D. 2012. (Maluma and Ryan storage). SAAGA Yearbook 35:12", acc="downloaded", fold="SAAGA2012_p12", cty="South Africa", gr="excluded", cv="no", seen="exposed",
  expo="Screen 2: text interleave and snippet exposed a Discussion sentence and a CA/SF firmness conclusion.", scr=[S2], notes="Excluded: cultivars Maluma and Ryan.")
r("Lemmer2002_1MCP", cit="Lemmer D, Kruger FJ, Malumane TR, Nxudu KY. 2002. 1-MCP: an alternative for controlled atmosphere storage of South African export avocados. SAAGA Yearbook 25:25-34",
  doi=AS + "Journals/SAAGA/SAAGA_2002/SAAGA_2002_PG_25-34.pdf", acc="downloaded", fold="Lemmer2002_1MCP", cty="South Africa", gr="B", expo="none", scr=[S2], notes="Unscreened (no Methods heading found); provisional B.")
r("Lemmer2003_SmartFresh", cit="Lemmer D, et al. 2003. Semi-commercial evaluation of SmartFresh with South African export avocados in static containers at the Westfalia packhouse during 2002. SAAGA Yearbook 26:55-64",
  doi=AS + "Journals/SAAGA/SAAGA_2003/SAAGA_2003_PG_55-64.pdf", acc="downloaded", fold="Lemmer2003_SmartFresh", cty="South Africa (Westfalia)", arms="SmartFresh 300/500 ppb vs untreated vs CA 6/4",
  gr="B", expo="none", scr=[S2])
r("Holcroft2001_filter", cit="Holcroft DM, Kruger L. 2001. Modification of ethylene-induced ripening of Hass avocados by an ethylene absorbing filter. SAAGA Yearbook 24:45-48",
  doi=AS + "Journals/SAAGA/SAAGA_2001/SAAGA_2001_PG_45-48.pdf", acc="downloaded", fold="Holcroft2001_filter", cty="South Africa", stor="flow-through at 4.5 C", arms="air / air+filter / 10 ppm C2H4 / C2H4+filter",
  n="6 reps x 10 fruit", gr="B", expo="figure captions only (no values) - not a results exposure", scr=[S2], notes="Screen grade B/C (composite; first kept).")
r("Oosthuyse2001_maturation", cit="Oosthuyse SA, Donkin D. 2001. Maximum maturation stage: factors affecting the post-storage quality of fruits taken from a Fuerte and Hass orchard. SAAGA Yearbook 24:17-23",
  doi=AS + "Journals/SAAGA/SAAGA_2001/SAAGA_2001_PG_17-23.pdf", acc="downloaded", fold="Oosthuyse2001_maturation", cty="South Africa (Mooketsi)", gr="C",
  expo="a Hass model-fit table of quality % was seen (not ripening time or firmness; noted per deviation 3)", scr=[S2])
r("Bower2005_coatings", cit="Bower JP. 2005. The effect of coatings and packaging on fruit quality in avocado cv Hass stored at low temperature for phytosanitary purposes. SAAGA Yearbook 28:28-31",
  doi=AS + "Journals/SAAGA/SAAGA_2005/SAAGA_2005_V28_PGS_28-31_Bower.pdf", acc="downloaded", fold="Bower2005_coatings", cty="South Africa", stor="low-temperature (phytosanitary) storage",
  arms="control, waxed, polypropylene bags", n="5 single-fruit replicates", gr="B", expo="none", scr=[S2])
for sid, cit, why in [
    ("Kruger2016_minerals", "Kruger FJ, Volschenk O, Lemmer D. 2016. Pulp mineral composition and ripening profiles of SA Hass. SAAGA Yearbook 39:64", "ripening profiles (days)"),
    ("Kruger2013_rainfall", "Kruger FJ et al. 2013. Rainfall, irrigation, fertilizer and ripening. SAAGA Yearbook 36:9", "ripening profiles"),
    ("Kruger2014_irrigation", "Kruger FJ, Lemmer D. 2014. Irrigation design and ripening patterns. SAAGA Yearbook 37:56", "ripening profiles"),
    ("Kruger2017_2016season", "Kruger FJ, Volschenk E, Volschenk GO. 2017. Factors that influence ripening of SA avocados, 2016 season. SAAGA Yearbook 40:92", "ripening"),
    ("Kruger2018_TSS", "Kruger FJ, Volschenk GO, Volschenk L. 2018. TSS-based maturity and ripening prediction. SAAGA Yearbook 41:115", "days to ripen vs maturity"),
    ("Kruger2019_TSS", "Kruger FJ et al. 2019. TSS-based ripening-efficacy tool. SAAGA Yearbook 42:82", "as Kruger 2018"),
    ("Kruger2019_iBA", "Kruger FJ et al. 2019. Intermittent balanced atmosphere for SA export avocados. SAAGA Yearbook 42:91", "storage atmosphere arms"),
    ("Smith1984_storagetemp", "Smith JHE. 1984. Storage temperature studies. SAAGA Yearbook 7:36-37", "cultivar unclear"),
    ("Weller1997_vapourheat", "Weller PL et al. 1997. Vapour heat treatment of Hass and Fuerte. SAAGA Yearbook 20:6-11", "treated arms + controls"),
    ("Woolf1996_heatNZ", "Woolf AB et al. 1996. Post-harvest responses of Hass to high temperature treatments: NZ overview. SAAGA Yearbook 19:8-10", "review-like; check against Woolf 1995 (seen)")]:
    r(sid, cit=cit, acc="open", cty="South Africa" if not sid.startswith("Woolf") else "New Zealand", gr="", cv="unclear" if sid.startswith("Smith") else "yes", expo="none (title only)", scr=[S2],
      notes="Title-only flag in screen 2 ('%s'); not graded." % why)
r("Lizana1992_WAC2", cit="Lizana LA et al. 1992. The influence of harvest maturity, type of packing and temperatures on avocado quality. Proc. WAC II pp. 435-442", doi=AS + "WAC2/WAC2_p435.pdf",
  acc="downloaded", fold="WAC2_p435_maturitypacking", cty="Chile", gr="excluded", cv="no", seen="exposed", expo="untouched_test_data.md: one result line printed by a keyword grep (Fuerte).", scr=[S2],
  notes="Excluded: cv. Fuerte only.")
r("Fuchs1995_WAC3_treatments", cit="Fuchs Y, Zauberman G. 1995. Effect of postharvest treatments and storage conditions on avocado fruit ripening and quality. Proc. WAC III pp. 323-330", doi=AS + "WAC3/wac3_p323.pdf",
  acc="downloaded", fold="WAC3_p323_treatments", cty="Israel (Volcani)", gr="", cv="unclear", expo="none", scr=[S2], notes="Unscreened: Methods heading not found; check whether Hass is included. Not graded.")
r("Inoue1995_WAC3_Japan", cit="Inoue et al. 1995. Proc. WAC III pp. 366-369 (cv. Fuerte; 5/10/25 C)", acc="downloaded", fold="WAC3_p366_Japan", cty="Japan", gr="excluded", cv="no", seen="exposed",
  expo="Parser included first Results paragraph (Fuerte).", scr=[S2], notes="Excluded: cv. Fuerte.")
r("WAC4_p365_altitude", cit="[authors not captured] 1999. Comportamiento postcosecha de fruta de aguacate cv. Hass con base en la altitud de produccion y tipo de floracion. WAC IV / Rev. Chapingo Ser. Hortic. 5:365-371",
  doi=AS + "WAC4/WAC4_p365.pdf", acc="downloaded", fold="WAC4_p365_altitude", cty="Mexico (Tacambaro, Michoacan)", lang="Spanish", seas="1996-97 and 1997-98", arms="altitude x flowering type", gr="B",
  expo="none", scr=[S2], notes="Screen grade B?.")
r("ObandoParedes2015_WAC8_CA", g="DG_ObandoParedes2015_Chao", cit="Obando Paredes G, Avalos Carranza C, Mendez Vilchez W. 2015. Efecto de atmosfera controlada sobre la calidad post-cosecha y tiempo de vida util de Persea americana var. Hass. Proc. WAC VIII (Lima)",
  doi=AS + "WAC8/Section_05/ObandoParedes2015b.pdf", acc="downloaded", fold="ObandoParedes2015_WAC8_CA", cty="Peru (Chao valley)", lang="Spanish", seas="mid-season, June 2014",
  stor="6 C, 85% RH, 28 or 35 d; air control + 3 CA (5/5, 10/10, 5/10 O2/CO2)", ripT="20", arms="4 atmospheres x 2 durations", endp="firmness, appearance, shelf life (vida util)", n="10 fruit x 3 reps",
  same="yes", gr="A?", expo="none", scr=[S2], notes="Screen grade 'A? (if shelf-life days or firmness curve reported)'.")
r("ObandoParedes2015_WAC8_biofilm", g="DG_ObandoParedes2015_Chao", cit="Obando Paredes G, et al. 2015. (biofilm coating, same congress). Proc. WAC VIII", doi=AS + "WAC8/Section_05/ObandoParedes2015.pdf",
  acc="open", cty="Peru", lang="Spanish", gr="B", expo="none (not opened)", scr=[S2], notes="Companion paper; 'likely same design' per screen 2 - grouped as possibly the same fruit lot.")
r("Hofman2011_WAC7_below5C", cit="Hofman P, Marques J, Dann E, Coates L, Stubbings B, Smith L, Dean J, Cooke A. 2011. Storage of Hass avocado below 5 C. Proc. WAC VII", doi=AS + "WAC7/Section_12/HofmanPeter2011.pdf",
  acc="closed", fold="Hofman2011_WAC7_below5C", cty="Australia", stor="< 5 C", gr="A?", seen="exposed",
  expo="Abstract only; screen 2 recorded 'has results: not recorded' (the abstract's results were seen but not written down). Conservative: exposed.",
  scr=[S2], notes="Only the abstract is on avocadosource (local folder holds it); full text not obtained. Screen grade 'unknown (potentially A)'. Possibly linked to a Hort Innovation AV report.")
r("Marques2011_WAC7_rootstock", cit="Marques J, Hofman P, Campbell T, Stubbings B. 2011. Rootstocks affect quality of Hass avocado fruit after storage. Proc. WAC VII", doi=AS + "WAC7/Section_12/MarquesJose2011.pdf",
  acc="downloaded", fold="Marques2011_WAC7_rootstock", cty="Australia (4 sites)", seas="2010/11", arms="6-10 rootstocks x 4 sites", n="20 fruit per tree; 6-10 single-tree reps", gr="B", seen="seen",
  expo="Screen 1 table B marks 'Marques 2011 ... rootstocks after storage' as seen (conflating it with the seen 'How to store partially ripened Hass'); screen 2 says this rootstock paper is not on the seen lists. Kept as seen per the screen rule.",
  scr=[S1, S2])
for sid, cit, note, url, acc_, cv_, gr_ in [
    ("Burdon2011_WAC7", "Burdon J et al. 2011. Fruit carbohydrate content and quality of NZ-grown Hass. Proc. WAC VII", "NZ, ripening at 20 C likely", "WAC7/Section_11/BurdonJ2011.pdf", "open", "yes", ""),
    ("Undurraga2003_WAC5", "Undurraga P, Olaeta JA, Opazo G. 2003. Histological/biochemical disorders of Hass in cold storage at two maturity stages. WAC V presentation/abstract", "related to Undurraga 2007 (seen) but an earlier, different study", "", "open", "yes", ""),
    ("Zoffoli2003_WAC5", "Zoffoli JP, Callejas MJ, Beltran JA. 2003. Harvest maturity and storage period of Hass influence 1-MCP effectiveness. WAC V abstract A-110", "Chile; abstract only", "", "open", "yes", ""),
    ("White2003_WAC5", "White A, Cox K, Woolf A, Arpaia ML. 2003. Uses of 1-MCP for improving Hass storage quality. WAC V abstract A-130", "abstract; related to Cox 2004 (seen) and Woolf 2005 1-MCP (exposed)", "", "open", "yes", ""),
    ("Shachnai2003_WAC5", "Shachnai A. 2003. MA/MH packaging for storage and ripening of Hass. WAC V abstract A-185", "abstract", "", "open", "yes", ""),
    ("Escobedo2015_WAC8", "Escobedo V, Vasquez K, Billing D, Burdon J. 2015. Peruvian Hass CA storage preliminary. WAC VIII abstract", "abstract", "", "open", "yes", ""),
    ("Burdon2015_WAC8", "Burdon J. 2015. CA storage of NZ Hass. WAC VIII abstract", "abstract only", "", "open", "yes", ""),
    ("Mazhar2015_WAC8", "Mazhar M, Joyce D, Hofman P, Collins R, Thanh N. 2015. Fruit holding temperature and bruise expression, Hass. WAC VIII abstract", "holding temperatures; bruising focus", "", "open", "yes", ""),
    ("Parodi2015_WAC8", "Parodi G, Benavides L, Baltazar M. 2015. Pedicel protection of Hass in cold storage. WAC VIII abstract", "Peru", "", "open", "yes", ""),
    ("WAC1_p146", "(1987) A storage temperature regime for South African export avocados. WAC I", "cultivar unknown (likely Fuerte)", "", "open", "unclear", ""),
    ("WAC3_p362", "(1995) N,O-carboxymethyl chitosan (Nutrasave) on Hass during cool storage. WAC III", "coating, control arm", "", "open", "yes", ""),
    ("WAC3_p307", "(1995) Fruit mineral concentrations and postharvest quality of Hass. WAC III", "likely Hofman/Australia", "", "open", "yes", ""),
    ("WAC4_p359", "(1999) Envase de carton corrugado y embalaje ... aguacate cv. Hass. WAC IV", "Mexico", "", "open", "yes", "")]:
    r(sid, cit=cit, doi=(AS + url) if url else "", acc=acc_, cv=cv_, gr=gr_, expo="none (title only)", scr=[S2], notes="Title-only flag in screen 2 (%s); not graded." % note)
r("WAC2_p494_SaucedoVeloz1992", cit="Saucedo-Veloz C, et al. 1992. Effect of conditioning temperatures, intermittent warming and high CO2 on ripening and chilling injury control in Hass. WAC II abstract (p. 494)",
  acc="open", cty="Mexico/Spain", gr="", expo="Abstract read earlier (storage_models_and_novelty.md): chilling-injury results only - not a ripening-time exposure under deviation 3; noted.", scr=[S2],
  notes="Title-only flag in screen 2; not graded. Author identified from project notes.")
r("OsunaGarcia2003_WAC5_abstracts", cit="Osuna-Garcia JA, Beltran JA. 2003. 1-MCP / refrigeration temperature x 1-MCP to prolong storage of Hass, Nayarit. WAC V Abstracts A-92 to A-95 (four abstracts)", acc="open", cty="Mexico",
  gr="", seen="exposed", expo="Screen 2: a search snippet stated the A-95 result (1-MCP extended shelf life by a stated number of days).", scr=[S2], notes="Abstracts only; full papers are journal articles (Osuna-Garcia 2005 seen).")
r("Ochoa2003_WAC5_abstracts", cit="Ochoa S, Beltran JA. 2003. 1-MCP + ethylene/temperature in Hass, Michoacan; simulated storage/transport; Mexico-Europe shipping. WAC V abstracts A-54, A-56, A-57, A-101, A-106",
  acc="open", cty="Mexico", gr="", expo="none (titles only)", scr=[S2], notes="Abstracts only; possibly related to Ochoa-Ascencio 2009 (exposed). Not graded.")
r("Mathaba2015_colour", g="DG_ARC_Kiepersol_2014_ripeningT", cit="Mathaba N, Mafeo TP, Kruger FJ. 2015. The skin colouring problem of Hass avocado fruit during ripening. SAAGA Yearbook 38:51",
  doi=AS + "Journals/SAAGA/SAAGA_2015/SAAGA_2015_38_PG_51.pdf", acc="downloaded", fold="Mathaba2015_colour", cty="South Africa (Kiepersol)", seas="early (May 2014), mid (Jun 2014), late (Jul 2014); two slopes",
  stor="5.5 C for up to 28 d", ripT="16, 21, 25", arms="3 harvests x 2 slopes x 3 ripening temperatures", endp="firmness + colour at 0, 2, 4, 6, 8 d of ripening", samp="2 d", same="yes", gr="A", seen="exposed",
  expo="Consolidation (conservative): same farm, harvest months, storage and 16/21/25 C design as Nthai 2017 (2014 season), whose ripening tables were transcribed for blind holdout 2 - very probably the same trial (Mathaba supervised the ARC programme). Screen 2 flagged the overlap risk.",
  scr=[S2])
r("Mathaba2015_WAC8_abs", g="DG_ARC_Kiepersol_2014_ripeningT", cit="Mathaba N, Mlimi J, Ntandane MJ, Mafeo TP, Kruger FJ. 2015. Effect of orchard slope, harvest time, ripening temperature on de-synchronization of Hass skin colour. WAC VIII abstract",
  acc="open", cty="South Africa", ripT="several", gr="A", seen="exposed", expo="Congress version of Mathaba 2015 SAAGA (see that row).", scr=[S2])
r("Mathaba2017_colour", g="DG_ARC_girdling_2016", cit="Mathaba N, Mathe S, Mafeo TP, Tesfay SZ, Mlimi J. 2017. Complexities of Hass avocado skin colour change during ripening. SAAGA Yearbook 40:129",
  doi=AS + "Journals/SAAGA/SAAGA_2017/SAAGA_2017_40_PG_129.pdf", acc="downloaded", fold="Mathaba2017_colour", cty="South Africa (Kiepersol)", seas="Exp 1: Apr, Jun, Aug 2016; Exp 2: early/mid x slope x girdling (Feb 2016)",
  stor="28 d at 5.5 C", ripT="21 (+ possibly others in Exp 2)", arms="harvest x 1-MCP; harvest x slope x girdling", endp="firmness + colour at 0-10 d", gr="B", seen="exposed",
  expo="Screen 2: a snippet stated a ripening-temperature effect on colour (colour only). Consolidation (conservative): Exp 2 (2016 girdling x harvest) very probably shares fruit with Sibuyi 2018 (seen; Results sentences exposed).",
  scr=[S2], notes="Screen grade B/A? (composite; first kept).")
r("Mathaba2016_1MCPcolour", g="DG_ARC_1MCP_colour_2015", cit="Mathaba N, Mathe S, Tesfay SZ, Mafeo TP, et al. 2016. Effect of 1-MCP, production region, harvest time, orchard slope and fruit canopy position on Hass colour development during ripening. SAAGA Yearbook 39:100",
  doi=AS + "Journals/SAAGA/SAAGA_2016/SAAGA_2016_39_PG_100.pdf", acc="downloaded", fold="Mathaba2016_1MCPcolour", cty="South Africa (Tzaneen; Hazyview)", seas="2015 (mid Jun, late Aug; Exp 2 early/mid/late)",
  stor="28 d at 5.5 C", ripT="21", arms="1-MCP vs control; harvest x region x slope", gr="B", seen="exposed",
  expo="Consolidation (conservative): probably the same 1-MCP x harvest-time trial as Mathe et al. 2018 Acta 1201 (exposed: qualitative 1-MCP result). The 2015 season may also overlap Nthai 2017's 2015 season.",
  scr=[S2])
r("EricksonKikuta1964_humidity", cit="Erickson LC, Kikuta Y. 1964. Ripening Hass avocados in high and low humidities. CAS Yearbook 48:90-91", doi=AS + "CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_90-91.pdf",
  acc="downloaded", fold="CAS1964_humidity", cty="USA (California)", seas="picked 17 July", stor="none", ripT="18", arms="humid jars vs open shelf", endp="softening (days)", same="yes", gr="B", seen="exposed",
  expo="Screen 2: a snippet stated the softening-timing result qualitatively; a weight-loss sentence also passed the filter. NOT blind.", scr=[S2],
  notes="Companion of Erickson & Yamashita 1964 (seen; CAS 48:92-95), same issue/lab. Screen 1 gave this title to the Yamashita paper.")
r("Arpaia1990_CAS_CA", g="DG_Faubion_CA_California", cit="Arpaia ML, Faubion D, Mitchell FG, Mayer G. 1990. The use of controlled atmosphere for long-term storage of Hass avocados (progress report). CAS Yearbook 74:43-48",
  doi=AS + "CAS_Yearbooks/CAS_74_1990/CAS_1990_PG_043-048.pdf", acc="downloaded", fold="CAS1990_CAHass", cty="USA (California, Santa Paula)", seas="9 Feb, 27 Apr, 2 Jul 1990",
  stor="5 C air vs CA; 0, 3, 6, 9 weeks", ripT="20 (5 d fixed after ethylene 10-20 ppm)", endp="quality after fixed 5 d (not days to ripe)", gr="B", seen="exposed",
  expo="Screen 2: one qualitative CO2-shock conclusion sentence seen.", scr=[S2], notes="Same trial as Faubion 1992 WAC II (seen).")
r("Erickson1970_overmaturity", cit="Erickson LC, Eaks IL, Porter GG. 1970. Over-maturity in Hass avocados. CAS Yearbook 54:62-65", doi=AS + "CAS_Yearbooks/CAS_54_1970/CAS_1970_PG_062-065.pdf",
  acc="downloaded", fold="CAS1970_overmaturity", cty="USA (California, Ventura County)", gr="C", expo="none", scr=[S2])
r("Young1979_CAS63", cit="Young RE. 1979. Ripening avocado fruit. CAS Yearbook 63:79-80", acc="downloaded", fold="CAS1979_ripening", cty="USA (California)", gr="C", cv="unclear", expo="none (title only)", scr=[S2],
  notes="Extension article, no Methods heading; likely C.")
r("Nothnagel1987_CAS71", cit="Nothnagel 1987. How avocado fruits soften during ripening. CAS Yearbook 71:193-198", acc="downloaded", fold="CAS1987_soften", cty="USA (California)", gr="C", cv="unclear", expo="none (title only)",
  scr=[S2], notes="Review-like; C.")
r("AV18000_bestpractice", cit="Ainsworth N et al. (c. 2022-2023). Implementing best practice of avocado fruit management and handling ... farm to ripening DC. Hort Innovation final report AV18000",
  doi="https://era.dpi.qld.gov.au/id/eprint/14410/1/final-report--av18000.pdf", acc="downloaded", fold="AV18000_bestpractice", cty="Australia", stor="supply-chain benchmarking; duplicates +14 d at 5 C", ripT="commercial (uncontrolled)",
  endp="quality at medium-soft ripe", gr="C", expo="none", scr=[S2, S4], notes="Screen 2 grade C (possibly B if ripening days logged); screen 4 item 50 merged.")
r("AV15009_report", cit="Joyce D et al. Supply chain quality improvement - technologies and practices to reduce bruising. Hort Innovation final report AV15009", doi="https://era.daf.qld.gov.au/id/eprint/9394/1/av15009-final-report-complete.pdf",
  acc="downloaded", fold="AV15009_report", cty="Australia", gr="C", expo="none", scr=[S2], notes="Bruising focus; appendices (Mazhar holding-temperature x ripening experiments?) not screened. Provisional C.")
r("AV03005_harvesttemp", cit="Harvest temperature effects on postharvest avocado quality (Western Australia, Hass; c. 2008). Hort Innovation report AV03005",
  doi="https://www.horticulture.com.au/globalassets/hort-innovation/historic-reports/harvest-temperature-effects-on-postharvest-avocado-quality-av03005.pdf", acc="open", fold="AV03005_harvesttemp", cty="Australia (WA)",
  stor="field-heat delays up to 24 h; 14 or 28 d cool storage", ripT="ethylene ripening", gr="B", seen="exposed", expo="Screens 2 and 4: a search snippet stated the main (qualitative) conclusion.",
  scr=[S2, S4], notes="Screen grade B/A? (composite; first kept). The local folder holds a 358 kB HTML page, not the report (horticulture.com.au blocks automated download).")
r("AV15010_report", cit="Hort Innovation final report AV15010 (supply-chain temperatures, ripener guidance)", acc="open", fold="AV15010_report", cty="Australia", gr="C", expo="none (snippet showed ripener guidance only)",
  scr=[S2, S4], notes="Screen 4: likely C (logging). The local folder holds a 358 kB HTML page, not the report.")
r("Dixon2008_lowtemplimits", cit="Dixon J, Elmsly TA, et al. 2008. Low temperature limits of New Zealand Hass avocado fruit. NZAGA Annual Research Report 8:111-122",
  doi=AS + "Journals/NZAGA/NZAGA_2008/NZAGA_2008_11.pdf", acc="downloaded", fold="Dixon2008_lowtemplimits", cty="New Zealand (Te Puke; 2 orchards)", seas="harvests 8-9 Feb 2007 and 26-27 Apr 2007",
  stor="1, 2, 3, 4 or 5 C (+/-0.5), 85% RH, for 14 or 28 d; plus non-stored control", ripT="19.5", arms="5 storage T x 2 durations + control, x 2 orchards x 2 harvests",
  endp="eating ripe (Dixon protocol: hand squeeze ~ firmometer >= 85; confirm)", n="100 fruit per orchard x harvest x treatment", same="yes", gr="A", expo="none (first ~800 chars of Methods)", scr=[S2],
  notes="Screen 2: HIGH VALUE. Not on any seen list; no project note mentions it (consolidation grep).")
r("Dixon2004_PEbags", cit="Dixon J, Smith DB, Elmsly TA. 2004. Quality of Hass avocado fruit after high humidity storage in polyethylene bags. NZAGA ARR 4:54-60", doi=AS + "Journals/NZAGA/NZAGA_2004/NZAGA_2004_54.pdf",
  acc="downloaded", fold="Dixon2004_PEbags", cty="New Zealand (one orchard)", seas="19 Dec 2003", arms="4 x 100 fruit: trays control; bagged in storage; bagged in ripening; both", gr="B", expo="none", scr=[S2],
  notes="Same harvest season as Dixon 2004 fruit-age study (seen) but a different orchard/experiment.")
r("Lallu2005_lateseason", cit="Lallu N, Burdon J, Haynes G, et al. 2005. Is the poor quality of late season NZ Hass fruit related to fruit characteristics at harvest? NZAGA ARR 5:57-66",
  doi=AS + "Journals/NZAGA/nzaga_2005/NZAGA_2005_P57-66.pdf", acc="downloaded", fold="Lallu2005_lateseason", cty="New Zealand (Opotiki; Far North)", seas="repeated harvests Dec 2004-Mar 2005", n="100 per harvest",
  gr="B", expo="none", scr=[S2])
r("Burdon2007_carbohydrate", cit="Burdon J, Lallu N, Haynes G, et al. 2007. Carbohydrate status of late season Hass avocado fruit. NZAGA ARR 7:97-102", doi=AS + "Journals/NZAGA/NZAGA_2007/NZAGA_2007_11.pdf",
  acc="downloaded", fold="Burdon2007_carbohydrate", cty="New Zealand (3 orchards)", seas="fortnightly harvests 20 Dec 2005-1 May 2006; weekly 7 Feb-11 Apr 2007", gr="C", expo="none", scr=[S2])
r("Yearsley2002_airflow", cit="Yearsley C, Lallu N, Burdon J, Billing D, Punter M, Osman S. 2002. Effects of airflows during storage or shipping on shelf life quality of Hass avocados. NZAGA ARR 2:16",
  doi=AS + "Journals/NZAGA/NZAGA_2002/NZAGA_2002_16.pdf", acc="downloaded", fold="Yearsley2002_airflow", cty="New Zealand (4 orchards)", seas="packed 18 Jan 2002", stor="4 weeks at 5 C under 4 airflows", gr="B",
  expo="none", scr=[S2], notes="Seen-adjacent: same authors and season as Yearsley 2002 prepack study (seen) but a different experiment; kept in its own group.")
r("NZAGA2008_12_DCA", cit="[Burdon/Lallu et al.] 2008. Dynamic controlled atmosphere storage of avocados: technology for managing exports? NZAGA ARR 8:123-126", doi=AS + "Journals/NZAGA/NZAGA_2008/NZAGA_2008_12.pdf",
  acc="downloaded", fold="NZAGA2008_12_DCA", cty="New Zealand (4 orchards)", seas="harvest 4 Dec 2006", mat="DM 30-36%", stor="6 weeks at 5 C: DCA vs static CA vs air", gr="B", expo="none", scr=[S2],
  notes="Possibly related to Burdon et al. 2008 PBT (CA delays).")
r("NZAGA2008_08_longterm", cit="[Everett et al.] 2008. Postharvest fungicide treatments and their effect on long-term storage of avocados from three NZ growing regions. NZAGA ARR 8:85-92", doi=AS + "Journals/NZAGA/NZAGA_2008/NZAGA_2008_08.pdf",
  acc="downloaded", fold="NZAGA2008_08_longterm", cty="New Zealand", gr="C", expo="none", scr=[S2], notes="Screen grade C/B (composite; first kept); rot focus.")
r("Yearsley2003_DCA_NZAGA", g="DG_Yearsley2003_DCA", cit="Yearsley CW et al. 2003. Can dynamic CA storage be used for Hass? NZAGA ARR 3:12", acc="open", cty="New Zealand", gr="", expo="none (title only)", scr=[S2],
  notes="Duplicate pair with WAC V p. 659. Not graded.")
r("Yearsley2003_WAC5_DCA", g="DG_Yearsley2003_DCA", cit="Yearsley CW, Lallu N, Burmeister D, Burdon J, Billing D. 2003. Can dynamic CA storage be used for Hass? Proc. WAC V p. 659", doi=AS + "WAC5/Papers/WAC5_p659.pdf", acc="open",
  cty="New Zealand", gr="", expo="none (title only)", scr=[S2], notes="Duplicate of NZAGA ARR 3:12. Not graded.")
for sid, cit, note, sn, ex in [
    ("Dixon2003_humidity", "Dixon J et al. 2003. Quality after high humidity storage and/or exogenous ethylene removal. NZAGA ARR 3:14", "text layer may be garbled", "seen", DIX),
    ("Dixon2004_Freshaway", "Dixon J et al. 2004. Quality after storage in MA Freshaway bags. NZAGA ARR 4:80", "control arm", "unseen", "none (title only)"),
    ("Dixon2005_coating", "Dixon J et al. 2005. Alobua FC-12 coating, late season Hass shelf-life. NZAGA ARR 5:51", "shelf-life endpoint", "seen", DIX),
    ("Dixon2005_picktopack", "Dixon J et al. 2005. Increasing pick to pack times increases ripe rots. NZAGA ARR 5:43", "delay arms", "seen",
     DIX + " Also: screen 2 snippet stated its conclusion; storage_models_and_novelty.md records that delays before storage shorten post-storage ripening time; untouched_test_data.md logs a snippet with design and a generic sentence."),
    ("Dixon2007_rootstock", "Dixon J et al. 2007. Effect of rootstock cultivar on ripe fruit quality. NZAGA ARR 7:09", "", "unseen", "none (title only)"),
    ("Elmsly2007_timeofday", "Elmsly TA et al. 2007. Time of day of harvest and ripe fruit quality. NZAGA ARR 7:10", "snippet showed design only (28 d at 4 C, ripen 20 C) -> B", "unseen", "none (design only)"),
    ("Elmsly2007_Biocoat", "Elmsly TA et al. 2007. Biocoat coating and ripe rots. NZAGA ARR 7:12", "", "unseen", "none (title only)"),
    ("Pak2001_earlyseason", "Pak HA, Dawes HM. 2001. Ripe fruit quality of early season fruit and factors influencing maturity. NZAGA ARR 1:06", "", "unseen", "none (title only)"),
    ("Pak2003_rainfall", "Pak HA et al. 2003. NZAGA ARR 3:03 (rainfall)", "standard 5 C / 20 C protocol likely", "unseen", "none (title only)"),
    ("Pak2003_earlymaturity", "Pak HA et al. 2003. NZAGA ARR 3:07 (early maturity)", "standard 5 C / 20 C protocol likely", "unseen", "none (title only)"),
    ("Mandemaker2006_drop", "Mandemaker AJ et al. 2006. Drop heights/harvest methods and quality. NZAGA ARR 6:97-104", "", "unseen", "none (title only)"),
    ("Dixon2001_outturn", "Dixon J. 2001. Fruit quality disorders at out-turn in USA. NZAGA ARR 1:07", "snippet: reference protocol 5 d at 7 C then 20 C to firmometer >= 85", "unseen", "none (protocol only)")]:
    r(sid, cit=cit, acc="open", cty="New Zealand", gr="B" if sid == "Elmsly2007_timeofday" else "", seen=sn, expo=ex, scr=[S2],
      notes=("Title-only flag in screen 2" + (" (%s)" % note if note else "") + "; " + ("graded B from design snippet." if sid == "Elmsly2007_timeofday" else "not graded.")))
r("Quezada2005_UChile_CA", cit="Quezada Tobar DS. 2005. Efecto de la atmosfera controlada y manejo de temperatura en la calidad de palta Hass. Memoria de Titulo, Univ. de Chile",
  doi=AS + "papers/Chile_Papers_A-Z/P-Q-R/QuezadaDiana2005.pdf", acc="downloaded", fold="Quezada2005_CA; Quezada2005_ACtemp", cty="Chile (Pomaire orchard; INIA La Platina)", lang="Spanish",
  seas="single harvest 28 Oct 2003", mat="24.5% DM (9.9% oil)", stor="4 and 6 C x 20, 30, 45 d; 6 atmospheres incl. air", ripT="20 (in air)", arms="2 T x 3 durations x 6 atmospheres; air arm = control",
  endp="individual days to madurez de consumo (0.5-1.0 kgf)", samp="each fruit until ripe", n="10 per removal; 40 for PEV", same="yes", gr="A", seen="seen",
  expo="Consolidation: read in full earlier (external_data_sources.md rank 9, Cuadro 6 [full text]; kept as a 'checked negative'). Screens 2 and 3 marked it unseen; screen 4 guessed 'likely SEEN'.",
  scr=[S2, S3, S4], notes="Two local folders hold copies.")
r("Echeverria1988_thesis", cit="Echeverria 1988. Chilean thesis (cv. Fuerte)", acc="downloaded", fold="Echeverria1988_thesis", cty="Chile", lang="Spanish", gr="excluded", cv="no", expo="none", scr=[S2], notes="Excluded: cv. Fuerte.")
r("Maibee1993_thesis", cit="Maibee 1993. Chilean thesis (cv. Fuerte)", acc="downloaded", fold="Maibee1993_thesis", cty="Chile", lang="Spanish", gr="excluded", cv="no", expo="none", scr=[S2], notes="Excluded: cv. Fuerte.")
r("Frias1995_abs", cit="Frias M. 1995. Evaluacion de distintas modificaciones atmosfericas en la conservacion de paltas cv. Hass. (abstract)", doi=AS + "papers/Chile_Papers_A-Z/D-E-F/FriasMarcia1995_ABS.pdf",
  acc="closed", fold="Frias1995_abs", cty="Chile", lang="Spanish", stor="modified atmospheres", gr="", seen="exposed", expo="Abstract only; screen 2 noted 'has results: not recorded' (results seen, not written). Conservative: exposed.",
  scr=[S2], notes="Only the abstract is held locally; full thesis not obtained. Grade unknown.")
r("Berger1982_abs", cit="Berger H et al. 1982. Almacenamiento de paltas cv. Fuerte y Hass en atmosfera controlada, modificada y refrigeracion comun. (abstract)", doi=AS + "papers/Chile_Papers_A-Z/A-B-C/BergerHorst1982_ABS.pdf",
  acc="closed", fold="Berger1982_abs", cty="Chile", lang="Spanish", stor="CA, MA and common refrigeration", gr="", seen="exposed", expo="Abstract only; 'has results: not recorded'. Conservative: exposed.",
  scr=[S2], notes="Hass arm present. Only the abstract is held locally. Grade unknown.")
for sid, cit in [("Sargent2010_FSHS_Monroe", "Sargent et al. 2010. Proc. Fla. State Hortic. Soc. 123 ('Monroe')"), ("Hatton1963_FSHS_Lula", "Hatton 1963. Proc. Fla. State Hortic. Soc. 76:370-374 ('Lula', 'Taylor')"),
                 ("USDA1965_mrr697_Florida", "Hatton, Reeder & Campbell. 1965. Ripening and storage of Florida avocados. USDA MRR-697 (doi:10.22004/ag.econ.313439)")]:
    r(sid, cit=cit, acc="open", cty="USA (Florida)", gr="excluded", cv="no", seen="exposed", expo="Screen 2 / screen 4: snippets stated results (irrelevant cultivars).", scr=[S2, S4] if sid.startswith("USDA") else [S2],
      notes="Excluded: Florida West-Indian/hybrid cultivars.")
