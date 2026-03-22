from fastapi import FastAPI, UploadFile, File
from rag.image import extract_image_text
import shutil
import os

from rag.pdf import extract_pdf_text
from rag.rag_core import store_in_db, query_db

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


import boto3

s3 = boto3.client("s3")
BUCKET_NAME = "rag-project-bucket-123"

@app.post("/upload")
async def upload(file: UploadFile = File(...)):

    # ✅ Upload to S3
    s3.upload_fileobj(file.file, BUCKET_NAME, file.filename)

    # ✅ Create S3 URL
    file_url = f"https://{BUCKET_NAME}.s3.us-east-2.amazonaws.com/{file.filename}"

    # 🔥 Detect file type
    if file.filename.endswith(".pdf"):
        docs = extract_pdf_text(file_url)
        file_type = "PDF"

    elif file.filename.endswith((".png", ".jpg", ".jpeg")):
        docs = extract_image_text(file_url)   # 👈 IMPORTANT: URL, not path
        file_type = "Image"

        print("🔥 Extracted docs:", docs)
        if docs:
            print("🔥 First doc content:", docs[0].page_content)

    else:
        return {"error": "Unsupported file type"}

    for doc in docs:
        doc.metadata = {
            "source": file_url,   # 👈 store URL (better)
            "type": file_type
        }

    store_in_db(docs)

    return {
        "message": f"{file_type} processed successfully",
        "file_url": file_url
    }

@app.get("/ask")
def ask(query: str):
    answer = query_db(query)
    return {"answer": answer}