# src/ind_mgt_ai/utils/prompt_loader.py

import hashlib
import uuid
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from loguru import logger

from ind_mgt_ai.models.prompt_context import PromptContext

# Default context to use if none provided
DEFAULT_CONTEXT = PromptContext(
    title="Untitled Research",
    authors=["Unknown Authors"],
    abstract="No abstract provided.",
    references=[],
)


def load_prompt_template(template_name: str, context: PromptContext = None) -> str:
    """
    Load a Jinja2 prompt template by file name from the prompts directory.

    Args:
        template_name (str): The name of the template file (e.g., 'consistency_check.j2').

    Returns:
        str: The content of the template file as a string.
        :param template_name:
        :param context:
    """
    project_root = Path(__file__).resolve().parent.parent
    env = Environment(loader=FileSystemLoader(project_root / "prompts"))

    # Load the Jinja2 template
    template = env.get_template(template_name)

    # Use default context if none provided
    context = context or DEFAULT_CONTEXT

    # Render and return the prompt
    return template.render(context)


def create_tmp_folder() -> str:
    """Creates a temporary folder for files to store.

    Returns
    -------
        str: The directory name.

    """
    # Create a temporary folder to save the files
    tmp_dir = Path.cwd() / f"tmp_{uuid.uuid4()}"
    try:
        tmp_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created new folder {tmp_dir}.")
    except ValueError as e:
        logger.error(f"Failed to create directory {tmp_dir}. Error: {e}")
        raise
    return str(tmp_dir)


# sha256 to String
def sha256_bytes(b: bytes) -> str:
    """Computes the SHA-256 hash of the given bytes.

    Args:
        b (bytes): The input bytes to hash.

    Returns
    -------
        str: The hexadecimal representation of the SHA-256 hash.
    """
    h = hashlib.sha256()
    h.update(b)
    return h.hexdigest()
