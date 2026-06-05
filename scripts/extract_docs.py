#!/usr/bin/env python3
"""Extract text from every .docx/.pdf/.xlsx in the course tree into build/extracted/."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import docx
import openpyxl
from pypdf import PdfReader

ROOT = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System")
OUT = ROOT / "build" / "extracted"
OUT.mkdir(parents=True, exist_ok=True)


def slugify(p: Path) -> str:
    rel = p.relative_to(ROOT).with_suffix("")
    s = str(rel).replace("/", "__")
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^\w\-_.]", "", s)
    return s


def extract_docx(p: Path) -> str:
    d = docx.Document(p)
    parts: list[str] = []
    for para in d.paragraphs:
        t = para.text.strip()
        if t:
            parts.append(t)
    for table in d.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))
    return "\n\n".join(parts)


def extract_pdf(p: Path) -> str:
    reader = PdfReader(str(p))
    out: list[str] = []
    for i, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as e:  # noqa: BLE001
            text = f"[error extracting page {i}: {e}]"
        out.append(f"## Page {i}\n\n{text.strip()}")
    return "\n\n".join(out)


def extract_xlsx(p: Path) -> str:
    wb = openpyxl.load_workbook(p, data_only=True, read_only=True)
    parts: list[str] = []
    for ws in wb.worksheets:
        parts.append(f"## Sheet: {ws.title}")
        for row in ws.iter_rows(values_only=True):
            if not any(c is not None and str(c).strip() for c in row):
                continue
            parts.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(parts)


HANDLERS = {".docx": extract_docx, ".pdf": extract_pdf, ".xlsx": extract_xlsx}


def main() -> int:
    files = []
    for ext in HANDLERS:
        files.extend(ROOT.rglob(f"*{ext}"))
    files = [f for f in files if "/build/" not in str(f)]
    files.sort()
    print(f"Found {len(files)} files")
    for p in files:
        ext = p.suffix.lower()
        if ext not in HANDLERS:
            continue
        out_path = OUT / f"{slugify(p)}.md"
        try:
            text = HANDLERS[ext](p)
        except Exception as e:  # noqa: BLE001
            text = f"[EXTRACTION ERROR: {e}]"
        header = f"# {p.relative_to(ROOT)}\n\nSource: `{p.name}`\nKind: {ext.lstrip('.')}\n\n---\n\n"
        out_path.write_text(header + text, encoding="utf-8")
        print(f"  -> {out_path.name}  ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
