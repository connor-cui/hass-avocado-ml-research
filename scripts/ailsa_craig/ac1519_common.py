"""Shared helpers for the 2015-2019 Ailsa Craig digitisation scripts (<ID>_digitise.py).

Only reads figure images (cv2.imread) from data/experimental/ailsa_craig/source_figures/<ID>/.
Nothing downloaded is executed.  Functions:
  * ticks()          : locate tick marks next to an axis line from a dark-pixel profile
  * linfit()         : least-squares pixel -> value mapping with residual report
  * blobs()          : marker centres by mask + morphological opening + connected components
  * trace_cap()      : follow an error-bar whisker from a marker edge to its cap
  * bar_top()        : top edge of a filled bar in a column range (two passes)
  * mid(), write_csv(): CSV in the EXTRACTION_SPEC schema (column order fixed)
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
AC = ROOT / "data/experimental/ailsa_craig"

COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]


def load(path):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    assert im is not None, path
    return im


def gray(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)


def groups(idx, gap=1):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            out.append(cur)
            cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def ticks(mask, axis, line, span, side, depth=(2, 7), minc=2):
    """Tick centres along an axis.
    axis='y': vertical axis line at column `line`; ticks are short horizontal marks at columns
    line-depth (side=-1, outward/left) or line+depth (side=+1, inward); span=(y0, y1).
    axis='x': horizontal axis line at row `line`; ticks below (side=+1) or above (side=-1)."""
    d0, d1 = depth
    if axis == "y":
        c = sorted([line + side * d0, line + side * d1])
        prof = mask[span[0]:span[1], c[0]:c[1] + 1].sum(1)
    else:
        r = sorted([line + side * d0, line + side * d1])
        prof = mask[r[0]:r[1] + 1, span[0]:span[1]].sum(0)
    idx = [i for i, v in enumerate(prof) if v >= minc]
    return [float(np.average(np.array(g) + span[0], weights=prof[g])) for g in groups(idx)]


def linfit(px, val):
    px, val = np.asarray(px, float), np.asarray(val, float)
    k, c = np.polyfit(px, val, 1)
    res = val - (k * px + c)
    return k, c, float(np.abs(res).max())


def blobs(mask, ksize, min_area, y_rng=None, x_rng=None):
    """Connected components that survive an opening with a ksize x ksize square (removes thin
    lines and whiskers).  Returns list of dicts (cx, cy, x0, y0, x1, y1, area)."""
    m = mask.astype(np.uint8)
    if y_rng is not None:
        m[:y_rng[0]] = 0
        m[y_rng[1]:] = 0
    if x_rng is not None:
        m[:, :x_rng[0]] = 0
        m[:, x_rng[1]:] = 0
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (ksize, ksize))
    op = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    n, lab, st, cen = cv2.connectedComponentsWithStats(op, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= min_area:
            out.append(dict(cx=float(cen[i][0]), cy=float(cen[i][1]), x0=int(x), y0=int(y),
                            x1=int(x + w - 1), y1=int(y + h - 1), area=int(a)))
    return sorted(out, key=lambda b: b["cx"])


def trace_cap(mask, xc, y_edge, direction, half=1, max_gap=1, limit=600, min_cap=5):
    """Follow a whisker column (xc-half..xc+half) from y_edge in `direction` while the mask
    is set (gaps <= max_gap rows tolerated).  Returns the cap row (centre of the last run of
    rows that are >= min_cap px wide) or the whisker end if no cap is found, plus a flag."""
    y, last, gap = y_edge, None, 0
    for _ in range(limit):
        y += direction
        if y < 0 or y >= mask.shape[0]:
            break
        if mask[y, xc - half:xc + half + 1].any():
            last, gap = y, 0
        else:
            gap += 1
            if gap > max_gap:
                break
    if last is None:
        return None, False
    rows = []
    for yy in range(last - 3 * direction, last + direction, direction):
        row = mask[yy]
        l = r = xc
        if not row[xc - half:xc + half + 1].any():
            continue
        while l > 0 and row[l - 1]:
            l -= 1
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        if r - l + 1 >= min_cap:
            rows.append(yy)
    if rows:
        # keep only the contiguous run of wide rows that contains the outermost wide row
        rows = sorted(rows, key=lambda yy: -direction * yy)          # outermost first
        run = [rows[0]]
        for yy in rows[1:]:
            if abs(yy - run[-1]) == 1:
                run.append(yy)
            else:
                break
        return float(np.mean(run)), True
    return float(last), False


def mid(dataset_id, t, series):
    return "ECLN-" + hashlib.sha1(f"{dataset_id}|{t}|{series}".encode("utf-8")).hexdigest()[:12]


def write_csv(path, rows):
    path = Path(path)
    assert not path.exists() or path.read_text(encoding="utf-8").startswith("Fruit,"), path
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            assert set(r) == set(COLS), set(COLS) ^ set(r)
            w.writerow(r)
    print("wrote", path, len(rows), "rows")


def fmt(v, nd=2):
    return "" if v is None else f"{v:.{nd}f}"
