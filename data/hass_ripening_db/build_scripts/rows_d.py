# Rows part D: screen 3 (LatAm) and screen 4 (theses/data) items not already merged; orphan folders.
from rows_a import r, S1, S2, S3, S4

# ---------------- Screen 3 ----------------
r("Escobar2019_InfTecnol", g="DG_Antioquia_DM_storage", cit="Escobar JV, et al. 2019. Influencia de la materia seca como indice de madurez de cosecha y tiempo de almacenamiento en frio sobre la calidad del aguacate cv. Hass producido en la Region del Tropico Alto. Inf. Tecnol. 30(3):199",
  doi="10.4067/S0718-07642019000300199", acc="downloaded", fold="InfoTec2019_materiaseca", cty="Colombia (Antioquia, 4 export farms)", lang="Spanish", mat="harvest at DM 22, 26, 30% (sampled every 15 d)",
  stor="5 C, 90% RH, 3, 4, 5 weeks", ripT="20 (90% RH)", arms="3 DM x 3 storage durations", endp="quality incl. firmness (endpoint to confirm)", same="yes within each DM", gr="A", expo="none", scr=[S3],
  notes="Probable same programme as Rodriguez et al. 2021 DYNA (DM 19/22/26/30%, 0/3/4/5 wk at 5 C, ripen 20 C) - grouped.")
r("Donadon2012_RBF", g="DG_Donadon_UNESP", cit="Donadon JR, Durigan JF, Morgado CMA, Santos LO. 2012. Armazenamento refrigerado de abacates 'Hass'. Rev. Bras. Frutic. 34(4):981", doi="10.1590/S0100-29452012000400004", acc="open",
  cty="Brazil (Bauru SP)", lang="Portuguese", seas="harvest 24 Sep 2007; test 2 harvest 12 Aug 2008", stor="5, 10, 15 C up to 21 d, lots moved to 22 C at 7/14/21 d; control direct to 22 C; test 2: 2 and 4 C for 45 d",
  ripT="22", arms="storage T x duration + 22 C control", endp="appearance score shelf life (useful life while score >= 3); firmness not seen", samp="2 d", n="10 fruit per combination (appearance)", same="yes within test",
  gr="A?", seen="seen", expo="Consolidation: a full-text summary of this paper is in the project notes (external_data_sources.md lists Donadon et al. 2012 RBF as read). Screen 3 treated it as clean.",
  scr=[S3], notes="Probable re-publication of part of Donadon 2009 thesis (harvest years differ between texts) - grouped.")
r("Donadon2009_UNESP_thesis", g="DG_Donadon_UNESP", cit="Donadon JR. 2009. Disturbio fisiologico provocado pelo frio e prevencao com tratamentos termicos em abacates. Doctoral thesis, UNESP Jaboticabal", doi="hdl:11449/105279", acc="downloaded",
  fold="UNESP2009_friotermico", cty="Brazil (Bauru SP)", lang="Portuguese", seas="Exp I 24 Sep 2005; Exp II 12 Aug 2006; 1 Aug 2007", stor="5, 10, 15 C for 21 d; lots moved at 7, 14, 21 (28) d", ripT="22",
  arms="storage T x duration", gr="A?", seen="exposed", expo="Screen 3: a search summary gave a qualitative Hass result (storage at >= 10 C only delayed ripening). Not blind.", scr=[S3])
r("Daiuto2012_RBPA", cit="Daiuto ER, Cabia NC, Fumes JGF, Vieites RL, Carvalho LR, Garcia MR. 2012. Capacidade anti radical livre e qualidade pos colheita de abacate 'Hass'. Rev. Bras. Prod. Agroind. 14(1):51-62",
  doi="https://repositorio.unesp.br/bitstreams/9aa7d809-09fd-4b37-afde-a3afeee44b8f/download", acc="downloaded", fold="UNESP_9aa7d809", cty="Brazil", lang="Portuguese", stor="none", ripT="24 (70% RH) vs 10 (90% RH)",
  arms="2 constant temperatures, 21 d", endp="postharvest quality (firmness to confirm)", same="probably yes", gr="A?", seen="exposed",
  expo="Consolidation (conservative): the project notes record the direction of a firmness result for a 'UNESP study, refrigerated (10 C) vs 24 C' Hass comparison - very probably this paper. Screen 3 recorded none.",
  scr=[S3], notes="Same UNESP Botucatu group as Cabia 2013 and Vieites/Russo.")
r("BarrientosPriego2016_RCSH_Ca", cit="Barrientos-Priego AF, Martinez-Damian MT, Vargas-Madriz H, Lazaro-Dzul M, et al. 2016. Effect of preharvest calcium spraying on ripening and chilling injury in 'Hass' avocado. Rev. Chapingo Ser. Hortic.",
  doi="10.5154/r.rchsh.2016.04.010", acc="downloaded", fold="Redalyc_60947915001", cty="Mexico", lang="English/Spanish", stor="5 C, 85% RH, 5 weeks vs ambient", ripT="22 (ambient arm)", arms="Ca sprays x 2 temperature regimes",
  endp="to confirm (weight loss, PPO, chilling injury)", n="6 trees per treatment, pooled", same="yes", gr="A?", expo="low: a search summary listed variables only (no results)", scr=[S3],
  notes="Screen grade A?/B (composite; first kept). Endpoint may be chilling injury rather than ripening - check.")
r("CamposGutierrez2020_UNALM", cit="Campos Gutierrez DC. 2020. Cambios metabolicos y fisicoquimicos durante la maduracion de palta Hass. MSc thesis, UNALM (Peru)", doi="https://repositorioslatinoamericanos.uchile.cl/handle/2250/4739648",
  acc="open", cty="Peru", lang="Spanish", stor="7 C, 90% RH, 0, 15, 30, 50 d", ripT="19-20", arms="4 storage histories", gr="A?", expo="none (search-result design line only; not opened)", scr=[S3],
  notes="UNALM/La Molina group: check overlap with Chirinos 2021 (exposed), 2022 and 2023 before sealing.")
r("CeraCandelilla_UNAM", cit="Preservacion del aguacate con emulsion de cera de candelilla. Tesis, Facultad de Quimica, UNAM (year n.s.; probably 1980s)", doi="https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000034926/3/0034926.pdf",
  acc="downloaded", fold="UNAM_0034926", cty="Mexico", lang="Spanish", stor="6 and 8 C vs ambient (~16-19 C)", ripT="ambient", arms="wax treatments x 3 temperature regimes", endp="'patron de maduracion' (to confirm)",
  same="probably yes", gr="A?", expo="table caption only (no values)", scr=[S3], notes="Scanned; OCR poor.")
r("Cabia2013_UNESP_thesis", g="DG_Cabia_1MCP_UNESP", cit="Cabia NC. 2013. Aplicacao de 1-MCP na conservacao de abacate 'Hass'. MSc thesis, UNESP Botucatu", doi="https://repositorio.unesp.br/server/api/core/bitstreams/60c284a0-e172-4acc-b5cd-1fa8f81eaf19/content",
  acc="downloaded", fold="UNESP2013_1MCPHass", cty="Brazil (Jaguacy, Bauru SP)", lang="Portuguese", seas="2011", stor="1-MCP 0/200/300/400 ppm 12 h, then 10 C 90% RH; to ambient after ~15 d", arms="4 doses (0 = control)",
  endp="firmness and others", samp="0, 3, ..., 18 d", same="yes", gr="B",
  expo="Accidental: thesis Results passage on mass loss (refrigerated vs ambient, %) was printed. Not a ripening-time/firmness exposure under deviation 3 (noted only).", scr=[S3])
r("Cabia2013_EnergAgric", g="DG_Cabia_1MCP_UNESP", cit="Cabia NC, Vieites RL. 2013. Energia na Agricultura 28(2):129-134 (1-MCP on Hass)", doi="10.17224/energagric.2013v28n2p129-134", acc="downloaded", fold="EnergAgric2013_1MCP",
  cty="Brazil", lang="Portuguese", gr="B", expo="none", scr=[S3], notes="Article version of the Cabia 2013 thesis.")
r("Vieites2014_RBF_MAP", g="DG_Russo_Vieites_MAP", cit="Vieites RL, Russo VC, Daiuto ER. 2014. Qualidade do abacate 'Hass' frigoarmazenado submetido a atmosferas modificadas ativas. Rev. Bras. Frutic. 36(2)", doi="10.1590/0100-2945-162/13",
  acc="open", cty="Brazil (Jaguacy)", lang="Portuguese", seas="2010 harvest, 21.6% oil", stor="MAP at 10 C, 90% RH, 25 d", ripT="none", arms="5 atmospheres", endp="firmness, PME, PG", samp="5 d", same="yes", gr="B", seen="exposed",
  expo="Group exposure: a search summary gave a qualitative firmness statement for the Russo/Vieites MAP study (same fruit lot).", scr=[S3])
r("Russo2012_UNESP_thesis", g="DG_Russo_Vieites_MAP", cit="Russo VC. 2012. Conservacao refrigerada de abacate 'Hass' e 'Fuerte' submetidos a atmosferas modificadas ativas. MSc thesis, UNESP Botucatu",
  doi="https://repositorio.unesp.br/server/api/core/bitstreams/4e6b02bd-6441-4011-86a6-24ba2343e127/content", acc="downloaded", fold="UNESP2012_MAPHassFuerte", cty="Brazil", lang="Portuguese", stor="10 C, 90% RH, 35 d, MAP",
  arms="MAP", endp="firmness, mass loss", samp="5 d", same="yes", gr="B", seen="exposed", expo="Screen 3: search summary, qualitative ('firmness maintained' under MAP).", scr=[S3])
r("Russo_EnergAgric_643", g="DG_Russo_Vieites_MAP", cit="Russo VC, Vieites RL, Daiuto ER. Energia na Agricultura (revistas.fca.unesp.br article 643)", acc="downloaded", fold="EnergAgric_643", cty="Brazil", lang="Portuguese", gr="B",
  seen="exposed", expo="Group exposure (see Russo 2012).", scr=[S3])
r("Garcia2026_UNESP_AVG_SA", cit="Garcia RM. 2026. Aplicacao de aminoetoxivinilglicina e acido salicilico para conservacao pos-colheita de abacate 'Hass'. MSc thesis, UNESP Botucatu", doi="https://repositorio.unesp.br/bitstreams/c919bc8c-2f1f-416a-9e45-a502effb1c54/download",
  acc="downloaded", fold="UNESP_c919bc8c", cty="Brazil", lang="Portuguese", stor="PVC trays at 10 C, 90% RH, 35 d", arms="AVG / SA doses", endp="firmness over 35 d", same="yes", gr="B", expo="none", scr=[S3])
r("Daiuto2012_Semina_propolis", cit="Daiuto ER, Minarelli PH, Vieites RL, Orsi RO. 2012. Propolis e cera vegetal na conservacao de abacate Hass. Semina Cienc. Agrar. 33(4):1463", doi="10.5433/1679-0359.2012v33n4p1463",
  acc="downloaded", fold="Semina2012_propolis", cty="Brazil", lang="Portuguese", stor="10 C, 90% RH, 15 d", ripT="23 (3 d simulated retail)", arms="8 coatings incl. control", endp="firmness (Stevens LFRA, TA 9/1000 probe)",
  samp="0-18 d every 3 d", n="3 reps", same="yes", gr="B", expo="none", scr=[S3])
r("RosasFlores2020_ActaAgron", g="DG_RosasFlores_etefon", cit="Rosas-Flores N, Saucedo-Veloz C, Saucedo-Reyes D, Lopez-Jimenez A, Valle-Guadarrama S, Ramirez-Guzman ME, Chavez-Franco SH. 2020. Maduracion en poscosecha de frutos de aguacate cultivares Hass y Mendez tratados con etefon. Acta Agron. 69(4)",
  doi="10.15446/acag.v69n4.89994", acc="downloaded", fold="ActaAgron2021_etefon", cty="Mexico (Salvador Escalante, Michoacan)", lang="Spanish", mat="23.4% DM", stor="none", ripT="20", arms="ethephon doses + control",
  endp="weight and firmness loss", samp="2 d", same="yes", gr="B", expo="none", scr=[S3], notes="Different paper from Rosas Flores 2016 RITP and 2026 (both seen).")
r("RosasFlores2021_TrendsHortic", g="DG_RosasFlores_etefon", cit="Rosas-Flores N, et al. 2021. English version of the ethephon paper. Trends in Horticulture 4(1)", doi="10.24294/th.v4i1.1805", acc="open", cty="Mexico", gr="B", expo="none", scr=[S3],
  notes="Duplicate (English version) of Acta Agron. 2020.")
r("HerreraGonzalez2017_REMEXCA", cit="Herrera-Gonzalez JA, Salazar-Garcia S. 2017. Impactos al fruto de aguacate 'Hass' en la linea de empacado y su efecto en la calidad postcosecha. REMEXCA Pub. Esp. 19", doi="10.29312/remexca.v0i19.672",
  acc="downloaded", fold="REMEXCA2017_impactos", cty="Mexico (4 packhouses, Sept 2012)", lang="Spanish", stor="study 3: impacts + refrigeration vs none", ripT="23", arms="impact types x heights; refrigeration arm",
  endp="quality at madurez de consumo (days to ripe to confirm)", n="20 per treatment", same="probably yes", gr="B", expo="none", scr=[S3], notes="Screen: B (A? if refrigerated and non-refrigerated controls share harvest); summary list called it A?.")
r("TochihuitlMartinon2018_REMEXCA", cit="Tochihuitl-Martinon A, Chavez-Franco SH, Saucedo-Veloz C, Suarez-Espinosa J, Guerra-Ramirez D. 2018. Extractos de Persea americana que retrasan maduracion en frutos de aguacate. REMEXCA 9(8)",
  doi="10.29312/remexca.v9i8.1720", acc="downloaded", fold="REMEXCA2018_extractos", cty="Mexico", lang="Spanish", seas="Nov 2015; 25.9% DM", stor="none", arms="extracts + control", endp="hand firmness 5-1 scale to 1", samp="daily",
  same="yes", gr="B", expo="none", scr=[S3])
r("TochihuitlMartinon2026_REMEXCA", cit="Tochihuitl-Martinon A, et al. 2026. Aplicacion de soluciones para retrasar la maduracion de aguacate 'Hass' en poscosecha. REMEXCA 17(6):e4259", doi="10.29312/remexca.v17i6.4259",
  acc="downloaded", fold="REMEXCA2026_soluciones", cty="Mexico", lang="Spanish", arms="plant extracts + 1-MCP control", samp="daily", same="yes", gr="B", expo="none", scr=[S3])
r("MorenoVelazquez2025_altitud", cit="Moreno-Velazquez D, Ruiz-Parra V, Ibanez-Martinez A, et al. Cambios fisicoquimicos poscosecha en frutos de aguacate 'Hass' cultivados a diferente altitud", doi="10.22004/ag.econ.352717",
  acc="downloaded", fold="Parra2025_altitud", cty="Mexico", lang="Spanish", stor="none", ripT="20 (20 d)", arms="orchards (altitude)", n="106 per orchard", same="no", gr="B", expo="table captions only (no values)", scr=[S3])
r("Marquez2014_TemasAgrarios", cit="Marquez CJ, Yepes DP, Sanchez L, et al. 2014. Cambios fisico-quimicos del aguacate cv. Hass en poscosecha para dos municipios de Antioquia. Temas Agrarios 19(1):32-47", doi="10.21897/rta.v19i1.723",
  acc="downloaded", fold="TemasAgrarios2016_Antioquia", cty="Colombia (Antioquia)", lang="Spanish", stor="none", arms="municipality x days", same="yes per farm", gr="B", expo="none", scr=[S3],
  notes="Local folder name says 2016; screen 3 gives 2014 - year mismatch to check.")
r("UCE2023_1MCP_Ecuador", cit="Aplicacion de 1-MCP en aguacate var. Hass para su conservacion en diferentes condiciones de almacenamiento. Thesis, Univ. Central del Ecuador, 2023", doi="https://www.dspace.uce.edu.ec/bitstreams/4de5addf-0121-4f3b-86bc-dc7be606bf69/download",
  acc="downloaded", fold="UCE2023_1MCP", cty="Ecuador", lang="Spanish", stor="refrigerated 5 C vs ambient", ripT="20", arms="1-MCP 0.10/0.20% + controls", endp="days to madurez de consumo", same="probably yes", gr="A?", seen="exposed",
  expo="Screen 3: Methods script overran into Results; a table of mean days to consumption maturity after refrigeration was printed. NOT blind.", scr=[S3], notes="Screen grade A?/B (composite; first kept).")
r("UCSM2012_Arequipa_MS", cit="Efecto de danos mecanicos en post cosecha y contenido de materia seca en la calidad de post cosecha de frutos de palta cv. Hass. Thesis, Univ. Catolica de Santa Maria, Arequipa, 2012",
  doi="https://repositorio.ucsm.edu.pe/bitstreams/c7da95ac-4f17-4c01-8dd0-5a73fe86e4f6/download", acc="downloaded", fold="UCSM2012_materiaseca", cty="Peru", lang="Spanish", mat="DM levels", ripT="22.7? (may be from literature review)",
  arms="damage x DM", gr="B", expo="none", scr=[S3], notes="Screen grade B?.")
r("UNAM_0845485_retardantes", cit="Retardantes de maduracion en manejo postcosecha de aguacate. Tesis Ing. Agricola, FES Cuautitlan, UNAM (2023)", doi="https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000845485/3/0845485.pdf",
  acc="downloaded", fold="UNAM_0845485", cty="Mexico", lang="Spanish", stor="27 d at 4.5-5.5 C", ripT="21-24 (6 d ambient)", arms="retardant treatments", gr="B", cv="unclear", expo="none", scr=[S3, S4],
  notes="Screen grade B?; cultivar to confirm. Screen 4 item 42 merged.")
r("UNAM_0040643_exportacion", cit="Conservacion de aguacate variedad Hass en fresco, para exportacion. Tesis Ing. Alimentos, FES Cuautitlan, UNAM (c. 1987)", doi="https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000040643/3/0040643.pdf",
  acc="downloaded", fold="UNAM_0040643", cty="Mexico", lang="Spanish", stor="ripe fruit at 2, 4, 6 C (phase II)", arms="storage T of ripe fruit", endp="texture of ripe fruit", gr="B", expo="none", scr=[S3, S4],
  notes="Screen grade B/C (composite; first kept): storage of ripe fruit, not time to ripe. Screen 4 item 42 merged.")
r("UVG2024_recubrimientos", cit="Evaluacion de recubrimientos para preservar las caracteristicas de calidad del aguacate var. Hass. Trabajo de graduacion, Univ. del Valle de Guatemala", doi="https://repositorio.uvg.edu.gt/bitstreams/a170dd16-3974-41f7-9538-a8d3722958c2/download",
  acc="downloaded", fold="UVG_a170dd16", cty="Guatemala", lang="Spanish", stor="7 C (first run failed), 5-10 C for 21 d", arms="coatings", same="yes", gr="B", expo="none", scr=[S3])
r("Madera2023_Biotecnia", cit="Madera-Santana TJ, et al. 2023. Evaluacion de peliculas comestibles de quitosano, agar y tomillo para mantener la calidad de frutos de aguacate 'Hass' durante su almacenamiento. Biotecnia 25(1):116-125",
  doi="10.18633/biotecnia.v25i1.1728", acc="downloaded", fold="Biotecnia2022_quitosano", cty="Mexico", lang="Spanish", arms="films", same="yes", gr="B", expo="none", scr=[S3], notes="Screen grade B?. Folder name says 2022.")
r("BenjumeaOrozco2024_AgronColomb", cit="Benjumea-Orozco S, Lizarazo-Pena P, Herrera AO. 2024. Effect of phosphine dose and exposure time on postharvest quality of Hass avocado. Agron. Colomb. 42(3)", doi="10.15446/agron.colomb.v42n3.117960",
  acc="downloaded", fold="AgronColomb2024_fosfina", cty="Colombia", arms="phosphine dose x time", same="yes", gr="B", expo="none", scr=[S3], notes="Screen grade B? (Methods not parsed).")
for sid, cit, doi, fold, cvar in [
    ("Jeronimo2002_PAB_1MCP", "Inibicao do amadurecimento de abacate com 1-metilciclopropeno. Pesq. Agropec. Bras. 37(7), 2002", "10.1590/S0100-204X2002000700001", "Jeronimo2002_1MCP_PAB", "Quintal"),
    ("Pereira2010_Embrapa_1MCP", "Pereira et al. 2010. Embrapa 1-MCP aqueous application (avocado)", "", "Embrapa2010_1MCPaquoso", "Beta"),
    ("ScientiaPlena2015_recobrimentos", "Scientia Plena 2015 (coatings on avocado)", "", "ScientiaPlena2015_recob", "Manteiga"),
    ("FigueiredoNeto2015_REVENG", "Figueiredo Neto et al. 2015. REVENG (compression of avocado)", "", "REVENG2015_compressao", "Geada")]:
    r(sid, cit=cit, doi=doi, acc="downloaded", fold=fold, cty="Brazil", lang="Portuguese", gr="excluded", cv="no", expo="none (Methods only)", scr=[S3], notes="Excluded: cultivar %s." % cvar)
r("Semina2011_packinghouse", cit="Semina Cienc. Agrar. 32(1):209, 2011 (Fuerte and Hass packhouse damage and disease survey)", doi="10.5433/1679-0359.2011v32n1p209", acc="downloaded", fold="Semina2011_FuerteHass",
  cty="Brazil", lang="Portuguese", gr="C", expo="none", scr=[S3])
r("Sanches2006_UNESP_injurias", cit="Sanches J. 2006. Efeito de injurias mecanicas na qualidade pos-colheita de abacates. Thesis, UNESP Jaboticabal", acc="downloaded", fold="UNESP2006_injurias", cty="Brazil", lang="Portuguese",
  ripT="25", gr="C", cv="unclear", expo="Abstract sentences on mass loss and chroma (qualitative; unrelated variables under deviation 3).", scr=[S3], notes="Screen grade C/B (composite; first kept).")
r("Zarazua_RCSH", cit="Zarazua-Escobar JA, Martinez-Damian MT, Colinas-Leon MT, Barrientos-Priego AF, et al. Rev. Chapingo Ser. Hortic. (Redalyc 60912502021)", acc="downloaded", fold="Redalyc_60912502021", cty="Mexico", lang="Spanish",
  ripT="25 (6 d)", gr="C", expo="none", scr=[S3], notes="No ripening endpoint (fruit ripened before biochemical work).")
r("UNAM_0674006_monografia", cit="UNAM monograph (review) on avocado postharvest", acc="downloaded", fold="UNAM_0674006", cty="Mexico", lang="Spanish", gr="C", expo="none", scr=[S3])
r("Valencia1990_Dialnet", cit="Influencia de la conservacion en condiciones variables y programadas sobre la fisiologia y calidad de mandarina 'Fortune' y aguacates 'Hass' y 'Fuerte'. Doctoral thesis, 1990 (Dialnet; probably UPV/IVIA)",
  acc="closed", cty="Spain", lang="Spanish", stor="fluctuating / programmed temperature storage", arms="temperature programmes", gr="A?", expo="none (not opened)", scr=[S3],
  notes="Not graded by screen 3 (title only; 'high relevance'). Graded A? here from the title (variable vs programmed storage). Reserved: needs library access.")
r("Correa1993_Dialnet_thesis", g="DG_Correa_UPM", cit="Estudio de los indices de madurez y calidad del aguacate tratado por frio mediante ensayos no destructivos. 1993 thesis (Dialnet; probably UPM, Correa PC)", acc="closed", cty="Spain",
  lang="Spanish", gr="", seen="exposed", expo="Not opened. Conservative: probably Correa's UPM doctoral thesis containing the Correa 1992 UPM reports (on the seen list).", scr=[S3],
  notes="Identity unconfirmed. Not graded.")
r("UPM1994_02_034", g="DG_Correa_UPM", cit="Ensayos no destructivos para la evaluacion de la madurez post-recoleccion de aguacate. oa.upm.es/16072 (1994)", doi="https://oa.upm.es/16072", acc="open", fold="UPM1994_noDestructivos", cty="Spain",
  lang="Spanish", gr="", seen="exposed", expo="Not opened (bot-blocked). Conservative: same UPM non-destructive avocado programme as the seen Correa 1992 reports.", scr=[S3],
  notes="Local folder holds a 7 kB HTML page, not the paper. Not graded.")
r("IVIA2026_POST26", cit="Comportamiento del aguacate 'Hass' tratado con un recubrimiento comercial durante la frigoconservacion y posterior maduracion. IVIA (POST26 abstract book)", acc="open", cty="Spain", lang="Spanish",
  gr="", expo="none (not opened)", scr=[S3], notes="Probably abstract only. Not graded.")
r("UNALM2024_AC_thesis", cit="Atmosfera controlada en frutos de palto cv. Hass. UNALM undergraduate thesis, 2024 (ALICIA record)", acc="open", cty="Peru", lang="Spanish", stor="CA 30/45/60 d", gr="", seen="exposed",
  expo="Screen 3: search summary gave a qualitative firmness statement.", scr=[S3], notes="Not opened. Not graded. Possibly related to the La Molina Chirinos/Campos Gutierrez work.")
r("AnalesCient2014_coberturas", cit="Efecto de coberturas naturales en el almacenamiento en frio de frutos de palto cv. Hass. Anales Cientificos (UNALM) 75(2)", doi="10.21704/ac.v75i2.975", acc="open", fold="AnalesCient2014_coberturas",
  cty="Peru", lang="Spanish", gr="", expo="none", scr=[S3], notes="Download failed; local folder is empty. Not graded.")
r("PuebloContinente2016_coberturas", cit="Efecto de las coberturas biodegradables y temperatura sobre el color, firmeza y perdida de peso en palta Hass durante el almacenamiento. Pueblo Continente (Peru) 2016", acc="closed", cty="Peru", lang="Spanish",
  stor="temperature factor (title)", endp="firmness (title)", gr="A?", expo="none", scr=[S3], notes="No URL found. Screen 3: 'possible A' (temperature factor + firmness). Reserved: needs library access.")
r("Agrosavia2019_protocolo", cit="Protocolo de almacenamiento y maduracion de aguacate cv. Hass en Antioquia. AGROSAVIA brochure", doi="10.21930/agrosavia.brochure.7402957", acc="open", cty="Colombia", lang="Spanish", gr="",
  expo="none", scr=[S3], notes="Not opened; may summarise Antioquia trials (possibly the Escobar/Rodriguez DM x storage programme). Not graded; treat as secondary.")
r("ActaAgricPec2016_biopolimeros", cit="Biopolimeros ... recubrimientos en almacenamiento y vida de anaquel de aguacate 'Hass' (Dialnet 6201363). Acta Agricola y Pecuaria 2016", acc="open", fold="ActaAgricPec2016_biopol", cty="Mexico?", lang="Spanish",
  gr="", expo="none", scr=[S3], notes="Download failed; local folder is empty. Not graded.")
r("ACI2024_almidones", cit="ACI (Ecuador) 2024 starch coatings on avocado", doi="10.31243/aci.v31i1.2234", acc="open", fold="ACI2024_almidones", cty="Ecuador", lang="Spanish", gr="", cv="unclear", expo="none", scr=[S3],
  notes="Download failed; local folder is empty. Not graded.")
r("UDCA2017_gelana", cit="Rev. UDCA 20(1), 2017 (gellan coating on avocado)", doi="10.31910/rudca.v20.n1.2017.67", acc="open", fold="UDCA2017_gelana", cty="Colombia", lang="Spanish", gr="", cv="unclear", expo="none", scr=[S3],
  notes="Download returned HTML (5 kB), not the paper; cultivar not in title. Not graded.")
for sid, cit in [("UChile2011_MAP", "Univ. de Chile 2011 thesis: MAP of palta Hass"),
                 ("UChile2014_lipidos", "Univ. de Chile 2014 thesis: lipids, early vs late harvest Hass")]:
    r(sid, cit=cit, acc="open", cty="Chile", lang="Spanish", gr="", expo="none (not opened)", scr=[S3], notes="Not opened; not graded.")
r("Alvarez2015_UChile_rheology", cit="Alvarez Carvajal AA. 2015. Relacion entre propiedades reologicas y de calidad durante la maduracion de palta Hass. Memoria, Univ. de Chile", doi="hdl:2250/137812", acc="open", cty="Chile", lang="Spanish",
  gr="B", expo="trivial qualitative statement in a search summary (softening during ripening)", scr=[S3, S4], notes="Screen 4 grade B/C (composite; first kept). Screen 3 item 52 (UChile2015_reologia_maduracion_Hass) merged (same handle).")
r("Chile2008_lateHarvest_disorders", cit="Study of factors involved in differential generation of physiological disorders during cold storage of delayed harvest 'Hass' avocados (hdl:10533/201495)", doi="hdl:10533/201495", acc="open",
  cty="Chile", gr="", expo="none (not opened)", scr=[S3], notes="Not graded.")
r("Irradiacao_RITP2010", g="DG_Irradiation_Hass_Brazil", cit="Conservacao pos colheita de abacate 'Hass' irradiado. Rev. Iberoam. Tecnol. Postcosecha 2010", acc="open", cty="Brazil", lang="Portuguese", gr="B", expo="none (not opened)", scr=[S3],
  notes="Screen: 'likely B (ambient)'. Grouped with the UNESP 2011 thesis and Energia na Agricultura 2014 paper as a probable single programme.")
r("Irradiacao_UNESP2011", g="DG_Irradiation_Hass_Brazil", cit="Conservacao de abacate 'Hass' e guacamole por irradiacao. UNESP 2011 thesis", doi="hdl:11449/101697", acc="open", cty="Brazil", lang="Portuguese", gr="B", expo="none (not opened)", scr=[S3])
r("Irradiacao_EnergAgric2014", g="DG_Irradiation_Hass_Brazil", cit="Qualidade pos-colheita de abacates 'Hass' mantidos em temperatura ambiente e tratados com diferentes radiacoes. Energia na Agricultura 29(3):213-219, 2014", doi="10.17224/energagric.2014v29n3p213-219",
  acc="open", cty="Brazil", lang="Portuguese", ripT="ambient", gr="B", expo="none (not opened)", scr=[S3])
r("Redalyc2002_gamma", cit="Maduracion de frutos de aguacate Hass tratados con radiacion gamma (Mexico, 2002)", acc="open", cty="Mexico", lang="Spanish", gr="", expo="none (not opened)", scr=[S3], notes="Not graded.")
r("Mexico2003_1MCP_cultivares", cit="Aplicacion poscosecha del 1-MCP para mejorar la calidad de varios cultivares de aguacate (Mexico, 2003)", acc="open", cty="Mexico", lang="Spanish", gr="", cv="unclear", expo="none (not opened)", scr=[S3],
  notes="Not graded; possibly related to Osuna-Garcia WAC V abstracts.")
r("Biotecnia2013_termicos", cit="Biotecnia 15(3), 2013 (thermal treatments on avocado)", doi="10.18633/bt.v15i3.154", acc="open", fold="Biotecnia2013_termicos", cty="Mexico", lang="Spanish", gr="", cv="unclear", expo="none", scr=[S3],
  notes="Download failed (22-byte file in local folder); cultivar not in title. Not graded.")
r("UES_termicos_ElSalvador", cit="Univ. de El Salvador tesina: thermal treatments (e.g. 40 C 10 min) and Hass avocado ripening", acc="open", fold="UES_termicos", cty="El Salvador", lang="Spanish", gr="B", seen="exposed",
  expo="Screens 3 and 4: search summaries stated a qualitative quality-retention result and a day value for one heat arm. Not blind.", scr=[S3, S4],
  notes="Screen 4 grade B?. Local folder holds a 7 kB HTML page, not the thesis.")
r("REMEXCA2017_danosMecanicos", cit="REMEXCA Pub. Esp. 19, 2017 (mechanical damage, Hass)", doi="10.29312/remexca.v0i19.659", acc="open", cty="Mexico", lang="Spanish", gr="", expo="none (not opened)", scr=[S3], notes="Not graded.")
r("VazquezLopez2022_Agrociencia", cit="Vazquez-Lopez Y, Iribe-Salazar R, Carrazco-Escalante M, et al. 2022. Quality variables of 'Hass' avocado stored in modified atmosphere packaging. Agrociencia 56(4)", doi="10.47163/agrociencia.v56i4.2460",
  acc="downloaded", fold="VazquezLopez2022_Agrociencia_MAP", cty="Mexico (Sinaloa)", stor="room 21 C; 8 C air; MAP at 8 C; 0, 8, 16, 24, 32 d", ripT="probably 21 (to confirm)", arms="3 storage types x 5 storage times x ripening time",
  endp="firmness, colour, pH, TSS", samp="8 d storage steps", same="yes", gr="A", expo="none", scr=[S3])
r("RodriguezAlarcon2021_UVG", cit="Rodriguez Alarcon MF. 2021. Prediccion de problemas de calidad en aguacate Hass por medio de la interrelacion de factores clave que afectan sus caracteristicas de calidad y vida util. Lic. thesis, Univ. del Valle de Guatemala",
  doi="https://repositorio.uvg.edu.gt/bitstreams/53587d79-5031-4214-b1e9-840726be41ef/download", acc="downloaded", fold="UVG_53587d79_prediccion; UVG_Guatemala_Hass", cty="Guatemala (Santa Maria de Jesus, Sacatepequez)", lang="Spanish",
  seas="harvests 8 Aug, 5 Sep, 3 Oct, 31 Oct (runs spread over dates)", stor="none before treatments", ripT="constant 4, 10, 22 (x RH 75/85/95% x drop 0.25/0.5/1.0 m)", arms="3 x 3 x 3 factorial, 27 runs x 28 fruit",
  endp="firmness, colour, CO2, DM, weight loss to export-acceptability limit (not eating-ripe)", samp="every other day ~26 d", n="756 fruit", same="partly (4 harvest dates; check allocation)", gr="A?", expo="none", scr=[S3, S4],
  notes="Screen 3 item 64 and screen 4 item 40 merged; screen 4 'A-candidate' -> A?. Two local folders hold copies.")
r("Villanueva1990_LaSalle", cit="Villanueva Rodriguez SJ. 1990. Evaluacion fisica de la calidad del aguacate var. Hass, transportado y almacenado en tres diferentes tipos de embalaje. Tesis, Univ. La Salle (UNAM)",
  doi="https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000120597/3/0120597.pdf", acc="downloaded", fold="Villanueva1990_UNAM_embalaje", cty="Mexico", lang="Spanish", stor="transport + 4 C, 90% RH", arms="3 packaging types",
  same="yes", gr="B", expo="none", scr=[S3])
r("UNAM_0037882_antracnosis", cit="Incidencia de antracnosis en aguacate variedad 'Hass' almacenado en refrigeracion y su relacion con el manejo cultural de las huertas. Tesis, FES Cuautitlan, UNAM (c. 1986)",
  doi="https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000037882/3/0037882.pdf", acc="downloaded", fold="UNAM_0037882_factores", cty="Mexico (Uruapan)", lang="Spanish", stor="6 C, 80% RH, 20 and 27 d", arms="orchards x storage time",
  endp="anthracnose (ripening endpoint to confirm)", gr="C", expo="none", scr=[S3], notes="Screen grade C/B (composite; first kept).")
r("CajusteBontemps1994a_RFM", cit="Cajuste Bontemps J, Saucedo Veloz C, Colinas Leon MT, et al. 1994. Comportamiento postcosecha de fruto de aguacate (cv. Hass) en funcion a la epoca de corte. Rev. Fitotec. Mex. 17(1):94", doi="10.35196/rfm.1994.1.94",
  acc="downloaded", fold="CajusteBontemps1994a_RFM_epocacorte", cty="Mexico", lang="Spanish", mat="harvest dates", arms="harvest dates", gr="A?", expo="none (title only; scan)", scr=[S3],
  notes="Screen grade 'A? (unread)'. Doubtful A: a harvest-date series alone is not an A design; needs OCR to check for storage arms.")
r("CajusteBontemps1994b_RFM", cit="Cajuste Bontemps JF, Saucedo Veloz C, Chavez Franco S, et al. 1994. Efecto de la epoca de corte en la calidad y resistencia a dano por frio de aguacate cv. Hass. Rev. Fitotec. Mex. 17(2):164", doi="10.35196/rfm.1994.2.164",
  acc="downloaded", fold="CajusteBontemps1994b_RFM_dañofrio", cty="Mexico", lang="Spanish", mat="harvest dates", stor="cold storage (T to confirm)", arms="harvest dates x storage", endp="chilling injury; ripening to confirm",
  gr="A?", expo="low: a chilling-injury finding of a related paper (Lopez & Cajuste-Bontemps 1999) was quoted in another introduction (disorder only; deviation 3 note).", scr=[S3],
  notes="Screen grade A?/C (composite; first kept). Screen 3 item 57 (RFM1994_epoca_corte_frio, same DOI) merged. Needs OCR.")

# ---------------- Screen 4 ----------------
r("Rodriguez2021_disorders_data", g="DG_Antioquia_export_disorders", cit="Rodriguez P. 2021. Dataset: Hass avocado internal disorders and flesh mineral content. Mendeley Data", doi="10.17632/f9kzdntj38.1", acc="open", cty="Colombia",
  stor="simulated export then shelf (n.s.)", gr="C", expo="none (DataCite metadata)", scr=[S4], notes="Screen grade C?. Data of Escobar et al. 2021 Horticulturae 7:77 (grouped).")
r("RodriguezLopez2017_figshare", cit="Rodriguez-Lopez CE, et al. 2017. BMC supplementary tables (Hass acetogenins/lipidomics during ripening). Figshare", doi="10.6084/m9.figshare.c.3894703", acc="open", cty="Mexico", gr="C", expo="none", scr=[S4])
for sid, cit, doi in [("Raisi2026_FruitLife", "Raisi 2026. FruitLife dataset (Zenodo) - no avocado", "10.5281/zenodo.22773330"),
                      ("Liang2024_HawaiiNIR", "Liang 2024. Dryad NIR variety discrimination, Hawaii cultivars", "10.5061/dryad.98sf7m0rj"),
                      ("Marques2024_Shepard", "Marques et al. 2024/2025. 'Shepard' cold storage (figshare)", "10.6084/m9.figshare.26977495"),
                      ("UB_Bacon_thesis", "Univ. Barcelona thesis on 'Bacon'", ""),
                      ("Parra2026_treeData", "Parra 2026 Mendeley tree-level data (no postharvest)", "")]:
    r(sid, cit=cit, doi=doi, acc="open", gr="excluded", cv="no", expo="none", scr=[S4],
      notes="Excluded: " + ("no ripening endpoint (no postharvest data)." if sid == "Parra2026_treeData" else "not Hass / no avocado."))
r("Zenodo2026_book99", cit="Zenodo 2026 'book 99' table records (secondary re-tabulations of published papers; many DOIs 10.5281/zenodo.248xxxxx)", acc="open", gr="C", cv="unclear", seen="exposed",
  expo="Screen 4: several record TITLES state numeric results for unnamed primaries (e.g. ripening-time difference under dry air; ACC at 20 C).", scr=[S4],
  notes="Secondary; pointer only. Not data. The dry-air title probably refers to Lallu et al. 2004 (marked exposed).")
r("DIB2025_strawberry_avocado_images", cit="Data in Brief 2025 image dataset (strawberry + avocado, unripe to rotten). Mendeley", acc="open", gr="C", cv="unclear", expo="none", scr=[S4], notes="Screen grade 'likely C'.")
r("Chaplin1984_UNSW_PhD", cit="Chaplin GR. 1984. Storage behaviour of avocados at low temperatures. PhD, UNSW Sydney", doi="10.26190/unsworks/12351", acc="open", cty="Australia", stor="low-T storage (title)", ripT="likely 20",
  gr="A?", cv="unclear", expo="none (title only)", scr=[S4], notes="Screen grade '? (potential A)'; graded A? here. Cultivars unknown (Hass and/or Fuerte). Full text availability not checked.")
r("Jessup1990_UNSW_curing", cit="Jessup AJ. 1990. Curing avocados for cold storage disinfestation. UNSW", doi="10.26190/unsworks/11967", acc="open", cty="Australia", gr="", cv="unclear", expo="none", scr=[S4], notes="Not graded.")
r("Liplap2014_McGill_hyperbaric", cit="Liplap P. 2014. PhD McGill (hyperbaric treatment on several commodities incl. avocado)", doi="10.82308/13875", acc="open", cty="Canada", gr="B", cv="unclear", expo="none", scr=[S4],
  notes="Screen grade B?/C (composite; first kept).")
r("Machipyane2017_UL_MSc", cit="Machipyane PB. 2017. Evaluation of cold storage potential and shelf-life of new 'Hass' type avocado selections. MSc Agric (Hort), Univ. Limpopo", doi="hdl:10386/3953", acc="open", cty="South Africa",
  mat="moisture content", stor="2.0 vs 5.5 C for 28 d", ripT="ambient (n.s.)", arms="2 storage T x selections (commercial Hass as control)", endp="firmness, days to ripening", n="3 reps", same="probably yes", gr="A?",
  seen="exposed", expo="Screen 4: a search summary stated a qualitative result for one non-Hass selection. Hass arm not stated to be exposed; marked exposed conservatively because the same results section covers the Hass control.",
  scr=[S4], notes="Screen grade 'A if ripening T stated, else B' -> A?. Same ARC/Limpopo programme as Nthai and Sibuyi theses (seen).")
r("UL2022_sucrose_calcium", cit="Univ. Limpopo MSc (2022). Effect of sucrose and calcium pulsing on early season 'Hass' avocado fruit exocarp colour change during ripening (AGRIS 67053e8ab1dfe472e1467b8f)", acc="open", cty="South Africa", gr="B",
  seen="exposed", expo="Screen 4: search summary stated a ripening-period result for the sucrose arm. Not blind.", scr=[S4], notes="Screen grade B?.")
r("UL2022_MeJA_SA_ultralow", cit="Univ. Limpopo MSc (2022). Methyl jasmonate / salicylic acid dips, 'Hass', ultra-low cold storage", acc="open", cty="South Africa", gr="B", seen="exposed",
  expo="Screen 4: qualitative result in a search summary. Not blind.", scr=[S4], notes="Screen grade B?.")
r("Kritzinger2002_SU_heatshock", cit="Kritzinger M. 2002. Evaluation of hot water and hot air heat shock treatments on South African avocados to minimise chilling injury. MSc Food Sci, Stellenbosch", doi="hdl:10019.1/52835", acc="open",
  cty="South Africa", stor="heat treatments then low-T shipping simulation (~15 d)", gr="B", expo="none", scr=[S4], notes="Screen grade B? (Hass arm among Fuerte, Edranol, Ryan, Pinkerton).")
r("Garate2014_UChile_rheology", cit="Garate Hernandez RA. 2014. Cambios en las propiedades reologicas y en el rendimiento de extraccion de materia grasa de la palta Hass durante su maduracion en condiciones de refrigeracion y ambiente. Memoria, Univ. de Chile",
  doi="hdl:2250/130085", acc="open", cty="Chile", lang="Spanish", seas="3 harvests", stor="5 C (refrigeration) vs 20 C (ambient) over 50 d", ripT="20", arms="2 constant T x 3 harvests", endp="firmness by penetrometer and texturometer",
  same="yes (per harvest)", gr="A?", expo="trivial: a search summary gave one qualitative statement attributed to a related 2015 memoria (softening during ripening)", scr=[S4],
  notes="Screen grade 'A-candidate' -> A?. Check whether 5 C fruit are transferred to 20 C.")
r("WUR2005_QUEST_Report555", g="DG_WUR_QUEST", cit="Agrotechnology & Food Innovations (WUR). 2005. QUEST progress report Mar-Aug 2005, Report 555", doi="https://edepot.wur.nl/472729", acc="downloaded", fold="WUR_472729", cty="Netherlands (import; SA and Spanish Hass)",
  seas="SA Hass harvested Sept 2004; Spanish Hass", stor="transport simulations at several temperatures and durations", ripT="15", arms="transport T x duration", endp="firmness; ripening model", same="probably yes", gr="A?", seen="exposed",
  expo="Screen 4: a keyword grep printed qualitative result sentences (softening increases with transport time; a temperature effect on firmness). Partially exposed; not blind.", scr=[S4],
  notes="Screen grade 'A-candidate' -> A?. Possible overlap with Hertog 2003/2004 (seen).")
r("Ishimado2023_Japan_1MCP", cit="Ishimado H, Saito S, Yoshida M, Baba T. 2023. Effect of 1-MCP on ripening of avocado fruit imported to Japan. ISSAAS Int. Sci. Congress abstract p. 241", acc="open", cty="Japan (Mexican fruit)",
  stor="CA reefer ~30 d", ripT="~20", arms="1-MCP vs control", gr="B", cv="unclear", expo="none", scr=[S4], notes="Abstract only; cultivar presumably Hass.")
r("Tsukuba_AAM13-4_fluorescence", cit="Tsukuba repository AAM_13-4: ripeness of Mexican Hass estimated by fluorescence fingerprinting", acc="open", cty="Japan", gr="C", expo="none", scr=[S4])
r("Lurie1995_WAC3_heat", cit="Lurie S, Zauberman G, et al. 1995. Prestorage heat treatment of Fuerte and Hass. Proc. WAC III pp. 344-347", doi="https://www.avocadosource.com/temp/OLD WAC III/WAC3_p344.htm", acc="open", cty="Israel",
  stor="6 wk storage (+ heat arm)", ripT="20", gr="B", expo="none (search snippet only)", scr=[S4], notes="Check overlap with Woolf 2000 / Zauberman & Jobin-Decor 1995 (seen).")
r("UTN_Ecuador_firmness", cit="Univ. Tecnica del Norte (Ecuador) trabajo de grado 03 EIA 649: models of Hass firmness during cold storage vs temperature and time", doi="repositorio.utn.edu.ec/bitstream/123456789/16831", acc="open",
  cty="Ecuador", lang="Spanish", stor="cold storage, temperature x time (per summary)", endp="firmness", gr="A?", expo="generic statement only in a search summary (no result)", scr=[S4],
  notes="Screen grade '? (potential A if >= 2 storage T)'; graded A? here. Download failed (empty); full text not confirmed - check before sealing.")
r("Rwanda_storage", cit="Rwanda J. Eng. Appl. Sci. (ajol rjeas 266769): storage environment vs ripening losses", acc="open", cty="Rwanda", gr="", cv="unclear", seen="exposed", expo="Screen 4: qualitative result in a search summary.", scr=[S4],
  notes="Not graded.")
r("WesternSydney_CA_thesis", cit="Western Sydney Univ. doctoral thesis: physiological and biochemical responses of avocado fruit to controlled atmosphere (author/year n.s.)", acc="open", cty="Australia", stor="CA at 5 C then air at 20 C",
  gr="", cv="unclear", seen="exposed", expo="Screen 4: search summary stated a qualitative CA result.", scr=[S4], notes="Not graded.")
r("AV10019_bruising", cit="Joyce D, Mazhar M, Hofman P. c. 2014. Reducing flesh bruising and skin spotting in 'Hass' avocado. Hort Innovation final report AV10019 (eRA eprint 2738)", acc="open", cty="Australia", gr="B",
  seen="exposed", expo="Screen 4: a search summary stated a qualitative supply-chain finding (squeezing at retail; bruising, not ripening time). Conservative: exposed.", scr=[S4], notes="Screen grade B?.")
r("AV19003_AV12009", cit="Hort Innovation final reports AV19003 and AV12009 (topics n.s.)", acc="open", cty="Australia", gr="", cv="unclear", expo="none", scr=[S4], notes="Not screened (file >10 MB; 404). Not graded.")
r("WUR2019_Report1907_Colombia", cit="WUR 2019 Report 1907: Colombian avocado chain quickscan", doi="https://edepot.wur.nl/563037", acc="open", cty="Colombia", gr="C", expo="none", scr=[S4], notes="Probably C; not opened.")

# ---------------- Orphan folders (no screen record) ----------------
ORPH = ("Folder exists in D:/hass_ripening_db_sources but none of the four screen files records who downloaded it or what was read. "
        "Conservative: exposed until the downloader confirms only Methods were read.")
for sid, fold, cit, cty, lang in [
    ("Kluge2012_armazenamentoHass", "Kluge2012_armazenamentoHass", "Kluge (2012), storage of Hass avocado (title inferred from folder name)", "Brazil", "Portuguese"),
    ("Kluge2014_MAPfrigoHass", "Kluge2014_MAPfrigoHass", "Kluge (2014), MAP and cold storage of Hass (title inferred from folder name)", "Brazil", "Portuguese"),
    ("Redalyc_169969274004", "Redalyc_169969274004", "Redalyc article 169969274004 (identity unknown)", "", ""),
    ("Redalyc_263153823006", "Redalyc_263153823006", "Redalyc article 263153823006 (identity unknown)", "", ""),
    ("UNAM_0657078", "UNAM_0657078", "UNAM thesis TES01000657078 (identity unknown)", "Mexico", "Spanish"),
    ("IFSULDEMINAS_3287", "IFSULDEMINAS_3287", "IFSULDEMINAS item 3287 (identity unknown)", "Brazil", "Portuguese"),
    ("UFV2022_PVOH", "UFV2022_PVOH", "UFV 2022 (PVOH coating?; title inferred from folder name)", "Brazil", "Portuguese"),
    ("Dialnet_7025171", "Dialnet_7025171", "Dialnet record 7025171 (identity unknown)", "", "Spanish?"),
    ("Meir1992_WAC2_CA", "Meir1992_WAC2_CA", "Meir et al. (1992), CA storage of avocado, Proc. WAC II (title inferred from folder name)", "Israel", "English")]:
    acc_ = "downloaded"
    extra = ""
    if fold == "UFV2022_PVOH":
        acc_, extra = "open", " The local file is only 4 kB (probably an HTML page, not the paper)."
    if fold == "Dialnet_7025171":
        acc_, extra = "open", " The local folder is empty."
    if fold == "Meir1992_WAC2_CA":
        extra = " The folder also holds an extracted text.txt (someone ran text extraction) - stronger reason to treat as exposed."
    r(sid, cit=cit, acc=acc_, fold=fold, cty=cty, lang=lang, gr="", cv="unclear", seen="exposed", expo=ORPH, scr=["none (orphan folder)"],
      notes="Not graded; not identified." + extra)
