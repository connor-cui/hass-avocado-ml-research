# Rows part A: screen 1 (journals) table A and table B, merged with other screens where duplicated.
S1, S2, S3, S4 = "screen_1_journals", "screen_2_yearbooks", "screen_3_latam", "screen_4_theses_data"
ROWS = []

def r(id, g=None, cit="", doi="", acc="closed", fold="", cty="", lang="English", seas="", mat="", stor="",
      ripT="", arms="", endp="", samp="", n="", same="", gr="", cv="yes", seen="unseen", expo="", scr=(), notes="",
      likely_hass=None):
    ROWS.append(dict(source_id=id, duplicate_group=g or ("DG_" + id), citation=cit, doi_or_url=doi, access=acc,
                     local_folder=fold, country=cty, language=lang, season_or_harvest=seas, maturity_info=mat,
                     storage_design=stor, ripening_T_C=ripT, arms=arms, endpoint_measure=endp, sampling=samp, n=n,
                     same_harvest=same, grade=gr, cultivar_confirmed_hass=cv, seen_status=seen, exposure_note=expo,
                     screens="; ".join(scr), notes=notes, _likely=likely_hass))

# ---------------- Screen 1, table A (not seen per screen 1) ----------------
r("Chirinos2023_storageAOX", cit="Chirinos R, Delgado-Pariona J, et al. 2023. Postharvest storage differentially modulates the enzymatic and non-enzymatic antioxidant system of the exocarp and mesocarp of Hass avocado. Plants 12:4008",
  doi="10.3390/plants12234008", acc="open", cty="Peru (La Molina, Lima)", seas="early (Apr 2021) and late (Jul 2021) harvests", mat="DM ~22% (early), ~31% (late)",
  stor="RA 7 C, 85-90% RH, 10/20/30 d; CA 4% O2 + 6% CO2 at 7 C, 15/30/50 d", ripT="20", arms="RA vs CA x duration x harvest",
  endp="edible ripeness = firmness 4-8 N", samp="per storage removal, then to ripe", n="20 per box; 10 to shelf life", same="yes (within each harvest)", gr="A",
  expo="none (Methods only, PMC XML)", scr=[S1], notes="La Molina group; Chirinos 2021 (exposed) and 2022 use different harvests per Methods; check overlap with Campos Gutierrez 2020 thesis before sealing.")
r("Chirinos2022_coldAOX", cit="Chirinos R, et al. 2022. Effect of prolonged cold storage on the dynamics of the enzymatic and non-enzymatic antioxidant system in the mesocarp of Hass avocado. Horticulturae 8:880",
  doi="10.3390/horticulturae8100880", acc="open", cty="Peru (La Molina)", seas="one harvest", mat="physiological maturity, DM ~25.7%",
  stor="7 C, 85% RH, 10/20/30 d (plus unstored initial sample)", ripT="~20", arms="storage duration", endp="edible ripeness = 4-8 N", samp="at removal and at ripe",
  n="30 per period (25 to shelf)", same="yes", gr="A", expo="none (Methods only, MDPI HTML)", scr=[S1, S4],
  notes="Screen 4 item 28 (UChile_theses_cluster_unidentified) describes 'an antioxidant thesis with 10/20/30 d at ~7 C, 85% RH, then shelf' from a search summary (design only); this probably refers to Chirinos 2022 or a related thesis - identity unresolved.")
r("Uarrota2022_firmnessModel", g="DG_Hernandez2021_ChileRA_CA", cit="Uarrota VG, et al. 2022. Mathematical modelling of Hass avocado firmness by using destructive and non-destructive devices at different maturity stages. Folia Horticulturae 34",
  doi="10.2478/fhort-2022-0011", acc="open", cty="Chile (Valparaiso; 2 orchards)", seas="seasons 2018/19 and 2019/20; early and middle harvests", mat="DM 23-26% (early), >27-30% (middle)",
  stor="RA 5 C 30 d vs CA (4 kPa O2, 6 kPa CO2) 5 C 55 d", ripT="n.c. (ready-to-eat stage; group standard 20)", arms="RA vs CA x maturity x orchard x season",
  endp="penetrometer 4 mm tip (N); non-destructive TA.XT; RTE stage", samp="RA: 0,10,20,30 d + RTE; CA: 20,35,55 d + RTE", n="400 per orchard; 50 per sampling", same="yes", gr="A",
  seen="exposed", expo="Not opened beyond Methods by screen 1. Marked exposed by consolidation: the 2018/19 early/middle-harvest RA 30 d at 5 C batches very probably overlap the 24 batches of Hernandez et al. 2021 (seen, full-text preprint incl. softening figure). Conservative.",
  scr=[S1], notes="Same Pedreschi/Defilippi programme and season as Hernandez 2021; confirm at extraction whether batches are shared.")
r("Rodriguez2021_DYNA", g="DG_Antioquia_DM_storage", cit="Rodriguez PE, et al. 2021. Effect of harvest index and storage duration on sensory quality of Hass avocado grown in Colombia. DYNA 88(217)",
  doi="10.15446/dyna.v88n217.87659", acc="open", cty="Colombia (Antioquia; 5 orchards)", seas="2016-2017", mat="harvested at DM 19, 22, 26, 30%",
  stor="5 C, 90% RH for 0, 3, 4, 5 weeks", ripT="20", arms="DM x storage duration", endp="ripening ended at ripeness rating 5 (scale ref. [13])", samp="n.c.", n="n.c.",
  same="yes (per DM)", gr="A", expo="none (Methods, PDF text)", scr=[S1],
  notes="Screen grade 'A (if days reported)'. Probably the same Antioquia DM x storage programme as Escobar 2019 (Inf. Tecnol.); grouped as a probable duplicate - confirm.")
r("Olivares2022_seq1MCP", cit="Olivares D, Garcia-Rojas M, Ulloa PA, Riveros A, Pedreschi R, Campos-Vargas R, Meneses C, Defilippi BG. 2022. Response mechanisms of Hass avocado to sequential 1-MCP applications at different maturity stages during cold storage. Plants 11:1781",
  doi="10.3390/plants11131781 (PMC9269533)", acc="open", cty="Chile (Cabildo)", seas="2017/18 and 2018/19", mat="low DM 20-23% vs high DM >27%",
  stor="5 C, 80% RH, 35 d, air; 1-MCP 300 ppb 12 h at 0/7/14/21 d vs untreated", ripT="20", arms="1-MCP timing x maturity (control primary)",
  endp="ready-to-eat < 8.9 N (Effegi FT327, 4/8 mm plunger, skin removed)", samp="0, 7, 14, 21 d + RTE", n="400 per maturity; 40 per treatment; 5 for firmness", same="yes", gr="B",
  seen="seen", expo="Already seen: research_notes external_data_sources.md (full text via PMC summary), lead L05, data_and_claims.md; abstract result in past_works_future_work.md.",
  scr=[S1, S4], notes="Screen 1 graded A? (control has one storage history); screen 4 graded B with fuller Methods; B kept.")
r("Olivares2024_delayedCA", cit="Olivares D, Ulloa PA, Vergara C, et al. 2024. Effects of delaying the storage of Hass avocados under a controlled atmosphere on skin color, bioactive compounds and ... Plants 13:1455",
  doi="10.3390/plants13111455", acc="open", cty="Chile (Panquehue)", seas="one harvest", mat="DM >30%",
  stor="5 C, 50 d: RA; CA 4 kPa O2/6 kPa CO2; RA 10 d + CA 40 d; RA 20 d + CA 30 d", ripT="n.c.", arms="4 storage regimes", endp="n.c. (evaluations every 10 d in storage)",
  samp="10 d", n="90 per treatment (3 x 30)", same="yes", gr="A?", seen="seen",
  expo="Consolidation found it already viewed: 'plants13111455' is in VIEWED_URLS of model/Hass Avocado ML/research_phase_4_2026_11_14/src/external.py and 'Olivares 2024' is listed as previously reviewed in literature_search_2026_11_15.md. Screens 1 and 4 did not know this.",
  scr=[S1, S4], notes="Screen 4 entry Olivares2024_CA_highDM (pointer from Zenodo book-99 title) merged here.")
r("Fuentealba2022_CAblackspot", cit="Fuentealba C, et al. 2022. Controlled atmosphere storage alleviates Hass avocado black spot disorder. Horticulturae 8:369",
  doi="10.3390/horticulturae8050369", acc="open", cty="Chile (Valparaiso; 6 orchards, 3 zones)", seas="2019/20; early and middle harvests", mat="DM 23-27% (early), >27-30% (middle)",
  stor="5 C 40 d: RA; CA 4/6 kPa; RA 10 d + CA 30 d; MeJA + RA ...", ripT="n.c.", arms="4 regimes x orchard x harvest", endp="n.c.", samp="n.c.", n="400 per orchard per harvest",
  same="yes", gr="A?", expo="none (Methods, MDPI HTML)", scr=[S1],
  notes="Same Pedreschi programme; 2019/20 season may overlap Uarrota 2022's second season (different storage durations). Black-spot (disorder) focus; ripening endpoint not confirmed.")
r("Burdon2024_NSC", cit="Burdon JN, et al. 2024. Non-structural carbohydrate composition of Hass avocado fruit is affected by maturity, storage, and ripening. Horticulturae 10:866",
  doi="10.3390/horticulturae10080866", acc="open", cty="New Zealand (Te Puke)", seas="3 harvests: 10 Oct, 9 Nov, 11 Jan; same 3 trees", stor="stored vs unstored (details n.c.)",
  arms="ripe/unripe x stored/unstored x harvest", endp="ripe state (definition n.c.)", n="12 per treatment (3 trees x 4)", same="yes", gr="B", expo="none (Methods, MDPI HTML)", scr=[S1],
  notes="Screen grade B? (2 storage histories, but small n; check if days reported).")
r("Perkins2020_impactRots", cit="Perkins ML, et al. 2020. Impact injury at harvest promotes body rots in Hass avocado fruit upon ripening. Horticulturae 6:11",
  doi="10.3390/horticulturae6010011 (also ERA Qld eprint 7419)", acc="open", cty="Australia (Queensland; 2 orchards)", seas="8 experiments, 2016-2018", mat="DM per experiment (Table 1)",
  stor="some experiments varied postharvest temperature regime", arms="impact x temperature regime x fungicide", endp="ripeness stage at assessment (n.c.)", same="yes within experiment", gr="B",
  expo="none", scr=[S1, S2], notes="Screen grade B? (rot focus). Screen 2 pointer 'Horticulturae 6:11 (2020), ERA Qld eprint 7419' merged.")
r("Escobar2021_exportSim", g="DG_Antioquia_export_disorders", cit="Escobar V, et al. 2021. Hass avocado internal disorders under simulated export conditions and its relationship with flesh mineral content and preharvest variables. Horticulturae 7:77",
  doi="10.3390/horticulturae7040077", acc="open", cty="Colombia (Antioquia; 4 farms)", stor="simulated export (n.c.)", arms="farm", n="400 per farm", gr="B", expo="none", scr=[S1],
  notes="Screen grade B?. Linked Mendeley dataset Rodriguez 2021 (doi:10.17632/f9kzdntj38) grouped here. Possibly the same farms/fruit as the Antioquia DM x storage group (Escobar 2019 / Rodriguez 2021 DYNA) - not confirmed.")
r("Rodriguez2023_FAminerals", cit="Rodriguez PE, et al. 2023. Fatty acids and minerals as markers useful to classify Hass avocado quality: ripening patterns, internal disorders, and sensory quality. Horticulturae 9:460",
  doi="10.3390/horticulturae9040460", acc="open", cty="Colombia (Cauca; 2 orchards)", seas="2 harvest cycles (flowering Aug 2020, Mar 2021)", arms="orchard x cycle", endp="'ripening patterns' (n.c.)",
  n="15 trees", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Ngubane2024_coatings", cit="Ngubane S, et al. 2024. The effect of composite edible coatings on the postharvest quality of Hass avocado fruit treated at different harvest maturities. Front. Sustain. Food Syst. 8:1473731",
  doi="10.3389/fsufs.2024.1473731", acc="open", cty="South Africa (Howick)", seas="3 maturities from July", mat="DM 25, 27, 30%", stor="5.5 C, 90% RH, 28 d", ripT="~23 (7 d shelf)",
  arms="coatings x maturity (uncoated control)", n="50 per treatment (5 x 10)", same="yes", gr="B", expo="none", scr=[S1], notes="One storage history; fixed shelf period.")
r("Chen2017_coldShock", cit="Chen J, Liu X, Li F, Li Y, Yuan D. 2017. Cold shock treatment extends shelf life of naturally ripened or ethylene-ripened avocado fruits. PLoS ONE 12:e0189991",
  doi="10.1371/journal.pone.0189991", acc="open", cty="China (Haikou, Hainan; market fruit)", mat="DM 29.3%", stor="none (3 h after harvest)", ripT="20",
  arms="natural vs ethylene ripening, +/- cold shock", endp="firmness (instrument n.c.)", samp="1 d (natural), 2 d (ethylene)", same="yes", gr="B", seen="seen",
  expo="Screen 1: Methods named the pilot's most effective cold-water treatment (qualitative). Consolidation: the project had already read its abstract as lead L13 (candidate_leads.csv) and classed it C_out_of_domain (data_and_claims.md).",
  scr=[S1], notes="Firmness curve at one temperature.")
r("CamachoVazquez2024_proteome", cit="Camacho-Vazquez C, et al. 2024. Towards characterization of Hass avocado peel and pulp proteome during postharvest shelf life. Proteomes 12:28",
  doi="10.3390/proteomes12040028", acc="open", cty="Mexico (Huatusco, Veracruz)", mat="green mature, 1 orchard, 3 trees", stor="none", ripT="24", arms="none", endp="firmness (method n.c.)",
  samp="0, 3, 6, 9 d", n="9 (+7 per tree for firmness)", same="yes", gr="B", expo="none", scr=[S1])
r("ChoqueQuispe2022_coating", cit="Choque-Quispe D, et al. 2022. Effect of the application of a coating native potato starch/nopal mucilage/pectin on physicochemical and physiological properties during storage of Fuerte and Hass avocado. Polymers 14:3421",
  doi="10.3390/polym14163421", acc="open", cty="Peru (Ocobamba)", mat="harvest maturity", stor="none", ripT="20 (20 d)", arms="coated vs uncoated", endp="penetrometer firmness", samp="2 d",
  same="yes", gr="B", expo="none", scr=[S1], notes="Fuerte and Hass; Hass arm only.")
r("CenobioGalindo2019_nanoemulsion", cit="Cenobio-Galindo AJ, et al. 2019. Influence of bioactive compounds incorporated in a nanoemulsion as coating on avocado fruits during postharvest storage. Antioxidants 8:500",
  doi="10.3390/antiox8100500", acc="open", cty="Mexico (Uruapan)", mat="mature", stor="6 C, 60 d (cold storage only)", ripT="none (6 C)", arms="3 coatings + control",
  endp="CT3 texture analyser, 5 mm cone, N", samp="10 d", n="10 per treatment", same="yes", gr="B", cv="unclear", expo="none", scr=[S1],
  notes="Listed in screen 1's Hass table but the title says only 'avocado'; Uruapan origin suggests Hass - confirm.")
r("GuzmanArmenteros2025_VI", cit="Guzman-Armenteros TM, et al. 2025. Enhancing the postharvest stability of Hass avocado through vacuum impregnation with antioxidants. Foods 14:3633",
  doi="10.3390/foods14213633", acc="open", cty="Ecuador? (coast region producers)", mat="firmness 20-25 N, DM 21-24% at selection", stor="12 C storage", ripT="12",
  arms="2 VI solutions + control", endp="firmness (N)", same="yes", gr="B", expo="none", scr=[S1])
r("BeiroValenzuela2025_C7", cit="Beiro-Valenzuela MG, et al. 2025. Cultivar-specific differences in C6 and C7 sugar metabolism during avocado ripening (Bacon, Fuerte, Hass). Plants 14:2856",
  doi="10.3390/plants14182856", acc="open", cty="Spain", seas="Hass harvested mid-January 2022", arms="cultivar", gr="B", expo="none", scr=[S1],
  notes="Screen grade B?/C (composite; first listed kept).")
r("Rashedy2024_ZnNP", cit="Rashedy AA, et al. 2024. Arabic gum/chitosan/Zn-NPs composite film maintains the quality of Hass avocado fruit by delaying ripening ... Sci Rep 14",
  doi="10.1038/s41598-023-50642-y", acc="open", cty="Egypt", arms="coatings", gr="B", expo="none", scr=[S1], notes="Screen grade B?; only film preparation Methods captured.")
r("Arpaia2015_coldBeforeAfter", cit="Arpaia ML, Collin S, Sievert J, Obenland D. 2015. Influence of cold storage prior to and after ripening on quality factors and sensory attributes of Hass avocados. Postharvest Biol. Technol. 110",
  doi="10.1016/j.postharvbio.2015.07.016", acc="closed", cty="USA (California)", stor="cold storage before vs after ripening (title)", arms="storage before vs after ripening",
  same="likely", gr="A?", expo="none recorded. Note: the seen Gwanpua 2018 introduction cites Arpaia et al. 2015 for rots/chilling injury only (disorders; not a ripening-time exposure under deviation 3).",
  scr=[S1, S3, S4], notes="Merged: screen 3 item 70 (PBT2015_cold_before_after) and screen 4 item 47 (UCDavis_coldstorage_before_after_ripening; postharvest.ucdavis.edu page 403). Different paper from Arpaia 2018 (seen). Reserved: needs library access.")
r("Barreiro2027_kinetic", cit="Barreiro et al. 2027 (online 2026). Kinetic modeling of postharvest quality evolution in Hass avocado under variable temperature conditions: application to reefer container transport and cold chain management. J. Food Eng.",
  doi="10.1016/j.jfoodeng.2026.113380", acc="closed", stor="variable temperature (title)", ripT="several (title)", arms="temperature profiles", endp="quality kinetics (likely firmness)",
  gr="A?", expo="none (title only; also listed title-only in untouched_test_data.md)", scr=[S1], notes="Reserved: needs library access.")
r("Woolf2003_LTconditioning", cit="Woolf AB, Cox KA, White A, Ferguson IB. 2003. Low temperature conditioning treatments reduce external chilling injury of Hass avocados. Postharvest Biol. Technol. 28:113-122",
  doi="10.1016/S0925-5214(02)00178-3", acc="open", cty="New Zealand", stor="conditioning (6 or 8 C, 3-5 d) + 3 wk at 0 C (per notes)", arms="conditioning regimes", same="likely",
  gr="A?", seen="seen", expo="Consolidation: already read in full (open avocadosource copy, Fig. 2A seen) per external_data_sources.md; abstract results also in storage_models_and_novelty.md. Screen 1 did not know.",
  scr=[S1], notes="Screen 1 listed access closed; an open avocadosource copy exists.")
r("Woolf2004_1MCPdisorders", cit="Woolf AB, Requejo-Tapia C, et al. 2005 (vol 35, online 2004). 1-MCP reduces physiological storage disorders of Hass avocados. Postharvest Biol. Technol. 35:43-60",
  doi="10.1016/j.postharvbio.2004.07.009", acc="closed", cty="New Zealand", stor="storage (title)", arms="1-MCP vs control", gr="A?", seen="exposed",
  expo="Consolidation: abstract was read earlier (external_data_sources.md '[abstract only]'), and the seen Gwanpua 2018 introduction states its ripening result (1-MCP increases uneven ripening, esp. late harvest). Qualitative ripening result -> exposed (deviation 3).",
  scr=[S1], notes="Screen grade A?/B? (composite; first kept).")
r("Hofman2003_LTconditioning", cit="Hofman PJ, Stubbings BA, Adkins MF, Corcoran RJ, White A, Woolf AB. 2003. Low temperature conditioning before cold disinfestation improves Hass avocado fruit quality. Postharvest Biol. Technol. 28",
  doi="10.1016/S0925-5214(02)00175-8", acc="closed", cty="Australia", stor="conditioning + disinfestation cold (title)", arms="conditioning", gr="A?",
  expo="none for ripening. The seen Gwanpua 2018 introduction cites it for rots/chilling injury only (disorders).", scr=[S1], notes="Screen grade A?/B? (composite; first kept). Reserved: needs library access.")
r("Burdon2008_CAdelay", cit="Burdon J, Lallu N, et al. 2008. The effect of delays in establishment of a static or dynamic controlled atmosphere on the quality of Hass avocado fruit. Postharvest Biol. Technol. 49",
  doi="10.1016/j.postharvbio.2008.01.002", acc="closed", cty="New Zealand", stor="static vs dynamic CA, delays (title)", arms="CA delay arms (+ air control?)", same="likely", gr="A?",
  expo="none", scr=[S1], notes="Possibly related to NZAGA 2008 DCA report (NZAGA2008_12_DCA) - check for shared fruit. Reserved: needs library access.")
r("OchoaAscencio2009_1MCPmodel", cit="Ochoa-Ascencio S, Hertog MLATM, Nicolai BM. 2009. Modelling the transient effect of 1-MCP on Hass avocado softening: a Mexican comparative study. Postharvest Biol. Technol. 51:62-72",
  doi="10.1016/j.postharvbio.2008.06.002", acc="closed", cty="Mexico (Michoacan, 8 orchards, 40 batches per notes)", arms="1-MCP vs control", endp="softening (firmness) model", gr="A?", seen="exposed",
  expo="Consolidation: abstract read earlier as lead L12 (candidate_leads.csv); project notes record firmness-model results (>95% of variation explained) and the seen Gwanpua 2018 intro cites its 1-MCP ripening delay. Conservative: exposed.",
  scr=[S1], notes="Screen grade A?/B? (composite; first kept). Conference version Hertog, Ochoa-Ascencio & Nicolai 2008 Acta Hortic 802 noted in project notes.")
r("Blakey2014_1C", g="DG_Blakey_UKZN_thesis", cit="Blakey RJ, Tesfay SZ, Bertling I, Bower JP. 2014. Ripening physiology and quality of Hass avocado after cold storage at 1 C. J. Hortic. Sci. Biotechnol. 89",
  doi="10.1080/14620316.2014.11513134", acc="closed", cty="South Africa", stor="1 C (vs standard?) (title)", arms="storage temperature", same="likely", gr="A?", seen="exposed",
  expo="Consolidation (conservative): probably a chapter publication of Blakey's 2011 UKZN PhD thesis, which the project read in full (external_data_sources.md, Tables 12-13, Fig. 8). Not confirmed.",
  scr=[S1], notes="Screen 1 kept it apart from Blakey 2011 Acta (seen).")
r("Rivera2017_preharvestLTS", g="DG_Chile_preharvest_LTS", cit="Rivera SA, Ferreyra R, Robledo P, Selles G, Arpaia ML, Saavedra J, Defilippi BG. 2017. Identification of preharvest factors determining postharvest ripening behaviors in Hass avocado under long term storage. Sci. Hortic. 216",
  doi="10.1016/j.scienta.2016.12.024", acc="closed", cty="Chile", stor="long-term storage (title)", arms="orchards/preharvest factors", endp="ripening behaviour", gr="B", seen="exposed",
  expo="Consolidation: the seen Gwanpua 2018 paper states its result (firmness and DM at harvest correlated with ripening). Ripening-result exposure (deviation 3).",
  scr=[S1], notes="Screen grade B?. Probably the same INIA/FONDEF orchard programme as Defilippi 2015 Acta 1071 - grouped.")
r("Hernandez2016_heterogeneity", cit="Hernandez I, Fuentealba C, Olaeta JA, et al. 2016. Factors associated with postharvest ripening heterogeneity of Hass avocados. Fruits 71",
  doi="10.1051/fruits/2016016", acc="open", cty="Chile", gr="B", seen="exposed",
  expo="Consolidation: the seen Gwanpua 2018 discussion cites it for batch differences in ripening rate by region and maturity (qualitative ripening result). Conservative.",
  scr=[S1], notes="Screen grade B?. Open KU Leuven repository PDF fetched to a session cache only; Methods not parsed.")
r("Hernandez2017_heatN2shock", cit="Hernandez I, et al. 2017. Effects of heat shock and nitrogen shock pre-treatments on ripening heterogeneity of Hass avocados stored in controlled atmosphere. Sci. Hortic. 225",
  doi="10.1016/j.scienta.2017.07.025", acc="closed", cty="Chile", stor="CA (title)", arms="pre-treatments vs control", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Fuentealba2016_heterogeneityStress", cit="Fuentealba C, Hernandez I, Olaeta JA, Defilippi B, Meneses C, Campos R, Lurie S, Robledo P, Pedreschi R. 2016. A statistical approach for assessing the heterogeneity of Hass avocados subjected to different postharvest abiotic stresses. Cien. Inv. Agr. 43(3)",
  doi="10.4067/S0718-16202016000300002", acc="open", cty="Chile (Valparaiso)", mat="several growers", stor="cooled to 5 C overnight; stresses (n.c.)", arms="abiotic stresses", gr="B",
  expo="none for results; project note past_works_future_work.md cites only its statistical method (abstract, OpenAlex).", scr=[S1], notes="Screen grade B?. Pedreschi co-author (Pedreschi group seen).")
r("Defilippi2015_preharvestLTS", g="DG_Chile_preharvest_LTS", cit="Defilippi BG, Robledo P, Ferreyra R, Soto S, Saavedra J. 2015. Preharvest factors influencing Hass avocado quality during long term storage. Acta Hortic. 1071:137-141",
  doi="10.17660/ActaHortic.2015.1071.13", acc="closed", cty="Chile (INIA; 11 commercial orchards)", seas="2009/10, 2010/11, 2011/12", stor="regular air vs CA (4% O2, 6% CO2), 40 and 55 d at 5 C, 90% RH",
  ripT="20", arms="2 durations x 2 atmospheres x orchard x season", endp="flesh firmness, colour, disorders, days to ripening (to RTE)", same="yes (per orchard-season)", gr="A",
  expo="none (abstract design sentences only)", scr=[S1, S4], notes="Screen 1 graded B? (title only); screen 4 graded A from abstract design. Reserved: needs library access. Group member Rivera 2017 is exposed.")
r("Burdon2015_DMripening", cit="Burdon J, et al. 2015. Relationship between dry matter and ripening time in Hass avocado. Acta Hortic. 1091",
  doi="10.17660/ActaHortic.2015.1091.36", acc="closed", cty="New Zealand", mat="DM series (title)", arms="DM", endp="ripening time (title)", gr="A?", expo="none", scr=[S1],
  notes="Screen grade A?/B? (composite; first kept). DM series alone is not an A design; A only if storage histories or temperatures vary. Reserved: needs library access.")
r("Burdon2022_dehydration", cit="Burdon JN, et al. 2022. Dehydration and the ripening of Hass avocado fruit. N.Z. J. Crop Hortic. Sci. 50", doi="10.1080/01140671.2022.2054827", acc="closed", cty="New Zealand",
  arms="water-loss treatments", endp="ripening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?. Possibly related to Lallu 2004 water-loss work (exposed).")
r("Burdon2013_metaAnalysis", cit="Burdon J, et al. 2013. A meta-analysis using a logit non-linear mixed effects model for Hass avocado postharvest performance data. Postharvest Biol. Technol. 86",
  doi="10.1016/j.postharvbio.2013.06.023", acc="closed", cty="New Zealand", stor="many storage trials (title)", endp="postharvest performance", gr="B", expo="none", scr=[S1],
  notes="Screen grade B?; may point to many NZ datasets (secondary).")
r("OrtizViedma2018_refrigeration", cit="Ortiz-Viedma J, et al. 2018. Textural, flow and viscoelastic properties of Hass avocado during ripening under refrigeration. J. Food Eng. 219",
  doi="10.1016/j.jfoodeng.2017.09.014", acc="closed", cty="Chile?", stor="refrigeration (title)", endp="texture (firmness)", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Obenland2012_maturityAroma", cit="Obenland D, Collin S, Sievert J, Negm F, Arpaia ML. 2012. Influence of maturity and ripening on aroma volatiles and flavor in Hass avocado. Postharvest Biol. Technol. 71",
  doi="10.1016/j.postharvbio.2012.03.006", acc="closed", cty="USA (California)", mat="maturity series (title)", arms="maturity", gr="B", expo="none", scr=[S1], notes="Screen grade B?/C (composite; first kept).")
r("Wang2012_harvestDate", cit="Wang M, Zheng Y, Khuong T, Lovatt CJ. 2012. Effect of harvest date on the nutritional quality and antioxidant capacity in Hass avocado during storage. Food Chem. 135",
  doi="10.1016/j.foodchem.2012.05.022", acc="closed", cty="USA (California)", mat="harvest dates (title)", stor="storage (title)", arms="harvest date", gr="B", expo="none", scr=[S1], notes="Screen grade B?/C (composite; first kept).")
r("SerranoGarcia2022_onTreeVsCold", cit="Serrano-Garcia I, et al. 2022. Prolonged on-tree maturation vs. cold storage of Hass avocado fruit: changes in metabolites of bioactive interest at edible ripeness. Food Chem. 394:133447",
  doi="10.1016/j.foodchem.2022.133447", acc="open", cty="Spain (Univ. Granada + IHSM La Mayora)", stor="on-tree vs prolonged cold storage ~4-5 C, ~90% RH, ~30 d", arms="storage history",
  endp="edible ripeness (title)", gr="A?", expo="none", scr=[S1, S4],
  notes="Screen 1 grade A?/C (composite; first kept); screen 4 (UGR_LaMayora_ontree_vs_coldstorage) graded 'likely C (metabolomics)'. Elsevier OA but 403 to bots. Doubtful A: composition focus; check that ripening days are reported before treating as A.")
r("Munhuweyi2020_nonchemical", cit="Munhuweyi K, et al. 2020. Extension of avocado fruit postharvest quality using non-chemical treatments. Agronomy 10:212", doi="10.3390/agronomy10020212", acc="open",
  cty="South Africa?", arms="non-chemical treatments", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?; cultivar to confirm.")
r("ArancibiaGuerra2022_colourSoftening", cit="Arancibia-Guerra C, et al. 2022. Color desynchronization with softening of Hass avocado. Postharvest Biol. Technol. 194", doi="10.1016/j.postharvbio.2022.112067",
  acc="closed", cty="Chile", endp="softening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("ArancibiaGuerra2025_maturitySync", cit="Arancibia-Guerra C, et al. 2025. Harvest maturity modulates the synchronization between exocarp color change and mesocarp softening in avocado cv. Hass. Postharvest Biol. Technol.",
  doi="10.1016/j.postharvbio.2025.113787", acc="open", cty="Chile", mat="maturity series (title)", arms="maturity", endp="softening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?; OA but 403 to bots.")
r("ArancibiaGuerra2026_CAsync", cit="Arancibia-Guerra C, et al. 2026. Controlled atmosphere storage modulates the exocarp-color and mesocarp-softening synchronization in Hass avocado. Postharvest Biol. Technol.",
  doi="10.1016/j.postharvbio.2026.114350", acc="closed", cty="Chile", stor="CA vs (air?) (title)", arms="storage atmosphere", endp="softening (title)", same="likely", gr="A?", expo="none", scr=[S1],
  notes="Reserved: needs library access. Same Chilean programme as Pedreschi/Hernandez (seen) - check shared batches.")
r("MeladoHerreros2021_ripeningIndex", cit="Melado-Herreros A, et al. 2021. Postharvest ripeness assessment of Hass avocado based on development of a new ripening index and Vis-NIR spectroscopy. Postharvest Biol. Technol. 181",
  doi="10.1016/j.postharvbio.2021.111683", acc="open", cty="Spain?", endp="firmness-based index (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?; open via Zenodo.")
r("Matsui2026_MRI", cit="Matsui T, et al. 2026. Spatio-temporal monitoring of maturation, ripening, and fungal rot development in Hass avocados using quantitative MRI. Postharvest Biol. Technol.",
  doi="10.1016/j.postharvbio.2026.114157", acc="open", cty="Japan?", gr="B", expo="none", scr=[S1], notes="Screen grade B?/C (composite; first kept). OA but 403 to bots.")
r("Bowen2018_antifungal", cit="Bowen J, et al. 2018. Maturity, storage and ripening effects on anti-fungal compounds in the skin of Hass avocado fruit. Postharvest Biol. Technol. 146",
  doi="10.1016/j.postharvbio.2018.08.005", acc="closed", cty="New Zealand", mat="maturity (title)", stor="storage (title)", arms="maturity x storage", same="likely", gr="A?", expo="none", scr=[S1],
  notes="Screen grade A?/C (composite; first kept). Antifungal-compound focus; A only if ripening times are reported. Reserved: needs library access.")
r("Woolf1999_sunExposure", cit="Woolf AB, et al. 1999. Preharvest exposure to the sun influences postharvest responses of Hass avocado fruit. Postharvest Biol. Technol. 15", doi="10.1016/S0925-5214(98)00077-5",
  acc="closed", cty="New Zealand", mat="sun vs shade fruit (title)", arms="canopy exposure", gr="B", expo="none", scr=[S1],
  notes="Screen grade B?. Woolf 2000 JASHS (sunlight, five cultivars) is seen; check whether experiments overlap.")
r("Hofman2000_lateHarvest", cit="Hofman PJ, et al. 2000. Percentage of dry matter and oil content are not reliable indicators of fruit maturity or quality in late-harvested Hass avocado. HortScience 35",
  doi="10.21273/HORTSCI.35.4.694", acc="closed", cty="Australia", mat="late harvests (title)", arms="harvest date", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Hofman1999_sampling", cit="Hofman PJ, et al. 1999. Effect of fruit sampling and handling procedures on the percentage dry matter, fruit mass, ripening and skin colour of Hass avocado. J. Hortic. Sci. Biotechnol. 74",
  doi="10.1080/14620316.1999.11511108", acc="closed", cty="Australia", arms="handling", endp="ripening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Hofman2002_treeYield", cit="Hofman PJ, Vuthapanich S, Whiley AW, et al. 2002. Tree yield and fruit minerals concentrations influence Hass avocado fruit quality. Sci. Hortic. 92",
  doi="10.1016/S0304-4238(01)00286-2", acc="closed", cty="Australia", arms="yield/minerals", gr="B", expo="none",
  scr=[S1], notes="Screen grade B?. Screen 1 flagged 'possibly seen (Hofman 2002)'. Resolved by consolidation: the seen Hofman 2002 is PBT 24:183 (hot water; external_data_sources.md), so this paper is unseen.")
r("Hofman2002_hotWater", cit="Hofman PJ, Stubbings BA, et al. 2002. Hot water treatments improve Hass avocado fruit quality after cold disinfestation. Postharvest Biol. Technol. 24:183",
  doi="10.1016/S0925-5214(01)00131-4", acc="closed", cty="Australia", stor="cold disinfestation (title)", arms="hot water vs control", gr="B", seen="seen",
  expo="Already seen: read in full per external_data_sources.md ('Hofman et al. 2002, PBT 24:183 [full text]').", scr=[S1], notes="Screen grade B?.")
r("Thorp1997_mineralSurvey", cit="Thorp TG, Hutching D, Lowe T, Marsh KB. 1997. Survey of fruit mineral concentrations and postharvest quality of New Zealand-grown Hass avocado. N.Z. J. Crop Hortic. Sci. 25",
  doi="10.1080/01140671.1997.9514014", acc="open", cty="New Zealand", mat="survey of orchards", arms="orchard", gr="B", expo="none", scr=[S1], notes="Screen grade B?; T&F 403 to bots.")
r("Johnston1998_coating", cit="Johnston JW, Banks NH. 1998. Selection of a surface coating and optimisation of its concentration for use on Hass avocado. N.Z. J. Crop Hortic. Sci. 26",
  doi="10.1080/01140671.1998.9514051", acc="open", cty="New Zealand", arms="coatings", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Wills1998_lowEthylene", cit="Wills RBH, Gibbons SL (screen 1 wrote 'Kim GH'). 1998. Use of very low ethylene levels to extend the postharvest life of Hass avocado fruit. Int. J. Food Prop. 1:71-76",
  doi="10.1080/10942919809524566", acc="open", cty="Australia", stor="low-ethylene atmospheres (title)", ripT="10 and 20 (per Gwanpua 2018 description)", arms="ethylene levels x temperature",
  endp="time to ripen (regression on ethylene concentration)", gr="A?", seen="exposed",
  expo="Consolidation: the seen Gwanpua 2018 paper describes its design (time to ripen at 10 or 20 C vs ethylene) and cites it for ethylene accelerating ripening (direction of an atmosphere effect). Conservative: exposed.",
  scr=[S1], notes="Screen grade B?/A?. Author list differs between screen 1 (Kim GH) and Gwanpua's reference list (Gibbons SL) for the same DOI - identity uncertain; DOI taken as authority.")
r("Eaks1973_clipSnap", cit="Eaks IL. 1973. Effects of clip vs. snap harvest of avocados on ripening and weight loss. J. Am. Soc. Hortic. Sci. 98:106", doi="10.21273/JASHS.98.1.106", acc="closed",
  cty="USA (California)", arms="harvest method", endp="ripening (title)", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?; cultivar to check.")
r("Eaks1985_calcium", cit="Eaks IL. 1985. Effect of calcium on ripening, respiratory rate, ethylene production, and quality of avocado fruit. J. Am. Soc. Hortic. Sci. 110:145", doi="10.21273/JASHS.110.2.145",
  acc="closed", cty="USA (California)", arms="calcium vs control", endp="ripening (title)", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?; cultivar to check.")
r("Liu1999_carbohydrateII", cit="Liu X, Robinson PW, Madore MA, Witney GW, Arpaia ML. 1999. Hass avocado carbohydrate fluctuations. II. Fruit growth and ripening. J. Am. Soc. Hortic. Sci. 124:676",
  doi="10.21273/JASHS.124.6.676", acc="open", cty="USA (California)", mat="seasonal harvests (title)", arms="harvest date", endp="ripening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?; ASHS 403 to bots.")
r("Flitsanov2000_ultrasound", cit="Flitsanov U, Mizrach A, Liberzon A, Akerman M, Zauberman G. 2000. Measurement of avocado softening at various temperatures using ultrasound. Postharvest Biol. Technol. 20",
  doi="10.1016/S0925-5214(00)00138-1", acc="closed", cty="Israel", ripT="several (title)", arms="temperature", endp="softening/firmness (title)", gr="A?", cv="unclear", expo="none", scr=[S1],
  notes="A? if Hass (cultivar unconfirmed). Distinct from Mizrach 2000 and Akerman & Zauberman 2000 (seen). Reserved: needs library access.")
r("Mizrach1999_ultrasonic", cit="Mizrach A, Flitsanov U, El-Batsri R, Degani C. 1999. Determination of avocado maturity by ultrasonic attenuation measurements / Nondestructive ultrasonic determination of avocado softening process. J. Food Eng. 40",
  doi="10.1016/S0260-8774(99)00038-2", acc="closed", cty="Israel", endp="softening", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade 'B? if Hass'. Citation title ambiguous in screen 1 (two titles given).")
r("EstradaFlores2003_acoustic", cit="Estrada-Flores S, et al. 2003. Acoustic measurement of avocado firmness during low temperature storage: effect of storage temperature. Acta Hortic. 604",
  doi="10.17660/ActaHortic.2003.604.34", acc="closed", cty="Australia?", stor="several storage temperatures (title)", arms="storage T", endp="acoustic firmness", same="likely", gr="A?", cv="unclear",
  expo="none (also title-only in untouched_test_data.md)", scr=[S1], notes="A? if Hass. Reserved: needs library access.")
r("Bower2008_ultraLow", cit="Bower JP, et al. 2008. Shelf life extension and reduction of chilling injury of Hass avocados stored at ultra-low temperatures. Acta Hortic. 768",
  doi="10.17660/ActaHortic.2008.768.22", acc="closed", cty="South Africa", stor="ultra-low vs standard storage T (title)", arms="storage T", endp="shelf life (title)", same="likely", gr="A?",
  expo="none", scr=[S1], notes="Bower/Bertling UKZN group (Kok and Blakey theses seen) - check whether data reappear in those theses. Reserved: needs library access.")
r("Kok2013_ULT1MCP", g="DG_Kok_ULT_UKZN", cit="Kok RD, Bower JP, Bertling I. 2013. Extending storage of Hass avocados using ultra-low temperature shipping and 1-MCP. Acta Hortic. 1007",
  doi="10.17660/ActaHortic.2013.1007.19", acc="closed", cty="South Africa", stor="ULT shipping (title)", arms="storage T x 1-MCP", same="likely", gr="A?", seen="exposed",
  expo="Consolidation (conservative): probably publishes data of Kok's 2011 UKZN MSc thesis, which the project read in full (external_data_sources.md).",
  scr=[S1], notes="Grouped with Kok 2010/2011 SAAGA, Kok 2011 WAC VII and Kok 2011 thesis.")
r("Marques2010_longTerm", cit="Marques JR, Hofman PJ, et al. 2010. A comparison of various systems for long term storage of Hass avocado fruit. Acta Hortic. 880",
  doi="10.17660/ActaHortic.2010.880.37", acc="closed", cty="Australia (SE Queensland)", stor="several storage systems; CA vs air at 5 C (title + screen 4)", arms="storage system", endp="eating-ripe outturn",
  same="likely", gr="A?", seen="exposed", expo="Screen 4 (Marques2010_SEQld_CA_Hass): a search summary stated a qualitative CA result. Not blind.",
  scr=[S1, S4], notes="Merged with screen 4 item 48. Different paper from Marques 2011 (seen).")
r("Mazhar2016_firmnessMeters", cit="Mazhar MS, et al. 2016. Comparison of firmness meters for measuring Hass avocado fruit firmness. Acta Hortic. 1119", doi="10.17660/ActaHortic.2016.1119.22",
  acc="closed", cty="Australia", arms="instruments", endp="firmness (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B? (instrument calibration value).")
r("Mendieta2016_waxing", cit="Mendieta B, et al. 2016. Reduction of cold damage during cold storage of Hass avocado by a combined use of pre-conditioning and waxing. Sci. Hortic. 200",
  doi="10.1016/j.scienta.2016.01.012", acc="closed", cty="Mexico?", stor="cold storage (title)", arms="preconditioning x wax", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("AguirreJoya2017_coating", cit="Aguirre-Joya JA, et al. 2017. Effects of a natural bioactive coating on the quality and shelf life prolongation at different storage conditions of avocado (Persea americana Mill.) cv. Hass. Food Packag. Shelf Life 14",
  doi="10.1016/j.fpsl.2017.09.003", acc="closed", cty="Mexico", stor="different storage conditions (title)", arms="coating x storage condition", endp="shelf life (title)", same="likely", gr="A?",
  expo="none", scr=[S1], notes="Reserved: needs library access.")
r("Fuenmayor2025_MAP", cit="Fuenmayor CA, et al. 2025. Enhancing Hass avocado preservation: combination of modified atmosphere packaging and cinnamaldehyde-based active system. Food Res. Int.",
  doi="10.1016/j.foodres.2025.116360", acc="open", cty="Colombia?", stor="MAP (title)", arms="MAP x active system", gr="B", expo="none", scr=[S1], notes="Screen grade B?; OA but 403 to bots.")
r("Hutchinson2024_1MCPdose", cit="Hutchinson MJ, et al. 2024. Effective dosing of different 1-methylcyclopropene formulations to extend the shelf life of Hass avocado. Int. J. Postharvest Technol. Innov.",
  doi="10.1504/IJPTI.2024.144950", acc="open", cty="Kenya?", arms="1-MCP doses + control", endp="shelf life (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B? (open per Unpaywall).")
r("Tesfay2017_CMCmoringa", cit="Tesfay SZ, Magwaza LS, et al. 2017. Carboxyl methylcellulose containing moringa plant extracts as new postharvest organic edible coating for avocado fruit. Sci. Hortic. 226",
  doi="10.1016/j.scienta.2017.08.047", acc="closed", cty="South Africa", arms="coatings", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?; cultivar to check.")
r("OsunaGarcia2010_harvestDate", cit="Osuna-Garcia JA, Doyon G, Salazar-Garcia S, Goenaga R, Gonzalez-Duran IJL. 2010. Effect of harvest date and ripening degree on quality and shelf life of Hass avocado in Mexico. Fruits 65:367",
  doi="10.1051/fruits/2010031", acc="closed", fold="OsunaGarcia2010_Fruits", cty="Mexico (Nayarit?)", mat="harvest dates (title)", arms="harvest date x ripening degree", endp="shelf life (title)", gr="A?",
  expo="none", scr=[S1, S3],
  notes="Screen 1 grade B?/A? ; screen 3 'likely A (harvest dates)'. Harvest-date series alone is not an A design (check for storage arms). pubhort.org is members-only; the local folder holds an 8.8 kB HTML page, not the paper. Osuna-Garcia 2005/2017 (seen) are different papers.")
r("RodriguezP2025_devAge", cit="Rodriguez PE, et al. 2025. Impact of fruit development age on postharvest quality of Hass avocado. Int. J. Fruit Sci. 25", doi="10.1080/15538362.2025.2480570", acc="open",
  cty="Colombia", mat="development age series", arms="fruit age", gr="B", expo="none", scr=[S1], notes="Screen grade B?; T&F 403 to bots.")
r("Kutsher2026_cuticleCA", cit="Kutsher et al. 2026. Postharvest modulation of the avocado fruit cuticular barrier via controlled atmosphere and shelf-life storage. Postharvest Biol. Technol.",
  doi="10.1016/j.postharvbio.2026.114520", acc="closed", cty="Israel?", stor="CA (title)", arms="CA vs air?", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?/C (composite; first kept); cultivar to check.")
r("Tinyane2018_shadeNet", cit="Tinyane PP, et al. 2018. Growing Hass avocado fruit under different coloured shade netting improves the marketable yield and affects fruit ripening. Sci. Hortic. 230",
  doi="10.1016/j.scienta.2017.11.020", acc="closed", cty="South Africa", mat="shade-net treatments", arms="net colour", endp="ripening (title)", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Mathe2018_1MCPcolour", g="DG_ARC_1MCP_colour_2015", cit="Mathe S, et al. 2018. Ripple effect of 1-MCP on Hass avocado colour development at different harvest times. Acta Hortic. 1201",
  doi="10.17660/ActaHortic.2018.1201.13", acc="closed", cty="South Africa", mat="harvest times (title)", arms="1-MCP x harvest", endp="colour (firmness?)", gr="B", seen="exposed",
  expo="Screen 2 exposure log: a search snippet stated a qualitative 1-MCP result for 'Mathe et al. (ISHS Acta Hort, 1-MCP x harvest season, Hass colour/ripening)' - taken to be this paper. Screen 1 recorded none.",
  scr=[S1, S2], notes="Screen 1 grade B?/C (composite; first kept). Probably the same 1-MCP x harvest-time trial as Mathaba et al. 2016 SAAGA 39:100 (Mathe co-author) - grouped.")
r("Kaluwa2011_silicon", cit="Kaluwa K, Bertling I, Bower JP, Tesfay SZ. 2011. Effect of postharvest silicon application on Hass avocado fruit physiology. Acta Hortic. 911", doi="10.17660/ActaHortic.2011.911.66",
  acc="closed", cty="South Africa", arms="silicon vs control", gr="B", expo="none", scr=[S1], notes="Screen grade B?.")
r("Meir1995_CA", cit="Meir S, Akerman M, Fuchs Y, Zauberman G. 1995. Further studies on the controlled atmosphere storage of avocados. Postharvest Biol. Technol. 5", doi="10.1016/0925-5214(94)00032-N",
  acc="closed", cty="Israel", stor="CA vs air (title)", arms="atmosphere", gr="A?", cv="unclear", expo="none", scr=[S1],
  notes="Screen grade A?/B? (composite; first kept); check for a Hass arm. Meir 1997 (seen) is a different paper. An undocumented local folder 'Meir1992_WAC2_CA' may hold an earlier Meir CA paper (see orphan rows). Reserved: needs library access.")
r("Apelbaum1977_subatmospheric", cit="Apelbaum A, Zauberman G, Fuchs Y. 1977. Prolonging storage life of avocado fruits by subatmospheric pressure. HortScience 12:115", doi="10.21273/HORTSCI.12.2.115",
  acc="closed", cty="Israel", stor="low-pressure storage (title)", arms="pressure", gr="B", cv="unclear", expo="none", scr=[S1], notes="Screen grade B?; cultivar unconfirmed.")
r("Lee2025_mobileImaging", cit="Lee IH, Li Z, Ma L. 2025. Explainable AI and mobile imaging for non-destructive avocado ripeness and internal quality assessment. Curr. Res. Food Sci. 11:101196",
  doi="10.1016/j.crfs.2025.101196", acc="open", cty="USA? (retail fruit)", seas="retail fruit, unknown harvest", stor="none known (retail)", ripT="~22.7 (room, plastic bags)", arms="2 batches",
  endp="ripeness classes / firmness (n.c.)", samp="daily", n="140 (2 x 70)", same="yes per batch", gr="B", cv="unclear", expo="none", scr=[S1],
  notes="Storage history unknown (retail). Listed in screen 1's Hass table; cultivar not confirmed in what was read.")
r("LopezHoyos2024_edaphoclimatic", cit="Lopez-Hoyos JH, Henao-Rojas JC, et al. 2024. Edaphoclimatic variation and harvest seasonality as determining factors of multidimensional quality in avocado cv. Hass. Heliyon 10:e34280",
  doi="10.1016/j.heliyon.2024.e34280", acc="open", cty="Colombia", seas="main and secondary harvest seasons, several batches", ripT="'controlled conditions' (n.c.)", arms="season x site", gr="B",
  expo="none", scr=[S1], notes="Screen grade B?.")
