"""Verify the complete PDF extraction using the bundled document Python runtime.

This reads the supplied PDF; it never changes the source or replaces an existing
canonical extraction unless every row, footnote and verification ID agrees.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]


def extract(path):
    rows, headers, footnote_pages = [], None, []
    with pdfplumber.open(path) as document:
        for number, page in enumerate(document.pages, 1):
            has_data_table = False
            for table in page.find_tables():
                values = table.extract()
                if not values or values[0][0] != "Fruit":
                    continue
                has_data_table = True
                headers = values[0]
                for index, cells in enumerate(values[1:], 1):
                    if cells[0] in (None, ""):
                        # A wrapped reference can create a physical continuation row.
                        # It belongs to the preceding observation, not a new fruit.
                        if not rows:
                            raise ValueError("Continuation without an observation")
                        for col, value in enumerate(cells):
                            if value:
                                rows[-1]["raw"][col] = (rows[-1]["raw"][col] or "") + " " + value
                        continue
                    box = table.rows[index].bbox
                    urls = sorted({link["uri"] for link in page.hyperlinks
                                   if link.get("uri") and box[1] <= link["top"] <= box[3]})
                    rows.append(dict(pdf_page=number, pdf_row=index, raw=cells, links=urls))
            if not has_data_table:
                footnote_pages.append(page.extract_text() or "")
    text = "\n".join(footnote_pages)
    notes = {match[1]: re.sub(r"\s+", " ", match[2]).strip() for match in
             re.finditer(r"(?:^|\n)\[(\d+)\]\s*(.*?)(?=(?:\n\[\d+\])|\Z)", text, re.S)}
    for row in rows:
        refs = re.findall(r"\[(\d+)\]", row["raw"][-1] or "")
        row["verification_ids"] = sorted({key for ref in refs for key in
                                         re.findall(r"ECLN-[a-f0-9]+", notes.get(ref, ""))})
        if len(row["verification_ids"]) != 1:
            raise ValueError("A source row lacks a unique inherited verification ID")
    return dict(source=str(path), headers=headers, rows=rows, footnotes=notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    result = extract(args.pdf)
    canonical = ROOT / "data/metadata/wt_integrated_pdf_extract.json"
    expected = json.loads(canonical.read_text(encoding="utf-8"))
    for field in ("headers", "rows", "footnotes"):
        if result[field] != expected[field]:
            raise ValueError(f"New extraction differs in {field}; review before changing data")
    report = dict(pdf=str(args.pdf), sha256=hashlib.sha256(args.pdf.read_bytes()).hexdigest(),
                  rows=len(result["rows"]), footnotes=len(result["footnotes"]),
                  unique_ids=len({r["verification_ids"][0] for r in result["rows"]}),
                  independent_reextraction_identical=True)
    destination = ROOT / "results/image_detection/wt_research/pdf_reextraction_check.json"
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
