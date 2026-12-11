# Rows part B: seen sources (screen 1 table B + seen lists named in the screens).
from rows_a import r, S1, S2, S3, S4

SEEN_LIST_NOTE = "On the project seen list (caller list / research_notes); never eligible for sealing; goes to extraction."

def seen(id, cit, doi="", acc="closed", scr=(S1,), gr="", g=None, expo="", notes="", cv="yes", fold="", cty="", lang="English", **kw):
    r(id, g=g, cit=cit, doi=doi, acc=acc, fold=fold, cty=cty, lang=lang, gr=gr, cv=cv, seen="seen", expo=expo or SEEN_LIST_NOTE, scr=scr, notes=notes, **kw)

# --- Screen 1 table B ---
r("Chirinos2021_hydrothermalCA", cit="Chirinos R, et al. 2021. Hydrothermal treatment and CA storage of Hass avocado (2 harvests). Plants 10:2427", doi="10.3390/plants10112427", acc="open",
  cty="Peru (La Molina)", seas="2 harvests", stor="CA 7 C, 30/50 d (+ hydrothermal treatment)", ripT="20", endp="shelf to 4-8 N", gr="A", seen="exposed",
  expo="Screen 1 exposure log: its Methods section states approximate days to edible ripeness per storage arm and harvest, printed before the leak filter was added. NOT blind.", scr=[S1])
seen("Xavier2024_deepLearning", g="DG_Xavier2024", cit="Xavier P, Rodrigues PM, Silva CLM. 2024. Foods 13:1150 (deep learning ripening stages)", doi="10.3390/foods13081150", acc="open", scr=[S1], gr="A",
     cty="Portugal (Lisbon market fruit)", ripT="10, 20, ambient", notes="Same fruit as the Mendeley photographic dataset (screen 4).")
seen("Xavier2024_photodataset", g="DG_Xavier2024", cit="Xavier P, Rodrigues P, Silva CLM. 2024. 'Hass' Avocado Ripening Photographic Dataset. Mendeley Data", doi="10.17632/3xd9n945v8", acc="open", scr=[S4], gr="A",
     cty="Portugal", seas="one acquisition, 3 d post-harvest", stor="none", ripT="10 (85% RH), 20 (85% RH), ambient", arms="3 temperature groups", endp="5-stage ripening index from daily photos; stage 4 = end of shelf life",
     samp="daily", n="478 fruit", same="yes", notes="Only per-fruit open Hass ripening dataset found. Screen 1 also names 'Rodrigues & Silva 2024' as seen (probably a related paper on the same data).")
seen("Gwanpua2018_model", cit="Gwanpua SG, Qian Z, East AR. 2018 (online 2017). Modelling ethylene regulated changes in Hass avocado quality. Postharvest Biol. Technol. 135", doi="10.1016/j.postharvbio.2017.10.002",
     scr=[S1], gr="A", cty="New Zealand", ripT="5, 10, 20", notes="The project's base model and calibration source (10 barrels).")
seen("Eaks1976_chilling", cit="Eaks IL. 1976. JASHS 101:538", doi="10.21273/JASHS.101.5.538", scr=[S1], gr="C", notes="Respiration only per external_data_sources.md.")
seen("Eaks1978_20to40C", cit="Eaks IL. 1978. Ripening, respiration, and ethylene production of 'Hass' avocado fruits at 20 to 40 C. JASHS 103:576", doi="10.21273/JASHS.103.5.576", scr=[S1], gr="A", ripT="20, 25, 30, 35, 40")
seen("Eaks1980_ethylene", cit="Eaks IL. 1980. JASHS 105:744", doi="10.21273/JASHS.105.5.744", scr=[S1], notes="Grade not assessed in the screens.")
seen("Eaks1983_chilling", cit="Eaks IL. 1983. HortScience 18:235-237", doi="10.21273/HORTSCI.18.2.235", acc="open", scr=[S1], gr="A", stor="0, 5, 10 C for 2/4/6 wk, then 20 C", ripT="20",
     notes="Digitised in hass_meta registry.")
seen("EricksonYamashita1964_temperature", cit="Erickson LC, Yamashita T. 1964. Effect of temperature on the ripening of Hass avocados. CAS Yearbook 48:92-95", doi="https://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf",
     acc="open", scr=[S1, S2], gr="A", ripT="12 constant temperatures 6-39", notes="Used as blind holdout 1 (D1). Screen 1 table B gave this paper the title of the companion humidity paper (Erickson & Kikuta, CAS 48:90-91); corrected here.")
seen("Hopkirk1994_rots", cit="Hopkirk G, White A, Beever DJ, Forbes SK. 1994. Influence of postharvest temperatures and the rate of fruit ripening on internal postharvest rots and disorders of New Zealand Hass avocado fruit. NZ J Crop Hort Sci 22:305-311",
     doi="10.1080/01140671.1994.9513839", acc="open", scr=[S1, S3], gr="A", cty="New Zealand", stor="1990: 0/2/4/6/10 C x 2-5 wk; 1991: 6 C 10 d and 2/4/6 C 3 wk; 1992: 6/15/20/25 C 10 d", ripT="15, 18, 20, 25, 30",
     endp="shelf life = mean days at ripening T to fully ripe (daily hand squeeze)",
     notes="storage series reserved for blind holdout 4. 1991 ripening-T series used in holdout 1; 1992 matrix used in holdout 3. Screen 1 also lists 'Hopkirk 1990/1991/1992' (the experiment years of this paper).")
seen("Zauberman1995_lowTemp", cit="Zauberman G, Jobin-Decor MP. 1995. Postharvest Biol. Technol. 5:235", doi="10.1016/0925-5214(94)00027-P", scr=[S1], cv="unclear", notes="= 'Jobin-Decor 1995' on the seen list.")
seen("Zamorano1994_lowTempEthylene", cit="Zamorano JP, et al. 1994. Postharvest Biol. Technol. 4:331", doi="10.1016/0925-5214(94)90044-2", acc="open", scr=[S1])
seen("Meir1997_MAP", cit="Meir S, Naiman D, Akerman M, Hyman JY, Zauberman G, Fuchs Y. 1997. Prolonged storage of 'Hass' avocado fruit using modified atmosphere packaging. Postharvest Biol. Technol. 12:51-60",
     doi="10.1016/S0925-5214(97)00038-0", acc="open", scr=[S1], gr="A", notes="Table 2 shelf life at 20 C after storage already transcribed (external_data_sources.md).")
seen("Woolf1995_dryHeat", cit="Woolf AB, Watkins CB, Bowen JH, Lay-Yee M, Maindonald JH, Ferguson IB. 1995. JASHS 120:1050-1056", doi="10.21273/JASHS.120.6.1050", acc="open", scr=[S1])
seen("Woolf1997_38C", cit="Woolf AB, Lay-Yee M. 1997. HortScience 32:1247", doi="10.21273/HORTSCI.32.7.1247", scr=[S1], expo="Screen 1: 'possibly (Woolf notes); treat as seen to be safe'.")
seen("Woolf2000_sunlight", cit="Woolf AB, Weksler A, Prusky D, Kobiler E, Lurie S. 2000. Direct sunlight influences postharvest temperature responses and ripening of five avocado cultivars. JASHS 125:370", doi="10.21273/JASHS.125.3.370", acc="open", scr=[S1])
seen("Feng2000_1MCP", cit="Feng X, Apelbaum A, Sisler EC, Goren R. 2000. Postharvest Biol. Technol. 20:143", doi="10.1016/S0925-5214(00)00126-5", scr=[S1], gr="B", ripT="22")
seen("Faubion1992_WAC2_CA", g="DG_Faubion_CA_California", cit="Faubion DF, Mitchell FG, Mayer G, Arpaia ML. 1992. Response of Hass avocado to postharvest storage in controlled atmosphere conditions. Proc. WAC II pp. 467-472",
     doi="https://www.avocadosource.com/WAC2/WAC2_p467.pdf", acc="open", scr=[S1, S2], gr="A?", cty="USA (California, Santa Paula)", seas="3 harvests 1989-90 (9 Feb, 27 Apr, 2 Jul), same trees", stor="5 C air control vs CA, CO2 shock",
     notes="Lead R2-01. Screen 1 cited the HortScience 27 abstract (doi 10.21273/HORTSCI.27.6.599c) for the same trial.")
seen("Faubion1992_HortSci_abs", g="DG_Faubion_CA_California", cit="Faubion DF, Mitchell FG, Mayer G, Arpaia ML. 1992. HortScience 27(6) abstract (CA storage of Hass)", doi="10.21273/HORTSCI.27.6.599c", scr=[S1],
     notes="Abstract version of the WAC II paper.")
seen("Hertog2003_MA", cit="Hertog MLATM, Nicholson SE, Whitmore K. 2003. Postharvest Biol. Technol. 29:41", doi="10.1016/S0925-5214(02)00211-9", scr=[S1])
seen("Cox2004_skinColour", cit="Cox KA, McGhie TK, White A, Woolf AB. 2004. Skin colour and pigment changes during ripening of Hass avocado fruit. Postharvest Biol. Technol. 31:287-294", doi="10.1016/j.postharvbio.2003.09.008",
     scr=[S1], gr="A?", ripT="15, 20, 25 (per notes)", expo="Caller list: colour direction exposed; firmness not seen. On seen list.", notes="Reserved for library access in earlier notes.")
seen("PerezSotoValdez2004_storageT", cit="Perez K, Mercado J, Soto-Valdez H. 2004. Note. Effect of storage temperature on the shelf life of Hass avocado. Food Sci. Technol. Int. 10:73", doi="10.1177/1082013204043763",
     scr=[S1, S3], gr="A?", notes="= 'Soto-Valdez 2004' on the seen list; screen 3 item 69 (FSTI2004_Note) merged (same DOI).")
seen("Landahl2009_spatialTexture", g="DG_Cranfield_Landahl", cit="Landahl S, Meyer MD, Terry LA. 2009. J. Agric. Food Chem. 57:7039", doi="10.1021/jf803669x", scr=[S1])
seen("Meyer2010_ethyleneControl", g="DG_Meyer2010_Cranfield", cit="Meyer MD, Terry LA. 2010. Food Chem. 121:1203; and three Acta Hortic. 2010 papers (858.44, 877.142, 884.8)", doi="10.1016/j.foodchem.2010.02.005", scr=[S1])
seen("Meyer2010_Cranfield_PhD", g="DG_Meyer2010_Cranfield", cit="Meyer MD. 2010. PhD thesis, Cranfield University", doi="hdl:1826/10459", acc="open", scr=[S4],
     expo="Seen list (Meyer 2010); screen 4: a search summary exposed qualitative results.")
seen("Meyer2017_ABA", cit="Meyer MD, Chope GA, Terry LA. 2017. J. Sci. Food Agric. 97:3656", doi="10.1002/jsfa.8225", acc="open", scr=[S1], gr="B",
     expo="Screen 1 put it in the seen table as 'group-seen?' (same Terry lab as seen Meyer & Terry / Landahl & Terry; not itself on a list). Kept as seen per screen.",
     notes="Coordinator may move it to unseen; it is B, so it does not affect sealing.")
seen("Donetti2014_markers", g="DG_Donetti_Cranfield", cit="Donetti M, Terry LA. 2014. J. Food Compos. Anal. 34:90; Donetti 2012 Acta Hortic. 945", doi="10.1016/j.jfca.2013.11.011", scr=[S1])
seen("Donetti2011_Cranfield_PhD", g="DG_Donetti_Cranfield", cit="Donetti M. 2011. Postharvest biochemical and physiological characterisation of imported avocado fruit. PhD thesis, Cranfield University", doi="hdl:1826/7672",
     scr=[S1, S4], ripT="18 and 23 (per notes)", notes="Screen 4 item 17 (Cranfield_1826_7672) is this thesis (title matches candidates.md).")
seen("Blakey2011_coldChain_Acta", g="DG_Blakey_UKZN_thesis", cit="Blakey RJ, Bower JP, Bertling I. 2011. Acta Hortic. 911 (cold chain)", doi="10.17660/ActaHortic.2011.911.65", scr=[S1])
seen("Blakey2011_UKZN_PhD", g="DG_Blakey_UKZN_thesis", cit="Blakey RJ. 2011. Management of avocado postharvest physiology. PhD thesis, Univ. KwaZulu-Natal", doi="hdl:10413/7893", acc="open", scr=[S4],
     expo="Read in full (external_data_sources.md rank 1: Tables 12-13, Fig. 8 seen).", notes="Named as 'Blakey 2011' in screen 4's seen list.")
seen("Marques2011_partlyRipe", g="DG_Marques2011_partlyRipe", cit="Marques J, Hofman P, Campbell T, Stubbings B. 2011. How to store partially ripened Hass avocado fruit. Proc. WAC VII, Cairns", acc="open", scr=[S1, S2], gr="B",
     expo="Seen list; search summaries printed approximate days from removal to ripe (cold_storage_history.md breach 2).",
     notes="Screen 1 table B conflated this with the rootstock paper; screen 2 separated them.")
seen("Pedreschi2014_metabolomics", g="DG_Pedreschi_Chile", cit="Pedreschi R, et al. 2014. Postharvest Biol. Technol. 92:172; also Pedreschi 2015 SAJB, 2021 and 2024 Acta, 2022 Foods", doi="10.1016/j.postharvbio.2014.01.024", scr=[S1])
seen("Hernandez2021_metabolites", g="DG_Hernandez2021_ChileRA_CA", cit="Hernandez I, Uarrota V, Paredes D, Fuentealba C, Defilippi BG, Campos-Vargas R, Meneses C, Hertog M, Pedreschi R. 2021. Postharvest Biol. Technol. 174:111457",
     doi="10.1016/j.postharvbio.2020.111457", scr=[S1, S3], gr="A?", cty="Chile", seas="2018-19; 12 orchards x early/middle harvest (24 batches)", stor="30 d at 5 C RA or CA", ripT="20",
     notes="Preprint read in full (CI2MA pp20-30).")
seen("Hernandez2020_CI2MA_preprint", g="DG_Hernandez2021_ChileRA_CA", cit="Hernandez I, et al. 2020. CI2MA preprint pp20-30 (preprint of PBT 174:111457)", doi="https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf", acc="open", scr=[S3])
seen("Arpaia2018_tempEthylene", g="DG_Arpaia2018", cit="Arpaia ML, Collin S, Sievert JR, Obenland D. 2018. Postharvest Biol. Technol. 140:76-84", doi="10.1016/j.postharvbio.2018.02.015", scr=[S1, S2],
     expo="Seen list; qualitative direction of ripening-temperature effect exposed.")
seen("ASHS2016_abs25135", g="DG_Arpaia2018", cit="ASHS 2016 abstract 25135. The influence of ripening temperature on Hass fruit quality", doi="https://ashs.confex.com/ashs/2016/webprogram/Paper25135.html", acc="open", scr=[S2],
     expo="Precursor of Arpaia et al. 2018 (seen).")
seen("Sivankalyani2015_quarantine", cit="Sivankalyani V, et al. 2015. PLoS ONE 10:e0140522", doi="10.1371/journal.pone.0140522", acc="open", scr=[S1])
seen("Hershkovitz2009_embryo", cit="Hershkovitz V, et al. 2009. J. Exp. Bot. 60:791", doi="10.1093/jxb/ern328", acc="open", scr=[S1])
seen("Burdon2017_CAhigherT", cit="Burdon J, Billing D, Pidakala P. 2017. HortScience 52:1107-1110", doi="10.21273/HORTSCI12070-17", acc="open", scr=[S1], gr="B",
     notes="= 'Billing & Pidakala 2017' on screen 1's seen list.")
seen("Burdon2026_review", cit="Burdon JN, et al. 2026. Postharvest quality and disorders of Hass. N.Z. J. Crop Hortic. Sci.", doi="10.1002/nzc2.70188", acc="open", scr=[S1], notes="Review (secondary).")
seen("Sierra2019_storageT", g="DG_Castellanos_Sierra_Colombia", cit="Sierra NM, Londono A, Gomez JM, Herrera AO, Castellanos DA. 2019. Food Sci. Technol. Int. 25", doi="10.1177/1082013219826825", scr=[S1, S3], gr="A?")
seen("Castellanos2016_respModel", g="DG_Castellanos_Sierra_Colombia", cit="Castellanos DA, Mendoza R, Gavara R, Herrera AO. 2016. Int. J. Food Prop. 20:333-349", doi="10.1080/10942912.2016.1160921", scr=[S1, S3], gr="C")
seen("Kassim2020_storage", g="DG_Kassim_UKZN", cit="Kassim A, Workneh TS. 2020. Heliyon 6:e04234", doi="10.1016/j.heliyon.2020.e04234", acc="open", scr=[S1], notes="No firmness variable (candidates.md).")
seen("Giuggioli2021_RTE", cit="Giuggioli NR, et al. 2021. Quality evaluation of the ready-to-eat avocado cv. Hass. Int. J. Food Sci. 6621449", doi="10.1155/2021/6621449", acc="open", scr=[S1], gr="B")
seen("RuizAracil2024_GABA1MCP", cit="Ruiz-Aracil MC, et al. 2024. Foods 13:2485; also Acta Hortic. 1396.78", doi="10.3390/foods13162485", acc="open", scr=[S1, S4], cty="Spain (Granada)", stor="35 d at 5 C, 90% RH",
     ripT="20 (5 d)", endp="firmness N/mm (TA-XT2i)", expo="Seen list; screen 4: a search summary stated the paper's focus (no values).")
seen("Han2023_hyperspectral", cit="Han Y, et al. 2023. Precision Agric.", doi="10.1007/s11119-023-10022-y", acc="open", scr=[S1])
seen("Sibeko2024_ripeningT", cit="Sibeko DS, Shikwambana K, Mathaba N. 2024. Effect of ripening temperature on early-season Hass exocarp colour ... Hort. Sci. (Prague) 51:152-159", doi="10.17221/72/2023-HORTSCI",
     acc="open", scr=[S1], gr="A", seas="May 2022", stor="5.5 C 28 d", ripT="16, 21, 25", expo="Seen list; results partly seen by accident (NOT blind).")
seen("MenaChacon2025_DMstorage", cit="Mena-Chacon LM, Fichet-Lagos T, Campos-Vargas R, Defilippi B, Escalona V. 2025. Ripening of avocado var. Hass with ethylene: effect of dry matter content at harvest and short-term cold storage. Rev. Chapingo Ser. Hortic. 31:e25003",
     doi="10.5154/r.rchsh.2025.02.003", acc="downloaded", fold="RCSH2025_DMstorage; Chapingo2025_etilenoMS", lang="Spanish/English", scr=[S1, S3, S4], gr="A", cty="Chile (Peumo, O'Higgins)",
     seas="7 Oct (DM <22.2%) and 25 Nov 2021 (DM >25.9%)", stor="5 C, 90% RH, 7 or 14 d; ethylene 0/25/110 ppm 24 h at 20 C", ripT="20", endp="consumption maturity = 4.4-8.9 N (Effegi, 8 mm tip)",
     n="3 reps x 30 fruit", same="yes (within harvest)",
     expo="Seen (caller list; external_data_sources.md Table 1 [full text]). Screen 4 listed it as blind-eligible without knowing this.",
     notes="Two local folders hold copies of the same paper.")
seen("Pachon2022_RFNAM", cit="Pachon YV, Balaguera-Lopez HE, Florez-Velasco N. 2022. Postharvest behavior and chilling injury in avocado cv. Hass treated with 1-MCP, ethylene, and intermittent warming. Rev. Fac. Nac. Agron. Medellin 75(2)",
     doi="10.15446/rfnam.v75n2.98741", acc="downloaded", fold="Pachon2022_RFNAM_calentamiento", scr=[S1, S3], gr="A", cty="Colombia", stor="29 d at 2 C; intermittent warming (4 d 2 C + 1 d 18 C; 7 d + 1 d 18 C); 1-MCP; ethylene; control",
     expo="Seen (project notes, full text per external_data_sources.md); screen 3 also logged abstract-conclusion exposure.")
seen("RosasFlores2026_storageT", cit="Rosas Flores N, Saucedo-Veloz C, Lopez-Jimenez A, Saucedo-Reyes D, Valle-Guadarrama S, Loera-Alvarado G. 2026. Agro Productividad", doi="10.32854/1jnde665", acc="open", scr=[S1, S3], gr="B",
     stor="20 C direct vs 2 C 21 d then 20 C")
seen("Eliseeva2026_forecast", cit="Eliseeva LG, et al. 2026. Forecasting the shelf life and marketing duration of Hass avocados. Technology and the study of merchandise", doi="10.33979/2219-8466-2026-4-11", acc="open", scr=[S1])
seen("Bittencourt2024_ethylene", cit="Bittencourt MCS. 2024. UFV thesis (ethylene ripening of Hass); and 2026 Proc. Fla. State Hortic. Soc. 135", doi="10.47328/ufvbbt.2024.499", acc="open", scr=[S1, S3],
     expo="Seen; search summaries quoted firmness values.")
seen("Guenther2025_GA", cit="Gunther CS, et al. 2025. Gibberellin metabolism ... Postharvest Biol. Technol. 113365", doi="10.1016/j.postharvbio.2024.113365", scr=[S1])

# --- Seen-list names from screen 1 ('outside scope') and screens 2-4 ---
seen("Nthai2017_UL_MSc", g="DG_ARC_Kiepersol_2014_ripeningT", cit="Nthai ZM. 2017. Effect of harvest season and time, ripening temperature and days on de-synchronisation of Hass skin colour change with softening during ripening. MSc, Univ. Limpopo",
     doi="hdl:10386/3955", acc="open", scr=[S1], gr="A", cty="South Africa (Kiepersol)", seas="2014 and 2015; May/June/July", stor="5.5 C 28 d", ripT="16, 21, 25",
     notes="Used as blind holdout 2 (transcribed).")
seen("Sibuyi2018_UL_MSc", g="DG_ARC_girdling_2016", cit="Sibuyi H. 2018. Effect of tree girdling, harvest time and ripening temperature on Hass skin colour development during ripening. MSc, Univ. Limpopo", acc="open", scr=[S1],
     gr="A", seas="May/June/July 2016", stor="5.5 C 28 d", ripT="16, 21, 25", expo="Seen; abstract and Results sentences seen (NOT blind).")
seen("Mare2002_CA", cit="Mare L, Truter AB, Dodd MC, Holcroft DM. 2002. CA storage, CO2 shock and/or 1-MCP on Fuerte and Hass avocados. SAAGA Yearbook 25:35-44", acc="open", scr=[S1, S2],
     notes="Fuerte and Hass; Hass arm only.")
seen("ZaubermanFuchs1973", cit="Zauberman G, Fuchs Y. 1973. Ripening processes in avocados stored in ethylene atmosphere in cold storage. JASHS 98:477-480", acc="open", scr=[S1], cv="unclear")
seen("EspinosaCruz2014_RFM_MAP", cit="Espinosa-Cruz CC, Valle-Guadarrama S, Ybarra-Moncada MC, Martinez-Damian MT. 2014. Rev. Fitotec. Mex. 37(3):235-242", doi="10.35196/rfm.2014.3.235", acc="open", lang="Spanish",
     scr=[S1, S3], gr="A?", ripT="18 and 5 (constant)", notes="Graded A- in earlier notes.")
seen("Lemmer2005_ripeprotocols", cit="Lemmer D, Malumane RT, Nxundu Y, Kruger FJ. 2005. Developing appropriate ripening protocols for the avocado 'ripe and ready' programmes. SAAGA Yearbook 28:14-17", acc="open", scr=[S1, S2], gr="B",
     notes="Screen 2 gives pages 28:18-23; candidates.md gives 28:14-17 - page range unresolved.")
seen("LemmerKruger2015_SAAGA38", cit="Lemmer D, Kruger FJ. 2015. [Maluma and Hass storage/ripening regimes]. SAAGA Yearbook 38:19", acc="downloaded", fold="SAAGA2015_p19", scr=[S1, S2], gr="B",
     notes="Methods opened again in screen 2; no results recorded.")
seen("Kok2011_UKZN_MSc", g="DG_Kok_ULT_UKZN", cit="Kok RD. 2011. Enhancement of Hass avocado shelf life using ultra-low temperature shipping or 1-MCP treatment and cold chain management. MSc, UKZN", doi="hdl:10413/8653", acc="open",
     scr=[S1, S4], gr="A?", stor="1 vs 5.5 C for 28 or 56 d; 1-MCP; wax; cold-chain breaks", expo="Seen (full text, external_data_sources.md).")
seen("Lutge2011_UKZN_thesis", cit="Lutge 2011. UKZN thesis (Fuerte)", scr=[S1], cv="no", gr="excluded", notes="Excluded: cultivar Fuerte.")
seen("Lutge2010_SAAGA33", cit="Lutge et al. 2010. SAAGA Yearbook 33:39 (Fuerte)", acc="open", scr=[S2], cv="no", gr="excluded", notes="Excluded: cultivar Fuerte.")
seen("WolteringPaillart2019_WUR1924", g="DG_WUR_GreenCHAINge", cit="Woltering E, Paillart M. 2019. Dynamics of ripening of avocado fruit. WFBR report 1924", doi="10.18174/503785", acc="open", scr=[S1, S2, S4], gr="B",
     expo="Seen; Section 3.1 read (not blind for 18-22 C softening).", notes="Screen 1 and 2 exposure logs mention edepot 503785.")
seen("WestraPaillart2018_WUR1858", g="DG_WUR_GreenCHAINge", cit="Westra E, Paillart M. 2018. Validation of Smart-r-tag ... strawberry and avocado. WFBR report 1858", doi="10.18174/563041", acc="open", scr=[S1, S4], gr="B")
seen("WUR_GC28_factsheet", g="DG_WUR_GreenCHAINge", cit="WUR GreenCHAINge factsheet GC28 (ready-to-eat avocado; softening at 18/20/22 C; RTE storage 8 vs 18 C)", acc="open", scr=[S4],
     expo="Search summaries quoted results; not blind.")
seen("WUR_GC30_factsheet", g="DG_WUR_GreenCHAINge", cit="WUR GreenCHAINge factsheet GC30 (homogeneity)", acc="open", scr=[S4], expo="Qualitative exposure; seen programme.")
seen("Arpaia1993_CAS77", cit="Arpaia ML. 1993. Studies in the postharvest handling of California avocados. CAS Yearbook 77:79-88", acc="open", scr=[S1, S2], gr="B", stor="1.1 vs 5 C for 0/2/3 wk", ripT="20")
seen("Undurraga2007_WAC6", cit="Undurraga P, Olaeta JA, San Martin J. 2007. Effect of temperature break ... Hass during refrigerated storage. Proc. WAC VI", acc="open", scr=[S1, S2, S3], gr="B")
seen("Canessa_PUCV_thesis", cit="Canessa Fernandez P. (year n.s.; harvests 2004-05). Efecto del quiebre de temperatura en almacenaje refrigerado ... paltas cv. Hass. Undergraduate thesis, PUCV", acc="open", lang="Spanish",
     scr=[S2, S3, S4], gr="B", expo="Seen; search summaries repeated design and a qualitative conclusion.")
seen("OsunaGarcia2005_RFM_1MCP", cit="Osuna-Garcia JA, Beltran JA, Vazquez-Valdivia V. 2005. Efecto del 1-MCP sobre el comportamiento postcosecha del aguacate Hass. Rev. Fitotec. Mex. 28(1):1-8", doi="10.35196/rfm.2005.1.1",
     acc="downloaded", fold="Redalyc_61028101", lang="Spanish", scr=[S1, S2, S3], gr="B", expo="Seen; a search summary also quoted shelf-life numbers.")
seen("OsunaGarcia2017_REMEXCA_clima", cit="Osuna-Garcia JA, et al. 2017. Influencia del clima y rugosidad sobre la tolerancia a refrigeracion del aguacate Hass. REMEXCA Pub. Esp. 19", doi="10.29312/remexca.v0i19.660",
     acc="downloaded", fold="REMEXCA2017_clima", lang="Spanish", scr=[S1, S3], gr="A", stor="4, 6, 8 C x 3 or 4 weeks", seas="2015-16 and 2016-17; 3 orchards", expo="Seen; preferred storage T exposed.")
seen("Langat2022_Kenya", g="DG_Kenya_charcoal_cooler", cit="Langat et al. 2022. Int. J. Agric. Environ. Res. 8(2) (charcoal evaporative cooler vs ambient, Hass, Kenya)", acc="open", scr=[S1, S3], gr="B", cty="Kenya",
     expo="Seen; firmness at day 0 and 12 seen via search summary.")
r("Ndirangu_JKUAT_charcoal_cooler", g="DG_Kenya_charcoal_cooler", cit="Ndirangu et al. Int. J. Agric. Environ. Res. (ageconsearch 333836): evaporative charcoal cooler with PV vs ambient, Hass", acc="open", cty="Kenya",
  stor="charcoal cooler vs ambient (fluctuating)", arms="2 storage environments", endp="firmness, weight loss, TSS, vitamin C", gr="B", seen="exposed",
  expo="Screen 4: abstract-level qualitative result in a search summary.", scr=[S4], notes="Probably the same study as Langat 2022 (seen): same journal, design and country - grouped.")
seen("Benitez2021_BSAA", cit="Benitez J, Sanchez A, Bolanos C, Bernal L, Ochoa-Martinez C, Velez C, et al. 2021. Cambios fisicoquimicos del aguacate Hass durante el almacenamiento frio y la maduracion acelerada. Biotecnol. Sect. Agropecu. Agroind. 19(2)",
     doi="10.18684/bsaa.v19.n2.2021.1490", acc="downloaded", fold="BSAA2021_frioacelerada; Unicauca_Hass_5-7-9_17-20-23", lang="Spanish", scr=[S1, S3, S4], gr="A", cty="Colombia (Valle del Cauca)",
     stor="5, 7, 9 C for 20 d", ripT="17, 20, 23", arms="3 x 3 storage T x ripening T",
     expo="Seen (external_data_sources.md full text); screens 3 and 4 also logged search-summary exposure (best combination; a firmness value).",
     notes="Screen 3 treated it as new-but-exposed; screen 4 as seen. Two local folders hold copies.")
seen("Ogawa2026_VisNIR", cit="Ogawa A, Terakado M, Nakadate R, Chiba R, Yamamoto N. 2026. AgriEngineering 8:130", doi="10.3390/agriengineering8040130", acc="open", scr=[S1, S4], gr="B", ripT="15, 20, 25, 30, 35 (2 d)",
     notes="Ripeness predicted by PLS, not measured (B-/C).")
seen("Tijskens2003_2004", cit="Tijskens LMM et al. 2003/2004 (keeping-quality models; Tijskens 2004 PhD thesis WUR edepot 121554)", acc="open", scr=[S1], gr="C", cv="unclear", notes="Modelling sources (secondary).")
seen("Maftoonazad2007_2008", g="DG_Maftoonazad_McGill", cit="Maftoonazad N, Ramaswamy HS, et al. 2007 Carbohydr. Polym. 68:341; 2008 (coated avocados at 5, 10, 20 C)", scr=[S1, S4], cv="unclear")
seen("MaftoonAzad2006_McGill_PhD", g="DG_Maftoonazad_McGill", cit="Maftoon Azad N. 2006. PhD thesis, McGill (pectin coatings)", doi="10.82308/36568", acc="open", scr=[S4], cv="unclear",
     expo="Seen (as Maftoonazad 2007/2008 papers); abstract qualitative result.")
seen("SaguyPesis2005", cit="Saguy & Pesis 2005", scr=[S1], cv="unclear", notes="Citation details not given in the screens.")
seen("Pesis2002_ethyleneCI", cit="Pesis E, et al. 2002. Ethylene involvement in chilling injury symptoms of avocado during cold storage. Postharvest Biol. Technol. 24:171-181", acc="open", scr=[S1])
seen("Mizrach2000_CEA", cit="Mizrach A, Flitsanov U, Akerman M, Zauberman G. 2000. Comput. Electron. Agric. 26:199-207", scr=[S1], cv="unclear")
seen("AkermanZauberman2000", cit="Akerman & Zauberman 2000", scr=[S1], cv="unclear", notes="Citation details not given in the screens.")
seen("Florissen1996_heat", cit="Florissen P, et al. 1996. Postharvest Biol. Technol. 8:129", scr=[S1])
seen("Correa1992_UPM_05-037", g="DG_Correa_UPM", cit="Correa PC, Ruiz-Altisent M, de la Plaza JL. 1992. Aplicacion del impacto mecanico no destructivo ... Hass durante la maduracion a +20 C y durante la conservacion a +6 C (UPM 05-037)",
     doi="https://oa.upm.es/21812/1/05-037.pdf", acc="open", lang="Spanish", scr=[S1, S3], gr="A?", ripT="20 and 6", expo="On seen list (untouched_test_data.md); never actually opened (bot-blocked).")
seen("Correa1992_UPM_05-041", g="DG_Correa_UPM", cit="Correa et al. 1992. Aplicacion de la cinetica de Arrhenius en la piel del aguacate cv. Hass en la maduracion durante la atmosfera modificada (UPM 05-041)", acc="open", lang="Spanish", scr=[S3],
     expo="On seen list per screen 3; never opened (bot-blocked).")
seen("LeeYoung1984", cit="Lee & Young 1984. JASHS 109:689 (Fuerte)", scr=[S1], cv="no", gr="excluded", notes="Excluded: cultivar Fuerte.")
seen("KosiyachindaYoung1976", cit="Kosiyachinda S, Young RE. 1976. JASHS 101:665", scr=[S1], cv="unclear")
seen("YoungKosiyachinda1975_CAS59", cit="Young RE, Kosiyachinda S. 1975-76. Low temperature storage of ripe avocado fruit. CAS Yearbook 59:73-76", acc="open", fold="CAS1975_ripestorage", scr=[S1, S2], gr="C", cv="unclear",
     notes="Storage of ripe fruit (not time to ripe). The local folder holds a 1.6 kB HTML page, not the paper.")
seen("Zauberman1977_storageT", cit="Zauberman G, Schiffmann-Nadel M, Yanko U. 1977. The response of avocado fruits to different storage temperatures. HortScience 12:353-354", doi="10.21273/HORTSCI.12.4.353", scr=[S1], cv="unclear",
     expo="Seen list; secondary qualitative statements exposed.")
seen("Ashton2006", cit="Ashton et al. 2006. J. Agric. Food Chem. (20 C only)", scr=[S1])
seen("BowerJackson2003", cit="Bower & Jackson 2003", scr=[S1], notes="Citation details not given in the screens.")
seen("BowerBertling2010", cit="Bower & Bertling 2010", scr=[S1], notes="Citation details not given in the screens.")
seen("VanRooyen2005_Pinkerton", cit="Van Rooyen 2005 (Pinkerton)", scr=[S1], cv="no", gr="excluded", notes="Excluded: cultivar Pinkerton.")
seen("Mans1995_KZNregimes", cit="Mans CC, Donkin DJ, Boshoff M. 1995. Maturity and storage temperature regimes for KwaZulu/Natal avocados. SAAGA Yearbook 18:102-105", acc="downloaded", fold="SAAGA1995_p102",
     scr=[S1, S2], gr="C", cty="South Africa", expo="Seen ('Donkin & Boshoff 1995' on screen 1's seen list; checked in candidates.md).",
     notes="Hass only in the maturity part (room temperature, 2 fruit/sample); storage-regime experiments used Fuerte.")
seen("Mukovhanama2019_UL_MSc", cit="Mukovhanama (2019/2020). Effect of partial root-zone drying, storage temperature and days to ripening on post-harvest quality of Hass. MSc, Univ. Limpopo", acc="open", scr=[S1, S4],
     stor="2.0 vs 5.5 C", expo="Seen list; a search summary stated a qualitative interaction result.")
seen("Gomez2000_UChile_AC", cit="Gomez Morales CA. 2000. Comportamiento de frutos de palto var. Hass almacenados a diferentes concentraciones de CO2 y O2. Memoria, Univ. de Chile", doi="https://www.avocadosource.com/papers/Chile_Papers_A-Z/G-H-I/GomezClaudia2000.pdf",
     acc="downloaded", fold="Gomez2000_UChile", lang="Spanish", scr=[S1, S2, S3], gr="A?", stor="4 C, 24 and 35 d; CO2/O2 13/7, 10/10, 6/5, 0/21 (air)", ripT="20",
     expo="Seen (screens 1-2 seen lists; external_data_sources.md read full text). Screen 3 listed it as clean without knowing this.")
seen("Ceroni2004_UChile", cit="Ceroni 2004. Univ. de Chile thesis (5 C for 6, 21, 35 d; ripen 20 C)", acc="open", lang="Spanish", scr=[S1, S2])
seen("Angulo1999_UChile", cit="Angulo 1999. Univ. de Chile thesis", acc="open", lang="Spanish", scr=[S1, S2])
seen("Falla2006_UVG", cit="Falla 2006. UVG thesis (Guatemala; harvest-maturity characterisation)", acc="open", lang="Spanish", scr=[S1], gr="C")
seen("Martin2007", cit="Martin 2007", scr=[S1], notes="Citation details not given in the screens.")
seen("Mondaca2003_UChile_AC", cit="Mondaca Arriagada CA. 2003. Comportamiento de paltas var. Hass almacenadas en atmosfera controlada. Memoria, Univ. de Chile", doi="https://www.avocadosource.com/papers/Chile_Papers_A-Z/M-N-O/MondacaClaudio2003.pdf",
     acc="downloaded", fold="Mondaca2003_AC", lang="Spanish", scr=[S1, S2, S3], gr="A", cty="Chile", seas="2000-2001", stor="5 C, 90-95% RH, 21/35/45 d; CA (air arm to confirm)", ripT="20",
     endp="days to soft (0.5-1.5 kgf)", expo="Seen (screens 1-2 seen lists; external_data_sources.md). Screen 3 listed it as clean without knowing this.")
seen("Bravo1997_UChile", cit="Bravo O. 1997. Efecto de la epoca de cosecha y la temperatura de almacenaje en la calidad de frutos de palto. Memoria, Univ. de Chile", acc="downloaded", fold="Bravo1997_epocacosecha", lang="Spanish",
     scr=[S1, S2, S3], gr="excluded", cv="no", expo="Seen list; a search summary gave the preferred storage T (qualitative).",
     notes="Excluded: main cultivar Gwen (0, 3, 6 C x 10/20/30 d, ripening 18 C); a Hass comparison at 1 vs 5 C may be literature - recheck before final exclusion.")
seen("Ledwaba2025_UL", cit="Ledwaba KF. 2025. MSc, Univ. Limpopo (Hass, Maluma-Hass, Carmen-Hass x harvest time)", acc="open", scr=[S2], gr="B",
     expo="Methods read earlier (candidates.md: ripening at ambient only); screen 2: a snippet stated a colour result at 25 C.")
seen("Forero2007_McGill_MA", cit="Forero MP. 2007. Storage life enhancement of avocado fruits. MSc, McGill", doi="10.82308/35388", acc="open", scr=[S4], gr="B", stor="MA vs air at 7 C, 90% RH", ripT="15")
seen("Vo2020_Massey_coldshock", cit="Vo DH. 2020. Does cold shock treatment extend the shelf life of avocado fruit? Master of Food Technology, Massey", doi="hdl:10179/16947", acc="open", scr=[S4], gr="B", cv="unclear",
     expo="Consolidation: already read in full (external_data_sources.md 'Vo DH 2020/2021 Massey thesis [full text]'; lead L01). Screen 4 listed it as unseen with a qualitative search-summary exposure.")
seen("RosasFlores2016_RITP", cit="Rosas Flores N, Saucedo Veloz C, Garcia Osorio C, Saucedo Reyes D. 2016. Produccion de etileno y cambios asociados a la maduracion de frutos de aguacate Hass y Carmen Hass. Rev. Iberoam. Tecnol. Postcosecha 17:24-29",
     acc="open", lang="Spanish", scr=[S3], expo="Consolidation: already read (external_data_sources.md Fig. 1A [full text]; lead L04). Screen 3 item 47 listed it as not opened.",
     notes="Hass and Carmen Hass; Hass arm only.")
seen("Eaks1966_ethylene_CAS50", cit="Eaks IL. 1966. The effect of ethylene upon ripening and respiratory rate of avocado fruit. CAS Yearbook 50:128-133", doi="https://www.avocadosource.com/CAS_Yearbooks/CAS_50_1966/CAS_1966_PG_128_133.pdf",
     acc="downloaded", fold="CAS1966_ethylene", scr=[S2], gr="B", ripT="20", expo="Consolidation: read in full earlier (lead L10; peak_physiology.md and the peak-variability report quote its results). Screen 2 marked it unseen.",
     notes="Hass and Fuerte per project notes (screen 2 could not confirm the cultivar).")
seen("Vuthapanich1995_WAC3_location", cit="Vuthapanich S, Hofman PJ, et al. 1995. Effects of production location in south-east Queensland on postharvest quality of Hass avocado fruit. Proc. WAC III pp. 316-320",
     doi="https://www.avocadosource.com/WAC3/wac3_p316.pdf", acc="downloaded", fold="Hofman1995_WAC3_location", scr=[S2], gr="A", cty="Australia (SE Queensland, 5 orchards)",
     seas="1993; early/mid/late harvests", mat="~24, 29, 34% DM", stor="none vs 7 C for 3 weeks", ripT="22", arms="5 orchards x 3 maturities x 2 storage histories", endp="days to eating soft by hand pressure",
     n="10 fruit per orchard x harvest x storage", same="yes",
     expo="Consolidation: this is project lead L18 (candidate_leads.csv, 'verified_from_full_text'); peak_physiology.md records results (days to max ethylene shorter in more mature and in stored fruit). Screen 2 listed it as unseen 'Hofman1995_WAC3_location'.",
     notes="Screen 2 attributed it to 'Hofman PJ et al.'; first author is Vuthapanich S (Hofman co-author). Not the same as Hofman, McLauchlan & Smith 1995 (WAC III p. 335, ethylene sensitivity; also seen as lead L02).")
seen("Kassim2013_UKZN_MSc", g="DG_Kassim_UKZN", cit="Kassim A. 2013. Evaluating the effects of pre-packaging, packaging and varying storage environment treatments on the quality of avocados. MSc Agric Eng, UKZN", doi="hdl:10413/11497",
     acc="open", scr=[S4], gr="B", stor="Exp I: 5 or 10 C x 85/90% RH 12 d; Exp II: stepped 5.5/5/4.5 C 28 d vs ambient", expo="Screen 4: a search summary stated a qualitative shelf-life result (packaged vs control).",
     notes="Probably the thesis behind Kassim & Workneh 2020 (seen) - grouped.")
seen("Cranfield_LDV_images_data", g="DG_Cranfield_Landahl", cit="Images of 'Hass' avocados from Spain and Chile. Cranfield Online Research Data (CORD)", doi="10.17862/cranfield.rd.11764188", acc="open", scr=[S4],
     expo="Consolidation: the project already uses this laser-Doppler firmness data (model/hass_cranfield_firmness, Spain and Chile viewed). Screen 4 listed it as unseen.")
r("Cranfield_1826_8229", g="DG_Cranfield_Landahl", cit="Biochemical and textural ripeness assessment of avocado fruit from different origins. Cranfield thesis (author unknown)", doi="hdl:1826/8229", acc="open", gr="", cv="unclear",
  seen="exposed", expo="Identity uncertain: screen 4 says 'possibly Landahl' (seen). Conservative: exposed.", scr=[S4], notes="DSpace 403; not screened. Grade not assessed.")
