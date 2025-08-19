import asyncio
import os
import shutil
import tempfile
from pathlib import Path

import aiofiles
from fastapi import (
    APIRouter,
    File,  # Add this import at the top if not present
    Form,
    HTTPException,
    UploadFile,
    status,
)
from loguru import logger
from mistralai import EmbeddingResponse

from ind_mgt_ai.models.document import DocumentMetadata
from ind_mgt_ai.services.langchain_rag import extract_text_and_split, store_doc_embeddings
from ind_mgt_ai.services.openai_service import summarize_sections
from ind_mgt_ai.services.s3_service import upload_to_s3
from ind_mgt_ai.utils.base_utils import create_tmp_folder

router = APIRouter()


@router.post("/upload")
async def upload_document(
    file: UploadFile,
    ind_number: str = Form(...),
    author: str = Form(...),
    doc_type: str = Form(...),
):
    metadata = DocumentMetadata(ind_number=ind_number, author=author, doc_type=doc_type)

    # Save file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{file.filename}") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    # Upload to S3
    s3_url = await upload_to_s3(file)

    # Trigger RAG indexing
    chunk_count = store_doc_embeddings(tmp_path, metadata.model_dump())

    sections = extract_text_and_split(tmp_path)
    summaries = summarize_sections(sections[:5])  # limit to 5 chunks for preview

    # You could persist this to DB or return immediately
    # Clean up local file
    os.remove(tmp_path)

    return {
        "status": "uploaded",
        "s3_url": s3_url,
        "embedded_chunks": chunk_count,
        "metadata": metadata.model_dump(),
    }


async def post_documents(
    files: list[UploadFile] = File(description="A list of files to upload"),
) -> EmbeddingResponse:
    collection_name = os.getenv("CHROMA_COLLECTION_NAME")
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files were uploaded.",
        )
    logger.info(f"Starting embedding process for {len(files)} documents.")
    tmp_dir = create_tmp_folder()
    file_names = []
    write_tasks = []

    for file in files:
        if not file.filename:
            # This case is unlikely with FastAPI's UploadFile but good for safety
            logger.warning("Skipping an upload that had no filename.")
            continue
        file_path = Path(tmp_dir) / file.filename
        file_names.append(file.filename)
        task = asyncio.create_task(_process_and_write_file(file, file_path))
        write_tasks.append(task)

    try:
        await asyncio.gather(*write_tasks)
    except OSError as e:
        # This catches errors from _write_file_to_disk
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A file writing error occurred on the server.",
        ) from e

    # Consider running this in a thread if it's a blocking CPU-bound operation
    service = EmbeddingManagement(collection_name=collection_name)


async def _process_and_write_file(file: UploadFile, file_path: Path) -> None:
    """Reads the content of an uploaded file and writes it to disk."""
    file_content = await file.read()
    await _write_file_to_disk(file_path, file_content)


async def _write_file_to_disk(file_path: Path, file_content: bytes) -> None:
    """Asynchronously writes file content to a specified path using aiofiles.

    This avoids blocking the event loop.
    """
    try:
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)
        logger.info(f"Successfully wrote file: {file_path}")
    except OSError as e:
        logger.error(f"Error writing file {file_path}: {e}")
        # Re-raising allows the global exception handler to catch it
        raise
