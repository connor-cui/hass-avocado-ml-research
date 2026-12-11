# Consolidation log: Hass ripening-time source table

Date: 11 Dec 2026. Consolidator: Claude (subagent; AI-written, student review pending).
Inputs: `protocol_database.json`, `deviations_database.json`, `screening/screen_1_journals.md`, `screen_2_yearbooks.md`, `screen_3_latam.md`, `screen_4_theses_data.md`;
project seen lists (research_notes: `Hass blind holdout screen/candidates.md`, `Hass temperature model refinements/untouched_test_data.md` and `cold_storage_history.md`,
`Research-ready Hass cold storage/external_data_sources.md` and `storage_models_and_novelty.md`, `Hass ethylene peak variability/peak_physiology.md`,
`Hass ML research grade review/data_and_claims.md`; `model/Hass_Avocado_ML_End_to_End_2026_11_15/data/external_candidates/candidate_leads.csv` and
`literature_search_2026_11_15.md`; `VIEWED_URLS` in `model/Hass Avocado ML/research_phase_4_2026_11_14/src/external.py`; the Gwanpua 2018 introduction text).
Source folders in `D:/hass_ripening_db_sources/` were LISTED only (names and file sizes). No source PDF or text was opened. The random draw was NOT run.

Outputs: `sources.csv` (398 rows, 352 duplicate groups, 31 of them multi-member), `sealing_eligible.txt` (18 groups), this log.

## Rules applied

- One row per publication/record; the same record found by several screens is merged (fields combined, most informative kept, every screen named in `screens`).
- `duplicate_group`: publications of the same trial/fruit (thesis + article, preprint + paper, Spanish + English, congress + journal, re-analysis + primary, dataset + paper) share a group id (`DG_...`). Single records get `DG_<source_id>`. Probable (not certain) duplicates were grouped when one member was seen/exposed, so that blindness is judged conservatively; the reason is in `notes`.
- `seen_status`: `seen` = on a project seen list or read in full/abstract earlier (including sources the screens did not know were already read); `exposed` = a ripening-time or firmness result (number or direction) was seen by any screen, search summary, or earlier project note (deviation 3); `unseen` otherwise. Unrelated results (mass loss, colour, respiration, disorders) are noted but do not make a source exposed. When unsure: exposed, with the reason.
- Group rule: a seen/exposed member makes the whole group ineligible; every member's `notes` says so. Member rows keep their own status.
- Composite grades in the screens (e.g. `A?/B?`, `B/C`) were reduced to the FIRST grade listed; the original is kept in `notes`. `A-candidate` -> `A?`; `A (if days reported)` / `A pending ripening T` -> `A`; `B?` -> `B`; `C?` -> `C`. Title-only or unscreened items have a blank grade (counted as `ungraded`).
- `excluded` = cultivar confirmed not Hass, or no ripening/postharvest endpoint at all. Grade C stays C.
- `access`: `downloaded` only if the local folder holds a real file of the paper (by file size); folders holding a small HTML page or nothing keep the screen's access (`open`/`closed`) and say so in `notes`.
- Hopkirk et al. 1994: `seen`, note 'storage series reserved for blind holdout 4' (deviation 5).
- Sealing eligibility (deviations 1, 2, 4): every member `unseen`; at least one member graded A or A? (A? counts as A) whose full text is `open` or `downloaded` and whose cultivar is Hass (or unclear but likely Hass). Closed A/A? groups that are otherwise eligible are listed below as 'reserved: needs library access'.

## Counts by grade x seen_status x access (rows)

| grade | seen_status | open | downloaded | closed | total |
|---|---|---|---|---|---|
| A | seen | 9 | 8 | 2 | 19 |
| A | exposed | 3 | 1 | 0 | 4 |
| A | unseen | 3 | 4 | 1 | 8 |
| A? | seen | 8 | 5 | 4 | 17 |
| A? | exposed | 2 | 6 | 6 | 14 |
| A? | unseen | 6 | 8 | 16 | 30 |
| B | seen | 19 | 5 | 2 | 26 |
| B | exposed | 9 | 8 | 2 | 19 |
| B | unseen | 35 | 31 | 21 | 87 |
| C | seen | 3 | 1 | 2 | 6 |
| C | exposed | 1 | 0 | 0 | 1 |
| C | unseen | 6 | 14 | 0 | 20 |
| excluded | seen | 1 | 1 | 3 | 5 |
| excluded | exposed | 3 | 3 | 0 | 6 |
| excluded | unseen | 5 | 6 | 0 | 11 |
| ungraded | seen | 31 | 0 | 25 | 56 |
| ungraded | exposed | 8 | 7 | 3 | 18 |
| ungraded | unseen | 50 | 1 | 0 | 51 |
| all | all | 202 | 109 | 87 | 398 |

Duplicate groups by group status: seen 113, exposed 44, unseen 195.

## Sealing-eligible groups (18)

- DG_Antioquia_DM_storage: Rodriguez2021_DYNA (A, open); Escobar2019_InfTecnol (A, downloaded)
- DG_BarrientosPriego2016_RCSH_Ca: BarrientosPriego2016_RCSH_Ca (A?, downloaded)
- DG_CajusteBontemps1994a_RFM: CajusteBontemps1994a_RFM (A?, downloaded)
- DG_CajusteBontemps1994b_RFM: CajusteBontemps1994b_RFM (A?, downloaded)
- DG_CamposGutierrez2020_UNALM: CamposGutierrez2020_UNALM (A?, open)
- DG_CeraCandelilla_UNAM: CeraCandelilla_UNAM (A?, downloaded)
- DG_Chirinos2022_coldAOX: Chirinos2022_coldAOX (A, open)
- DG_Chirinos2023_storageAOX: Chirinos2023_storageAOX (A, open)
- DG_Dixon2008_lowtemplimits: Dixon2008_lowtemplimits (A, downloaded)
- DG_Fuentealba2022_CAblackspot: Fuentealba2022_CAblackspot (A?, open)
- DG_Garate2014_UChile_rheology: Garate2014_UChile_rheology (A?, open)
- DG_Lemmer2006_extended: Lemmer2006_extended (A, downloaded)
- DG_Lemmer2007_lateseason: Lemmer2007_lateseason (A?, downloaded)
- DG_ObandoParedes2015_Chao: ObandoParedes2015_WAC8_CA (A?, downloaded); ObandoParedes2015_WAC8_biofilm (B, open)
- DG_RodriguezAlarcon2021_UVG: RodriguezAlarcon2021_UVG (A?, downloaded)
- DG_SerranoGarcia2022_onTreeVsCold: SerranoGarcia2022_onTreeVsCold (A?, open)
- DG_UTN_Ecuador_firmness: UTN_Ecuador_firmness (A?, open)
- DG_VazquezLopez2022_Agrociencia: VazquezLopez2022_Agrociencia (A, downloaded)

Caveats to check before the draw (these stay in the list because the rules admit them, but a coordinator may drop them):
- `DG_CamposGutierrez2020_UNALM`: not downloaded; the handle was seen in a search result only. Confirm the full text is open. Also check overlap with Chirinos 2021 (exposed).
- `DG_UTN_Ecuador_firmness`: download failed (empty); full-text availability and design not confirmed.
- `DG_CajusteBontemps1994a_RFM` and `DG_CajusteBontemps1994b_RFM`: unread scans (title only). A harvest-date series alone is not an A design; 1994b may be chilling injury only (screen grade A?/C). Both need OCR of Methods before the draw.
- `DG_Fuentealba2022_CAblackspot`: same Pedreschi programme as Hernandez 2021 (seen) and Uarrota 2022 (exposed); its 2019/20 fruit may overlap Uarrota's second season. Black-spot focus; ripening endpoint not confirmed.
- `DG_Lemmer2006_extended`, `DG_Lemmer2007_lateseason`: ripening temperature not in the excerpt; Kruger 2016 re-analysed some Lemmer primaries (unidentified), which would not change blindness (Kruger 2016 is unseen) but should be checked.
- `DG_CeraCandelilla_UNAM`: scanned 1980s thesis, poor OCR; ripening at ambient temperature.
- `DG_SerranoGarcia2022_onTreeVsCold`: composition paper; screen 4 thought C. A only if ripening days are reported. Elsevier OA copy is bot-blocked.
- `DG_RodriguezAlarcon2021_UVG`: endpoint is export acceptability, not eating-ripe; harvest dates spread over runs.
- `DG_Chirinos2022_coldAOX`, `DG_Chirinos2023_storageAOX`: La Molina group; Chirinos 2021 is exposed. Methods say different harvests, so kept separate.
- `DG_BarrientosPriego2016_RCSH_Ca`: endpoint may be chilling injury only.
- `DG_Antioquia_DM_storage` (Rodriguez 2021 DYNA + Escobar 2019): grouped as a probable single programme; if they are separate trials they become two units.
- `DG_ObandoParedes2015_Chao`: the biofilm companion was not opened; grouped as possibly the same fruit lot.

## Reserved: needs library access (closed; otherwise eligible) (16)

- DG_AguirreJoya2017_coating: AguirreJoya2017_coating (A?, cv yes)
- DG_ArancibiaGuerra2026_CAsync: ArancibiaGuerra2026_CAsync (A?, cv yes)
- DG_Arpaia2015_coldBeforeAfter: Arpaia2015_coldBeforeAfter (A?, cv yes)
- DG_Barreiro2027_kinetic: Barreiro2027_kinetic (A?, cv yes)
- DG_Bowen2018_antifungal: Bowen2018_antifungal (A?, cv yes)
- DG_Bower2008_ultraLow: Bower2008_ultraLow (A?, cv yes)
- DG_Burdon2008_CAdelay: Burdon2008_CAdelay (A?, cv yes)
- DG_Burdon2015_DMripening: Burdon2015_DMripening (A?, cv yes)
- DG_EstradaFlores2003_acoustic: EstradaFlores2003_acoustic (A?, cv unclear)
- DG_Flitsanov2000_ultrasound: Flitsanov2000_ultrasound (A?, cv unclear)
- DG_Hofman2003_LTconditioning: Hofman2003_LTconditioning (A?, cv yes)
- DG_Kruger2016_VanRooyen2010: Kruger2016_intraseasonal (C, cv yes); VanRooyen2010_pointer (A?, cv unclear)
- DG_Meir1995_CA: Meir1995_CA (A?, cv unclear)
- DG_OsunaGarcia2010_harvestDate: OsunaGarcia2010_harvestDate (A?, cv yes)
- DG_PuebloContinente2016_coberturas: PuebloContinente2016_coberturas (A?, cv yes)
- DG_Valencia1990_Dialnet: Valencia1990_Dialnet (A?, cv yes)

Rows with cv `unclear` in this list (Flitsanov 2000, Estrada-Flores 2003, Meir 1995, Van Rooyen 2010) also need the cultivar confirmed.

## Unseen A/A? groups not eligible because the cultivar is unclear

- DG_Chaplin1984_UNSW_PhD: Chaplin1984_UNSW_PhD (A?, cv unclear, open)

## Multi-member duplicate groups

- DG_Hernandez2021_ChileRA_CA [seen]: Uarrota2022_firmnessModel (exposed); Hernandez2021_metabolites (seen); Hernandez2020_CI2MA_preprint (seen)
- DG_Antioquia_DM_storage [unseen]: Rodriguez2021_DYNA (unseen); Escobar2019_InfTecnol (unseen)
- DG_Antioquia_export_disorders [unseen]: Escobar2021_exportSim (unseen); Rodriguez2021_disorders_data (unseen)
- DG_Blakey_UKZN_thesis [seen]: Blakey2014_1C (exposed); Blakey2011_coldChain_Acta (seen); Blakey2011_UKZN_PhD (seen); Blakey2009_coldchain (exposed)
- DG_Chile_preharvest_LTS [exposed]: Rivera2017_preharvestLTS (exposed); Defilippi2015_preharvestLTS (unseen)
- DG_Kok_ULT_UKZN [seen]: Kok2013_ULT1MCP (exposed); Kok2011_UKZN_MSc (seen); Kok2010_lowtemp (seen); Kok2011_ultralow (exposed); Kok2011_WAC7 (seen)
- DG_ARC_1MCP_colour_2015 [exposed]: Mathe2018_1MCPcolour (exposed); Mathaba2016_1MCPcolour (exposed)
- DG_Xavier2024 [seen]: Xavier2024_deepLearning (seen); Xavier2024_photodataset (seen)
- DG_Faubion_CA_California [seen]: Faubion1992_WAC2_CA (seen); Faubion1992_HortSci_abs (seen); Arpaia1990_CAS_CA (exposed)
- DG_Cranfield_Landahl [seen]: Landahl2009_spatialTexture (seen); Cranfield_LDV_images_data (seen); Cranfield_1826_8229 (exposed)
- DG_Meyer2010_Cranfield [seen]: Meyer2010_ethyleneControl (seen); Meyer2010_Cranfield_PhD (seen)
- DG_Donetti_Cranfield [seen]: Donetti2014_markers (seen); Donetti2011_Cranfield_PhD (seen)
- DG_Arpaia2018 [seen]: Arpaia2018_tempEthylene (seen); ASHS2016_abs25135 (seen)
- DG_Castellanos_Sierra_Colombia [seen]: Sierra2019_storageT (seen); Castellanos2016_respModel (seen)
- DG_Kassim_UKZN [seen]: Kassim2020_storage (seen); Kassim2013_UKZN_MSc (exposed)
- DG_ARC_Kiepersol_2014_ripeningT [seen]: Nthai2017_UL_MSc (seen); Mathaba2015_colour (exposed); Mathaba2015_WAC8_abs (exposed)
- DG_ARC_girdling_2016 [seen]: Sibuyi2018_UL_MSc (seen); Mathaba2017_colour (exposed)
- DG_WUR_GreenCHAINge [seen]: WolteringPaillart2019_WUR1924 (seen); WestraPaillart2018_WUR1858 (seen); WUR_GC28_factsheet (seen); WUR_GC30_factsheet (seen)
- DG_Kenya_charcoal_cooler [seen]: Langat2022_Kenya (seen); Ndirangu_JKUAT_charcoal_cooler (exposed)
- DG_Maftoonazad_McGill [seen]: Maftoonazad2007_2008 (seen); MaftoonAzad2006_McGill_PhD (seen)
- DG_Correa_UPM [seen]: Correa1992_UPM_05-037 (seen); Correa1992_UPM_05-041 (seen); Correa1993_Dialnet_thesis (exposed); UPM1994_02_034 (exposed)
- DG_NZ_prepack_holding [seen]: Lallu2003_prepack (unseen); Yearsley2002_prepack (seen)
- DG_Kruger_SmartFresh_holdback [unseen]: Kruger2012_soilmoisture (unseen); Kruger2011_WAC7_holdback (unseen)
- DG_Kruger2016_VanRooyen2010 [unseen]: Kruger2016_intraseasonal (unseen); VanRooyen2010_pointer (unseen)
- DG_ObandoParedes2015_Chao [unseen]: ObandoParedes2015_WAC8_CA (unseen); ObandoParedes2015_WAC8_biofilm (unseen)
- DG_Yearsley2003_DCA [unseen]: Yearsley2003_DCA_NZAGA (unseen); Yearsley2003_WAC5_DCA (unseen)
- DG_Donadon_UNESP [seen]: Donadon2012_RBF (seen); Donadon2009_UNESP_thesis (exposed)
- DG_Cabia_1MCP_UNESP [unseen]: Cabia2013_UNESP_thesis (unseen); Cabia2013_EnergAgric (unseen)
- DG_Russo_Vieites_MAP [exposed]: Vieites2014_RBF_MAP (exposed); Russo2012_UNESP_thesis (exposed); Russo_EnergAgric_643 (exposed)
- DG_RosasFlores_etefon [unseen]: RosasFlores2020_ActaAgron (unseen); RosasFlores2021_TrendsHortic (unseen)
- DG_Irradiation_Hass_Brazil [unseen]: Irradiacao_RITP2010 (unseen); Irradiacao_UNESP2011 (unseen); Irradiacao_EnergAgric2014 (unseen)

## Seen-status corrections against the screens

The screens did not know that several of their 'unseen' candidates had already been read for the project. Corrected here (details in each row's `exposure_note`):

- Dixon et al. 2004 fruit age x storage T x maturity (NZAGA 4:47; screen 2 'unseen', top A candidate): SEEN - its ripening result (5 C fruit ripened faster than 2 C) is in `storage_models_and_novelty.md`.
- Hofman1995_WAC3_location = Vuthapanich, Hofman et al. 1995 WAC III p. 316 (screen 2 'unseen' A): SEEN - project lead L18, full text; peak_physiology.md records results.
- Quezada 2005 (screens 2-3 'unseen' A): SEEN - read in full (external_data_sources.md, Cuadro 6). Screen 4 had guessed this.
- Mondaca 2003 and Gomez 2000 (screen 3 'clean'): SEEN - on screens 1-2 seen lists and in external_data_sources.md.
- Kok 2010 SAAGA 33:33, Kok 2011 SAAGA 34:13, Kok 2011 WAC VII (screen 2): seen/exposed - read in full or same data as the Kok 2011 thesis.
- Lemmer & Kruger 2010 SAAGA 33:14 (screen 2 'partial exposure'): SEEN - read in full earlier.
- Woolf et al. 2003 PBT 28:113 (screen 1 'unseen' A?): SEEN - full text and Fig. 2A read earlier.
- Olivares et al. 2022 and 2024 (screens 1, 4 'unseen'): SEEN - 2022 read via PMC summary (lead L05); 2024 is in `VIEWED_URLS` (plants13111455).
- Donadon et al. 2012 RBF (screen 3 'clean' A?): SEEN - full-text entry in external_data_sources.md; grouped with the exposed Donadon 2009 thesis.
- Eaks 1966 CAS 50:128 (screen 2 'unseen'): SEEN - lead L10, results quoted in peak_physiology.md.
- Chen et al. 2017 PLoS ONE (screen 1 'unseen'): SEEN - lead L13 abstract.
- Vo 2020 Massey thesis (screen 4 'unseen'): SEEN - full text read earlier (lead L01).
- Rosas Flores et al. 2016 RITP (screen 3 'not opened'): SEEN - read earlier (Fig. 1A, lead L04).
- Cranfield LDV image/firmness dataset (screen 4 'unseen'): SEEN - used in `model/hass_cranfield_firmness`.
- Mathaba et al. 2015 SAAGA 38:51 and WAC VIII abstract (screen 2 'unseen' A): EXPOSED - same Kiepersol 2014 16/21/25 C trial as Nthai 2017 (blind holdout 2).
- Mathaba et al. 2017 SAAGA 40:129: EXPOSED - shares 2016 girdling fruit with Sibuyi 2018 (seen) and a colour snippet was seen.
- Mathaba et al. 2016 SAAGA 39:100: EXPOSED - probably the same trial as Mathe et al. 2018 (exposed).
- Uarrota et al. 2022 (screen 1 'unseen' A): EXPOSED - 2018/19 batches very probably shared with Hernandez et al. 2021 (seen).
- Blakey & Bower 2009 SAAGA 32:48 and Blakey et al. 2014 JHSB (screens 1-2 'unseen'): EXPOSED - probably chapters of Blakey's 2011 PhD thesis (read in full).
- Kok et al. 2013 Acta 1007 (screen 1 'unseen'): EXPOSED - probably Kok 2011 thesis data.
- Woolf et al. 2005 1-MCP, Ochoa-Ascencio et al. 2009, Wills & Gibbons 1998, Rivera et al. 2017, Hernandez et al. 2016 (screen 1 'unseen'): EXPOSED - abstracts read earlier and/or their ripening results are stated in the seen Gwanpua 2018 paper.
- Daiuto et al. 2012 RBPA (screen 3 'clean' A?): EXPOSED - project notes record a firmness direction for a UNESP 10 C vs 24 C Hass study, very probably this one.
- Machipyane 2017 (screen 4 'blind-eligible'): EXPOSED (conservative) - a non-Hass arm result was seen in the same results section.
- Hofman et al. 2011 WAC VII, Frias 1995, Berger 1982 (abstract-only folders, 'has results: not recorded'): EXPOSED - the abstracts' results were seen even though not written down.
- Lallu et al. 2004 water loss (screen 2 snippet): EXPOSED - also probably the primary behind a Zenodo 'book 99' title that states a ripening-time difference.
- Hofman et al. 2002 Sci. Hortic. 92 (tree yield): resolved as UNSEEN - the seen 'Hofman 2002' is PBT 24:183 (hot water).
- Dixon 2003 NZAGA reports (storage temperature, fruit age, ethylene, humidity) and Dixon 2005 (coating, pick-to-pack): SEEN - screen 1's seen list says only 'Dixon 2003/2005', applied to all of them conservatively. Dixon 2004 PE bags, Dixon 2004 Freshaway, Dixon 2007 and Dixon 2008 low-temperature limits stay unseen.
- Mena-Chacon et al. 2025 and Benitez et al. 2021 (screen 4 'blind-eligible' / screen 3 'new'): SEEN - both on the seen list (external_data_sources.md full text).
- Marques et al. 2011 rootstock WAC VII: kept SEEN per screen 1, although screen 2 says only the 'partly ripe' paper is on the seen lists (see unresolved).

## Uncertain identities

- Wills1998_lowEthylene: screen 1 lists authors 'Wills RBH, Kim GH'; Gwanpua 2018's reference list gives Wills & Gibbons for the same DOI (10.1080/10942919809524566). DOI taken as authority.
- EricksonYamashita1964 vs EricksonKikuta1964: screen 1 gave the humidity title to the Yamashita temperature paper. Corrected: CAS 48:92-95 = temperature (seen, holdout 1); CAS 48:90-91 = humidity (exposed).
- Vuthapanich1995_WAC3_location: screen 2 called it Hofman et al.; first author is Vuthapanich (lead L18).
- Cranfield_1826_8229 (possibly Landahl, seen) and Cranfield_1826_7672 (= Donetti 2011 thesis by title).
- Mathe2018_1MCPcolour vs Mathaba2016_1MCPcolour: grouped as one trial on author/design overlap; not confirmed.
- Mathaba2015_colour vs Nthai 2017: grouped as one trial on farm/season/design overlap; not confirmed.
- Lallu2003_prepack vs Yearsley2002_prepack (seen): near-identical titles and authors; grouped.
- Rodriguez2021_DYNA vs Escobar2019_InfTecnol: grouped as one Antioquia programme; not confirmed.
- Escobar2021 Horticulturae + Rodriguez 2021 Mendeley dataset: linked by the dataset's description.
- Ndirangu (JKUAT) vs Langat 2022 (seen): same journal, design and country; grouped.
- Kassim 2013 MSc vs Kassim & Workneh 2020 (seen): probable thesis/article pair; grouped.
- Correa 1993 Dialnet thesis and UPM 1994 02-034: grouped with the seen Correa 1992 UPM reports as one UPM programme (unconfirmed).
- SerranoGarcia2022 = screen 4's UGR_LaMayora_ontree_vs_coldstorage (matching design; merged).
- Arpaia2015 PBT = screen 3 'PBT2015_cold_before_after' = screen 4 'UCDavis_coldstorage_before_after_ripening' (same title; merged).
- PerezSotoValdez2004 = screen 3 'FSTI2004_Note' (same DOI; seen).
- Marquez2014_TemasAgrarios (folder says 2016) and Madera2023_Biotecnia (folder says 2022): year mismatches between folder names and citations.
- Lemmer2005_ripeprotocols: SAAGA 28 pages 14-17 (candidates.md) vs 18-23 (screen 2).
- Chirinos2022 may be the 'antioxidant thesis, 10/20/30 d at ~7 C, 85% RH' in screen 4's unidentified U. Chile cluster.
- VanRooyen2010_pointer: primary of Kruger 2016 not located; grade from the pointer only.
- Orphan folders (no screen record; identities inferred from folder names only): Kluge2012_armazenamentoHass, Kluge2014_MAPfrigoHass, Redalyc_169969274004, Redalyc_263153823006, UNAM_0657078, IFSULDEMINAS_3287, UFV2022_PVOH (4 kB file), Dialnet_7025171 (empty), Meir1992_WAC2_CA (has an extracted text.txt). All marked exposed and ungraded until the downloader confirms what was read.

## Unresolved items

- Screen 4 'UChile_theses_cluster_unidentified': a temperature-break thesis (tests at 20/25/30 d; perhaps Canessa, seen), a 2005 thesis (= Quezada 2005, seen) and an antioxidant thesis (perhaps Chirinos 2022). No row was made for the cluster itself; needs handle lookup.
- Zenodo 'book 99' titles state numeric results for unnamed primaries (dry-air ripening-time difference; ACC at 20 C). Any primary later matched to them is not blind. Lallu 2004 is already marked exposed for this reason.
- Exposure route not checked: `model/hass_blind_holdout2/extraction_A/nthai_text.txt` (the transcribed Nthai 2017 thesis) contains a literature review that may summarise ripening results of Mathaba, Kok, Blakey, Bower, Kruger and others. A search of it was refused by the permission classifier (it could have exposed unseen results), so it was not retried. The coordinator should decide whether sources cited there count as exposed.
- The seen Gwanpua 2018 introduction (read during this consolidation to check exposures) states results for Rivera 2017, Woolf 2005, Wills & Gibbons 1998, Hernandez 2016 and Ochoa-Ascencio 2009 (all marked exposed), and cites Arpaia 2015 and Hofman 2003 for disorders only (left unseen per deviation 3).
- Marques 2011: screen 1's seen table conflates the rootstock paper with 'How to store partially ripened Hass'. The rootstock paper was kept seen (screen rule: if a screen marks it seen). It is B, so this does not change eligibility.
- Bravo 1997 is excluded (main cultivar Gwen); a Hass comparison may exist. Recheck before final exclusion.
- Chaplin 1984 UNSW PhD (A?, cultivar unclear, open): not eligible until the cultivar is confirmed.
- López & Cajuste-Bontemps 1999 (chilling injury vs altitude) was quoted in another paper's introduction; not screened, no row made.
- Screen 3 gaps: Agrociencia, Agro Productividad, Cienc. Inv. Agr., Idesia, Rev. Colomb. Cienc. Hortic., Ciencia Rural, Food Sci. Technol. (Campinas), Colpos/Chapingo theses, IFAPA reports not searched directly. Screen 4 gaps: Lincoln/Auckland, Pretoria, Volcani, CSIRO, Plant & Food, KCI/CNKI, ALICIA. Screen 2: several NZAGA PDFs have unreadable font encodings (need OCR).
- Title-only or unscreened rows (blank grade) cannot enter the draw until graded from Methods.
- Meyer et al. 2017 JSFA was put in screen 1's seen table as 'group-seen?'; kept seen. It is B, so eligibility is unaffected.

## Local folder check

All 129 folders in `D:/hass_ripening_db_sources/` are referenced by at least one row.
Folders holding an HTML page or a tiny file instead of the paper (access not counted as downloaded): AV03005_harvesttemp, AV15010_report, CAS1975_ripestorage, OsunaGarcia2010_Fruits, UDCA2017_gelana, UES_termicos, UPM1994_noDestructivos, Biotecnia2013_termicos, UFV2022_PVOH. Empty folders: ACI2024_almidones, ActaAgricPec2016_biopol, AnalesCient2014_coberturas, Dialnet_7025171.

