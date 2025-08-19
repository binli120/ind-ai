# rag_pipeline/summarizer.py
from langchain.chat_models import ChatOpenAI
from langchain.chains import RetrievalQA
from langchain.vectorstores import Chroma
from langchain.prompts import PromptTemplate
from langchain_openai import OpenAIEmbeddings

from ind_mgt_ai.utils.base_utils import load_prompt_template


def generate_summary(collection_name: str, query: str):
    vectordb = Chroma(
        collection_name=collection_name,
        embedding_function=OpenAIEmbeddings(),
        persist_directory="./chroma_store"
    )
    retriever = vectordb.as_retriever()

    llm = ChatOpenAI(temperature=0, model="gpt-4")
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=load_prompt_template("qa_summary.j2")
    )
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt}
    )
    return chain.run(query)
