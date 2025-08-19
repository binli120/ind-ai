# Author: Bin lee
# Email: blee@filynai.com
# Description: Utility functions for text processing and version comparison.
# Created_time: 08/07/2025
import re
import unicodedata
from ast import Dict
from importlib.metadata import PackageNotFoundError, version
from typing import Any, tuple

from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger
from packaging.version import parse as parse_version

from ind_mgt_ai.utils.constants import HDR_RE


def split_text(txt: str, chunk_size=500):
    """
    Split the input text into chunks.

    Args:
        txt (str): The input text to be split.
        chunk_size (int): The size of each chunk. Default is 500.

    Returns:
        list: A list of text chunks.
    """

    overlap = int(chunk_size * 0.15)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=lambda x: len(x),
        separators=["\n\n", "\n", ".", ",", " "],
    )

    return text_splitter.split_text(txt)


def remove_non_ascii(text: str) -> str:
    return re.sub(r"[^\x00-\x7F]+", "", text)


def remove_non_printable(text) -> str:
    # Replace any special Unicode whitespace characters with a regular space
    text = re.sub(r"[\u2000-\u200B\u202F\u205F\u3000]", " ", text)

    # Replace unusual line terminators with a single newline
    text = re.sub(r"[\u2028\u2029\r]", "\n", text)

    # Remove control characters, except newlines and tabs
    text = "".join(char for char in text if unicodedata.category(char)[0] != "C" or char in "\n\t")

    # Replace non-breaking spaces with regular spaces
    text = text.replace("\xa0", " ").strip()

    # Keep letters (including accented ones), numbers, spaces, newlines, tabs, and basic punctuation
    return re.sub(r"[^\w\s.,!?\-\n\t]", "", text, flags=re.UNICODE)


def get_installed_version(package_name: str) -> str:
    """
    Get the version of an installed package.

    Args:
        package_name (str): Name of the installed package

    Returns:
        str: Version string of the installed package

    Raises:
        PackageNotFoundError: If the package is not installed
    """
    try:
        return version(package_name)
    except PackageNotFoundError:
        raise PackageNotFoundError(f"Package '{package_name}' not found") from None


def compare_versions(version1: str, version2: str) -> int:
    """
    Compare two semantic versions.

    Args:
        version1 (str): First version string
        version2 (str): Second version string

    Returns:
        int: -1 if version1 < version2
              0 if version1 == version2
              1 if version1 > version2
    """
    v1 = parse_version(version1)
    v2 = parse_version(version2)

    if v1 < v2:
        return -1
    elif v1 > v2:
        return 1
    else:
        return 0


## Regular expression pattern to match <think>...</think> blocks
## some time we need to extract thinking content from AI responses
THINK_PATTERN = re.compile(r"<think>(.*?)</think>", re.DOTALL)


def parse_thinking_content(content: str) -> tuple[str, str]:
    """
    Parse message content to extract thinking content from <think> tags.

    Args:
        content (str): The original message content

    Returns:
        Tuple[str, str]: (thinking_content, cleaned_content)
            - thinking_content: Content from within <think> tags
            - cleaned_content: Original content with <think> blocks removed

    Example:
        >>> content = "<think>Let me analyze this</think>Here's my answer"
        >>> thinking, cleaned = parse_thinking_content(content)
        >>> print(thinking)
        "Let me analyze this"
        >>> print(cleaned)
        "Here's my answer"
    """
    # Input validation
    if not isinstance(content, str):
        return "", str(content) if content is not None else ""

    # Limit processing for very large content (100KB limit)
    if len(content) > 100000:
        return "", content

    # Find all thinking blocks
    thinking_matches = THINK_PATTERN.findall(content)

    if not thinking_matches:
        return "", content

    # Join all thinking content with double newlines
    thinking_content = "\n\n".join(match.strip() for match in thinking_matches)

    # Remove all <think>...</think> blocks from the original content
    cleaned_content = THINK_PATTERN.sub("", content)

    # Clean up extra whitespace
    cleaned_content = re.sub(r"\n\s*\n\s*\n", "\n\n", cleaned_content).strip()

    return thinking_content, cleaned_content


def clean_thinking_content(content: str) -> str:
    """
    Remove thinking content from AI responses, returning only the cleaned content.

    This is a convenience function for cases where you only need the cleaned
    content and don't need access to the thinking process.

    Args:
        content (str): The original message content with potential <think> tags

    Returns:
        str: Content with <think> blocks removed and whitespace cleaned

    Example:
        >>> content = "<think>Let me think...</think>Here's the answer"
        >>> clean_thinking_content(content)
        "Here's the answer"
    """
    _, cleaned_content = parse_thinking_content(content)
    return cleaned_content


def generic_extract(blob: bytes) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """Very simple generic extractor for non-PDF/DOCX types.
    Attempts UTF-8 decode; returns (text, tables, page_map).
    """
    try:
        text = blob.decode("utf-8", errors="ignore")
    except Exception:
        # As a last resort, treat as binary and return empty text
        text = ""
    tables: list[dict[str, Any]] = []
    page_map: dict[str, Any] = {}
    return text, tables, page_map


def topic_segment(text: str) -> list[Dict[str, Any]]:
    """Lightweight, deterministic topic segmentation.
    Splits on lines that look like numbered or ALL-CAPS headings.
    Returns: [{"label","span":(start,end),"ref_tag"}]
    """
    lines = text.splitlines()
    indices = []
    for i, line in enumerate(lines):
        if HDR_RE.match(line.strip()):
            indices.append(i)
    # Always include start if not present
    if 0 not in indices:
        indices = [0] + indices
    # Build sections
    sections: list[Dict[str, Any]] = []
    for idx, start_line in enumerate(indices):
        end_line = indices[idx + 1] if idx + 1 < len(indices) else len(lines)
        start = sum(len(l) + 1 for l in lines[:start_line])
        end = sum(len(l) + 1 for l in lines[:end_line])
        heading = lines[start_line].strip() if lines[start_line : start_line + 1] else "Section"
        ref_tag = f"ref{idx + 1}"
        sections.append(
            {
                "label": heading,
                "span": (start, end),
                "ref_tag": ref_tag,
            }
        )
    return sections


def save_sections(
    document_id: str, sections: list[Dict[str, Any]], page_map: Dict[str, Any]
) -> None:
    """Persist sections and page map. Stub implementation logs only.
    Replace with real DB inserts using SQLAlchemy.
    """
    logger.info("[INGEST] save_sections document_id=%s sections=%d", document_id, len(sections))
    # Example stub: place where you would call your ORM to persist
    # e.g., db.add(Section(...)); db.add(PageMap(...)); db.commit()
    _ = page_map  # unused in stub


def make_chunks(
    text: str, sections: list[Dict[str, Any]], max_chars: int = 2000, overlap: int = 200
) -> list[Dict[str, Any]]:
    """Chunk text for RAG while preserving traceability to the nearest section.
    Returns list of dicts: {"text","ref_tag","span"}
    """
    chunks: list[Dict[str, Any]] = []
    n = len(text)
    i = 0
    # Build quick index mapping of char position -> section ref_tag
    sec_bounds = [(s["span"][0], s["span"][1], s["ref_tag"]) for s in sections]
    sec_bounds.sort()

    def ref_for(pos: int) -> str:
        for s0, s1, r in sec_bounds:
            if s0 <= pos < s1:
                return r
        return sec_bounds[-1][2] if sec_bounds else "ref0"

    while i < n:
        j = min(i + max_chars, n)
        chunk_text = text[i:j]
        ref_tag = ref_for(i)
        chunks.append(
            {
                "text": chunk_text,
                "ref_tag": ref_tag,
                "span": (i, j),
            }
        )
        if j == n:
            break
        i = max(0, j - overlap)
    return chunks
