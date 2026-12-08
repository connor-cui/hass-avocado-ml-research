"""Digitiser B: transcribe ripening % (Nthai 2017, Tables 4.1/4.2) and compute days to 50% ripe.
Values typed from text_B.txt (pypdf text layer of the Word-generated PDF; tables are text, not images)."""
import json, sys
DAYS = [0, 2, 4, 6, 8]
# Table 4.2 (2015). None = '*' (experiment terminated)
T42 = {
 "early": {"25": [0.00, 0.00, 67.00, None, None],
           "21": [0.00, 7.00, 50.00, 100.00, None],
           "16": [0.00, 0.00, 3.00, 13.33, 83.33]},
 "mid":   {"25": [0.00, 37.33, 97.00, None, None],
           "21": [0.00, 3.33, 77.00, 100.00, None],
           "16": [0.00, 0.00, 33.00, 70.00, 100.00]},
 "late":  {"25": [0.00, 0.00, 70.00, None, None],
           "21": [0.00, 0.00, 7.00, 53.00, None],
           "16": [0.00, 0.00, 33.00, 70.00, 100.00]},
}
# Table 4.1 (2014) as printed: every ripening % entry identical to Table 4.2 (checked by diff in log)
T41 = json.loads(json.dumps(T42))

def d50(pts):
    pts = [(d, p) for d, p in pts if p is not None]
    for (d0, p0), (d1, p1) in zip(pts, pts[1:]):
        if p0 >= 50: return float(d0)
        if p1 >= 50: return round(d0 + (d1 - d0) * (50 - p0) / (p1 - p0), 4)
    if pts and pts[-1][1] >= 50: return float(pts[-1][0])
    return f">{pts[-1][0]}"

out = {"batches": {}, "as_printed_2014": {}, "points": {}}
for season, tab in (("2015", T42), ("2014", T41)):
    for h, temps in tab.items():
        b = f"{season}_{h}"
        res = {}
        for T, vals in temps.items():
            pts = [[d, v] for d, v in zip(DAYS, vals) if v is not None]
            out["points"][f"{b}|{T}"] = pts
            res[T] = d50(pts)
        if season == "2015": out["batches"][b] = res
        else: out["as_printed_2014"][b] = res
json.dump(out, sys.stdout, indent=1)
