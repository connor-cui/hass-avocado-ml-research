"""Pass-2 helper: list dark-pixel column groups (or row groups) in a thin band.

Usage: python -I band_cols.py <image> <x0> <y0> <x1> <y1> <cols|rows> [thresh] [minhits]
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

p = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
mode = sys.argv[6]
th = int(sys.argv[7]) if len(sys.argv) > 7 else 110
mh = int(sys.argv[8]) if len(sys.argv) > 8 else 2
img = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
band = img[y0:y1, x0:x1] < th
prof = band.sum(0) if mode == "cols" else band.sum(1)
off = x0 if mode == "cols" else y0
idx = np.where(prof >= mh)[0]
g = []
for v in idx:
    if g and v - g[-1][-1] <= 1:
        g[-1].append(v)
    else:
        g.append([v])
print([round(off + float(np.average(x, weights=prof[x])), 1) for x in g])
