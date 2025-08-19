# from ultra-simple-config import load_config  # Removed due to unresolved import
import hashlib
from typing import Optional

from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, PyPDFium2Loader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger

# from omegaconf import DictConfig
from openai import OpenAI

client = OpenAI()


class EmbeddingManagement:
    def __init__(self, cfg: DictConfig, collection_name: Optional[str] = None):
        super().__init__()
        self.collection_name = collection_name
        # self.cfg = cfg
        if collection_name:
            self.collection_name = collection_name
            # Initialize vector database (Chroma in local dir, can be swapped with real DB)
        persist_dir = getattr(cfg, "chroma_dir", ".chroma")
        self.vector_db = Chroma(
            collection_name=self.collection_name,
            persist_directory=persist_dir,
            embedding_function=embed_texts,
        )

        # def embed_documents(self, directory: str, file_ending: str = ".pdf") -> None:
        """Embeds the documents in the given directory.
        Args:
        ----
            directory (str): PDF Directory.
            file_ending (str): File ending of the documents.
        """
        # TODO: refactor to use markdownit
        docs = []
        if file_ending == ".pdf":
            import glob

            pdf_files = glob.glob(f"{directory}/*{file_ending}")
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=750,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", ".", "!"],
            )
            for pdf_file in pdf_files:
                pdf_loader = PyPDFium2Loader(pdf_file)
                docs.extend(pdf_loader.load_and_split(splitter))
        elif file_ending == ".txt":
            text_loader = DirectoryLoader(directory, glob="*" + file_ending, loader_cls=TextLoader)
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=750,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", ".", "!"],
            )
            docs = text_loader.load_and_split(splitter)
        else:
            msg = "File ending not supported."
            raise ValueError(msg)
        logger.info(f"Loaded {len(docs)} documents.")
        text_list = [doc.page_content for doc in docs]
        metadata_list = [doc.metadata for doc in docs]
        for m in metadata_list:
            # only when there are / in the source
            if "/" in m["source"]:
                m["source"] = m["source"].split("/")[-1]
            self.vector_db.add_texts(texts=text_list, metadatas=metadata_list)
            logger.info("SUCCESS: Texts embedded.")

    def embed_texts(texts: list[str]) -> list[list[float]]:
        resp = client.embeddings.create(model="text-embedding-3-large", input=texts)

        return [d.embedding for d in resp.data]

    def sha(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def upsert_chunks(chunks, meta_common):
        ids = [sha(c["text"] + c["section_path"] + c["version"]) for c in chunks]
        embeddings = embed_texts([c["text"] for c in chunks])
        metadatas = [
            {
                **meta_common,
                **{
                    "doc_id": c["doc_id"],
                    "version": c["version"],
                    "section_path": c["section_path"],
                    "page_start": c.get("page_start"),
                    "page_end": c.get("page_end"),
                },
            }
            for c in chunks
        ]
        documents = [c["text"] for c in chunks]
        collection.upsert(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)

    def search(query, customer_id, doc_filter=None, k=15):
        q_emb = embed_texts([query])[0]
        where = {"customer_id": customer_id}
        if doc_filter:  # e.g., {"doc_type": "Module2_4", "active": True}
            where.update(doc_filter)
        res = collection.query(query_embeddings=[q_emb], n_results=k, where=where)
        return list(zip(res["documents"][0], res["metadatas"][0], res["ids"][0]))
