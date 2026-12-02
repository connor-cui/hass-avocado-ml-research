
"""Recover the native chamber figures from the pinned source paper."""

import hashlib
from pathlib import Path

from pypdf import PdfReader


HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[3] / "papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf"
EXPECTED = "f2a13c2edbd5f60858be4436ec5a81e33e29a88b8e3af728f17df4750d0a6fa3"


def main():
    if hashlib.sha256(PAPER.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Paper differs from the reviewed copy.")
    pdf = PdfReader(PAPER)
    cal = pdf.pages[4].images[0].image.convert("RGB")
    val = pdf.pages[8].images[0].image.convert("RGB")
    if cal.size != (1001, 599) or val.size != (1300, 947):
        raise ValueError("Native figure dimensions changed.")
    cal.save(HERE / "figure_2.png")
    # Keep only the atmosphere panel. Panel 8B and the other outcomes are outside this crop.
    val.crop((0, 0, 631, 450)).save(HERE / "figure_8a.png")


if __name__ == "__main__":
    main()

