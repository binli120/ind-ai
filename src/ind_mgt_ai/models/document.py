from typing import Optional

from pydantic import BaseModel


class DocumentMetadata(BaseModel):
    ind_number: str
    author: str
    doc_type: str
    versionId: Optional[str] = None
