# src/ind_mgt_ai/jobs/job_handlers.py

from loguru import logger

from ..services import consistency, exporter_docx, gap_rules, ingestion, rag, summarize


def handle_ingest(payload: dict):
    """
    Ingest a new document:
    - Download from storage
    - Extract text/tables
    - Segment into sections
    - Save sections into DB
    - Chunk + embed
    """
    try:
        doc_id = payload["document"]
        logger.info(f"[INGEST] Starting ingestion for doc {doc_id}")
        ingestion.ingest(payload)  # calls services/ingestion.py
        logger.info(f"[INGEST] Done for doc {doc_id}")
    except Exception as e:
        logger.exception(f"[INGEST] Failed: {e}")
        raise


def handle_embed(payload: dict):
    """
    Explicit embedding job (if needed).
    """
    try:
        project_id = payload["project"]
        doc_id = payload["document"]
        logger.info(f"[EMBED] Embedding doc {doc_id}")
        rag.embed_chunks(project_id, doc_id, payload["chunks"])
    except Exception as e:
        logger.exception(f"[EMBED] Failed: {e}")
        raise


def handle_summarize(payload: dict):
    """
    Summarize a document or module.
    """
    try:
        project_id = payload["project"]
        module = payload.get("module", "2.6.3")
        logger.info(f"[SUMMARIZE] Project {project_id}, module {module}")
        result = summarize.summarize(project_id, {"module": module})
        logger.info(f"[SUMMARIZE] Completed summary for {module}")
        return result
    except Exception as e:
        logger.exception(f"[SUMMARIZE] Failed: {e}")
        raise


def handle_consistency(payload: dict):
    """
    Run cross-document consistency check.
    """
    try:
        project_id = payload["project"]
        logger.info(f"[CONSISTENCY] Checking consistency for project {project_id}")
        docs = []  # TODO: load docs/sections from DB
        result = consistency.build_consistency_map(docs)
        logger.info(f"[CONSISTENCY] Found {len(result.get('issues', []))} issues")
        return result
    except Exception as e:
        logger.exception(f"[CONSISTENCY] Failed: {e}")
        raise


def handle_gap(payload: dict):
    """
    Run gap analysis against CFR/ICH rules.
    """
    try:
        project_id = payload["project"]
        logger.info(f"[GAP] Running gap analysis for project {project_id}")
        result = gap_rules.evaluate_gaps(project_id)
        logger.info("[GAP] Completed gap analysis")
        return result
    except Exception as e:
        logger.exception(f"[GAP] Failed: {e}")
        raise


def handle_export(payload: dict):
    """
    Export a linked summary to DOCX (with refs back to source PDFs).
    """
    try:
        project_id = payload["project"]
        doc_id = payload["document"]
        logger.info(f"[EXPORT] Exporting summary for doc {doc_id}")
        summary = payload["summary"]  # already generated JSON
        pdf_uri = payload["pdf_uri"]
        docx_bytes = exporter_docx.write_linked_summary(summary, pdf_uri)
        # TODO: save docx_bytes to storage
        logger.info(f"[EXPORT] Completed export for doc {doc_id}")
        return docx_bytes
    except Exception as e:
        logger.exception(f"[EXPORT] Failed: {e}")
        raise
