from chromadb.config import Settings
from langchain_chroma import Chroma

from ind_mgt_ai.config import Config


def initialize_chroma_vector_db(
    collection_name: str, embedding_function=None, persist_directory=".chroma_db"
):
    """
    Initializes a Chroma vector database.

    Args:
        collection_name (str): Name of the Chroma collection.
        embedding_function: Embedding function to use (optional).
        persist_directory (str): Directory to persist Chroma data.

    Returns:
        Chroma: Initialized Chroma vector store.
    """
    chroma_client = Chroma(
        collection_name=collection_name,
        embedding_function=embedding_function,
        client_settings=Settings(
            persist_directory=persist_directory,
        ),
    )
    return chroma_client


def initialize_all_vector_dbs(config: Config) -> None:
    """Initializes all vector dbs."""
    initialize_chroma_vector_db(
        collection_name=config.chroma_collection_name,
        embedding_function=None,
        persist_directory=config.chroma_persistent_directory,
    )
