import io
from typing import Optional

from PyPDF2 import PdfReader


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages).strip()


def extract_text_from_upload(filename: str, content: bytes) -> str:
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        return extract_text_from_pdf(content)
    if lower_name.endswith((".txt", ".md")):
        return content.decode("utf-8", errors="ignore").strip()
    raise ValueError("Unsupported file type. Upload PDF or TXT.")
