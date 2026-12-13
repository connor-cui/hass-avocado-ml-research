"""C035 pass 1: wild-type (black) bars, Fig 3A ethylene emission of 10.3389/fpls.2018.01370.

Pass-1 method (DIGITISATION_SPEC.md): dark-pixel column mask for the black WT bar fill, grey-level
profiles for bar tops, error-bar whiskers and caps, and y-axis tick marks. Both WT groups are recorded
(dark-ripened and light-ripened); hp2 (light grey bars) is skipped. AI-written (Claude), 2026-12-13.

Run: python -I scripts/micro_tom/C035_pass1.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = Path(r"D:\Connor's_Drive\Codex_Editing_downloads\micro-tom\C035\fpls-09-01370-g003_frontiers.webp")
OUT_CSV = ROOT / "data" / "experimental" / "micro_tom" / "digitised" / "C035_pass1.csv"
OUT_PNG = ROOT / "data" / "experimental" / "micro_tom" / "digitised" / "C035_pass1_overlay.png"

# Top subplot of panel A (ethylene emission) in the 2500 x 2462 px Frontiers image, inside the frame.
X0, X1, Y0, Y1 = 153, 1181, 61, 440
MAJOR_LABELS = [0.8, 0.6, 0.4, 0.2]  # labelled major ticks above the x axis, top to bottom
STAGES = ["MG", "Bk", "Bk1", "Bk3", "Bk6", "Bk12"]
GROUPS = ["Dark", "Light"]
AFTER_BK = {"Bk": 0, "Bk1": 1, "Bk3": 3, "Bk6": 6, "Bk12": 12}
MOL_VOL = 24.47  # L/mol at 25 C, 1 atm (protocol section 7)


def runs(flags, offset):
    out, start = [], None
    for i, f in enumerate(flags):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((offset + start, offset + i - 1))
            start = None
    if start is not None:
        out.append((offset + start, offset + len(flags) - 1))
    return out


def centroid(profile, lo, hi):
    w = profile[lo:hi + 1]
    return lo + float((np.arange(len(w)) * w).sum() / w.sum())


def crossing(prof, k):
    """Sub-pixel row where a top-down grey profile passes 50 % between white and black, above row k."""
    a, b = prof[k - 1], prof[k]
    return k - 1 + (a - 127.5) / (a - b) if a != b else float(k)


def main():
    img = cv2.imread(str(FIG))
    if img is None:
        sys.exit(f"cannot read {FIG}")
    grey = img.astype(float).mean(axis=2)
    if (img.max(axis=2).astype(int) - img.min(axis=2)).max() > 120:
        print("warning: colour present in panel; mask assumes greyscale")

    # x axis: the frame's bottom edge (3 px line), centre row = value 0
    rows_dark = (grey[Y0:Y1 + 5, X0:X1] < 100).sum(axis=1)
    axis_rows = [Y0 + i for i in np.flatnonzero(rows_dark > 0.9 * (X1 - X0))]
    axis_row = float(np.mean(axis_rows))
    # major ticks protrude 10 px left of the frame (cols 140-149); minor ticks are shorter and fainter
    tick_prof = (255 - grey[:, 140:150]).mean(axis=1)
    major = []
    for lo, hi in runs(tick_prof[Y0:int(axis_rows[0]) - 2] > 95, Y0):
        major.append(centroid(tick_prof, lo - 1, hi + 1))
    if len(major) != len(MAJOR_LABELS):
        sys.exit(f"expected {len(MAJOR_LABELS)} major ticks, found {major}")
    tick_rows = major + [axis_row]
    tick_vals = MAJOR_LABELS + [0.0]
    slope, intercept = np.polyfit(tick_rows, tick_vals, 1)
    resid = np.array(tick_vals) - (slope * np.array(tick_rows) + intercept)
    print(f"x axis rows {axis_rows} -> zero at {axis_row:.2f}")
    print("ticks (row -> label):", [(round(r, 2), v) for r, v in zip(tick_rows, tick_vals)])
    print(f"tick spacing px {np.round(np.diff(tick_rows), 2)} (equal spacing -> linear axis)")
    print(f"value = {slope:.6f} * row + {intercept:.4f}; 1 px = {abs(slope):.5f} nmol/g DW/h; "
          f"max |residual| = {np.abs(resid).max():.5f}")
    minor = [centroid(tick_prof, lo - 1, hi + 1)
             for lo, hi in runs(tick_prof[Y0:int(axis_rows[0]) - 2] > 45, Y0)]
    minor = [m for m in minor if min(abs(m - t) for t in tick_rows) > 10]
    print("minor tick check (row -> fitted value):", [(round(m, 1), round(slope * m + intercept, 4)) for m in minor])

    def val(row):
        return slope * row + intercept

    # black WT bars: column runs that are black in a band just above the axis
    base = grey[int(axis_rows[0]) - 10:int(axis_rows[0]) - 3, X0:X1].mean(axis=0)
    bars = [(lo, hi) for lo, hi in runs(base < 80, X0) if hi - lo >= 15]
    print("black bar column runs:", bars)
    if len(bars) != len(STAGES) * len(GROUPS):
        sys.exit(f"expected 12 black bars, found {len(bars)}")

    # bar outline stroke: integrated darkness of the top outline of the light-grey hp2 bars,
    # read left of the bar centre (away from the whisker); fill ~197 below, white above
    strokes = []
    bottom = int(axis_rows[0]) - 5
    for lo, hi in runs((base > 150) & (base < 230), X0):
        if hi - lo < 10:
            continue
        prof = grey[:, lo + 3:lo + 9].mean(axis=1)
        fill = float(np.median(prof[bottom - 4:bottom + 1]))
        y = bottom
        while 150 < prof[y - 1] < 240:
            y -= 1
        darkest = y - 1
        while prof[darkest - 1] < prof[darkest]:
            darkest -= 1
        thick = sum((255 - prof[r]) / 255 for r in range(darkest - 2, darkest))
        thick += sum((fill - prof[r]) / fill for r in range(darkest, y))
        strokes.append(round(float(thick), 2))
    stroke = float(np.median(strokes))
    print(f"hp2 outline stroke thickness (px): {strokes} -> median {stroke}")

    overlay = img[Y0 - 25:Y1 + 40, X0 - 80:X1 + 15].copy()
    oy, ox = Y0 - 25, X0 - 80
    rows = []
    for n, (lo, hi) in enumerate(bars):
        group, stage = GROUPS[n // 6], STAGES[n % 6]
        xc = (lo + hi) / 2.0
        far = [c for c in range(lo + 3, hi - 2) if abs(c - xc) > 8]
        cap_cols = [c for c in range(lo + 3, hi - 2) if 2.5 < abs(c - xc) <= 4.5]
        prof = grey[:, far].mean(axis=1)
        k = int(axis_rows[0]) - 5
        while prof[k - 1] < 127.5:
            k -= 1
        edge = crossing(prof, k)  # outer edge of the top outline
        bar_row = edge + stroke / 2.0

        # Error bars are thin grey lines. Cap darkness = cap columns darker than the far bar columns;
        # trace the whisker up from the bar edge and stop at a 2-row white gap (letters sit higher).
        capd = prof - grey[:, cap_cols].mean(axis=1)
        cc = sorted({int(np.floor(xc)), int(np.ceil(xc))})
        y, top_dark, gap = int(np.ceil(edge)), None, 0
        while y > Y0:
            y -= 1
            if grey[y, cc].min() < 215 or capd[y] > 30:
                top_dark, gap = y, 0
            else:
                gap += 1
                if gap >= 2:
                    break
        cap_row = None
        if top_dark is not None:
            lo_c = top_dark
            while capd[lo_c + 1] > 30 and lo_c + 1 < edge:
                lo_c += 1
            w = np.clip(capd[top_dark - 1:lo_c + 2], 0, None)
            if capd[top_dark:lo_c + 1].max() > 30:
                cap_row = top_dark - 1 + float((np.arange(len(w)) * w).sum() / w.sum())
                cap_dark = int((grey[int(round(cap_row)), int(xc) - 10:int(xc) + 12] < 200).sum())
        v = val(bar_row)
        se = val(cap_row) - v if cap_row is not None else None
        if se is None:
            err_note = (f"no whisker or cap visible above the bar top: SE bar hidden by the outline "
                        f"(SE < ~1 px = {abs(slope):.4f})")
        elif cap_row > edge - 1.5:
            err_note = (f"SE = cap centre minus bar top; cap touches the bar outline (cap {cap_dark} px wide), "
                        "so SE is sub-pixel and rough")
        else:
            err_note = f"SE = cap centre minus bar top (cap {cap_dark} px wide)"
        print(f"{group:5s} {stage:4s}: cols {lo}-{hi} edge={edge:.2f} bar_row={bar_row:.2f} value={v:.4f}; "
              f"cap_row={'-' if cap_row is None else round(cap_row, 2)} SE={'-' if se is None else round(se, 4)}")
        rows.append(dict(group=group, stage=stage, x=xc, bar_row=bar_row, v=v, se=se, err_note=err_note))

        X, Yb = int(round(xc - ox)), int(round(bar_row - oy))
        cv2.line(overlay, (X - 20, Yb), (X + 20, Yb), (0, 0, 255), 2)
        cv2.circle(overlay, (X, Yb), 6, (0, 0, 255), 2)
        if cap_row is not None:
            Yc = int(round(cap_row - oy))
            cv2.line(overlay, (X - 12, Yc), (X + 12, Yc), (0, 170, 0), 2)
        cv2.putText(overlay, f"{v:.3f}", (X - 26, Yb - 30 if n % 2 else Yb - 48),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
    for tr in tick_rows:
        Y = int(round(tr - oy))
        cv2.line(overlay, (140 - ox - 6, Y), (160 - ox, Y), (255, 0, 255), 2)
    overlay = cv2.resize(overlay, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(OUT_PNG), overlay)

    tol = round(1.5 * abs(slope), 4)
    header = ["series_id", "doi", "figure", "curve_label", "time_value", "time_unit", "time_origin", "time_days",
              "value_original", "unit_original", "ethylene_uL_kg_h", "conversion", "err_type",
              "err_value_original", "n_fruit", "storage_temp_C", "temp_stated", "x_px", "y_px",
              "tolerance_original", "notes"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(header)
        for r in rows:
            if r["stage"] == "MG":
                origin = "harvest at mature green (~30 dpa); MG sampled 2 days after harvest (Methods)"
                days = 2
            else:
                origin = (f"breaker + {AFTER_BK[r['stage']]} d (Methods); days from harvest to breaker not "
                          "given and differ between light and dark")
                days = ""
            wr.writerow([
                "C035", "10.3389/fpls.2018.01370", "Fig 3A (ethylene emission, top subplot)",
                f"WT {r['group'].lower()}-ripened (black bar, left of each pair; '{r['group']}' half of the panel)",
                r["stage"], "stage", origin, days,
                round(r["v"], 4), "nmol g-1 DW h-1", "",
                f"not converted: dry-weight basis. Mol to volume would be x {MOL_VOL} (nL per nmol at 25 C, 1 atm): "
                f"{r['v'] * MOL_VOL:.2f} nL g-1 DW h-1 = uL kg-1 DW h-1",
                "SE", "" if r["se"] is None else round(r["se"], 4),
                ">=20 (4 biological samples of >=5 fruits; ethylene on intact fruit, typically 4 per tube)",
                25, "yes (Methods: growth chamber 25 +/- 1 C)", round(r["x"], 1), round(r["bar_row"], 2), tol,
                "bar chart, stage axis (descriptive only); value = centre of bar top outline (outer edge + "
                f"half stroke); {r['err_note']}; lower whisker hidden inside the black bar; "
                f"continuous {'darkness' if r['group'] == 'Dark' else 'white light ~50 umol m-2 s-1'}; "
                "fruit in 0.5-L vessels flushed with ethylene-free air, sealed 1 h for sampling",
            ])
    print(f"wrote {OUT_CSV} and {OUT_PNG}; tolerance +/-{tol} nmol/g DW/h (1.5 px)")


if __name__ == "__main__":
    main()
