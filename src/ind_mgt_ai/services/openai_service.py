import loguru
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from typing import List
import os

from ind_mgt_ai.utils.base_utils import load_prompt_template

# Load the Jinja2 environment and template
jinja_template = load_prompt_template("summary.j2")
# Create the LLM
llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))

# Render the template as a string compatible with PromptTemplate
SUMMARY_PROMPT = PromptTemplate.from_template(jinja_template)


def summarize_sections(docs: List[Document]) -> List[dict]:
    results = []
    for doc in docs:
        prompt = SUMMARY_PROMPT.format(section_text=doc.page_content)
        response = llm.invoke(prompt)
        results.append({
            "text": doc.page_content,
            "summary": response,
            "metadata": doc.metadata
        })
    return results
