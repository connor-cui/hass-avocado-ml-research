"""Pass-2 helper: list candidate error-bar cap rows in a column window.

A cap row has a dark run (gray < th) through cx of width wmin..wmax px with light pixels
just beyond both ends. Usage: python -I caps_probe.py <image> <cx> <y0> <y1> [th] [wmin] [wmax]
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

p = sys.argv[1]
cx, y0, y1 = map(int, sys.argv[2:5])
th = int(sys.argv[5]) if len(sys.argv) > 5 else 200
wmin = int(sys.argv[6]) if len(sys.argv) > 6 else 16
wmax = int(sys.argv[7]) if len(sys.argv) > 7 else 36
g = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
hits = []
for y in range(y0, y1):
    row = g[y] < th
    if not row[cx]:
        continue
    l = cx
    while l > 0 and row[l - 1]:
        l -= 1
    r = cx
    while r < len(row) - 1 and row[r + 1]:
        r += 1
    w = r - l + 1
    if wmin <= w <= wmax:
        hits.append((y, w, round((l + r) / 2, 1)))
groups = []
for h in hits:
    if groups and h[0] - groups[-1][-1][0] <= 1:
        groups[-1].append(h)
    else:
        groups.append([h])
print([(round(float(np.mean([h[0] for h in G])), 1), max(h[1] for h in G), G[0][2]) for G in groups])
