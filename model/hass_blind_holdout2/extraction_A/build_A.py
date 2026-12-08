"""Digitiser A: transcribe Nthai (2017) Tables 4.1/4.2 ripening % and compute days to 50% ripe."""
import json
# Transcribed from pypdf text layer, pdf pages 26 (Table 4.1, 2014) and 27 (Table 4.2, 2015).
# day -> ripening % (mean of 30 fruit); 25C terminated after day 4, 21C after day 6 ('*').
TABLE = {
 "early": {"25": [(0,0.00),(2,0.00),(4,67.00)],
           "21": [(0,0.00),(2,7.00),(4,50.00),(6,100.00)],
           "16": [(0,0.00),(2,0.00),(4,3.00),(6,13.33),(8,83.33)]},
 "mid":   {"25": [(0,0.00),(2,37.33),(4,97.00)],
           "21": [(0,0.00),(2,3.33),(4,77.00),(6,100.00)],
           "16": [(0,0.00),(2,0.00),(4,33.00),(6,70.00),(8,100.00)]},
 "late":  {"25": [(0,0.00),(2,0.00),(4,70.00)],
           "21": [(0,0.00),(2,0.00),(4,7.00),(6,53.00)],
           "16": [(0,0.00),(2,0.00),(4,33.00),(6,70.00),(8,100.00)]},
}
SEASON_TABLES = {"2014": TABLE, "2015": TABLE}  # Tables 4.1 and 4.2 are printed identically

def t50(pts):
    for (d0,p0),(d1,p1) in zip(pts, pts[1:]):
        if p0 >= 50: return float(d0)
        if p1 >= 50: return round(d0 + (d1-d0)*(50-p0)/(p1-p0), 3)
    return float(pts[0][0]) if pts[0][1] >= 50 else f">{pts[-1][0]}"

batches, points = {}, {}
for s, tab in SEASON_TABLES.items():
    for h, temps in tab.items():
        key = f"{s}_{h}"; batches[key] = {}
        for T, pts in temps.items():
            batches[key][T] = t50(pts)
            points[f"{key}|{T}"] = [[d,p] for d,p in pts]
out = {
 "source_objects": "Nthai ZM (2017) MSc dissertation, Univ. Limpopo, hdl:10386/3955. Table 4.1 (2014 season, pdf page 26, printed p.15) and Table 4.2 (2015 season, pdf page 27, printed p.16), column 'Ripening %' (mean of 30 fruit +/- SE). Methods 3.3.3 (pdf p.21): Ripening % = fully ripe fruit / fruit evaluated x 100, ripe = 25 Sinclair units.",
 "method": "Direct transcription of tabulated ripening % from the PDF text layer (pypdf 7.2.0; tables are text, not images, so no pixel digitisation was needed). Days to 50% ripe = first sampled day with ripening % >= 50, else linear interpolation between the bracketing sampled days (days 0,2,4,6,8). 25 C rows end at day 4 and 21 C rows at day 6 ('*Experiment was terminated'); every series reached 50% before termination, so no '>L' values.",
 "batches": batches,
 "ripening_percent_points": points,
 "flags": {
   "season_tables_identical": True,
   "consequence": "2014 and 2015 values are not independent: Table 4.1 and Table 4.2 body rows are character-for-character identical (only the C* P-value footnote differs: 0.809 vs 0.815). Treat as at most 3 distinct harvest batches, not 6.",
   "which_season_is_genuine": "Unresolved. Results text for 2015 firmness (25.00 early / 18.06 late at 25 C day 4) matches the shared table; 2014 text values (firmness 14.76 mid/21 C day 6, 27.06 late/16 C day 8; hue 111.85 late/25 C day 4) do NOT appear in it, suggesting the shared table is 2015 and Table 4.1 is a copy error. But 2015 ripening-% text says early-harvest 16 C reached 100% at day 8 while the table shows 83.33, whereas the 2014 ripening-% text (mid-harvest 21/16 C 100% at day 6/8) matches. Appendix 11 vs 12 ANOVA sums of squares for ripening % differ (e.g. ripening days SS 124881.4 vs 141592.8), so the true 2014 and 2015 data were different."
 },
 "notes": "All 18 cells filled from the printed tables; 2014_* and 2015_* are identical by construction of the source. Early 21 C hits exactly 50.00% at day 4 (value 4.0, no interpolation). Firmness column is labelled '(N)' but values (ripe ~21-25) match the Sinclair-unit scale described in Methods; firmness was not used because ripening % is reported. Day-0 = removal from 28 d at 5.5 C. Discussion (pdf p.33) states fruit were fully ripe within 4, 6 and 8 days at 25, 21 and 16 C irrespective of season/harvest."
}
json.dump(out, open("extracted_A.json","w"), indent=1)
for k,v in batches.items(): print(k, v)
