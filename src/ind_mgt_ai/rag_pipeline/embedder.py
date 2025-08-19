# rag_pipeline/embedder.py
from langchain.chains import RetrievalQA
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from utils.base_utils import load_prompt_template


def embed_documents(docs, collection_name: str):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(docs)
    vectordb = Chroma(
        collection_name=collection_name,
        embedding_function=OpenAIEmbeddings(),
        persist_directory="./chroma_store",
    )
    vectordb.add_documents(chunks)
    vectordb.persist()


def generate_summary(collection_name: str, query: str):
    vectordb = Chroma(
        collection_name=collection_name,
        embedding_function=OpenAIEmbeddings(),
        persist_directory="./chroma_store",
    )
    retriever = vectordb.as_retriever()

    llm = ChatOpenAI(temperature=0, model="gpt-4")
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=load_prompt_template("create_ref"),
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
    )
    return chain.run(query)
