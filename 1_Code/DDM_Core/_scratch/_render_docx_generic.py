# -*- coding: utf-8 -*-
"""Render a DOCX through Microsoft Word and PyMuPDF, including contact sheets."""
from __future__ import annotations

import argparse
from pathlib import Path

import fitz
import win32com.client as win32
from PIL import Image, ImageDraw


def render_pdf(docx: Path, pdf: Path) -> int:
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(
            str(docx),
            ConfirmConversions=False,
            ReadOnly=True,
            AddToRecentFiles=False,
        )
        pages = int(doc.ComputeStatistics(2))
        doc.ExportAsFixedFormat(str(pdf), 17)
        doc.Close(False)
        doc = None
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()
    return pages


def make_contact_sheets(pngs: list[Path], out_dir: Path, cols: int = 4, rows: int = 3) -> list[Path]:
    sheets = []
    thumb_w, thumb_h = 500, 707
    margin = 28
    label_h = 32
    per_sheet = cols * rows
    for start in range(0, len(pngs), per_sheet):
        chunk = pngs[start:start + per_sheet]
        sheet = Image.new(
            "RGB",
            (cols * (thumb_w + margin) + margin,
             rows * (thumb_h + label_h + margin) + margin),
            "white",
        )
        draw = ImageDraw.Draw(sheet)
        for j, path in enumerate(chunk):
            page_no = start + j + 1
            img = Image.open(path).convert("RGB")
            img.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            col, row = j % cols, j // cols
            x = margin + col * (thumb_w + margin)
            y = margin + row * (thumb_h + label_h + margin)
            draw.text((x, y), f"Page {page_no}", fill="black")
            sheet.paste(img, (x, y + label_h))
        out = out_dir / f"contact_{start // per_sheet + 1:02d}.png"
        sheet.save(out)
        sheets.append(out)
    return sheets


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("output_dir")
    ap.add_argument("--dpi", type=int, default=110)
    args = ap.parse_args()

    docx = Path(args.docx)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    pdf = out / (docx.stem + ".pdf")
    pdf_pages = render_pdf(docx, pdf)

    doc = fitz.open(pdf)
    if doc.page_count != pdf_pages:
        print(f"warning: Word reported {pdf_pages}, PDF has {doc.page_count}")
    pngs = []
    for i in range(doc.page_count):
        pix = doc[i].get_pixmap(dpi=args.dpi, alpha=False)
        path = out / f"page-{i + 1:03d}.png"
        pix.save(path)
        pngs.append(path)
    sheets = make_contact_sheets(pngs, out)
    print(f"PDF: {pdf} ({doc.page_count} pages)")
    print(f"PNG pages: {len(pngs)}")
    for path in sheets:
        print(f"contact: {path}")


if __name__ == "__main__":
    main()
