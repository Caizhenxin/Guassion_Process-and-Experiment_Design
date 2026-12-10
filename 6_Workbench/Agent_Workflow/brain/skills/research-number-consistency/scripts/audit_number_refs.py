#!/usr/bin/env python3
"""Read-only locator scan for research numbers and terms.

Scans text, DOCX, and PPTX files and reports matching locations. It does not
modify inputs and does not decide which occurrences are correct.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable

DEFAULT_EXTENSIONS = {".md", ".txt", ".py", ".html", ".htm", ".docx", ".pptx"}
SKIP_DIRS = {".git", ".venv", ".venv-manim", "__pycache__", "node_modules"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def matched_terms(text: str, terms: list[str], ignore_case: bool) -> list[str]:
    haystack = text.casefold() if ignore_case else text
    out: list[str] = []
    for term in terms:
        needle = term.casefold() if ignore_case else term
        if needle in haystack:
            out.append(term)
    return out


def compact(text: str, max_chars: int = 500) -> str:
    text = " ".join(text.split())
    return text if len(text) <= max_chars else text[: max_chars - 1] + "…"


def is_excluded(rel: Path, patterns: list[str]) -> bool:
    posix = rel.as_posix()
    return any(fnmatch.fnmatch(posix, pattern) for pattern in patterns)


def iter_files(root: Path, inputs: list[str], extensions: set[str], excludes: list[str]) -> Iterable[Path]:
    seen: set[Path] = set()
    for raw in inputs:
        target = Path(raw)
        if not target.is_absolute():
            target = root / target
        target = target.resolve()
        if not target.exists():
            raise FileNotFoundError(f"scan target does not exist: {raw}")
        candidates = [target] if target.is_file() else target.rglob("*")
        for path in candidates:
            if not path.is_file() or path in seen:
                continue
            rel = path.resolve().relative_to(root.resolve())
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            if is_excluded(rel, excludes):
                continue
            if path.suffix.lower() not in extensions:
                continue
            seen.add(path)
            yield path


def scan_text(path: Path, rel: str, terms: list[str], ignore_case: bool) -> list[dict]:
    hits: list[dict] = []
    with path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        for lineno, line in enumerate(fh, 1):
            found = matched_terms(line, terms, ignore_case)
            if found:
                hits.append(
                    {
                        "path": rel,
                        "kind": "text",
                        "locator": f"L{lineno}",
                        "text": compact(line),
                        "terms": found,
                    }
                )
    return hits


def scan_docx(path: Path, rel: str, terms: list[str], ignore_case: bool) -> list[dict]:
    try:
        from docx import Document
        from docx.table import Table
        from docx.text.paragraph import Paragraph
    except ImportError as exc:
        raise RuntimeError("python-docx is required to scan DOCX files") from exc

    doc = Document(path)
    hits: list[dict] = []
    heading = ""
    last_text = ""
    paragraph_index = 0
    table_index = 0

    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            para = Paragraph(child, doc)
            paragraph_index += 1
            text = " ".join(para.text.split())
            style = para.style.name if para.style else ""
            if style.startswith("Heading") or style in {"Title", "Subtitle"}:
                heading = text
            if not text:
                continue
            found = matched_terms(text, terms, ignore_case)
            if found:
                hits.append(
                    {
                        "path": rel,
                        "kind": "docx-paragraph",
                        "locator": f"P{paragraph_index - 1} | heading={heading or 'no heading'} | style={style}",
                        "text": compact(text),
                        "terms": found,
                    }
                )
            last_text = compact(text, 120)
        elif tag == "tbl":
            table = Table(child, doc)
            caption = last_text
            for row_index, row in enumerate(table.rows, 1):
                for cell_index, cell in enumerate(row.cells, 1):
                    text = " ".join(cell.text.split())
                    found = matched_terms(text, terms, ignore_case)
                    if found:
                        hits.append(
                            {
                                "path": rel,
                                "kind": "docx-table",
                            "locator": f"T{table_index} | R{row_index}C{cell_index} | heading={heading or 'no heading'} | caption={caption}",
                                "text": compact(text),
                                "terms": found,
                            }
                        )
            table_index += 1
    return hits


def scan_pptx(path: Path, rel: str, terms: list[str], ignore_case: bool) -> list[dict]:
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise RuntimeError("python-pptx is required to scan PPTX files") from exc

    prs = Presentation(path)
    hits: list[dict] = []
    for slide_number, slide in enumerate(prs.slides, 1):
        for shape_index, shape in enumerate(slide.shapes, 1):
            name = getattr(shape, "name", "") or f"shape {shape_index}"
            if getattr(shape, "has_text_frame", False):
                text = " ".join(shape.text.split())
                found = matched_terms(text, terms, ignore_case)
                if found:
                    hits.append(
                        {
                            "path": rel,
                            "kind": "pptx-shape",
                            "locator": f"slide {slide_number} | {name}",
                            "text": compact(text),
                            "terms": found,
                        }
                    )
            if getattr(shape, "has_table", False):
                for row_index, row in enumerate(shape.table.rows, 1):
                    cells = [" ".join(cell.text.split()) for cell in row.cells]
                    text = " | ".join(cells)
                    found = matched_terms(text, terms, ignore_case)
                    if found:
                        hits.append(
                            {
                                "path": rel,
                                "kind": "pptx-table",
                                "locator": f"slide {slide_number} | {name} | row {row_index}",
                                "text": compact(text),
                                "terms": found,
                            }
                        )
        try:
            notes = slide.notes_slide.notes_text_frame.text
        except Exception:
            notes = ""
        found = matched_terms(notes, terms, ignore_case)
        if found:
            hits.append(
                {
                    "path": rel,
                    "kind": "pptx-notes",
                    "locator": f"slide {slide_number} | speaker notes",
                    "text": compact(notes, 1000),
                    "terms": found,
                }
            )
    return hits


def render_markdown(result: dict) -> str:
    lines = [
        "# Research number scan",
        "",
        f"- Root: `{result['root']}`",
        f"- Terms: {', '.join('`' + x + '`' for x in result['terms'])}",
        f"- Files scanned: {result['files_scanned']}",
        f"- Hits: {len(result['hits'])}",
    ]
    if result["warnings"]:
        lines += ["", "## Warnings", ""]
        lines += [f"- {warning}" for warning in result["warnings"]]
    by_file: dict[str, list[dict]] = {}
    for hit in result["hits"]:
        by_file.setdefault(hit["path"], []).append(hit)
    for path, hits in sorted(by_file.items()):
        lines += ["", f"## `{path}`", "", "| Kind | Locator | Matched | Context |", "|---|---|---|---|"]
        for hit in hits:
            context = hit["text"].replace("|", "\\|")
            matched = ", ".join(hit["terms"]).replace("|", "\\|")
            locator = hit["locator"].replace("|", "\\|")
            lines.append(f"| {hit['kind']} | {locator} | {matched} | {context} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Repository root")
    parser.add_argument("--path", action="append", required=True, help="Relative file/directory to scan; repeatable")
    parser.add_argument("--term", action="append", required=True, help="Literal term to find; repeatable")
    parser.add_argument("--extensions", default=",".join(sorted(DEFAULT_EXTENSIONS)), help="Comma-separated file extensions")
    parser.add_argument("--exclude", action="append", default=[], help="fnmatch pattern; repeatable")
    parser.add_argument("--ignore-case", action="store_true")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    parser.add_argument("--out", type=Path, help="Optional output path; stdout when omitted")
    parser.add_argument("--max-file-mb", type=float, default=50.0)
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.exists():
        parser.error(f"root does not exist: {root}")
    extensions = {x if x.startswith(".") else "." + x for x in args.extensions.split(",") if x.strip()}
    max_bytes = int(args.max_file_mb * 1024 * 1024)
    hits: list[dict] = []
    warnings: list[str] = []
    files_scanned = 0

    for path in iter_files(root, args.path, extensions, args.exclude):
        rel = path.resolve().relative_to(root).as_posix()
        try:
            size = path.stat().st_size
            if size > max_bytes:
                warnings.append(f"skipped >{args.max_file_mb:g} MB: {rel}")
                continue
            suffix = path.suffix.lower()
            if suffix == ".docx":
                file_hits = scan_docx(path, rel, args.term, args.ignore_case)
            elif suffix == ".pptx":
                file_hits = scan_pptx(path, rel, args.term, args.ignore_case)
            else:
                file_hits = scan_text(path, rel, args.term, args.ignore_case)
            files_scanned += 1
            digest = sha256_file(path) if file_hits else ""
            for hit in file_hits:
                hit["sha256"] = digest
            hits.extend(file_hits)
        except Exception as exc:
            warnings.append(f"{rel}: {type(exc).__name__}: {exc}")

    result = {
        "root": args.root.as_posix(),
        "terms": args.term,
        "files_scanned": files_scanned,
        "hit_count": len(hits),
        "hits_by_file": dict(Counter(hit["path"] for hit in hits)),
        "warnings": warnings,
        "hits": hits,
    }
    rendered = render_markdown(result) if args.format == "markdown" else json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0 if not warnings else 1


if __name__ == "__main__":
    raise SystemExit(main())
