"""Pass-2 helper: find long dark axis lines and tick marks in a (cropped) figure panel.

Usage: python -I axes_probe.py <image> <x0> <y0> <x1> <y1> [thresh]
Reports candidate axis rows/columns (in full-image pixel coordinates) and tick positions
found just outside the x axis (below) and y axis (left).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

p = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
th = int(sys.argv[6]) if len(sys.argv) > 6 else 110
img = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
print("size", img.shape)
c = img[y0:y1, x0:x1] < th
rows = c.sum(1); cols = c.sum(0)
W = x1 - x0; H = y1 - y0
r_c = [(y0 + i, int(v)) for i, v in enumerate(rows) if v > 0.5 * W]
c_c = [(x0 + i, int(v)) for i, v in enumerate(cols) if v > 0.5 * H]
print("axis rows", r_c)
print("axis cols", c_c)
if r_c and c_c:
    ay = max(r for r, _ in r_c)  # lowest long row = x axis
    ax = min(c for c, _ in c_c)  # leftmost long column = y axis
    full = img < th
    # x ticks: columns with dark pixels in rows ay+2..ay+5 (outside ticks) or ay-5..ay-2 (inside)
    for name, band in (("xtick_out", full[ay + 2:ay + 6, :]), ("xtick_in", full[ay - 6:ay - 2, :])):
        cols_t = np.where(band.sum(0) >= 3)[0]
        cols_t = cols_t[(cols_t > ax)]
        g = []
        for v in cols_t:
            if g and v - g[-1][-1] <= 1:
                g[-1].append(v)
            else:
                g.append([v])
        print(name, [round(float(np.mean(x)), 1) for x in g])
    for name, band in (("ytick_out", full[:, ax - 6:ax - 2]), ("ytick_in", full[:, ax + 3:ax + 7])):
        rows_t = np.where(band.sum(1) >= 3)[0]
        rows_t = rows_t[rows_t < ay]
        g = []
        for v in rows_t:
            if g and v - g[-1][-1] <= 1:
                g[-1].append(v)
            else:
                g.append([v])
        print(name, [round(float(np.mean(x)), 1) for x in g])
