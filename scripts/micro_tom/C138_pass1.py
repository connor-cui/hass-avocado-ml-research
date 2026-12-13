"""C138 pass 1: mock (distilled-water injected) WT bars, Fig 2D of 10.1093/hr/uhad275.

Pass-1 method (DIGITISATION_SPEC.md): colour mask for the MOCK bar fill, dark-pixel
profiles for the bar outline, error-bar caps and y-axis ticks. AI-written (Claude), 2026-12-13.

Run: python -I scripts/micro_tom/C138_pass1.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
BASE = ROOT / "data" / "experimental" / "micro_tom"
FIG = BASE / "source_figures" / "C138" / "uhad275f2.jpg"
OUT_CSV = BASE / "digitised" / "C138_pass1.csv"
OUT_PNG = BASE / "digitised" / "C138_pass1_overlay.png"

# Panel D region in the PMC image (666 x 337 px), plot area only (legend excluded: x < 182).
X0, X1, Y0, Y1 = 40, 182, 215, 335
TICK_LABELS = [10, 8, 6, 4, 2, 0]  # y-axis labels, top to bottom (read from the figure)
CATEGORIES = [7, 10, 14]  # x-axis labels "7 DPI", "10 DPI", "14 DPI" (categorical axis)


def dark_centroid(profile, idx, half=2):
    lo, hi = max(0, idx - half), min(len(profile), idx + half + 1)
    w = profile[lo:hi]
    return float((np.arange(lo, hi) * w).sum() / w.sum())


def parabolic_min(prof, k):
    """Sub-pixel position of a minimum at row k of a {row: grey} profile."""
    a, b, c = prof[k - 1], prof[k], prof[k + 1]
    den = a - 2 * b + c
    return k + (0.5 * (a - c) / den if den > 0 else 0.0)


def main():
    img = cv2.imread(str(FIG))
    if img is None:
        sys.exit(f"cannot read {FIG}")
    bgr = img.astype(int)
    grey = bgr.mean(axis=2)
    roi = grey[Y0:Y1, X0:X1]

    # y axis = the column with most dark pixels; x axis = the row with most dark pixels
    axis_x = X0 + int(np.argmax((roi < 100).sum(axis=0)))
    axis_y = Y0 + int(np.argmax((roi < 100).sum(axis=1)))

    # tick marks: darkness in the 3 columns just left of the axis line
    tick_prof = (255 - grey[Y0:Y1, axis_x - 3:axis_x]).mean(axis=1)
    peaks = [i for i in range(1, len(tick_prof) - 1)
             if tick_prof[i] > 80 and tick_prof[i] >= tick_prof[i - 1] and tick_prof[i] >= tick_prof[i + 1]]
    merged = []
    for p in peaks:
        if merged and p - merged[-1] <= 2:
            if tick_prof[p] > tick_prof[merged[-1]]:
                merged[-1] = p
            continue
        merged.append(p)
    tick_rows = [Y0 + dark_centroid(tick_prof, p) for p in merged]
    if len(tick_rows) != len(TICK_LABELS):
        sys.exit(f"expected {len(TICK_LABELS)} ticks, found {tick_rows}")
    slope, intercept = np.polyfit(tick_rows, TICK_LABELS, 1)
    resid = np.array(TICK_LABELS) - (slope * np.array(tick_rows) + intercept)
    spacing = np.diff(tick_rows)
    print(f"y axis column {axis_x}, x axis row {axis_y}")
    print("ticks (row -> label):", [(round(r, 2), v) for r, v in zip(tick_rows, TICK_LABELS)])
    print(f"tick spacing px {np.round(spacing, 2)} (equal spacing -> linear axis)")
    print(f"value = {slope:.5f} * row + {intercept:.4f}; 1 px = {abs(slope):.4f} nL/g/h; "
          f"max |residual| = {np.abs(resid).max():.4f}")

    def val(row):
        return slope * row + intercept

    # MOCK fill colour (legend swatch ~ BGR 250,141,143): blue-violet, distinct from lighter PAC
    b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
    mask = ((b > 190) & (g < 175) & (r < 175) & (b - g > 50)).astype(np.uint8)
    mask[:Y0] = 0
    mask[Y1:] = 0
    mask[:, :X0] = 0
    mask[:, X1:] = 0
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=4)
    bars = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 15 and stats[i, cv2.CC_STAT_HEIGHT] >= 4]
    bars.sort(key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    print("mask components (left, top, w, h, area):",
          [tuple(int(v) for v in stats[i, :5]) for i in bars])
    if len(bars) != len(CATEGORIES):
        sys.exit(f"expected {len(CATEGORIES)} MOCK bars, found {len(bars)}")

    rows = []
    overlay = cv2.resize(img, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    for day, i in zip(CATEGORIES, bars):
        left, top, w, h = (int(v) for v in stats[i, :4])
        xc = left + (w - 1) / 2.0
        fill_grey = float(np.median(grey[lab == i]))
        # Chroma blur (JPEG 4:2:0) weakens the colour near the bar top, so the mask only gives the
        # columns and a seed row deep in the fill; the top outline is found in grey values.
        edge_cols = [left, left + w - 1]
        seed = top + h // 2
        y = seed
        while y > Y0 and grey[y - 1, edge_cols].mean() < 235:
            y -= 1
        run_top = y  # first non-white row of the bar column (outline blur)
        prof = {yy: grey[yy, edge_cols].mean() for yy in range(run_top - 1, run_top + 5)}
        k = min(range(run_top, run_top + 4), key=lambda yy: prof[yy])
        bar_row = parabolic_min(prof, k)
        # whisker: dark run in the centre columns, from the outline upward
        cc = [int(np.floor(xc)), int(np.ceil(xc))]
        cap_cols = list(range(int(np.floor(xc)) - 1, int(np.ceil(xc)) + 2))
        y = int(round(bar_row))
        top_dark = y
        gap = 0
        while y > Y0:
            y -= 1
            if grey[y, cc].min() < 160:
                top_dark = y
                gap = 0
            else:
                gap += 1
                if gap >= 2:
                    break
        capp = {yy: grey[yy, cap_cols].mean() for yy in range(top_dark - 1, top_dark + 4)}
        cap_row = parabolic_min(capp, min(range(top_dark, top_dark + 3), key=lambda yy: capp[yy]))
        cap_width = int((grey[int(round(cap_row)), int(xc) - 4:int(xc) + 6] < 170).sum())
        # lower whisker inside the bar: centre columns darker than the fill by > 40 grey levels
        y = int(round(bar_row)) + 1
        last = None
        while y < axis_y - 1 and grey[y, cc].min() < fill_grey - 40:
            last = y
            y += 1
        if last is not None and last - 2 > bar_row:
            lowp = {yy: grey[yy, cap_cols].mean() for yy in range(last - 3, last + 2)}
            low_row = parabolic_min(lowp, min(range(last - 2, last + 1), key=lambda yy: lowp[yy]))
        else:
            low_row = None
        low_dark = low_row
        v = val(bar_row)
        err_up = val(cap_row) - v
        err_low = v - val(low_dark) if low_dark is not None else float("nan")
        print(f"{day} DPI: x={xc:.1f} run_top={run_top} bar_row={bar_row:.2f} value={v:.3f}; "
              f"cap_row={cap_row:.2f} (width {cap_width}px) upper SD={err_up:.3f}; "
              f"lower cap row={low_dark if low_dark is None else round(low_dark, 2)} -> lower SD~{err_low:.3f}; fill grey {fill_grey:.0f}")
        rows.append(dict(day=day, x=xc, bar_row=bar_row, v=v, cap_row=cap_row, err=err_up, err_low=err_low))
        X, Yb, Yc = int(round((xc + 0.5) * 4)), int(round((bar_row + 0.5) * 4)), int(round((cap_row + 0.5) * 4))
        cv2.circle(overlay, (X, Yb), 7, (0, 0, 255), 2)
        cv2.line(overlay, (X - 10, Yc), (X + 10, Yc), (0, 160, 0), 2)
        cv2.putText(overlay, f"{v:.2f}", (X - 22, Yb + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    for tr, lv in zip(tick_rows, TICK_LABELS):
        Y = int(round((tr + 0.5) * 4))
        cv2.line(overlay, ((axis_x - 4) * 4, Y), ((axis_x + 3) * 4, Y), (255, 0, 255), 2)
    crop = overlay[(Y0 - 20) * 4:(Y1 + 2) * 4, 0:(X1 + 60) * 4]
    cv2.imwrite(str(OUT_PNG), crop)

    tol = round(1.5 * abs(slope), 3)
    header = ["series_id", "doi", "figure", "curve_label", "time_value", "time_unit", "time_origin", "time_days",
              "value_original", "unit_original", "ethylene_uL_kg_h", "conversion", "err_type",
              "err_value_original", "n_fruit", "storage_temp_C", "temp_stated", "x_px", "y_px",
              "tolerance_original", "notes"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(header)
        for rr in rows:
            wr.writerow([
                "C138", "10.1093/hr/uhad275", "Fig 2D", "MOCK (distilled water injected WT; darkest blue-violet bar, first in each group)",
                rr["day"], "days post injection", "injection of detached fruit collected at 32 DPA (immature green); same-day collection implied by caption, not stated",
                rr["day"], round(rr["v"], 3), "nL g-1 h-1", round(rr["v"], 3), "nL g-1 h-1 = uL kg-1 h-1 (factor 1)",
                "SD", round(rr["err"], 3), 10, 22, "yes (caption)", round(rr["x"], 2), round(rr["bar_row"], 2), tol,
                "bar chart; value = bar top outline; error = upper whisker cap minus bar top; x is categorical "
                "(time from label); "
                f"lower whisker end inside bar gives {rr['err_low']:.3f} (check only); PMC image 666x337 px is small",
            ])
    print(f"wrote {OUT_CSV} and {OUT_PNG}; tolerance +/-{tol} nL/g/h (1.5 px)")


if __name__ == "__main__":
    main()
