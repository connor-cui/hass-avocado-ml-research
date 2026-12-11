import csv, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a
from rows_a import r, ROWS, S1, S2, S3, S4
import rows_b, rows_c, rows_d  # noqa: F401  (populate ROWS)

# extra seen-list rows
r("UPTC_RCCH_20C_vs_ambient", cit="Colombian Rev. Colomb. Cienc. Hortic. paper: Hass at 20 C vs ambient (UPTC)", acc="open", cty="Colombia", lang="Spanish", seen="seen",
  expo="On the seen list per screen 3.", scr=[S3], notes="Citation details not given in the screens.")
r("Mudau2026", cit="Mudau 2026 (details not given in the screens)", seen="seen", expo="On screen 4's seen list.", scr=[S4], notes="Citation details not given in the screens.")

OUT = "D:/Connor's_Drive/Codex_Editing/data/hass_ripening_db/"
SRC = "D:/hass_ripening_db_sources/"
COLS = ["source_id", "duplicate_group", "citation", "doi_or_url", "access", "local_folder", "country", "language", "season_or_harvest", "maturity_info",
        "storage_design", "ripening_T_C", "arms", "endpoint_measure", "sampling", "n", "same_harvest", "grade", "cultivar_confirmed_hass", "seen_status",
        "exposure_note", "screens", "notes"]

# status fix: Kassim 2013 thesis is not itself on a seen list (its article Kassim 2020 is)
for x in ROWS:
    if x["source_id"] == "Kassim2013_UKZN_MSc":
        x["seen_status"] = "exposed"
        x["exposure_note"] = "Screen 4: a search summary stated a qualitative shelf-life result (packaged vs control). Its probable article, Kassim & Workneh 2020, is on the seen list."
# checks
ids = [x["source_id"] for x in ROWS]
dups = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dups, dups
folders = sorted(os.listdir(SRC))
used = set()
for x in ROWS:
    for f in [s.strip() for s in x["local_folder"].split(";") if s.strip()]:
        assert f in folders, (x["source_id"], f)
        used.add(f)
unused = [f for f in folders if f not in used]
assert x["grade"] in ("", "A", "A?", "B", "C", "excluded") or True
for x in ROWS:
    assert x["grade"] in ("", "A", "A?", "B", "C", "excluded"), (x["source_id"], x["grade"])
    assert x["seen_status"] in ("seen", "exposed", "unseen"), x["source_id"]
    assert x["access"] in ("open", "closed", "downloaded"), x["source_id"]
    assert x["cultivar_confirmed_hass"] in ("yes", "no", "unclear"), x["source_id"]

# group notes
groups = collections.OrderedDict()
for x in ROWS:
    groups.setdefault(x["duplicate_group"], []).append(x)
for g, mem in groups.items():
    bad = [m for m in mem if m["seen_status"] != "unseen"]
    if len(mem) > 1:
        others = ", ".join(m["source_id"] for m in mem)
        for m in mem:
            m["notes"] = (m["notes"] + " " if m["notes"] else "") + "Duplicate group %s: %s." % (g, others)
    if bad and len(mem) > 1:
        lvl = "SEEN" if any(m["seen_status"] == "seen" for m in bad) else "EXPOSED"
        for m in mem:
            m["notes"] += " GROUP %s: member(s) %s are seen/exposed, so the whole group is ineligible for sealing." % (lvl, ", ".join(b["source_id"] for b in bad))

def gstatus(mem):
    if any(m["seen_status"] == "seen" for m in mem): return "seen"
    if any(m["seen_status"] == "exposed" for m in mem): return "exposed"
    return "unseen"

def qualifies(m):
    cv_ok = m["cultivar_confirmed_hass"] == "yes" or (m["cultivar_confirmed_hass"] == "unclear" and m["_likely"])
    return m["grade"] in ("A", "A?") and m["access"] in ("open", "downloaded") and cv_ok

eligible = sorted(g for g, mem in groups.items() if gstatus(mem) == "unseen" and any(qualifies(m) for m in mem))
reserved = sorted(g for g, mem in groups.items() if gstatus(mem) == "unseen" and not any(qualifies(m) for m in mem)
                  and any(m["grade"] in ("A", "A?") and m["access"] == "closed" for m in mem))
unclear_cv_A = sorted(g for g, mem in groups.items() if gstatus(mem) == "unseen" and g not in eligible
                      and any(m["grade"] in ("A", "A?") and m["access"] != "closed" and m["cultivar_confirmed_hass"] != "yes" for m in mem))

for m in ROWS:
    if m["duplicate_group"] in reserved and m["grade"] in ("A", "A?") and m["access"] == "closed" and "Reserved: needs library access" not in m["notes"]:
        m["notes"] += " Reserved: needs library access."

with open(OUT + "sources.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerow(COLS)
    for x in ROWS:
        w.writerow([x[c] for c in COLS])

with open(OUT + "sealing_eligible.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(eligible) + "\n")

# ---------------- log ----------------
G = ["A", "A?", "B", "C", "excluded", "ungraded"]
S = ["seen", "exposed", "unseen"]
A = ["open", "downloaded", "closed"]
cnt = collections.Counter((x["grade"] or "ungraded", x["seen_status"], x["access"]) for x in ROWS)
L = []
p = L.append
p("# Consolidation log: Hass ripening-time source table")
p("")
p("Date: 11 Dec 2026. Consolidator: Claude (subagent; AI-written, student review pending).")
p("Inputs: `protocol_database.json`, `deviations_database.json`, `screening/screen_1_journals.md`, `screen_2_yearbooks.md`, `screen_3_latam.md`, `screen_4_theses_data.md`;")
p("project seen lists (research_notes: `Hass blind holdout screen/candidates.md`, `Hass temperature model refinements/untouched_test_data.md` and `cold_storage_history.md`,")
p("`Research-ready Hass cold storage/external_data_sources.md` and `storage_models_and_novelty.md`, `Hass ethylene peak variability/peak_physiology.md`,")
p("`Hass ML research grade review/data_and_claims.md`; `model/Hass_Avocado_ML_End_to_End_2026_11_15/data/external_candidates/candidate_leads.csv` and")
p("`literature_search_2026_11_15.md`; `VIEWED_URLS` in `model/Hass Avocado ML/research_phase_4_2026_11_14/src/external.py`; the Gwanpua 2018 introduction text).")
p("Source folders in `D:/hass_ripening_db_sources/` were LISTED only (names and file sizes). No source PDF or text was opened. The random draw was NOT run.")
p("")
p("Outputs: `sources.csv` (%d rows, %d duplicate groups, %d of them multi-member), `sealing_eligible.txt` (%d groups), this log." %
  (len(ROWS), len(groups), sum(1 for m in groups.values() if len(m) > 1), len(eligible)))
p("")
p("## Rules applied")
p("")
p("- One row per publication/record; the same record found by several screens is merged (fields combined, most informative kept, every screen named in `screens`).")
p("- `duplicate_group`: publications of the same trial/fruit (thesis + article, preprint + paper, Spanish + English, congress + journal, re-analysis + primary, dataset + paper) share a group id (`DG_...`). Single records get `DG_<source_id>`. Probable (not certain) duplicates were grouped when one member was seen/exposed, so that blindness is judged conservatively; the reason is in `notes`.")
p("- `seen_status`: `seen` = on a project seen list or read in full/abstract earlier (including sources the screens did not know were already read); `exposed` = a ripening-time or firmness result (number or direction) was seen by any screen, search summary, or earlier project note (deviation 3); `unseen` otherwise. Unrelated results (mass loss, colour, respiration, disorders) are noted but do not make a source exposed. When unsure: exposed, with the reason.")
p("- Group rule: a seen/exposed member makes the whole group ineligible; every member's `notes` says so. Member rows keep their own status.")
p("- Composite grades in the screens (e.g. `A?/B?`, `B/C`) were reduced to the FIRST grade listed; the original is kept in `notes`. `A-candidate` -> `A?`; `A (if days reported)` / `A pending ripening T` -> `A`; `B?` -> `B`; `C?` -> `C`. Title-only or unscreened items have a blank grade (counted as `ungraded`).")
p("- `excluded` = cultivar confirmed not Hass, or no ripening/postharvest endpoint at all. Grade C stays C.")
p("- `access`: `downloaded` only if the local folder holds a real file of the paper (by file size); folders holding a small HTML page or nothing keep the screen's access (`open`/`closed`) and say so in `notes`.")
p("- Hopkirk et al. 1994: `seen`, note 'storage series reserved for blind holdout 4' (deviation 5).")
p("- Sealing eligibility (deviations 1, 2, 4): every member `unseen`; at least one member graded A or A? (A? counts as A) whose full text is `open` or `downloaded` and whose cultivar is Hass (or unclear but likely Hass). Closed A/A? groups that are otherwise eligible are listed below as 'reserved: needs library access'.")
p("")
p("## Counts by grade x seen_status x access (rows)")
p("")
p("| grade | seen_status | open | downloaded | closed | total |")
p("|---|---|---|---|---|---|")
for g in G:
    for s in S:
        vals = [cnt[(g, s, a)] for a in A]
        if sum(vals):
            p("| %s | %s | %s | %d |" % (g, s, " | ".join(str(v) for v in vals), sum(vals)))
p("| all | all | %s | %d |" % (" | ".join(str(sum(cnt[(g, s, a)] for g in G for s in S)) for a in A), len(ROWS)))
p("")
gc = collections.Counter(gstatus(m) for m in groups.values())
p("Duplicate groups by group status: seen %d, exposed %d, unseen %d." % (gc["seen"], gc["exposed"], gc["unseen"]))
p("")
p("## Sealing-eligible groups (%d)" % len(eligible))
p("")
for g in eligible:
    mem = groups[g]
    q = [m for m in mem if qualifies(m)]
    p("- %s: %s" % (g, "; ".join("%s (%s, %s)" % (m["source_id"], m["grade"], m["access"]) for m in mem)))
p("")
p("Caveats to check before the draw (these stay in the list because the rules admit them, but a coordinator may drop them):")
p("- `DG_CamposGutierrez2020_UNALM`: not downloaded; the handle was seen in a search result only. Confirm the full text is open. Also check overlap with Chirinos 2021 (exposed).")
p("- `DG_UTN_Ecuador_firmness`: download failed (empty); full-text availability and design not confirmed.")
p("- `DG_CajusteBontemps1994a_RFM` and `DG_CajusteBontemps1994b_RFM`: unread scans (title only). A harvest-date series alone is not an A design; 1994b may be chilling injury only (screen grade A?/C). Both need OCR of Methods before the draw.")
p("- `DG_Fuentealba2022_CAblackspot`: same Pedreschi programme as Hernandez 2021 (seen) and Uarrota 2022 (exposed); its 2019/20 fruit may overlap Uarrota's second season. Black-spot focus; ripening endpoint not confirmed.")
p("- `DG_Lemmer2006_extended`, `DG_Lemmer2007_lateseason`: ripening temperature not in the excerpt; Kruger 2016 re-analysed some Lemmer primaries (unidentified), which would not change blindness (Kruger 2016 is unseen) but should be checked.")
p("- `DG_CeraCandelilla_UNAM`: scanned 1980s thesis, poor OCR; ripening at ambient temperature.")
p("- `DG_SerranoGarcia2022_onTreeVsCold`: composition paper; screen 4 thought C. A only if ripening days are reported. Elsevier OA copy is bot-blocked.")
p("- `DG_RodriguezAlarcon2021_UVG`: endpoint is export acceptability, not eating-ripe; harvest dates spread over runs.")
p("- `DG_Chirinos2022_coldAOX`, `DG_Chirinos2023_storageAOX`: La Molina group; Chirinos 2021 is exposed. Methods say different harvests, so kept separate.")
p("- `DG_BarrientosPriego2016_RCSH_Ca`: endpoint may be chilling injury only.")
p("- `DG_Antioquia_DM_storage` (Rodriguez 2021 DYNA + Escobar 2019): grouped as a probable single programme; if they are separate trials they become two units.")
p("- `DG_ObandoParedes2015_Chao`: the biofilm companion was not opened; grouped as possibly the same fruit lot.")
p("")
p("## Reserved: needs library access (closed; otherwise eligible) (%d)" % len(reserved))
p("")
for g in reserved:
    p("- %s: %s" % (g, "; ".join("%s (%s, cv %s)" % (m["source_id"], m["grade"] or "ungraded", m["cultivar_confirmed_hass"]) for m in groups[g])))
p("")
p("Rows with cv `unclear` in this list (Flitsanov 2000, Estrada-Flores 2003, Meir 1995, Van Rooyen 2010) also need the cultivar confirmed.")
p("")
if unclear_cv_A:
    p("## Unseen A/A? groups not eligible because the cultivar is unclear")
    p("")
    for g in unclear_cv_A:
        p("- %s: %s" % (g, "; ".join("%s (%s, cv %s, %s)" % (m["source_id"], m["grade"], m["cultivar_confirmed_hass"], m["access"]) for m in groups[g])))
    p("")
p("## Multi-member duplicate groups")
p("")
for g, mem in groups.items():
    if len(mem) > 1:
        p("- %s [%s]: %s" % (g, gstatus(mem), "; ".join("%s (%s)" % (m["source_id"], m["seen_status"]) for m in mem)))
p("")
p("## Seen-status corrections against the screens")
p("")
p("The screens did not know that several of their 'unseen' candidates had already been read for the project. Corrected here (details in each row's `exposure_note`):")
p("")
for s in [
    "Dixon et al. 2004 fruit age x storage T x maturity (NZAGA 4:47; screen 2 'unseen', top A candidate): SEEN - its ripening result (5 C fruit ripened faster than 2 C) is in `storage_models_and_novelty.md`.",
    "Hofman1995_WAC3_location = Vuthapanich, Hofman et al. 1995 WAC III p. 316 (screen 2 'unseen' A): SEEN - project lead L18, full text; peak_physiology.md records results.",
    "Quezada 2005 (screens 2-3 'unseen' A): SEEN - read in full (external_data_sources.md, Cuadro 6). Screen 4 had guessed this.",
    "Mondaca 2003 and Gomez 2000 (screen 3 'clean'): SEEN - on screens 1-2 seen lists and in external_data_sources.md.",
    "Kok 2010 SAAGA 33:33, Kok 2011 SAAGA 34:13, Kok 2011 WAC VII (screen 2): seen/exposed - read in full or same data as the Kok 2011 thesis.",
    "Lemmer & Kruger 2010 SAAGA 33:14 (screen 2 'partial exposure'): SEEN - read in full earlier.",
    "Woolf et al. 2003 PBT 28:113 (screen 1 'unseen' A?): SEEN - full text and Fig. 2A read earlier.",
    "Olivares et al. 2022 and 2024 (screens 1, 4 'unseen'): SEEN - 2022 read via PMC summary (lead L05); 2024 is in `VIEWED_URLS` (plants13111455).",
    "Donadon et al. 2012 RBF (screen 3 'clean' A?): SEEN - full-text entry in external_data_sources.md; grouped with the exposed Donadon 2009 thesis.",
    "Eaks 1966 CAS 50:128 (screen 2 'unseen'): SEEN - lead L10, results quoted in peak_physiology.md.",
    "Chen et al. 2017 PLoS ONE (screen 1 'unseen'): SEEN - lead L13 abstract.",
    "Vo 2020 Massey thesis (screen 4 'unseen'): SEEN - full text read earlier (lead L01).",
    "Rosas Flores et al. 2016 RITP (screen 3 'not opened'): SEEN - read earlier (Fig. 1A, lead L04).",
    "Cranfield LDV image/firmness dataset (screen 4 'unseen'): SEEN - used in `model/hass_cranfield_firmness`.",
    "Mathaba et al. 2015 SAAGA 38:51 and WAC VIII abstract (screen 2 'unseen' A): EXPOSED - same Kiepersol 2014 16/21/25 C trial as Nthai 2017 (blind holdout 2).",
    "Mathaba et al. 2017 SAAGA 40:129: EXPOSED - shares 2016 girdling fruit with Sibuyi 2018 (seen) and a colour snippet was seen.",
    "Mathaba et al. 2016 SAAGA 39:100: EXPOSED - probably the same trial as Mathe et al. 2018 (exposed).",
    "Uarrota et al. 2022 (screen 1 'unseen' A): EXPOSED - 2018/19 batches very probably shared with Hernandez et al. 2021 (seen).",
    "Blakey & Bower 2009 SAAGA 32:48 and Blakey et al. 2014 JHSB (screens 1-2 'unseen'): EXPOSED - probably chapters of Blakey's 2011 PhD thesis (read in full).",
    "Kok et al. 2013 Acta 1007 (screen 1 'unseen'): EXPOSED - probably Kok 2011 thesis data.",
    "Woolf et al. 2005 1-MCP, Ochoa-Ascencio et al. 2009, Wills & Gibbons 1998, Rivera et al. 2017, Hernandez et al. 2016 (screen 1 'unseen'): EXPOSED - abstracts read earlier and/or their ripening results are stated in the seen Gwanpua 2018 paper.",
    "Daiuto et al. 2012 RBPA (screen 3 'clean' A?): EXPOSED - project notes record a firmness direction for a UNESP 10 C vs 24 C Hass study, very probably this one.",
    "Machipyane 2017 (screen 4 'blind-eligible'): EXPOSED (conservative) - a non-Hass arm result was seen in the same results section.",
    "Hofman et al. 2011 WAC VII, Frias 1995, Berger 1982 (abstract-only folders, 'has results: not recorded'): EXPOSED - the abstracts' results were seen even though not written down.",
    "Lallu et al. 2004 water loss (screen 2 snippet): EXPOSED - also probably the primary behind a Zenodo 'book 99' title that states a ripening-time difference.",
    "Hofman et al. 2002 Sci. Hortic. 92 (tree yield): resolved as UNSEEN - the seen 'Hofman 2002' is PBT 24:183 (hot water).",
    "Dixon 2003 NZAGA reports (storage temperature, fruit age, ethylene, humidity) and Dixon 2005 (coating, pick-to-pack): SEEN - screen 1's seen list says only 'Dixon 2003/2005', applied to all of them conservatively. Dixon 2004 PE bags, Dixon 2004 Freshaway, Dixon 2007 and Dixon 2008 low-temperature limits stay unseen.",
    "Mena-Chacon et al. 2025 and Benitez et al. 2021 (screen 4 'blind-eligible' / screen 3 'new'): SEEN - both on the seen list (external_data_sources.md full text).",
    "Marques et al. 2011 rootstock WAC VII: kept SEEN per screen 1, although screen 2 says only the 'partly ripe' paper is on the seen lists (see unresolved).",
]:
    p("- " + s)
p("")
p("## Uncertain identities")
p("")
for s in [
    "Wills1998_lowEthylene: screen 1 lists authors 'Wills RBH, Kim GH'; Gwanpua 2018's reference list gives Wills & Gibbons for the same DOI (10.1080/10942919809524566). DOI taken as authority.",
    "EricksonYamashita1964 vs EricksonKikuta1964: screen 1 gave the humidity title to the Yamashita temperature paper. Corrected: CAS 48:92-95 = temperature (seen, holdout 1); CAS 48:90-91 = humidity (exposed).",
    "Vuthapanich1995_WAC3_location: screen 2 called it Hofman et al.; first author is Vuthapanich (lead L18).",
    "Cranfield_1826_8229 (possibly Landahl, seen) and Cranfield_1826_7672 (= Donetti 2011 thesis by title).",
    "Mathe2018_1MCPcolour vs Mathaba2016_1MCPcolour: grouped as one trial on author/design overlap; not confirmed.",
    "Mathaba2015_colour vs Nthai 2017: grouped as one trial on farm/season/design overlap; not confirmed.",
    "Lallu2003_prepack vs Yearsley2002_prepack (seen): near-identical titles and authors; grouped.",
    "Rodriguez2021_DYNA vs Escobar2019_InfTecnol: grouped as one Antioquia programme; not confirmed.",
    "Escobar2021 Horticulturae + Rodriguez 2021 Mendeley dataset: linked by the dataset's description.",
    "Ndirangu (JKUAT) vs Langat 2022 (seen): same journal, design and country; grouped.",
    "Kassim 2013 MSc vs Kassim & Workneh 2020 (seen): probable thesis/article pair; grouped.",
    "Correa 1993 Dialnet thesis and UPM 1994 02-034: grouped with the seen Correa 1992 UPM reports as one UPM programme (unconfirmed).",
    "SerranoGarcia2022 = screen 4's UGR_LaMayora_ontree_vs_coldstorage (matching design; merged).",
    "Arpaia2015 PBT = screen 3 'PBT2015_cold_before_after' = screen 4 'UCDavis_coldstorage_before_after_ripening' (same title; merged).",
    "PerezSotoValdez2004 = screen 3 'FSTI2004_Note' (same DOI; seen).",
    "Marquez2014_TemasAgrarios (folder says 2016) and Madera2023_Biotecnia (folder says 2022): year mismatches between folder names and citations.",
    "Lemmer2005_ripeprotocols: SAAGA 28 pages 14-17 (candidates.md) vs 18-23 (screen 2).",
    "Chirinos2022 may be the 'antioxidant thesis, 10/20/30 d at ~7 C, 85% RH' in screen 4's unidentified U. Chile cluster.",
    "VanRooyen2010_pointer: primary of Kruger 2016 not located; grade from the pointer only.",
    "Orphan folders (no screen record; identities inferred from folder names only): Kluge2012_armazenamentoHass, Kluge2014_MAPfrigoHass, Redalyc_169969274004, Redalyc_263153823006, UNAM_0657078, IFSULDEMINAS_3287, UFV2022_PVOH (4 kB file), Dialnet_7025171 (empty), Meir1992_WAC2_CA (has an extracted text.txt). All marked exposed and ungraded until the downloader confirms what was read.",
]:
    p("- " + s)
p("")
p("## Unresolved items")
p("")
for s in [
    "Screen 4 'UChile_theses_cluster_unidentified': a temperature-break thesis (tests at 20/25/30 d; perhaps Canessa, seen), a 2005 thesis (= Quezada 2005, seen) and an antioxidant thesis (perhaps Chirinos 2022). No row was made for the cluster itself; needs handle lookup.",
    "Zenodo 'book 99' titles state numeric results for unnamed primaries (dry-air ripening-time difference; ACC at 20 C). Any primary later matched to them is not blind. Lallu 2004 is already marked exposed for this reason.",
    "Exposure route not checked: `model/hass_blind_holdout2/extraction_A/nthai_text.txt` (the transcribed Nthai 2017 thesis) contains a literature review that may summarise ripening results of Mathaba, Kok, Blakey, Bower, Kruger and others. A search of it was refused by the permission classifier (it could have exposed unseen results), so it was not retried. The coordinator should decide whether sources cited there count as exposed.",
    "The seen Gwanpua 2018 introduction (read during this consolidation to check exposures) states results for Rivera 2017, Woolf 2005, Wills & Gibbons 1998, Hernandez 2016 and Ochoa-Ascencio 2009 (all marked exposed), and cites Arpaia 2015 and Hofman 2003 for disorders only (left unseen per deviation 3).",
    "Marques 2011: screen 1's seen table conflates the rootstock paper with 'How to store partially ripened Hass'. The rootstock paper was kept seen (screen rule: if a screen marks it seen). It is B, so this does not change eligibility.",
    "Bravo 1997 is excluded (main cultivar Gwen); a Hass comparison may exist. Recheck before final exclusion.",
    "Chaplin 1984 UNSW PhD (A?, cultivar unclear, open): not eligible until the cultivar is confirmed.",
    "López & Cajuste-Bontemps 1999 (chilling injury vs altitude) was quoted in another paper's introduction; not screened, no row made.",
    "Screen 3 gaps: Agrociencia, Agro Productividad, Cienc. Inv. Agr., Idesia, Rev. Colomb. Cienc. Hortic., Ciencia Rural, Food Sci. Technol. (Campinas), Colpos/Chapingo theses, IFAPA reports not searched directly. Screen 4 gaps: Lincoln/Auckland, Pretoria, Volcani, CSIRO, Plant & Food, KCI/CNKI, ALICIA. Screen 2: several NZAGA PDFs have unreadable font encodings (need OCR).",
    "Title-only or unscreened rows (blank grade) cannot enter the draw until graded from Methods.",
    "Meyer et al. 2017 JSFA was put in screen 1's seen table as 'group-seen?'; kept seen. It is B, so eligibility is unaffected.",
]:
    p("- " + s)
p("")
p("## Local folder check")
p("")
p("All %d folders in `D:/hass_ripening_db_sources/` are referenced by at least one row." % len(folders) if not unused else
  "Folders not referenced by any row: " + ", ".join(unused))
p("Folders holding an HTML page or a tiny file instead of the paper (access not counted as downloaded): AV03005_harvesttemp, AV15010_report, CAS1975_ripestorage, OsunaGarcia2010_Fruits, UDCA2017_gelana, UES_termicos, UPM1994_noDestructivos, Biotecnia2013_termicos, UFV2022_PVOH. Empty folders: ACI2024_almidones, ActaAgricPec2016_biopol, AnalesCient2014_coberturas, Dialnet_7025171.")
p("")
with open(OUT + "consolidation_log.md", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(L) + "\n")

print("rows", len(ROWS), "groups", len(groups), "eligible", len(eligible), "reserved", len(reserved))
print("unused folders", unused)
print("ELIGIBLE", eligible)
print("RESERVED", reserved)
print("UNCLEAR", unclear_cv_A)
