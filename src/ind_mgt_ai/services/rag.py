# services/rag.py
from chromadb import PersistentClient
from openai import OpenAI

client = OpenAI()

chroma = PersistentClient(path="./chroma")


def collection(tenant_id: str, project_id: str):
    return chroma.get_or_create_collection(name=f"{tenant_id}:{project_id}")


def embed_chunks(project_id: str, document_id: str, chunks: list[dict]):
    texts = [c["text"] for c in chunks]
    metas = [
        {"document_id": document_id, "ref_tag": c["ref_tag"], "span": c["span"]} for c in chunks
    ]
    ids = [f"{document_id}:{i}" for i, _ in enumerate(chunks)]
    emb = client.embeddings.create(model="text-embedding-3-large", input=texts)  # or -small
    collection(...).upsert(
        ids=ids, embeddings=[e.embedding for e in emb.data], metadatas=metas, documents=texts
    )


# services/rag.py
from chromadb import PersistentClient
from openai import OpenAI

client = OpenAI()

chroma = PersistentClient(path="./chroma")


def collection(tenant_id: str, project_id: str):
    return chroma.get_or_create_collection(name=f"{tenant_id}:{project_id}")


def embed_chunks(project_id: str, document_id: str, chunks: list[dict]):
    texts = [c["text"] for c in chunks]
    metas = [
        {"document_id": document_id, "ref_tag": c["ref_tag"], "span": c["span"]} for c in chunks
    ]
    ids = [f"{document_id}:{i}" for i, _ in enumerate(chunks)]
    emb = client.embeddings.create(model="text-embedding-3-large", input=texts)  # or -small
    collection(...).upsert(
        ids=ids, embeddings=[e.embedding for e in emb.data], metadatas=metas, documents=texts
    )
