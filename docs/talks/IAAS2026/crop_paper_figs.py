"""Crop published figures used in the deck from the local paper PDFs (one-off).

Run from this directory:
    uv run --no-project --with pymupdf python crop_paper_figs.py
The PDFs in papers/ are publisher copies: kept local, not committed.
"""
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
CROPS = {
    # Steglich et al. 2006 J Bacteriol 188:7796, Fig. 4 (hli fold changes), page 6.
    "steglich2006_fig4.png": (
        "steglich-et-al-2006-genome-wide-analysis-of-light-sensing-in-prochlorococcus.pdf",
        6, (301.2, 496.1, 541.2, 659.1)),
}

if __name__ == "__main__":
    (HERE / "figs").mkdir(exist_ok=True)
    for out, (pdf, page, rect) in CROPS.items():
        doc = pymupdf.open(HERE / "papers" / pdf)
        doc[page - 1].get_pixmap(dpi=300, clip=pymupdf.Rect(*rect)).save(HERE / "figs" / out)
        print("wrote", HERE / "figs" / out)
