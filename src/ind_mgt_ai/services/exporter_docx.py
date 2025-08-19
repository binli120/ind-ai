# services/exporter_docx.py
from docx import Document
from scipy import io

from .pdf_links import pdf_page_url  # builds {pdf_uri}#page=N


def write_linked_summary(doc_summary, pdf_uri) -> bytes:
    d = Document()
    for sec in doc_summary["sections"]:
        p = d.add_paragraph().add_run(sec["title"]).bold = True
        for ref in sec["source_refs"]:
            page = lookup_page_from_ref(ref)  # via sections.page_hint
            url = pdf_page_url(pdf_uri, page)
            d.add_paragraph().add_run(f"[source {ref}]").hyperlink = url
        d.add_paragraph(sec["summary"])
    bio = io.BytesIO()
    d.save(bio)
    return bio.getvalue()
