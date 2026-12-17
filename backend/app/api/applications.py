"""Saved jobs, application tracker CRUD, and application analytics endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.application import Application, SavedJob
from app.models.job import Job
from app.models.user import User
from app.schemas.application import (
    VALID_APPLICATION_STATUSES,
    ApplicationAnalyticsResponse,
    ApplicationCreateRequest,
    ApplicationResponse,
    ApplicationUpdateRequest,
    SavedJobResponse,
    SaveJobRequest,
)

router = APIRouter(prefix="/applications", tags=["Application Tracker"])


@router.get("/saved", response_model=List[SavedJobResponse])
def list_saved_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List jobs bookmarked by the authenticated user."""
    return (
        db.query(SavedJob)
        .options(joinedload(SavedJob.job))
        .filter(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.created_at.desc())
        .all()
    )


@router.post("/saved", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
def save_job(
    payload: SaveJobRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Bookmark a job vacancy for the authenticated user."""
    job = db.query(Job).filter(Job.id == payload.job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == payload.job_id)
        .first()
    )
    if existing:
        existing.notes = payload.notes if payload.notes is not None else existing.notes
        db.commit()
        db.refresh(existing)
        return existing

    saved = SavedJob(user_id=current_user.id, job_id=payload.job_id, notes=payload.notes)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@router.delete("/saved/{saved_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_saved_job(
    saved_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a saved job belonging to the authenticated user."""
    saved = (
        db.query(SavedJob)
        .filter(SavedJob.id == saved_id, SavedJob.user_id == current_user.id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found.")
    db.delete(saved)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/analytics", response_model=ApplicationAnalyticsResponse)
def get_application_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return real analytics derived exclusively from the user's tracked applications."""
    apps = (
        db.query(Application)
        .filter(Application.user_id == current_user.id)
        .all()
    )
    breakdown = {st: 0 for st in VALID_APPLICATION_STATUSES}
    for app in apps:
        breakdown[app.status] = breakdown.get(app.status, 0) + 1

    active_statuses = {"Applied", "Interview Scheduled", "Assessment Pending"}
    return ApplicationAnalyticsResponse(
        total_applications=len(apps),
        active_applications=sum(1 for a in apps if a.status in active_statuses),
        interviews=breakdown.get("Interview Scheduled", 0),
        offers=breakdown.get("Selected", 0),
        rejections=breakdown.get("Rejected", 0),
        status_breakdown=breakdown,
    )


@router.get("", response_model=List[ApplicationResponse])
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all job applications tracked by the authenticated user."""
    return (
        db.query(Application)
        .filter(Application.user_id == current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a manually submitted or tracked job application."""
    if payload.status not in VALID_APPLICATION_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed values: {', '.join(VALID_APPLICATION_STATUSES)}",
        )
    if payload.job_id is not None:
        job = db.query(Job).filter(Job.id == payload.job_id).first()
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referenced job not found.")

    record = Application(
        user_id=current_user.id,
        job_id=payload.job_id,
        company_name=payload.company_name.strip(),
        job_role=payload.job_role.strip(),
        job_link=payload.job_link.strip() if payload.job_link else None,
        status=payload.status,
        application_date=payload.application_date,
        interview_date=payload.interview_date,
        personal_notes=payload.personal_notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.patch("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    payload: ApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update status, interview date, or notes for a user's own tracked application."""
    record = (
        db.query(Application)
        .filter(Application.id == application_id, Application.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found.")

    if payload.status is not None:
        if payload.status not in VALID_APPLICATION_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Allowed values: {', '.join(VALID_APPLICATION_STATUSES)}",
            )
        record.status = payload.status
    if payload.application_date is not None:
        record.application_date = payload.application_date
    if payload.interview_date is not None:
        record.interview_date = payload.interview_date
    if payload.personal_notes is not None:
        record.personal_notes = payload.personal_notes
    if payload.job_link is not None:
        record.job_link = payload.job_link

    db.commit()
    db.refresh(record)
    return record


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an application belonging to the authenticated user."""
    record = (
        db.query(Application)
        .filter(Application.id == application_id, Application.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found.")
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
