"""Minimal .xlsx reader (openpyxl is not installed): returns each sheet as a list of rows."""
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def read(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    sheets = {}
    for s in wb.find("m:sheets", NS):
        rid = s.get(f"{{{NS['r']}}}id")
        p = "xl/" + target[rid].lstrip("/").replace("xl/", "")
        rows = []
        for row in ET.fromstring(z.read(p)).iter(f"{{{NS['m']}}}row"):
            vals = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                if v is None:
                    isel = c.find("m:is", NS)
                    val = "".join(t.text or "" for t in isel.iter(f"{{{NS['m']}}}t")) if isel is not None else None
                elif c.get("t") == "s":
                    val = shared[int(v.text)]
                else:
                    val = v.text
                    try:
                        val = float(val)
                    except (TypeError, ValueError):
                        pass
                vals[_col(c.get("r"))] = val
            if vals:
                rows.append([vals.get(i) for i in range(max(vals) + 1)])
        sheets[s.get("name")] = rows
    return sheets
