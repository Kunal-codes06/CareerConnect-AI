"""Safe resume file validation and PDF/DOCX text extraction."""

import io
import zipfile
from pathlib import Path
from typing import Tuple

import fitz  # PyMuPDF
from docx import Document


ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def validate_resume_upload(
    filename: str, content: bytes, max_bytes: int
) -> Tuple[str, str]:
    """
    Validate file extension, size, and magic-byte signature.
    Returns (file_type, error_message) where error_message is empty if valid.
    """
    if not filename:
        return "", "Filename is required."

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return "", "Only PDF (.pdf) and Word (.docx) resume files are supported."

    if not content:
        return "", "Uploaded file is empty."

    if len(content) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        return "", f"File exceeds the maximum allowed size of {max_mb} MB."

    if ext == ".pdf":
        if not content.startswith(b"%PDF-"):
            return "", "Invalid PDF file signature. Please upload a genuine PDF document."
        return "pdf", ""

    if ext == ".docx":
        if not content.startswith(b"PK\x03\x04"):
            return "", "Invalid DOCX file signature. Please upload a genuine Word .docx document."
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                if "word/document.xml" not in zf.namelist():
                    return "", "The uploaded .docx archive does not contain a valid Word document."
        except zipfile.BadZipFile:
            return "", "Corrupted DOCX archive."
        return "docx", ""

    return "", "Unsupported file type."


def extract_resume_text(file_path: Path, file_type: str) -> Tuple[str, str]:
    """
    Extract plain text safely from a validated PDF or DOCX file.
    Returns (extracted_text, error_message).
    """
    try:
        if file_type == "pdf":
            text_chunks = []
            with fitz.open(str(file_path)) as doc:
                if doc.is_encrypted:
                    return "", "PDF is password-protected and cannot be parsed."
                for page in doc:
                    page_text = page.get_text("text") or ""
                    if page_text.strip():
                        text_chunks.append(page_text.strip())
            extracted = "\n\n".join(text_chunks).strip()
            if not extracted:
                return "", (
                    "No selectable text could be extracted from this PDF (it may be a scanned image). "
                    "Please upload a text-based PDF or DOCX file."
                )
            return extracted, ""

        if file_type == "docx":
            doc = Document(str(file_path))
            parts = []
            for p in doc.paragraphs:
                if p.text.strip():
                    parts.append(p.text.strip())
            for table in doc.tables:
                for row in table.rows:
                    row_vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_vals:
                        parts.append(" | ".join(row_vals))
            extracted = "\n".join(parts).strip()
            if not extracted:
                return "", "The DOCX document contains no readable text."
            return extracted, ""

        return "", f"Unsupported file type: {file_type}"
    except Exception as exc:
        return "", f"Resume parsing failed: {str(exc)}"
