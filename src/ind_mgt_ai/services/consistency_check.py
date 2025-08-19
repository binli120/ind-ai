import os

# No need to import List, use built-in list instead
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from utils.base_utils import load_prompt_template

prompt_template_str = load_prompt_template("consistency_check.j2")
llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))

CONSISTENCY_PROMPT = PromptTemplate.from_template(prompt_template_str)


def check_consistency(chunks: list[Document]):
    joined = "\n\n".join([f"{d.metadata.get('source', '')}: {d.page_content}" for d in chunks])
    prompt = CONSISTENCY_PROMPT.format(joined_chunks=joined)
    response = llm.invoke(prompt)
    return response
