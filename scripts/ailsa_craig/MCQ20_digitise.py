"""MCQ20: digitise McQuinn et al. (2020) Plant Biotechnol J 18:2210, Fig 7a and 7b, wild type AC++ bars.

Source: source_figures/MCQ20/PBI-18-2210-g003.jpg (PMC CDN blob = Figure 7; 709 x 994 px).
  (The PMC 'instance/.../bin/PBI-18-2210-g003.jpg' URL served Figure 3 instead; that file was
  discarded and the CDN copy, verified visually as Figure 7, used.)
Outputs: digitised/MCQ20.csv, digitised/MCQ20_overlay.png

Method:
  * y ticks (light grey, U.ticks_y cols 80-82, thr 225):
      7a: 18..0 by 2 -> rows 22.5 ... 373.5 (19.5 px/unit);  7b: 12..0 by 2 -> rows 470.0 ... 915.0 (37.1 px/unit).
  * 7a AC++ = black bars (first of each group). Bar top read in a column 4 px inside the bar's left edge
    (the black error line sits on the bar centre). Error bars are plain vertical lines (no caps) centred
    on the mean; SD = top of the line (walk up in the centre column) minus bar top.
  * 7b AC++ = first group: 3DPB mid-grey (~173) and 5DPB light grey (~239) bars; SD = half the length
    of the black line (whole line visible on the grey bars).
  * Axis label "Ethylene (nl/g/hr)"; the legend says "ng/g/hr" - axis taken as authoritative.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\MCQ20_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "MCQ20"
bgr, g = U.load(SID, "PBI-18-2210-g003.jpg")
ya = U.ticks_y(g, 80, 82, 10, 390, thr=225, frac=0.6)
yb = U.ticks_y(g, 80, 82, 440, 930, thr=225, frac=0.6)
assert len(ya) == 10 and len(yb) == 7, (ya, yb)
aa, ba, ra = U.fit(ya, list(range(18, -1, -2)))
ab, bb, rb = U.fit(yb, list(range(12, -1, -2)))
print("7a map %.5f*row+%.3f (res %.4f); 7b map %.5f*row+%.3f (res %.4f)" % (aa, ba, ra, ab, bb, rb))
dark = g < 80


def runs_in_row(mask_row, x0):
    cols = np.nonzero(mask_row)[0]
    if len(cols) == 0:
        return []
    blocks = np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1)
    return [(x0 + b_[0], x0 + b_[-1]) for b_ in blocks]


rows, P, Bs = [], [], []

# ---- Fig 7a: black AC++ bars; find black runs on a row just above the axis (row 370)
blk = [r for r in runs_in_row(dark[368, 86:700], 86) if r[1] - r[0] >= 20]
print("7a black bars at row 368:", blk)
assert len(blk) == 3, blk
DSa = "MCQ20-F7A-WT"
for (c0, c1), (st, d) in zip(blk, [("Breaker", 0), ("3DPB", 3), ("7DPB", 7)]):
    edge = c0 + 4
    top = U.fill_top(dark, edge, 370, 20)
    c = (c0 + c1) // 2
    # error line: dark pixels above the bar in the centre column (+/-3 px), contiguous
    wtop = top
    for r in range(top - 1, top - 120, -1):
        if dark[r, c - 3:c + 4].any():
            wtop = r
        else:
            break
    v = aa * top + ba
    sd = aa * wtop + ba - v
    print("7a %s: cols %d-%d top %d line top %d -> %.2f +/- %.2f" % (st, c0, c1, top, wtop, v, sd))
    P.append((c - 40, top, "%s %.2f" % (st, v)))
    Bs.append((c - 40, wtop, top))
    rows.append(dict(t=d, st=st, v=v, sd=sd, ds=DSa, fig="Fig 7a",
                     exp="AC++ control for ZDS-RNAi lines", n="n >= 3"))

# ---- Fig 7b: first group (AC++), mid-grey 3DPB and light-grey 5DPB bars
mid = (np.abs(g - 173) < 12)
light = (np.abs(g - 239) < 6)
DSb = "MCQ20-F7B-WT"
for mask, (st, d), xr in [(mid, ("3DPB", 3), (100, 165)), (light, ("5DPB", 5), (158, 215))]:
    rr = runs_in_row(mask[900, xr[0]:xr[1]], xr[0])
    c0, c1 = max(rr, key=lambda r: r[1] - r[0])
    top = U.fill_top(mask, c0 + 4, 905, 470)
    c = (c0 + c1) // 2
    col = np.nonzero(dark[470:915, c - 4:c + 5].any(axis=1))[0] + 470
    l0, l1 = col.min(), col.max()
    v = ab * top + bb
    vm = ab * (l0 + l1) / 2 + bb
    sd = abs(ab) * (l1 - l0) / 2
    print("7b %s: cols %d-%d top %d line %d-%d (mid %.2f) -> %.2f +/- %.2f" % (st, c0, c1, top, l0, l1, vm, v, sd))
    P.append((c - 40, top, "%s %.2f" % (st, v)))
    Bs.append((c - 40, l0, l1))
    rows.append(dict(t=d, st=st, v=v, sd=sd, ds=DSb, fig="Fig 7b",
                     exp="AC++ control for AtZDS.OE lines (separate harvest)", n="n > 5"))

out = []
for r in rows:
    out.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": r["t"], "Ethylene (µL/kg/h)": "%.2f" % r["v"], "Temp (°C)": "",
        "Std Dev": "%.2f" % r["sd"], "Reference": "McQuinn et al. (2020) — %s AC++" % r["fig"], "Image Available?": "No",
        "Time Origin": "Days post breaker (DPB) on the vine; Breaker = 0",
        "Experiment": "McQuinn 2020 | Ailsa Craig WT (AC++) | %s | glasshouse | %s" % (r["exp"], r["fig"]),
        "Notes": ("Stage: %s. AC++ = Ailsa Craig WT used as the transformation background (ZDS-RNAi and AtZDS.OE in AC). "
                  "Fruit harvested at breaker + n days (on-vine ripening). Legend reports 'ng/g/hr' but the axis reads "
                  "'nl/g/hr'; axis unit used. Error bars plotted as plain lines (no caps); error type not stated in the "
                  "legend (SE assumed?), %s. Assay details: see review." % (r["st"], r["n"])),
        "Dataset ID": r["ds"], "Measurement ID": U.mid(r["ds"], r["t"], "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1111/pbi.13377",
        "Figure": r["fig"], "Original value": "%.2f" % r["v"], "Original units": "nl/g/hr (axis); ng/g/hr (legend)",
        "Conversion": "x1 (axis unit nL g-1 h-1)", "Error type": "unstated bar type, %s" % r["n"], "n": r["n"],
        "Extraction method": "Manual pixel digitisation (bar-edge column + error-line extent)",
        "Extraction tolerance": "0.10" if r["fig"] == "Fig 7a" else "0.05",
        "Lab group": "Giovannoni lab, BTI / USDA-ARS Ithaca (McQuinn, Gapper, Giovannoni)",
        "Applicability": "Support: on-vine Br, Br+3, Br+7 (7a) / Br+3, Br+5 (7b)"})
print(U.write_csv(out, SID))
print(U.overlay([(bgr[0:930, 40:709], P, Bs, "Fig 7a/7b AC++ bars (red), error lines (green)")], SID,
                "MCQ20 McQuinn et al. 2020 Fig 7"))
