import os
import uuid

import boto3
from dotenv import load_dotenv
from fastapi import UploadFile

from ind_mgt_ai.models.response_data import S3FileResponse

load_dotenv()

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION"),
)

REGION = os.getenv("AWS_REGION")

BUCKET = os.getenv("S3_BUCKET")


async def push_to_s3(file: UploadFile, tenant_id: str, project_id: str) -> S3FileResponse:
    """
    Upload a file to S3.
    """
    return await _upload_to_s3(file, tenant_id, project_id)


async def _get_object(file: UploadFile, tenant_id: str, project_id: str) -> str:
    """
    Get a file from S3.
    """
    return await _put_object(file.file.read(), file.filename, tenant_id, project_id)


async def _upload_to_s3(file: UploadFile, tenant_id: str, project_id: str) -> S3FileResponse:
    key = f"{tenant_id}/{project_id}/{uuid.uuid4()}_{file.filename}"
    res = await s3.upload_fileobj(file.file, BUCKET, key)
    return S3FileResponse(
        version=res["VersionId"],
        file_name=file.filename,
        file_url=f"https://{REGION}.amazonaws.com/{BUCKET}/{key}",
    )


async def _put_object(
    bytes_: bytes, filename: str, tenant_id: str, project_id: str
) -> S3FileResponse:
    key = f"{tenant_id}/{project_id}/{uuid.uuid4()}_{filename}"
    res = await s3.put_object(Bucket=BUCKET, Key=key, Body=bytes_, ServerSideEncryption="aws:kms")
    return S3FileResponse(
        version=res["VersionId"],
        file_name=filename,
        file_url=f"https://{REGION}.amazonaws.com/{BUCKET}/{key}",
    )


def get_object(uri: str) -> bytes:
    """Fetch raw bytes from storage. Supports s3://bucket/key and local paths.
    - s3://BUCKET/KEY -> uses boto3 if available
    - file://... or absolute/relative path -> open locally
    """
    if uri.startswith("s3://"):
        if boto3 is None:
            raise RuntimeError("boto3 not available but s3:// URI was provided")
        _, _, rest = uri.partition("s3://")
        bucket, _, key = rest.partition("/")
        s3 = boto3.client("s3")
        obj = s3.get_object(Bucket=bucket, Key=key)
        return obj["Body"].read()
    if uri.startswith("file://"):
        path = uri.replace("file://", "", 1)
        with open(path, "rb") as f:
            return f.read()
    # Fallback: treat as local path
    if os.path.exists(uri):
        with open(uri, "rb") as f:
            return f.read()
    raise FileNotFoundError(f"Unsupported or missing URI: {uri}")
