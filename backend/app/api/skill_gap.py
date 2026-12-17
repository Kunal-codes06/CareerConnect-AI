"""Skill Gap Analysis and 7/30/60/90-day career roadmap endpoints."""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.agents.skill_gap_agent import SkillGapAgent
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.job import Job
from app.models.profile import StudentProfile
from app.models.skill_gap import SkillGapReport
from app.models.user import User
from app.schemas.skill_gap import SkillGapReportResponse, SkillGapRequest

router = APIRouter(prefix="/skill-gap", tags=["Skill Gap & Roadmap"])


@router.post("/analyze", response_model=SkillGapReportResponse)
def generate_skill_gap_report(
    payload: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze user skills against real retrieved jobs for target_role and generate 7/30/60/90-day roadmaps."""
    profile = (
        db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    )

    role_tokens = [t.strip() for t in payload.target_role.split() if len(t.strip()) >= 2]
    q = db.query(Job).filter(Job.is_active == True)  # noqa: E712
    if role_tokens:
        filters = [Job.title.ilike(f"%{tok}%") for tok in role_tokens[:3]] + [
            Job.category.ilike(f"%{tok}%") for tok in role_tokens[:3]
        ]
        q = q.filter(or_(*filters))
    relevant_jobs = q.limit(25).all()

    if payload.ai_consent and not current_user.ai_processing_consent:
        current_user.ai_processing_consent = True
        current_user.ai_consent_updated_at = datetime.now(timezone.utc)

    agent = SkillGapAgent()
    use_gemini = bool(payload.ai_consent or current_user.ai_processing_consent)
    result = agent.analyze(
        profile=profile,
        target_role=payload.target_role.strip(),
        relevant_jobs=relevant_jobs,
        use_gemini=use_gemini,
    )

    report = SkillGapReport(user_id=current_user.id, **result)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/reports", response_model=List[SkillGapReportResponse])
def list_my_skill_gap_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List past skill gap and roadmap reports for the authenticated user."""
    return (
        db.query(SkillGapReport)
        .filter(SkillGapReport.user_id == current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .limit(15)
        .all()
    )
