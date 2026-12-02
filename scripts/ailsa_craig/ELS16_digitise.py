"""Digitise El-Sharkawy I et al. (2016) BMC Plant Biol 16:56 (doi 10.1186/s12870-016-0746-z,
PMC4772300), Fig 4a: C2H4 production of wild-type Ailsa Craig fruit (filled circles, solid line)
at 8 on-vine stages EIM, IMG, MG, BR, OR, ER, R, RR (no day mapping given).  PslTIR1 (open circles,
dashed) not extracted.

Input : source_figures/ELS16/12870_2016_746_Fig4_HTML.jpg (472x440 grey, NCBI PMC CDN; the
        Springer full-size copy is the same 472x440 image)
Output: digitised/ELS16.csv, digitised/ELS16_overlay.png

Method:
  * Y: 5 major outward ticks (0-16 by 4) on the left axis (col 103), least squares
    (9.75 px per nl g-1 h-1).  X: 8 category ticks below the axis.
  * BR..RR: filled circle = component surviving a 5x5 opening of the dark mask (gray < 100)
    near each category tick (pass A); 4x4 opening (pass B).  Tolerance max(|A-B|, 1 px).
  * EIM, IMG, MG: the WT filled circle is hidden under the white-filled PslTIR1 open circle
    (only its lower rim peeks out at IMG/MG).  The value given is the open-circle centre read
    from pixel dumps (ring rows 166-172, 158-164, 142-148), with tolerance = half a marker
    (4 px = 0.41 units).  Flagged in Notes.
  * SE: whisker traced from the WT circle edge on the side away from the PslTIR1 marker.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa

SRC = AC / "source_figures/ELS16/12870_2016_746_Fig4_HTML.jpg"
im = load(SRC)
assert im.shape[:2] == (440, 472), im.shape
g = gray(im)
D = g < 120
yt = ticks(D, "y", 103, (10, 185), -1, (5, 7))
assert len(yt) == 5, yt
ky, cy, yres = linfit(yt, [16, 12, 8, 4, 0])
ppu = -1 / ky
xt = ticks(D, "x", 177, (106, 440), +1, (2, 4))
assert len(xt) == 8, xt
STAGES = ["EIM", "IMG", "MG", "BR", "OR", "ER", "R", "RR"]
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")
print("X ticks", xt)

B = g < 100
b5 = blobs(B, 5, 8, y_rng=(30, 174), x_rng=(108, 440))
b4 = blobs(B, 4, 8, y_rng=(30, 174), x_rng=(108, 440))
HIDDEN = {"EIM": 169.0, "IMG": 161.0, "MG": 145.0}
# which whisker arm is clear of the PslTIR1 series (open circle above -> use lower arm)
ARM = {"BR": +1, "OR": +1, "ER": +1, "R": -1, "RR": -1}
res = []
for st, x in zip(STAGES, xt):
    if st in HIDDEN:
        ya = yb = HIDDEN[st]
        xc = x
        tol = 4.0 / ppu
        se, cap = None, None
        note = ("WT filled circle hidden under the white-filled PslTIR1 open circle; value = open-circle centre "
                "(WT within half a marker). SE not readable (overlapping bars).")
    else:
        a = min([b for b in b5 if abs(b["cx"] - x) < 6], key=lambda b: abs(b["cx"] - x))
        bb = min([b for b in b4 if abs(b["cx"] - x) < 6], key=lambda b: abs(b["cx"] - x))
        ya, yb, xc = a["cy"], bb["cy"], a["cx"]
        tol = max(abs(ya - yb), 1.0) / ppu
        d = ARM[st]
        edge = int(round(ya + d * 4))
        cap, capped = trace_cap(g < 140, int(round(xc)), edge, d, half=1, max_gap=1, min_cap=5)
        se = abs(cap - ya) / ppu if (cap is not None and capped and abs(cap - ya) > 4.0) else None
        note = ("SE from the %s whisker (the other arm overlaps the PslTIR1 series)." % ("lower" if d > 0 else "upper")
                if se is not None else "SE not readable (whisker inside the symbol or overlapping).")
    v = ky * ya + cy
    res.append(dict(st=st, x=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy, se=se, cap=cap, tol=tol, note=note))
    print(f"  {st:4s} x={xc:.1f} A={v:.3f} B={ky*yb+cy:.3f} SE={fmt(se,3)} cap={cap} tol={tol:.3f}")

URL = "https://doi.org/10.1186/s12870-016-0746-z"
BASE = ("cv. Ailsa Craig WT (non-transformed; the PslTIR1 lines were made in AC). Growth: controlled conditions "
        "14 h/10 h, 300 umol m-2 s-1, 25/20 C, 80% RH. Fruit harvested ON THE VINE at early immature green (EIM), "
        "immature green (IMG), mature green (MG), breaker (BR), orange (OR), early red (ER), red (R) and red-ripe (RR) "
        "(destructive; DPA for each stage not given). Assay: 'quantified in 5 fruit/treatment/replicate with three "
        "independent biological replicates using gas chromatography' - jar volume, incubation time and temperature "
        "not stated. Error bars SE (per Fig 1 'other details'), n = 3 biological replicates of 5 fruit. Curve drawn "
        "as a smoothed spline through the means. Small, low-resolution figure (9.75 px per unit).")
rows = []
for r in res:
    did = "ELS16-F4A-WT"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "",
        "Ethylene (µL/kg/h)": f"{max(r['val'], 0):.2f}", "Temp (°C)": "", "Std Dev": fmt(r["se"]),
        "Reference": "El-Sharkawy et al. (2016) - Fig 4a WT",
        "Image Available?": "No", "Time Origin": "On-vine ripening stage (no day mapping)",
        "Experiment": "El-Sharkawy 2016 | Ailsa Craig WT | on-vine, harvested at each stage | growth 25/20 C, assay temp unstated | Fig 4a",
        "Notes": BASE + f" Stage: {r['st']}. Temp blank: growth 25/20 C, assay temperature unstated. " + r["note"],
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, r["st"], "WT"),
        "Image Match": "None", "Image QC": "No photos of WT stages", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 4a",
        "Original value": f"{r['val']:.3f}", "Original units": "C2H4 (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n = 3 biological replicates (5 fruit each)",
        "n": "3", "Colour metric": "", "Colour value": "",
        "Extraction method": ("Manual pixel digitisation (open-circle centre; WT marker hidden)" if r["st"] in HIDDEN
                              else "colour-mask centroid (opened dark mask) + whisker tracing"),
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Jayasankar / El-Sharkawy, Vineland Research Station - University of Guelph",
        "Applicability": ("Support (stage series, no day axis) - 8 on-vine stages EIM..RR, peak at ER (~9.6); "
                          "assay conditions unstated; EIM-MG values hidden under the transgenic marker"),
    })
write_csv(AC / "digitised/ELS16.csv", rows)

S = 3
X0, Y0 = 60, 5
crop = im[Y0:200, X0:440].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(92, py), P(100, py), (255, 0, 255), 2)
for px in xt:
    cv2.line(ov, P(px, 180), P(px, 186), (255, 0, 255), 2)
for r in res:
    col = (255, 0, 0) if r["st"] in HIDDEN else (0, 0, 255)
    cv2.drawMarker(ov, P(r["x"], r["ya"]), col, cv2.MARKER_CROSS, 14, 2)
    cv2.drawMarker(ov, P(r["x"], r["yb"]), (0, 170, 0), cv2.MARKER_TILTED_CROSS, 9, 1)
    if r["se"] is not None:
        cv2.line(ov, P(r["x"] + 5, r["ya"] - r["se"] * ppu), P(r["x"] + 5, r["ya"] + r["se"] * ppu), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x"] + 6, r["ya"] + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 1, cv2.LINE_AA)
cv2.putText(ov, "ELS16 Fig 4a WT: red = filled circle (A), blue = hidden (open-circle centre), green x = B, orange = SE",
            (5, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/ELS16_overlay.png"), ov)
print("wrote overlay")
