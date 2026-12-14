"""Tests for PDF/DOCX resume parsing, general audit, shortlist gap analysis, and application tracker."""

import io
import fitz
from docx import Document


def _make_sample_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 72), text)
    return doc.tobytes()


def _make_sample_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_resume_upload_validation_parsing_and_shortlist_analysis(test_client):
    client, _ = test_client
    reg = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Sneha Roy", "email": "sneha@example.com", "password": "TestPass123"},
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    # Reject fake PDF with invalid magic bytes
    bad_upload = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("fake.pdf", b"not-a-real-pdf", "application/pdf")},
        data={"ai_consent": "false"},
        headers=headers,
    )
    assert bad_upload.status_code == 400

    resume_text = (
        "Sneha Roy | sneha@example.com | github.com/sneha\n"
        "Education: B.Tech Computer Science, 2026, CGPA 8.7\n"
        "Technical Skills: Python, SQL, FastAPI, Git, React\n"
        "Projects:\n"
        "- Career API built with FastAPI and SQLite, improved latency by 35%.\n"
    )

    # Upload real PDF
    pdf_bytes = _make_sample_pdf_bytes(resume_text)
    pdf_up = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("sneha_resume.pdf", pdf_bytes, "application/pdf")},
        data={"ai_consent": "false"},
        headers=headers,
    )
    assert pdf_up.status_code == 201, pdf_up.text
    resume_id = pdf_up.json()["id"]
    assert pdf_up.json()["parse_status"] == "parsed"

    # Upload real DOCX as well
    docx_bytes = _make_sample_docx_bytes(resume_text)
    docx_up = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "sneha_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"ai_consent": "false"},
        headers=headers,
    )
    assert docx_up.status_code == 201
    assert docx_up.json()["parse_status"] == "parsed"

    # General Resume Audit (works cleanly even with no Gemini API key)
    audit = client.post(
        "/api/v1/resumes/analyze",
        json={"resume_id": resume_id, "ai_consent": False},
        headers=headers,
    )
    assert audit.status_code == 200
    audit_data = audit.json()
    assert audit_data["ai_provider_used"] == "deterministic_fallback"
    assert audit_data["overall_score"] > 0

    # 'Why Am I Not Getting Shortlisted?' Analysis against a custom real JD
    shortlist = client.post(
        "/api/v1/resumes/shortlist-analysis",
        json={
            "resume_id": resume_id,
            "custom_job_title": "Backend ML Engineer",
            "custom_job_description": (
                "We require Python, FastAPI, Docker, Kubernetes, PyTorch, and CI/CD pipelines. "
                "Bachelor degree in Computer Science required. 2+ years experience preferred."
            ),
            "ai_consent": False,
        },
        headers=headers,
    )
    assert shortlist.status_code == 200
    sr = shortlist.json()["shortlist_report"]
    assert sr is not None
    assert "Docker" in sr["missing_skills"]
    assert "PyTorch" in sr["missing_skills"]
    assert len(sr["requirement_comparison"]) > 0
    assert "possible gaps" in sr["disclaimer"].lower()

    # Export gated behind user truthfulness confirmation
    blocked_export = client.post(
        "/api/v1/resumes/export-approved",
        json={
            "resume_id": resume_id,
            "approved_summary": "CS graduate experienced in Python and FastAPI.",
            "approved_skills_line": "Python, FastAPI, SQL",
            "edited_resume_body": resume_text,
            "user_confirmed_truthfulness": False,
            "format": "docx",
        },
        headers=headers,
    )
    assert blocked_export.status_code == 400

    ok_export = client.post(
        "/api/v1/resumes/export-approved",
        json={
            "resume_id": resume_id,
            "approved_summary": "CS graduate experienced in Python and FastAPI.",
            "approved_skills_line": "Python, FastAPI, SQL",
            "edited_resume_body": resume_text,
            "user_confirmed_truthfulness": True,
            "format": "docx",
        },
        headers=headers,
    )
    assert ok_export.status_code == 200
    assert ok_export.content.startswith(b"PK")


def test_skill_gap_advisor_and_application_tracker(test_client):
    client, _ = test_client
    reg = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Kiran Patel", "email": "kiran@example.com", "password": "TestPass123"},
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    # Skill Gap Roadmap
    sg = client.post(
        "/api/v1/skill-gap/analyze",
        json={"target_role": "AI and Machine Learning Engineer", "ai_consent": False},
        headers=headers,
    )
    assert sg.status_code == 200
    sg_data = sg.json()
    assert len(sg_data["roadmap_7_day"]) > 0
    assert len(sg_data["roadmap_90_day"]) > 0
    assert len(sg_data["learning_resources"]) > 0

    # Career Advisor fallback chat
    chat = client.post(
        "/api/v1/advisor/chat",
        json={"message": "Which companies hire AIML freshers?", "ai_consent": False},
        headers=headers,
    )
    assert chat.status_code == 200
    assert "assistant_message" in chat.json()

    # Application Tracker CRUD & Analytics
    c1 = client.post(
        "/api/v1/applications",
        json={"company_name": "Microsoft", "job_role": "SDE Intern", "status": "Applied"},
        headers=headers,
    )
    assert c1.status_code == 201
    app_id = c1.json()["id"]

    u1 = client.patch(
        f"/api/v1/applications/{app_id}",
        json={"status": "Interview Scheduled", "interview_date": "2026-12-20"},
        headers=headers,
    )
    assert u1.status_code == 200
    assert u1.json()["status"] == "Interview Scheduled"

    stats = client.get("/api/v1/applications/analytics", headers=headers).json()
    assert stats["total_applications"] == 1
    assert stats["interviews"] == 1
