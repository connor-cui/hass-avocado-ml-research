"""C020 pass 2: Su et al. 2015 BMC Plant Biol 15:114, Fig 8, Control curve.

Independent second pass (AI-written, Claude, 2026-12-13). Method: manual pixel picking on
zoomed crops (12x nearest-neighbour with a 5 px grid). The marker centres below were read by
eye from those crops; the script only calibrates the axes, converts the picks and draws the
overlay. Two line-segment fits are used as cross-checks, and one of them supplies the y of the
hidden 6 h marker (see PICKS).

Pixel convention: (column, row) array indices of the 897 x 786 image, origin top-left.
"""
import sys

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
MT = ROOT / "data" / "experimental" / "micro_tom"
FIG = MT / "source_figures" / "C020" / "Fig8_from_pdf_897x786.png"
OUT_CSV = MT / "digitised" / "C020_pass2.csv"
OUT_PNG = MT / "digitised" / "C020_pass2_overlay.png"

X_AXIS_ROW = 666  # darkest row of the x-axis line
Y_AXIS_COL = 129  # darkest column of the y-axis line

# Labelled ticks: (value, approximate pixel) found on the crops; refined below by centroid.
X_TICKS = [(0, 128.5), (50, 314.5), (100, 499.5), (150, 686.5), (200, 872.5)]
Y_TICKS = [(0, 665.5), (2, 594.5), (4, 523.5), (6, 453.5), (8, 380.5),
           (10, 309.5), (12, 239.5), (14, 166.5)]

# Manual picks of the filled black Control circles (diameter about 18 px).
# 6 h: hidden. All five treatment markers overlap at 6 h and the open markers cover the filled
#      circle. x = centre of the marker cluster; y = Control line segment (6 h -> 48 h) fitted
#      over x 172-291 and evaluated at that x. The cluster's own vertical centre (~536.5) would
#      give a value about 0.05 lower.
# 48 h: clear; dark pixels cols 299-314, rows 505-522.
# 96 h: top of the circle is overlapped by the PCIB star; read from the left/right/bottom edges
#      (cols 476-494, bottom row 312) and the 18 px diameter.
# 192 h: clear; edges cols 833-851, rows 371-390.
PICKS = [
    # nominal hours, x_px, y_px, status
    (6, 151.0, None, "hidden"),
    (48, 306.5, 513.3, "clear"),
    (96, 485.0, 303.3, "partly overlapped"),
    (192, 842.0, 380.5, "clear"),
]

# LSD (0.05) bars, one per time, shared by all treatments: (hours, col, top cap row, bottom cap row).
# Cap rows are the centres of the 2 px cap lines.
LSD_BARS = {48: (307, 192.5, 268.5), 96: (485.5, 181.5, 238.5), 192: (842, 306.5, 355.5)}

TOL = {"clear": 0.05, "partly overlapped": 0.10, "hidden": 0.15}

UNIT = "umol g-1 h-1"  # axis label: "Ethylene (µmoles.g-1.h-1)"


def darkness(img):
    return 255.0 - np.asarray(img.convert("L")).astype(float)


def refine_x_ticks(a):
    out = []
    for val, px in X_TICKS:
        lo, hi = int(px) - 3, int(px) + 4
        w = a[X_AXIS_ROW + 2:X_AXIS_ROW + 7, lo:hi].sum(0)
        out.append((val, float((np.arange(lo, hi) * w).sum() / w.sum())))
    return out


def refine_y_ticks(a):
    out = []
    for val, py in Y_TICKS:
        lo, hi = int(py) - 3, int(py) + 4
        w = a[lo:hi, Y_AXIS_COL - 7:Y_AXIS_COL - 2].sum(1)
        out.append((val, float((np.arange(lo, hi) * w).sum() / w.sum())))
    return out


def fit(ticks):
    v = np.array([t[0] for t in ticks], float)
    p = np.array([t[1] for t in ticks], float)
    slope, icpt = np.polyfit(p, v, 1)  # value = slope * px + icpt
    resid = v - (slope * p + icpt)
    return slope, icpt, resid


def line_y(a, x_from, x_to, p0, p1, half=4):
    """Fit the darkness centroid of a line segment that runs between points p0 and p1."""
    xs, ys = [], []
    for x in range(x_from, x_to):
        yexp = p0[1] + (p1[1] - p0[1]) * (x - p0[0]) / (p1[0] - p0[0])
        lo, hi = int(yexp - half), int(yexp + half + 1)
        col = a[lo:hi, x]
        if col.sum() < 200:
            continue
        xs.append(x)
        ys.append((np.arange(lo, hi) * col).sum() / col.sum())
    m, b = np.polyfit(xs, ys, 1)
    return m, b


def main():
    img = Image.open(FIG).convert("RGB")
    a = darkness(img)

    xt, yt = refine_x_ticks(a), refine_y_ticks(a)
    sx, ix, rx = fit(xt)
    sy, iy, ry = fit(yt)
    print("x ticks (h, px):", [(v, round(p, 2)) for v, p in xt])
    print(f"x: hours = {sx:.6f} * px + {ix:.4f}  ({1 / sx:.3f} px per h); residuals h:",
          np.round(rx, 3))
    print("y ticks (value, px):", [(v, round(p, 2)) for v, p in yt])
    print(f"y: value = {sy:.6f} * px + {iy:.4f}  ({-1 / sy:.3f} px per unit); residuals:",
          np.round(ry, 4))
    print("both axes linear: tick spacing is uniform (residuals above).")

    # Hidden 6 h point from the 6 -> 48 h Control line segment.
    m1, b1 = line_y(a, 172, 292, (160, 531), (298, 515))
    picks = []
    for h, x, y, status in PICKS:
        if y is None:
            y = m1 * x + b1
        picks.append((h, x, y, status))
    print(f"6-48 h segment at x=306.5: y={m1 * 306.5 + b1:.2f} (manual 48 h pick 513.3)")
    m2, b2 = line_y(a, 330, 470, (306.5, 513), (485, 303), half=5)
    print(f"48-96 h segment at x=485: y={m2 * 485 + b2:.2f} (manual 96 h pick 303.3)")
    m3, b3 = line_y(a, 510, 825, (485, 303), (842, 380.5))
    print(f"96-192 h segment at x=485: y={m3 * 485 + b3:.2f}; at x=842: y={m3 * 842 + b3:.2f}"
          " (manual picks 303.3, 380.5)")

    rows = []
    for h, x, y, status in picks:
        t_read = sx * x + ix
        val = sy * y + iy
        if h in LSD_BARS:
            _, top, bot = LSD_BARS[h]
            lsd = abs(sy) * (bot - top)
            err_type, err_val = "LSD_0.05 (one bar per time, shared by all treatments)", f"{lsd:.2f}"
        else:
            err_type, err_val = "none drawn at this time", ""
        note = (
            f"Pass 2, manual pixel picking on 12x crops. Marker: filled black circle (Control = "
            f"buffer-injected mock). Status: {status}. Digitised x reads {t_read:.1f} h; nominal "
            f"{h} h from Methods (6, 48, 96 h, some fruit to 8 d). "
        )
        if status == "hidden":
            note += ("All five markers overlap at 6 h; y taken from the Control 6-48 h line "
                     "segment at the cluster centre. ")
        if status == "partly overlapped":
            note += "PCIB star covers the top of the circle; centre from the other edges. "
        note += ("Weight basis (fresh or dry) not stated in the axis label, caption or Methods "
                 "text; axis says umoles; not converted (units unresolved). Caption: n = 3 "
                 "biological replicates, error bars are LSD at 0.05.")
        rows.append({
            "series_id": "C020",
            "doi": "10.1186/s12870-015-0495-4",
            "figure": "Fig 8",
            "curve_label": "Control (buffer only; filled black circle)",
            "time_value": h,
            "time_unit": "h",
            "time_origin": "treatment (buffer injection of fruit harvested at mature green)",
            "time_days": round(h / 24, 4),
            "value_original": round(val, 3),
            "unit_original": UNIT,
            "ethylene_uL_kg_h": "",
            "conversion": "none: weight basis not stated; mol-based axis left unconverted per task",
            "err_type": err_type,
            "err_value_original": err_val,
            "n_fruit": "3 biological replicates (fruit per replicate not stated in caption)",
            "storage_temp_C": 26,
            "temp_stated": "yes (Methods: culture room at 26 C after treatment)",
            "x_px": round(x, 1),
            "y_px": round(y, 1),
            "tolerance_original": TOL[status],
            "notes": note,
        })

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["time_value"], "h ->", r["value_original"], UNIT, "+/-", r["tolerance_original"],
              "| LSD", r["err_value_original"])

    # Overlay at 2x.
    s = 2
    ov = img.resize((img.width * s, img.height * s), Image.NEAREST)
    d = ImageDraw.Draw(ov)
    for _, p in xt:
        d.line([(p * s, (X_AXIS_ROW + 2) * s), (p * s, (X_AXIS_ROW + 14) * s)], fill=(0, 150, 255), width=2)
    for _, p in yt:
        d.line([((Y_AXIS_COL - 14) * s, p * s), ((Y_AXIS_COL - 2) * s, p * s)], fill=(0, 150, 255), width=2)
    for (h, x, y, status), r in zip(picks, rows):
        col = (255, 0, 0) if status == "clear" else (255, 140, 0)
        X, Y = x * s, y * s
        d.ellipse([X - 20, Y - 20, X + 20, Y + 20], outline=col, width=3)
        d.line([(X - 28, Y), (X + 28, Y)], fill=col, width=2)
        d.line([(X, Y - 28), (X, Y + 28)], fill=col, width=2)
        d.text((X + 24, Y + 18), f"{h} h: {r['value_original']:.2f} ({status})", fill=col)
    for h, (bx, top, bot) in LSD_BARS.items():
        d.line([(bx * s + 12, top * s), (bx * s + 12, bot * s)], fill=(0, 170, 0), width=3)
    d.text((20, 20), "C020 pass 2: red = clear pick, orange = hidden/overlapped, "
                     "blue = tick centroids, green = LSD bars read", fill=(255, 0, 0))
    ov.save(OUT_PNG)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
