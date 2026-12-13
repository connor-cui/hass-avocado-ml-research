"""C035 pass 2: Front Plant Sci 2018 (10.3389/fpls.2018.01370), Fig 3A top subplot (ethylene emission), WT bars.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Method: manual pixel picking on 8x nearest-neighbour zoomed crops, refined to sub-pixel with the printed grey
values of the picked rows (no colour mask). Pass 1 files were not opened.

Picking procedure (integer pixel indices of the Frontiers webp, 2500 x 2462; panel A top subplot is the top-left):
- Curve identity: WT is the black bar, left of each WT/hp2 pair (legend 'WT' black, 'hp2' light grey). The
  left half of the subplot is 'Dark', the right half 'Light'; six stages each: MG, Bk, Bk1, Bk3, Bk6, Bk12.
- Y axis (linear, labelled 0.0-0.8 every 0.2, minor ticks at the odd tenths): major tick centres are the
  darkness-weighted rows of the outward tick marks in columns 143-146 (axis line is columns 150-152). Minor
  ticks (columns 154-156, inside) are a check only. X axis is categorical; bar centre columns are recorded.
- Bar top: black fill with a black outline. Outer top edge = deep bar row + 0.5 minus the summed coverage of
  the rows above it, read in columns 2-9 px inside each bar edge (clear of the error-bar stem and cap). The
  value sits at the outline centre, so half the outline width (0.55 px, measured on the grey hp2 bar outlines)
  is added to the outer edge.
- Error bars (SE, caption): only the upper cap shows; the lower half is hidden in the black bar. Cap centre =
  coverage-weighted row inside a hand-picked row window, cap columns 2-3 px either side of the stem, coverage
  taken relative to the bar-edge columns on the same row (so a cap touching the bar top is still separated).
  SE = value row minus cap row.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C035_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = Path(r"D:\Connor's_Drive\Codex_Editing_downloads\micro-tom\C035\fpls-09-01370-g003_frontiers.webp")
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C035_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C035_pass2_overlay.png"

# (value nmol g-1 DW h-1, approximate tick row); centres are refined from the image
MAJOR_TICKS = [(0.8, 131), (0.6, 207), (0.4, 284), (0.2, 360), (0.0, 436)]
MINOR_TICKS = [(0.9, 94), (0.7, 169), (0.5, 246), (0.3, 322), (0.1, 398)]

OUTLINE_HALF_PX = 0.55

# curve, stage, bar left col, bar right col, deep bar row (fully black), cap row window (None = no cap seen)
PICKS = [
    ("WT dark", "MG", 164, 193, 417, None),
    ("WT dark", "Bk", 248, 277, 178, (148, 151)),
    ("WT dark", "Bk1", 332, 361, 130, (120, 123)),
    ("WT dark", "Bk3", 416, 446, 234, (229, 231)),
    ("WT dark", "Bk6", 500, 530, 337, (330, 333)),
    ("WT dark", "Bk12", 585, 614, 393, (387, 390)),
    ("WT light", "MG", 679, 709, 412, (407, 409)),
    ("WT light", "Bk", 765, 795, 313, (305, 308)),
    ("WT light", "Bk1", 851, 881, 264, (257, 260)),
    ("WT light", "Bk3", 937, 967, 277, (270, 273)),
    ("WT light", "Bk6", 1023, 1053, 346, (337, 340)),
    ("WT light", "Bk12", 1109, 1139, 401, (396, 398)),
]


def tick_centre(grey, approx, cols):
    rows = np.arange(approx - 5, approx + 6)
    dark = 255 - grey[rows][:, cols].mean(axis=1)
    dark[dark < 8] = 0
    return float((dark * rows).sum() / dark.sum())


def fit(ticks):
    v = np.array([t[0] for t in ticks])
    p = np.array([t[1] for t in ticks])
    b, a = np.polyfit(v, p, 1)  # pixel = a + b * value
    return a, b, p - (a + b * v)


def edge_columns(left, right):
    return list(range(left + 2, left + 10)) + list(range(right - 9, right - 1))


def bar_top_edge(grey, left, right, deep_row):
    cols = edge_columns(left, right)
    rows = np.arange(deep_row - 5, deep_row + 1)
    cover = np.clip((255 - grey[rows][:, cols].mean(axis=1)) / 255, 0, 1)
    cover[cover < 0.03] = 0
    return deep_row + 0.5 - cover.sum()


def cap_centre(grey, left, right, window):
    mid = (left + right) // 2
    cap_cols = [mid - 3, mid - 2, mid + 2, mid + 3]
    rows = np.arange(window[0], window[1] + 1)
    edge = grey[rows][:, edge_columns(left, right)].mean(axis=1)
    cap = grey[rows][:, cap_cols].mean(axis=1)
    cover = np.clip((edge - cap) / 255, 0, 1)
    cover[cover < 0.03] = 0
    return float((cover * rows).sum() / cover.sum()), float(cover.sum())


def main():
    img = cv2.imread(str(FIG))
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(float)

    major = [(v, tick_centre(grey, r, [143, 144, 145, 146])) for v, r in MAJOR_TICKS]
    minor = [(v, tick_centre(grey, r, [154, 155, 156])) for v, r in MINOR_TICKS]
    ay, by, ry = fit(major)
    to_val = lambda py: (py - ay) / by
    print("major ticks (value, row):", [(v, round(p, 2)) for v, p in major])
    print(f"y: pixel = {ay:.3f} + ({by:.3f}) * value; tick residuals px {np.round(ry, 3)}")
    minor_err = [to_val(p) - v for v, p in minor]
    print("minor-tick check, read minus labelled:", np.round(minor_err, 4))
    tol = 1.0 / abs(by)

    rows = []
    marks = []
    for curve, stage, left, right, deep, window in PICKS:
        outer = bar_top_edge(grey, left, right, deep)
        py = outer + OUTLINE_HALF_PX
        px = (left + right) / 2
        val = to_val(py)
        if window is None:
            cap_row, se, cap_note = None, None, ("no upper cap visible above the bar top; SE smaller than about "
                                                 "half the outline (< ~0.002); err left blank")
        else:
            cap_row, cap_px = cap_centre(grey, left, right, window)
            se = (py - cap_row) / abs(by)
            cap_note = f"upper cap row {cap_row:.2f} (line coverage {cap_px:.2f} px); lower cap hidden in black bar"
        marks.append((px, py, cap_row))
        rows.append(dict(
            series_id="C035", doi="10.3389/fpls.2018.01370", figure="Fig 3A (top subplot, ethylene emission)",
            curve_label=curve, stage=stage,
            time_value=stage, time_unit="stage", time_origin="harvest at mature green (about 30 dpa)",
            time_days=2.0 if stage == "MG" else "",
            value_original=round(val, 5),
            unit_original="nmol g-1 DW h-1 (axis 'Ethylene emission (nmol g-1 DW h-1)')",
            ethylene_uL_kg_h="",
            conversion=("not converted: dry-weight basis; fresh-weight rate in uL kg-1 h-1 would need the fruit "
                        "dry-matter fraction (x24.47 L/mol would give nL g-1 DW h-1 only)"),
            err_type="SE (caption: means +/- SE of at least three biological replicates)",
            err_value_original="" if se is None else round(se, 5),
            n_fruit="",
            storage_temp_C=25.0, temp_stated="yes: growth chamber 25 +/- 1 C (Methods, Light Treatments)",
            x_px=px, y_px=round(py, 2), tolerance_original=round(tol, 4),
            notes=(f"pass 2 manual pick on 8x crop; black WT bar, left of pair; {curve.split()[1]} half of the "
                   f"subplot; bar top outer edge row {outer:.2f} + {OUTLINE_HALF_PX} px outline half width; "
                   f"{cap_note}; stage axis, time_days only for MG (2 d after start of treatment per Fig 1 "
                   f"caption); held in vessels continuously flushed with ethylene-free air, enclosed in a "
                   f"sealed tube for 1 h to sample (typically 4 fruits)"),
        ))
        print(f"{curve:9s} {stage:5s} col {px:7.1f} row {py:7.2f} value {val:.4f}"
              + ("" if se is None else f"  SE {se:.4f}"))
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    x0, y0, x1, y1 = 100, 40, 1190, 470
    z = 1.5
    crop = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
    P = lambda x, y: (int(round((x - x0 + 0.5) * z)), int(round((y - y0 + 0.5) * z)))
    for v, p in major:
        cv2.line(crop, P(128, p), P(142, p), (255, 0, 255), 2)
    for px, py, cap_row in marks:
        cv2.line(crop, P(px - 20, py), P(px + 20, py), (0, 0, 255), 1)
        cv2.circle(crop, P(px, py), 5, (0, 0, 255), 1)
        if cap_row is not None:
            cv2.line(crop, P(px + 6, cap_row), P(px + 24, cap_row), (0, 200, 0), 1)
    crop = cv2.copyMakeBorder(crop, 0, 26, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(crop, "C035 pass 2: red = WT bar tops (dark, light), green = upper SE caps, magenta = y ticks",
                (8, crop.shape[0] - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
