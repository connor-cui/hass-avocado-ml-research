# Analysis tables (duplicate-resolved), PROVISIONAL

AI-written (Claude). Built by `build_analysis_table.py`. Provisional until the student hand check is done.

## ripening_times

- primary rows: 1051; independent rows: 947; independent experiment groups: 70
- independent rows by seen_status: {'seen': 554, 'unseen': 288, 'exposed': 105}
- groups with more than one member present (canonical first):
  - DG_ARC_Kiepersol_2014_ripeningT: **Mathaba2015_colour** (3) + Nthai2017_UL_MSc (3)
  - DG_Donadon_UNESP: **Donadon2009_UNESP_thesis** (19) + Donadon2012_RBF (19)
  - DG_Kok_ULT_UKZN: **Kok2010_lowtemp** (20) + Kok2011_WAC7 (18), Kok2011_ultralow (18)
  - DG_ObandoParedes2015_Chao: **ObandoParedes2015_WAC8_biofilm** (10) + ObandoParedes2015_WAC8_CA (9)
  - DG_RosasFlores_etefon: **RosasFlores2020_ActaAgron** (3) + RosasFlores2021_TrendsHortic (3)
  - DG_Xavier2024: **Xavier2024_photodataset** (9) + Xavier2024_deepLearning (6)
  - DGx_Dixon_fruitage: **Dixon2004_fruitage** (30) + Dixon2003_fruitage (28)

## firmness_curves

- primary rows: 2352; independent rows: 2071; independent experiment groups: 63
- independent rows by seen_status: {'exposed': 825, 'unseen': 784, 'seen': 462}
- groups with more than one member present (canonical first):
  - DG_ARC_Kiepersol_2014_ripeningT: **Mathaba2015_colour** (144) + Nthai2017_UL_MSc (72)
  - DG_ARC_girdling_2016: **Sibuyi2018_UL_MSc** (66) + Mathaba2017_colour (52)
  - DG_Cabia_1MCP_UNESP: **Cabia2013_EnergAgric** (28) + Cabia2013_UNESP_thesis (28)
  - DG_Faubion_CA_California: **Arpaia1990_CAS_CA** (32) + Faubion1992_WAC2_CA (29)
  - DG_Irradiation_Hass_Brazil: **Irradiacao_UNESP2011** (50) + Irradiacao_RITP2010 (25)
  - DG_ObandoParedes2015_Chao: **ObandoParedes2015_WAC8_CA** (24) + ObandoParedes2015_WAC8_biofilm (24)
  - DG_RosasFlores_etefon: **RosasFlores2020_ActaAgron** (16) + RosasFlores2021_TrendsHortic (16)
  - DG_Russo_Vieites_MAP: **Russo_EnergAgric_643** (30) + Russo2012_UNESP_thesis (5), Vieites2014_RBF_MAP (30)

Known within-source duplicate not resolved here: UL2022_sucrose_calcium chapter 4 control may repeat the chapter 3 control (reader A flag). Check by hand before counting it twice.

Conservative groupings to revisit by hand: the two ObandoParedes2015 papers may use different fruit lots (Mar Verde Apr 2015 vs Frusol Jun 2014, reader B), so the screening group may be authors only. Irradiacao_UNESP2011 (canonical for firmness) has Tabela 14 digit-identical to Tabela 5 (reader A), so its experiment II firmness is unreliable.
