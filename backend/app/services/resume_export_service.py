"""User-approved improved resume export service (.docx or .txt)."""

import io
from docx import Document

from app.schemas.resume import ResumeExportRequest


def build_approved_resume_bytes(payload: ResumeExportRequest) -> bytes:
    """
    Generate a downloadable DOCX or TXT file from user-reviewed and approved content only.
    Caller must enforce payload.user_confirmed_truthfulness == True.
    """
    if payload.format == "txt":
        sections = [
            "PROFESSIONAL SUMMARY",
            payload.approved_summary.strip(),
            "",
        ]
        if payload.approved_skills_line.strip():
            sections.extend(["SKILLS", payload.approved_skills_line.strip(), ""])
        sections.extend(["RESUME CONTENT", payload.edited_resume_body.strip()])
        return "\n".join(sections).encode("utf-8")

    doc = Document()
    doc.add_heading("Professional Summary", level=2)
    doc.add_paragraph(payload.approved_summary.strip())

    if payload.approved_skills_line.strip():
        doc.add_heading("Technical Skills", level=2)
        doc.add_paragraph(payload.approved_skills_line.strip())

    doc.add_heading("Experience, Education & Projects", level=2)
    for line in payload.edited_resume_body.splitlines():
        stripped = line.strip()
        if stripped:
            doc.add_paragraph(stripped)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
