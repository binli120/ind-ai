# src/ind_mgt_ai/services/extractors/pdf.py
from __future__ import annotations

import io
from typing import Any, dict, list, tuple

# Try PyMuPDF first (best page/text fidelity); fall back to pypdf.
try:
    import fitz  # PyMuPDF

    _HAVE_FITZ = True
except Exception:
    _HAVE_FITZ = False
    fitz = None  # type: ignore

try:
    from pypdf import PdfReader

    _HAVE_PYPDF = True
except Exception:
    _HAVE_PYPDF = False
    PdfReader = None  # type: ignore


def _extract_with_fitz(blob: bytes) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """Extract text page-by-page and build a page_map using PyMuPDF."""
    doc = fitz.open(stream=blob, filetype="pdf")
    texts: list[str] = []
    pages_meta: list[dict[str, int]] = []
    cursor = 0

    # NOTE: This is text extraction; table extraction is intentionally a no-op here.
    # You can integrate table engines (Camelot/Tabula) later if needed.
    for i, page in enumerate(doc):
        t = page.get_text("text") or ""
        texts.append(t)
        start = cursor
        end = start + len(t)
        pages_meta.append({"page": i + 1, "start": start, "end": end})
        cursor = end
        # Add a page separator so spans don’t merge across pages
        texts.append("\n")

    full_text = "".join(texts)
    page_map = {"pages": pages_meta, "num_pages": len(pages_meta)}
    tables: list[dict[str, Any]] = []
    return full_text, tables, page_map


def _extract_with_pypdf(blob: bytes) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """Extract text page-by-page with pypdf (fallback)."""
    reader = PdfReader(io.BytesIO(blob))
    texts: list[str] = []
    pages_meta: list[dict[str, int]] = []
    cursor = 0

    for i, page in enumerate(reader.pages):
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        texts.append(t)
        start = cursor
        end = start + len(t)
        pages_meta.append({"page": i + 1, "start": start, "end": end})
        cursor = end
        texts.append("\n")

    full_text = "".join(texts)
    page_map = {"pages": pages_meta, "num_pages": len(pages_meta)}
    tables: list[dict[str, Any]] = []
    return full_text, tables, page_map


def extract_pdf_text_and_tables(blob: bytes) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """
    Returns:
      text: concatenated page text
      tables: [] (stub; integrate Camelot/Tabula later if desired)
      page_map: {"pages":[{"page":1,"start":0,"end":123}, ...], "num_pages":N}
    """
    if _HAVE_FITZ:
        return _extract_with_fitz(blob)
    if _HAVE_PYPDF:
        return _extract_with_pypdf(blob)
    # If no PDF backend is available, return empty text so the pipeline still runs
    return "", [], {"pages": [], "num_pages": 0}
