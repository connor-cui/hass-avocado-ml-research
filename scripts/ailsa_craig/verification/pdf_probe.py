"""Pass-2 helper: report image XObjects and page count in a PDF without any PDF library
(read-only byte scan). Usage: python -I pdf_probe.py <pdf>"""
import re
import sys

b = open(sys.argv[1], "rb").read()
print("bytes", len(b), "pages", len(re.findall(rb"/Type\s*/Page[^s]", b)))
for m in re.finditer(rb"/Subtype\s*/Image", b):
    s = b[max(0, m.start() - 300):m.start() + 300]
    w = re.search(rb"/Width\s+(\d+)", s); h = re.search(rb"/Height\s+(\d+)", s)
    f = re.search(rb"/Filter\s*/?\[?\s*/(\w+)", s)
    print("image", w and w.group(1), h and h.group(1), f and f.group(1))
print("streams", len(re.findall(rb"stream\r?\n", b)))
