"""Secure resume upload, analysis, 'Why Am I Not Getting Shortlisted?', and export endpoints."""

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.agents.resume_analysis_agent import ResumeAnalysisAgent
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.job import Job
from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis, ResumeFile
from app.models.user import User
from app.schemas.resume import (
    ResumeAnalysisRequest,
    ResumeAnalysisResponse,
    ResumeExportRequest,
    ResumeFileResponse,
    ShortlistAnalysisRequest,
    ShortlistGapReportSchema,
)
from app.services.resume_export_service import build_approved_resume_bytes
from app.utils.resume_parser import extract_resume_text, validate_resume_upload

router = APIRouter(prefix="/resumes", tags=["Resume & Shortlist Analyzer"])


def _serialize_resume(rf: ResumeFile) -> ResumeFileResponse:
    return ResumeFileResponse(
        id=rf.id,
        original_filename=rf.original_filename,
        file_type=rf.file_type,
        file_size_bytes=rf.file_size_bytes,
        parse_status=rf.parse_status,
        parse_error=rf.parse_error,
        ai_consent_granted=rf.ai_consent_granted,
        ai_consent_at=rf.ai_consent_at,
        extracted_preview=(rf.extracted_text or "")[:500],
        created_at=rf.created_at,
    )


def _serialize_analysis(ra: ResumeAnalysis) -> ResumeAnalysisResponse:
    shortlist_obj = (
        ShortlistGapReportSchema(**ra.shortlist_report)
        if ra.shortlist_report
        else None
    )
    return ResumeAnalysisResponse(
        id=ra.id,
        resume_id=ra.resume_id,
        job_id=ra.job_id,
        analysis_type=ra.analysis_type,
        job_title_context=ra.job_title_context,
        overall_score=ra.overall_score,
        section_presence=ra.section_presence or {},
        strengths=ra.strengths or [],
        weaknesses=ra.weaknesses or [],
        missing_sections=ra.missing_sections or [],
        skill_recommendations=ra.skill_recommendations or [],
        improvement_suggestions=ra.improvement_suggestions or [],
        project_recommendations=ra.project_recommendations or [],
        improved_summary_suggestion=ra.improved_summary_suggestion,
        shortlist_report=shortlist_obj,
        ai_provider_used=ra.ai_provider_used,
        created_at=ra.created_at,
    )


@router.post("/upload", response_model=ResumeFileResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    ai_consent: bool = Form(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Validate, securely store (private per user), and extract text from a PDF or DOCX resume."""
    settings = get_settings()
    raw_bytes = await file.read()

    file_type, err = validate_resume_upload(
        file.filename or "", raw_bytes, settings.max_resume_bytes
    )
    if err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)

    user_dir = settings.upload_path / f"user_{current_user.id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex}.{file_type}"
    dest_path = (user_dir / stored_filename).resolve()

    # Path traversal protection
    if settings.upload_path.resolve() not in dest_path.parents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid storage path.",
        )

    dest_path.write_bytes(raw_bytes)
    extracted_text, parse_err = extract_resume_text(dest_path, file_type)

    now = datetime.now(timezone.utc)
    if ai_consent:
        current_user.ai_processing_consent = True
        current_user.ai_consent_updated_at = now

    resume_record = ResumeFile(
        user_id=current_user.id,
        original_filename=Path(file.filename or f"resume.{file_type}").name,
        stored_filename=stored_filename,
        file_path=str(dest_path),
        file_type=file_type,
        file_size_bytes=len(raw_bytes),
        extracted_text=extracted_text,
        parse_status="parsed" if not parse_err else "failed",
        parse_error=parse_err or None,
        ai_consent_granted=bool(ai_consent),
        ai_consent_at=now if ai_consent else None,
    )
    db.add(resume_record)
    db.commit()
    db.refresh(resume_record)
    return _serialize_resume(resume_record)


@router.get("", response_model=List[ResumeFileResponse])
def list_my_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List only the authenticated user's uploaded resumes."""
    rows = (
        db.query(ResumeFile)
        .filter(ResumeFile.user_id == current_user.id)
        .order_by(ResumeFile.created_at.desc())
        .all()
    )
    return [_serialize_resume(r) for r in rows]


@router.get("/analyses", response_model=List[ResumeAnalysisResponse])
def list_my_analyses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List saved resume audit and shortlist analyses for the authenticated user."""
    rows = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .limit(30)
        .all()
    )
    return [_serialize_analysis(r) for r in rows]


@router.get("/{resume_id}/text")
def get_resume_extracted_text(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve extracted text for a user's own resume so they can review or edit suggestions."""
    rf = (
        db.query(ResumeFile)
        .filter(ResumeFile.id == resume_id, ResumeFile.user_id == current_user.id)
        .first()
    )
    if not rf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    return {
        "id": rf.id,
        "original_filename": rf.original_filename,
        "parse_status": rf.parse_status,
        "parse_error": rf.parse_error,
        "extracted_text": rf.extracted_text,
    }


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a resume belonging to the authenticated user."""
    rf = (
        db.query(ResumeFile)
        .filter(ResumeFile.id == resume_id, ResumeFile.user_id == current_user.id)
        .first()
    )
    if not rf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    try:
        p = Path(rf.file_path)
        if p.exists():
            p.unlink()
    except OSError:
        pass
    db.delete(rf)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/analyze", response_model=ResumeAnalysisResponse)
def analyze_resume(
    payload: ResumeAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run general resume audit; sends text to Gemini only when explicit consent is granted."""
    rf = (
        db.query(ResumeFile)
        .filter(ResumeFile.id == payload.resume_id, ResumeFile.user_id == current_user.id)
        .first()
    )
    if not rf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    if rf.parse_status != "parsed" or not rf.extracted_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=rf.parse_error or "Resume text could not be extracted.",
        )

    if payload.ai_consent:
        rf.ai_consent_granted = True
        rf.ai_consent_at = datetime.now(timezone.utc)
        current_user.ai_processing_consent = True
        current_user.ai_consent_updated_at = rf.ai_consent_at

    use_gemini = bool(payload.ai_consent or rf.ai_consent_granted)
    profile = (
        db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    )

    agent = ResumeAnalysisAgent()
    result = agent.analyze_general_resume(
        resume_text=rf.extracted_text,
        profile=profile,
        use_gemini=use_gemini,
    )

    record = ResumeAnalysis(
        user_id=current_user.id,
        resume_id=rf.id,
        analysis_type="general",
        overall_score=result["overall_score"],
        section_presence=result["section_presence"],
        strengths=result["strengths"],
        weaknesses=result["weaknesses"],
        missing_sections=result["missing_sections"],
        skill_recommendations=result["skill_recommendations"],
        improvement_suggestions=result["improvement_suggestions"],
        project_recommendations=result["project_recommendations"],
        improved_summary_suggestion=result["improved_summary_suggestion"],
        ai_provider_used=result["ai_provider_used"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_analysis(record)


@router.post("/shortlist-analysis", response_model=ResumeAnalysisResponse)
def analyze_why_not_shortlisted(
    payload: ShortlistAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run 'Why Am I Not Getting Shortlisted?' comparison against a real job vacancy or pasted JD."""
    rf = (
        db.query(ResumeFile)
        .filter(ResumeFile.id == payload.resume_id, ResumeFile.user_id == current_user.id)
        .first()
    )
    if not rf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    if rf.parse_status != "parsed" or not rf.extracted_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=rf.parse_error or "Resume text could not be extracted.",
        )

    job_obj = None
    if payload.job_id is not None:
        job_obj = db.query(Job).filter(Job.id == payload.job_id).first()
        if not job_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected job vacancy not found.")
        job_title = f"{job_obj.title} — {job_obj.company_name}"
        job_description = job_obj.description_plain
    elif payload.custom_job_description and payload.custom_job_description.strip():
        job_title = (payload.custom_job_title or "Target Job Vacancy").strip()
        job_description = payload.custom_job_description.strip()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Select a job vacancy or provide a real job description to compare against.",
        )

    if payload.ai_consent:
        rf.ai_consent_granted = True
        rf.ai_consent_at = datetime.now(timezone.utc)
        current_user.ai_processing_consent = True
        current_user.ai_consent_updated_at = rf.ai_consent_at

    use_gemini = bool(payload.ai_consent or rf.ai_consent_granted)
    profile = (
        db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    )

    agent = ResumeAnalysisAgent()
    report, ai_provider = agent.analyze_shortlist_gap(
        resume_text=rf.extracted_text,
        job_title=job_title,
        job_description=job_description,
        job_obj=job_obj,
        profile=profile,
        use_gemini=use_gemini,
    )

    record = ResumeAnalysis(
        user_id=current_user.id,
        resume_id=rf.id,
        job_id=job_obj.id if job_obj else None,
        analysis_type="shortlist_gap",
        job_title_context=job_title,
        overall_score=report.resume_vs_job_match_score,
        section_presence=agent.detect_sections(rf.extracted_text),
        strengths=report.strong_matching_areas,
        weaknesses=report.weak_resume_sections,
        missing_sections=[],
        skill_recommendations=report.missing_skills,
        improvement_suggestions=report.specific_resume_improvement_suggestions,
        project_recommendations=report.recommended_projects,
        shortlist_report=report.model_dump(),
        ai_provider_used=ai_provider,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_analysis(record)


@router.post("/export-approved")
def export_approved_resume(
    payload: ResumeExportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Allow download of an improved resume ONLY after explicit user review & truthfulness confirmation."""
    rf = (
        db.query(ResumeFile)
        .filter(ResumeFile.id == payload.resume_id, ResumeFile.user_id == current_user.id)
        .first()
    )
    if not rf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    if not payload.user_confirmed_truthfulness:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please review all edits and confirm that every statement is accurate before downloading.",
        )

    file_bytes = build_approved_resume_bytes(payload)
    if payload.format == "txt":
        return Response(
            content=file_bytes,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="CareerConnect_Approved_Resume.txt"'},
        )
    return Response(
        content=file_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="CareerConnect_Approved_Resume.docx"'},
    )
