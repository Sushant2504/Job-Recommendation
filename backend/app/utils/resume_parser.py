from io import BytesIO

import pdfplumber
from docx import Document


KNOWN_SKILLS = [
    "python",
    "java",
    "javascript",
    "react",
    "node",
    "sql",
    "postgresql",
    "mysql",
    "fastapi",
    "django",
    "machine learning",
    "data science",
    "pandas",
    "numpy",
    "docker",
    "aws",
    "git",
]


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(BytesIO(file_bytes)) as document:
        for page in document.pages:
            text_parts.append(page.extract_text() or "")
    return "\n".join(part for part in text_parts if part).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = Document(BytesIO(file_bytes))
    return "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text).strip()


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    if lower_name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)

    return file_bytes.decode("utf-8", errors="ignore").strip()


def extract_skills(text: str):
    lowered_text = text.lower()
    return [skill for skill in KNOWN_SKILLS if skill in lowered_text]
