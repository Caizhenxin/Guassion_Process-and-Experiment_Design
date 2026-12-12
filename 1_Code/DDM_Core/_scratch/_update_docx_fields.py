# -*- coding: utf-8 -*-
"""Update TOC and page fields in a DOCX with Microsoft Word."""
from __future__ import annotations

import argparse
from pathlib import Path

import win32com.client as win32


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    args = ap.parse_args()
    path = Path(args.docx).resolve()

    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(
            str(path),
            ConfirmConversions=False,
            ReadOnly=False,
            AddToRecentFiles=False,
        )
        doc.Fields.Update()
        toc_count = int(doc.TablesOfContents.Count)
        for i in range(1, toc_count + 1):
            doc.TablesOfContents(i).Update()
        doc.Repaginate()
        pages = int(doc.ComputeStatistics(2))
        doc.Save()
        print(f"updated fields: {path}")
        print(f"TOC sections: {toc_count}; pages: {pages}")
        doc.Close(False)
        doc = None
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


if __name__ == "__main__":
    main()
