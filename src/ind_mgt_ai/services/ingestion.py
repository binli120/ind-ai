# services/ingestion.py
from ind_mgt_ai.services.db_service import (
    save_sections,  # Add this import if save_sections is defined there
)
from ind_mgt_ai.services.s3_service import get_object
from ind_mgt_ai.utils.text_utils import (
    generic_extract,
    make_chunks,  # Add this import if make_chunks is defined there
    topic_segment,
)

from .extractors.pdf import extract_pdf_text_and_tables
from .extractors.word import extract_docx_text
from .rag import embed_chunks


def ingest(document: dict):
    # 1) download bytes from storage uri
    blob = get_object(document["storage_uri"])
    # 2) pick extractor
    if document["media_type"] == "application/pdf":
        text, tables, page_map = extract_pdf_text_and_tables(blob)
    elif document["media_type"] in (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
    ):
        text, tables, page_map = extract_docx_text(blob)
    else:
        text, tables, page_map = generic_extract(blob)

    # 3) topic-aware segmentation → sections with <refX>
    sections = topic_segment(text)  # returns list[{"label","span","ref_tag"}]
    save_sections(document["id"], sections, page_map)  # DB persist
    # 4) chunk for RAG + embed
    chunks = make_chunks(text, sections)  # keep ref_tag metadata in each chunk
    embed_chunks(document["project_id"], document["id"], chunks)
