"""Pass-2 helper: find tick-label glyph groups in a band and print their bounding-box centres.

Usage: python -I label_centres.py <image> <x0> <y0> <x1> <y1> [thresh] [merge_gap]
Connected dark components are merged when horizontally closer than merge_gap px and
vertically overlapping (multi-digit numbers).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

p = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
th = int(sys.argv[6]) if len(sys.argv) > 6 else 128
gap = int(sys.argv[7]) if len(sys.argv) > 7 else 8
g = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
b = (g[y0:y1, x0:x1] < th).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
boxes = [list(st[i][:4]) for i in range(1, n) if st[i][4] >= 6]
boxes.sort(key=lambda r: r[0])
groups = []
for x, y, w, h in boxes:
    for G in groups:
        gx, gy, gw, gh = G
        if x - (gx + gw) < gap and x + w - gx > -gap and not (y > gy + gh or y + h < gy):
            nx, ny = min(gx, x), min(gy, y)
            G[:] = [nx, ny, max(gx + gw, x + w) - nx, max(gy + gh, y + h) - ny]
            break
    else:
        groups.append([x, y, w, h])
for x, y, w, h in sorted(groups, key=lambda r: (r[1] // 20, r[0])):
    print(f"cx={x0 + x + w / 2:.1f} cy={y0 + y + h / 2:.1f} w={w} h={h}")
