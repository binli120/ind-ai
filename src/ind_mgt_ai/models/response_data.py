from enum import Enum

from pydantic import BaseModel, Field


class Status(str, Enum):
    """Status."""

    SUCCESS = "success"
    FAILURE = "failure"


class EmbeddingResponse(BaseModel):
    """The Response for the Embedding endpoint."""

    status: Status = Field(Status.SUCCESS, title="Status", description="The status of the request.")
    files: list[str] = Field([], title="Files", description="The list of files that were embedded.")


class S3FileResponse(BaseModel):
    """The Response for the File endpoint."""

    status: Status = Field(Status.SUCCESS, title="Status", description="The status of the request.")
    file_name: str = Field(
        ..., title="File Name", description="The name of the file that was uploaded."
    )
    file_url: str = Field(..., title="File URL", description="The URL of the uploaded file.")
    metadata: dict = Field({}, title="Metadata", description="Metadata associated with the file.")


class FileResponse(BaseModel):
    """The Response for the File endpoint."""

    status: Status = Field(Status.SUCCESS, title="Status", description="The status of the request.")
    file_name: str = Field(
        ..., title="File Name", description="The name of the file that was uploaded."
    )
    file_url: str = Field(..., title="File URL", description="The URL of the uploaded file.")
    metadata: dict = Field({}, title="Metadata", description="Metadata associated with the file.")
