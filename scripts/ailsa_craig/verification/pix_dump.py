"""Pass-2 helper: print grey values of a small image block. Usage: pix_dump.py <img> x0 x1 y0 y1"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import load

g = load(sys.argv[1], gray=True)
x0, x1, y0, y1 = map(int, sys.argv[2:6])
for y in range(y0, y1):
    print(y, " ".join(f"{v:3d}" for v in g[y, x0:x1]))
