"""Resume text extraction from PDF / DOCX / TXT files."""
from __future__ import annotations

import io
from typing import Tuple

import pdfplumber
from docx import Document


class ResumeParseError(Exception):
    pass


def extract_text(filename: str, file_bytes: bytes) -> str:
    """Return plain text extracted from a resume file."""
    name = (filename or "").lower()

    try:
        if name.endswith(".pdf"):
            return _extract_pdf(file_bytes)
        if name.endswith(".docx"):
            return _extract_docx(file_bytes)
        if name.endswith(".txt"):
            return file_bytes.decode("utf-8", errors="ignore")
    except Exception as exc:  # noqa: BLE001
        raise ResumeParseError(f"Failed to parse resume: {exc}") from exc

    raise ResumeParseError(
        "Unsupported file type. Please upload a PDF, DOCX, or TXT file."
    )


def _extract_pdf(data: bytes) -> str:
    chunks: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text.strip():
                chunks.append(text)
    return "\n".join(chunks).strip()


def _extract_docx(data: bytes) -> str:
    doc = Document(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip()).strip()
