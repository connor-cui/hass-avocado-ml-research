"""Shared helpers for the 2020-2026 Ailsa Craig digitisations (search_2020_2026.md).

Imported by the <ID>_digitise.py scripts written in that batch; it only reads images and writes
CSV/PNG files into data/experimental/ailsa_craig/digitised/. Nothing here is executed from the
downloaded figures (they are opened as images only).
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import csv
import hashlib
import os

import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"D:\Connor's_Drive\Codex_Editing"
BASE = os.path.join(ROOT, "data", "experimental", "ailsa_craig")
SRC = os.path.join(BASE, "source_figures")
OUT = os.path.join(BASE, "digitised")

COLUMNS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
           "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
           "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
           "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
           "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]


def load(study_id, fname):
    path = os.path.join(SRC, study_id, fname)
    bgr = cv2.imread(path)
    if bgr is None:
        raise SystemExit("image not found: " + path)
    return bgr, cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(float)


def runs(mask_1d, offset=0):
    """Centres of consecutive True runs in a 1-D boolean array."""
    out, start = [], None
    for i, v in enumerate(list(mask_1d) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append(offset + (start + i - 1) / 2.0)
            start = None
    return out


def ticks_y(gray, col0, col1, row0, row1, thr=140, frac=0.6):
    """Rows of horizontal tick marks: rows where >= frac of columns col0..col1 are dark."""
    sub = gray[row0:row1 + 1, col0:col1 + 1] < thr
    return runs(sub.mean(axis=1) >= frac, row0)


def ticks_x(gray, row0, row1, col0, col1, thr=140, frac=0.6):
    """Columns of vertical tick marks: columns where >= frac of rows row0..row1 are dark."""
    sub = gray[row0:row1 + 1, col0:col1 + 1] < thr
    return runs(sub.mean(axis=0) >= frac, col0)


def fit(pix, val):
    """Linear pixel -> value map; returns (slope, intercept, max abs residual in value units)."""
    pix = np.asarray(pix, float); val = np.asarray(val, float)
    a, b = np.polyfit(pix, val, 1)
    return a, b, float(np.max(np.abs(a * pix + b - val)))


def centroid(mask, x, y, half):
    """Centroid (x, y) of True pixels of mask in a (2*half+1) window around (x, y)."""
    x0, y0 = int(round(x)) - half, int(round(y)) - half
    sub = mask[y0:y0 + 2 * half + 1, x0:x0 + 2 * half + 1]
    ys, xs = np.nonzero(sub)
    if len(xs) == 0:
        return x, y, 0
    return x0 + xs.mean(), y0 + ys.mean(), len(xs)


def bbox_centre(mask, x, y, half):
    """Centre of the bounding box of the connected component of mask nearest (x, y)."""
    x0, y0 = int(round(x)) - half, int(round(y)) - half
    sub = mask[y0:y0 + 2 * half + 1, x0:x0 + 2 * half + 1].astype(np.uint8)
    n, lab, stats, cents = cv2.connectedComponentsWithStats(sub, 8)
    if n <= 1:
        return x, y, 0
    d = [(np.hypot(cents[i][0] - half, cents[i][1] - half), i) for i in range(1, n)]
    i = min(d)[1]
    l, t, w, h, a = stats[i]
    return x0 + l + (w - 1) / 2.0, y0 + t + (h - 1) / 2.0, a


def grid_crop(bgr, x0, y0, x1, y1, out_png, scale=3, step=10):
    """Save an enlarged crop with a labelled pixel grid (for manual picking; QA only)."""
    crop = bgr[y0:y1, x0:x1]
    big = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    for gx in range((x0 // step + 1) * step, x1, step):
        X = (gx - x0) * scale
        cv2.line(big, (X, 0), (X, big.shape[0] - 1), (255, 200, 0) if gx % (5 * step) else (0, 0, 255), 1)
        if gx % (5 * step) == 0:
            cv2.putText(big, str(gx), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = (gy - y0) * scale
        cv2.line(big, (0, Y), (big.shape[1] - 1, Y), (255, 200, 0) if gy % (5 * step) else (0, 0, 255), 1)
        if gy % (5 * step) == 0:
            cv2.putText(big, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    cv2.imwrite(out_png, big)


def grey_fill(bgr, lo=70, hi=160, tol=18):
    """Mask of neutral grey pixels (bar fill of 'WT' bars in many figures)."""
    b, g, r = [bgr[:, :, i].astype(int) for i in range(3)]
    m = (np.maximum(np.maximum(b, g), r) - np.minimum(np.minimum(b, g), r)) <= tol
    v = (b + g + r) / 3.0
    return m & (v >= lo) & (v <= hi)


def bars(mask, x0, x1, ytop, ybase, min_width=4, min_height=2):
    """Column runs inside [x0, x1] where mask has >= min_height pixels between ytop and ybase.
    Returns list of (col_start, col_end, top_row_of_mask) per run."""
    sub = mask[ytop:ybase, x0:x1 + 1]
    cnt = sub.sum(axis=0)
    out, start = [], None
    for i, v in enumerate(list(cnt >= min_height) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_width:
                # walk up from the baseline in the central column while the fill continues
                # (gaps of <= 2 rows allowed), so text/antialiasing above the bar is ignored
                c = x0 + (start + i - 1) // 2
                top, gap = ybase - 1, 0
                for r in range(ybase - 1, ytop - 1, -1):
                    if mask[r, c - 1:c + 2].any():
                        top, gap = r, 0
                    else:
                        gap += 1
                        if gap > 2:
                            break
                out.append((x0 + start, x0 + i - 1, top))
            start = None
    return out


def whisker_top(gray, col, from_row, thr=200, max_gap=0, max_len=400):
    """Walk up a whisker from from_row in column col (+/-1 px); return the highest dark row
    reached before a gap longer than max_gap."""
    top, gap = from_row, 0
    for r in range(from_row - 1, max(from_row - max_len, 0), -1):
        if (gray[r, col - 1:col + 2] < thr).any():
            top, gap = r, 0
        else:
            gap += 1
            if gap > max_gap:
                break
    return top


def fill_top(mask, col, ybase, ytop):
    """Top row of the bar fill in column col (+/-1), walking up from ybase (gaps <= 2 rows)."""
    top, gap = ybase, 0
    for r in range(ybase, ytop - 1, -1):
        if mask[r, col - 1:col + 2].any():
            top, gap = r, 0
        else:
            gap += 1
            if gap > 2:
                break
    return top


def whisker_cap(gray, col, from_row, thr=170, max_len=400, half=12):
    """Walk up from the bar top: skip the bar outline, follow the narrow whisker, return the
    row of the cap (first row whose dark run through the whisker is >= 4 px wide after at least
    one narrow whisker row). Returns (cap_row, whisker_rows_seen). If no whisker, cap = from_row."""
    def width(r):
        row = gray[r, col - half:col + half + 1] < thr
        if not row[half - 1:half + 2].any():
            return 0
        c = half - 1 + int(np.argmax(row[half - 1:half + 2]))
        a = c
        while a > 0 and row[a - 1]:
            a -= 1
        b = c
        while b < len(row) - 1 and row[b + 1]:
            b += 1
        return b - a + 1
    r = from_row
    while r > from_row - 6 and width(r) >= 4:  # outline
        r -= 1
    narrow = 0
    while r > from_row - max_len:
        w = width(r)
        if w == 0:
            return (r + 1 if narrow else from_row), narrow
        if w >= 4:
            return (r if narrow else from_row), narrow
        narrow += 1
        r -= 1
    return r, narrow


def mid(dataset_id, t, series):
    return "ECLN-" + hashlib.sha1(f"{dataset_id}|{t}|{series}".encode("utf-8")).hexdigest()[:12]


def write_csv(rows, study_id):
    path = os.path.join(OUT, study_id + ".csv")
    if os.path.exists(path):
        raise SystemExit("refusing to overwrite existing " + path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
    return path


def overlay(panels, study_id, title):
    """panels: list of (bgr_crop, [(px, py, label), ...], [(px, ytop, ybot), ...] error bars, subtitle)."""
    n = len(panels)
    fig, axs = plt.subplots(1, n, figsize=(6.5 * n, 6), squeeze=False)
    for ax, (img, pts, bars, sub) in zip(axs[0], panels):
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        for (px, py, lab) in pts:
            ax.plot(px, py, "+", color="red", ms=14, mew=1.5)
            ax.plot(px, py, "o", mfc="none", mec="red", ms=9, mew=1)
            if lab:
                ax.annotate(lab, (px, py), xytext=(6, -8), textcoords="offset points", color="red", fontsize=7)
        for (px, y0, y1) in bars:
            ax.plot([px + 4, px + 4], [y0, y1], "-", color="lime", lw=1.2)
        ax.set_title(sub, fontsize=9)
        ax.axis("off")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    path = os.path.join(OUT, study_id + "_overlay.png")
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path
