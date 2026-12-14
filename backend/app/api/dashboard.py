"""Personalized dashboard aggregation and system integration status endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.job_matching_agent import JobMatchingAgent
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.application import Application, SavedJob
from app.models.job import Job
from app.models.resume import ResumeAnalysis, ResumeFile
from app.models.skill_gap import SkillGapReport
from app.models.user import User
from app.services.profile_service import calculate_profile_completion, get_or_create_profile

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("")
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Aggregate strictly real user and verified job statistics for the dashboard."""
    settings = get_settings()
    profile = get_or_create_profile(db, current_user)
    completion = calculate_profile_completion(profile)

    active_jobs = (
        db.query(Job)
        .filter(Job.is_active == True)  # noqa: E712
        .order_by(Job.last_verified_at.desc())
        .limit(60)
        .all()
    )
    matcher = JobMatchingAgent()
    scored_jobs = [matcher.score_job(profile, j) for j in active_jobs]
    scored_jobs.sort(key=lambda r: r.match_score, reverse=True)

    matching_internships = sum(
        1 for j in active_jobs if j.employment_type == "Internship"
    )
    full_time_count = sum(
        1 for j in active_jobs if j.employment_type == "Full-time"
    )
    saved_count = (
        db.query(SavedJob).filter(SavedJob.user_id == current_user.id).count()
    )
    apps = (
        db.query(Application)
        .filter(Application.user_id == current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    upcoming_interviews = [
        {
            "id": a.id,
            "company_name": a.company_name,
            "job_role": a.job_role,
            "date": a.interview_date,
            "status": a.status,
        }
        for a in apps
        if a.interview_date
    ][:5]

    upcoming_deadlines = [
        {
            "job_id": j.id,
            "title": j.title,
            "company_name": j.company_name,
            "deadline": j.application_deadline,
        }
        for j in active_jobs
        if j.application_deadline
    ][:5]

    latest_skill_gap = (
        db.query(SkillGapReport)
        .filter(SkillGapReport.user_id == current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .first()
    )
    latest_resume = (
        db.query(ResumeFile)
        .filter(ResumeFile.user_id == current_user.id)
        .order_by(ResumeFile.created_at.desc())
        .first()
    )
    latest_analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )

    recent_activity = []
    for a in apps[:4]:
        recent_activity.append(
            {
                "type": "application",
                "label": f"{a.status}: {a.job_role} at {a.company_name}",
                "timestamp": a.updated_at.isoformat(),
            }
        )
    if latest_analysis:
        recent_activity.append(
            {
                "type": "resume_analysis",
                "label": f"Resume analysis ({latest_analysis.analysis_type.replace('_', ' ')}): {latest_analysis.overall_score}/100",
                "timestamp": latest_analysis.created_at.isoformat(),
            }
        )
    if latest_skill_gap:
        recent_activity.append(
            {
                "type": "skill_gap",
                "label": f"Skill roadmap generated for {latest_skill_gap.target_role}",
                "timestamp": latest_skill_gap.created_at.isoformat(),
            }
        )

    return {
        "welcome_name": profile.full_name,
        "profile_completion": completion,
        "stats": {
            "verified_jobs_in_db": len(active_jobs),
            "matching_internships": matching_internships,
            "full_time_opportunities": full_time_count,
            "saved_jobs": saved_count,
            "applications_submitted": len([a for a in apps if a.status != "Saved"]),
            "total_tracked_applications": len(apps),
            "resumes_uploaded": db.query(ResumeFile).filter(ResumeFile.user_id == current_user.id).count(),
        },
        "recommended_jobs": [r.model_dump() for r in scored_jobs[:5]],
        "upcoming_interviews": upcoming_interviews,
        "upcoming_deadlines": upcoming_deadlines,
        "skill_gap_summary": {
            "target_role": latest_skill_gap.target_role,
            "possessed_count": len(latest_skill_gap.possessed_skills or []),
            "missing_count": len(
                (latest_skill_gap.missing_technical_skills or [])
                + (latest_skill_gap.missing_tools or [])
                + (latest_skill_gap.missing_frameworks or [])
                + (latest_skill_gap.recommended_languages or [])
            ),
            "top_missing": (
                (latest_skill_gap.missing_technical_skills or [])
                + (latest_skill_gap.missing_frameworks or [])
                + (latest_skill_gap.missing_tools or [])
            )[:6],
        }
        if latest_skill_gap
        else None,
        "latest_resume": {
            "id": latest_resume.id,
            "filename": latest_resume.original_filename,
            "latest_score": latest_analysis.overall_score if latest_analysis else None,
        }
        if latest_resume
        else None,
        "recent_activity": recent_activity,
        "integrations_status": {
            "gemini_configured": settings.has_gemini_key,
            "adzuna_configured": settings.has_adzuna_keys,
            "remotive_available": True,
            "arbeitnow_available": True,
            "greenhouse_configured": bool(settings.greenhouse_boards_list),
            "lever_configured": bool(settings.lever_boards_list),
        },
    }
