"""Pass-2 helper: inflate FlateDecode streams of a PDF (read-only) and print their sizes and the
first characters of each. Usage: python -I pdf_streams.py <pdf> [index_to_dump] [nchars]"""
import re
import sys
import zlib

b = open(sys.argv[1], "rb").read()
out = []
for m in re.finditer(rb"<<(.*?)>>\s*stream\r?\n", b, re.S):
    start = m.end()
    end = b.find(b"endstream", start)
    raw = b[start:end]
    try:
        data = zlib.decompress(raw) if b"FlateDecode" in m.group(1) else raw
    except Exception as e:
        data = b"<inflate error>"
    out.append((m.group(1)[:120], data))
for i, (hdr, d) in enumerate(out):
    print(i, len(d), hdr.replace(b"\n", b" ")[:100])
if len(sys.argv) > 2:
    i = int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
    print(out[i][1][:n].decode("latin-1"))
