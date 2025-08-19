import os
import boto3
import tempfile
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.docstore.document import Document
from PyPDF2 import PdfReader
import pandas as pd
import docx
import textract
import pyreadstat
from bs4 import BeautifulSoup
from PIL import Image
import pytesseract

# === Load Environment ===
load_dotenv()

S3_BUCKET = os.getenv("S3_BUCKET")
S3_FOLDER = os.getenv("S3_FOLDER", "demo/")
CHROMA_DIR = os.getenv("CHROMA_DIR", "chroma_index")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# === Init AWS and LangChain ===
s3 = boto3.client("s3")
embeddings = OpenAIEmbeddings()
chroma = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

# === Supported Extensions ===
SUPPORTED_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".txt", ".csv", ".xls", ".xlsx",
    ".rtf", ".xpt", ".xml", ".sas", ".jpg"
}

# === Fingerprint ===
def compute_fingerprint(file_path):
    with open(file_path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def already_indexed(fingerprint):
    return chroma._collection.count_documents({"metadata.fingerprint": fingerprint}) > 0

# === S3 Handling ===
def list_s3_files(bucket, prefix):
    response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    return [
        obj["Key"]
        for obj in response.get("Contents", [])
        if Path(obj["Key"]).suffix.lower() in SUPPORTED_EXTENSIONS
    ]

# === File Parsers ===
def extract_text(file_path: str, ext: str) -> str:
    ext = ext.lower()
    try:
        if ext == ".pdf":
            reader = PdfReader(file_path)
            return "\n\n".join([page.extract_text() or "" for page in reader.pages])
        elif ext in [".xls", ".xlsx", ".csv"]:
            df = pd.read_excel(file_path) if ext in [".xls", ".xlsx"] else pd.read_csv(file_path)
            return df.to_string()
        elif ext == ".docx":
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])
        elif ext == ".doc":
            return textract.process(file_path).decode("utf-8")
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        elif ext == ".rtf":
            return textract.process(file_path).decode("utf-8")
        elif ext == ".xpt":
            df, _ = pyreadstat.read_xport(file_path)
            return df.to_string()
        elif ext == ".sas":
            df, _ = pyreadstat.read_sas7bdat(file_path)
            return df.to_string()
        elif ext == ".xml":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                soup = BeautifulSoup(f.read(), "lxml")
                return soup.get_text()
        elif ext == ".jpg":
            image = Image.open(file_path)
            return pytesseract.image_to_string(image)
    except Exception as e:
        print(f"⚠️ Failed to parse {file_path} ({ext}): {e}")
        return ""
    return ""

# === Index Logic ===
def index_file_from_s3(s3_key):
    print(f"Downloading {s3_key}")
    ext = Path(s3_key).suffix.lower()

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp_file:
        s3.download_file(S3_BUCKET, s3_key, tmp_file.name)
        fingerprint = compute_fingerprint(tmp_file.name)

        if already_indexed(fingerprint):
            print(f"✔️ Already indexed: {s3_key}")
            return

        text = extract_text(tmp_file.name, ext)
        if not text.strip():
            print(f"No text extracted from: {s3_key}")
            return

        chunks = text_splitter.split_text(text)
        chroma.add_texts(
            texts=chunks,
            metadatas=[{"source": s3_key, "fingerprint": fingerprint}] * len(chunks)
        )
        chroma.persist()
        print(f"✅ Indexed {len(chunks)} chunks from {s3_key}")
        os.remove(tmp_file.name)

# === Main ===
def main():
    print("🔍 Searching for new documents in S3...")
    s3_keys = list_s3_files(S3_BUCKET, S3_FOLDER)
    print(f"🗂️ Found {len(s3_keys)} supported files")

    for s3_key in s3_keys:
        try:
            index_file_from_s3(s3_key)
        except Exception as e:
            print(f"Error indexing {s3_key}: {e}")

if __name__ == "__main__":
    main()