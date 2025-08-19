from pydantic import BaseModel


class PromptContext(BaseModel):
    title: str
    authors: list[str]
    abstract: str
    references: list[str]

