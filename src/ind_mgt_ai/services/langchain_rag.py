import os
from typing import Union

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import Docx2txtLoader, PyMuPDFLoader
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import SecretStr

load_dotenv()

OPENAI_KEY = os.getenv("OPENAI_API_KEY")


llm = ChatOpenAI(
    model="gpt-4o", temperature=0, api_key=SecretStr(OPENAI_KEY) if OPENAI_KEY else None
)
embedding = OpenAIEmbeddings(
    model="text-embedding-3-large", api_key=SecretStr(OPENAI_KEY) if OPENAI_KEY else None
)

# ChromaDB store
CHROMA_DIR = os.getenv("CHROMADB_DIR", "./chroma")
vectorstore = Chroma(persist_directory=CHROMA_DIR, embedding_function=embedding)

# Text splitter
splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

loader: Union[PyMuPDFLoader, Docx2txtLoader]


def extract_text_and_split(path: str) -> list[Document]:
    if path is None:
        return []

    try:
        from langchain_community.document_loaders import (
            Docx2txtLoader,
            PyMuPDFLoader,
        )
    except Exception as e:
        raise ImportError(
            "Optional document loaders not available. Install 'langchain-community'"
            " and the necessary extras (e.g., pymupdf, docx2txt)"
        ) from e

    if path.endswith(".pdf"):
        docs = PyMuPDFLoader(path).load()
    elif path.endswith(".docx"):
        docs = Docx2txtLoader(file_path=path).load()
    else:
        raise ValueError("Unsupported file format: expected .pdf or .docx")

    return splitter.split_documents(docs)


def store_doc_embeddings(path: str, metadata: dict):
    documents = extract_text_and_split(path)
    for doc in documents:
        doc.metadata.update(metadata)

    vectorstore.add_documents(documents)
    # no need to call vectorstore.persist()
    return len(documents)


def search_similar_chunks(query: str, k: int = 5):
    results = vectorstore.similarity_search(query, k=k)
    return results
