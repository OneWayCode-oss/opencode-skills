#!/usr/bin/env python3
"""Extract text from a .docx file as Markdown-ish plain text.

Fallback for environments without pandoc. Uses python-docx and walks the
document body in order, preserving headings, lists, and tables.

Usage:
    python3 extract_text.py input.docx
    python3 extract_text.py input.docx -o output.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    """Yield Paragraph and Table objects in document order."""
    if hasattr(parent, "element") and hasattr(parent.element, "body"):
        parent_elm = parent.element.body
    elif hasattr(parent, "_tc"):
        parent_elm = parent._tc
    else:
        parent_elm = parent._element

    for child in parent_elm.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def style_prefix(paragraph: Paragraph) -> str:
    style = paragraph.style
    name = (style.name if style is not None else "") or ""
    low = name.lower()
    if low == "title":
        return "# "
    if low.startswith("heading"):
        digits = "".join(ch for ch in name if ch.isdigit())
        level = int(digits) if digits else 1
        return "#" * max(1, min(level, 6)) + " "
    if "list bullet" in low:
        return "- "
    if "list number" in low:
        return "1. "
    return ""


def paragraph_text(paragraph: Paragraph) -> str:
    text = paragraph.text
    if text:
        return text
    # Fallback for hyperlinks / complex runs not covered by paragraph.text
    parts = []
    for node in paragraph._p.iter():
        if node.tag == qn("w:t") and node.text:
            parts.append(node.text)
        elif node.tag == qn("w:tab"):
            parts.append("\t")
        elif node.tag == qn("w:br"):
            parts.append("\n")
    return "".join(parts)


def cell_text(cell) -> str:
    chunks = []
    for block in iter_block_items(cell):
        if isinstance(block, Paragraph):
            t = paragraph_text(block).strip()
            if t:
                chunks.append(t)
        else:
            t = table_to_markdown(block).strip()
            if t:
                chunks.append(t)
    return "<br>".join(chunks).replace("|", "\\|")


def table_to_markdown(table: Table) -> str:
    rows = []
    for row in table.rows:
        cells = [cell_text(cell) for cell in row.cells]
        rows.append("| " + " | ".join(cells) + " |")
    if not rows:
        return ""
    ncols = len(table.rows[0].cells)
    sep = "| " + " | ".join(["---"] * ncols) + " |"
    return "\n".join([rows[0], sep, *rows[1:]])


def extract(path: Path) -> str:
    document = Document(str(path))
    out: list[str] = []
    for block in iter_block_items(document):
        if isinstance(block, Paragraph):
            text = paragraph_text(block)
            if not text.strip():
                out.append("")
                continue
            prefix = style_prefix(block)
            out.append(prefix + text)
        else:
            md = table_to_markdown(block)
            out.append("")
            out.append(md)
            out.append("")

    # Collapse runs of blank lines
    cleaned: list[str] = []
    prev_blank = False
    for line in out:
        blank = line.strip() == ""
        if blank and prev_blank:
            continue
        cleaned.append(line)
        prev_blank = blank
    return "\n".join(cleaned).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract text from a .docx as Markdown-ish text")
    parser.add_argument("input", help="Path to .docx file")
    parser.add_argument("-o", "--output", help="Write to file instead of stdout")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2
    text = extract(path)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
