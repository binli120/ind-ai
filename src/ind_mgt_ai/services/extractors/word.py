# src/ind_mgt_ai/services/extractors/word.py
from __future__ import annotations

import io
from typing import Any, dict, list, tuple

# python-docx is optional; we’ll degrade gracefully if missing.
try:
    import docx  # python-docx

    _HAVE_DOCX = True
except Exception:
    _HAVE_DOCX = False
    docx = None  # type: ignore


def extract_docx_text(blob: bytes) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """
    Extracts text and (lightweight) tables from a DOCX.
    Returns:
      text: paragraph-joined text
      tables: list of {rows: [[cell,...], ...]} for basic downstream use
      page_map: {} (DOCX has no pages; we keep empty and rely on ref_tags)
    """
    if not _HAVE_DOCX:
        # Fallback: best-effort UTF-8 decode (keeps pipeline alive)
        try:
            text = blob.decode("utf-8", errors="ignore")
        except Exception:
            text = ""
        return text, [], {}

    document = docx.Document(io.BytesIO(blob))

    # Paragraph text
    paras: list[str] = []
    for p in document.paragraphs:
        txt = p.text.strip()
        if txt:
            paras.append(txt)
    text = "\n".join(paras)

    # Simple table extraction (cells -> strings)
    tables: list[dict[str, Any]] = []
    for tb in document.tables:
        rows = []
        for r in tb.rows:
            rows.append([cell.text.strip() for cell in r.cells])
        tables.append({"rows": rows})

    # No reliable page mapping in DOCX; rely on <refX> section tags
    page_map: dict[str, Any] = {}
    return text, tables, page_map
