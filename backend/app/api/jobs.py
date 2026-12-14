"""Job discovery, filtering, matching, and eligibility endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.agents.eligibility_agent import EligibilityAgent
from app.agents.job_discovery_agent import JobDiscoveryAgent
from app.agents.job_matching_agent import JobMatchingAgent
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.job import Job
from app.models.profile import StudentProfile
from app.models.user import User
from app.schemas.job import (
    EligibilityAnalysisResponse,
    JobDiscoveryResponse,
    JobResponse,
    JobSearchRequest,
    RecommendedJobResponse,
    SourceStatusItem,
)

router = APIRouter(prefix="/jobs", tags=["Jobs & Matching"])

JOB_CATEGORIES_LIST = [
    "Software Development",
    "AI and Machine Learning",
    "Data Science",
    "Data Analytics",
    "Web Development",
    "Cybersecurity",
    "Cloud Computing",
    "DevOps",
    "Business Analytics",
    "Digital Marketing",
    "Mechanical Engineering",
    "Electrical Engineering",
    "Civil Engineering",
    "Other",
]


@router.get("/sources-status")
def get_sources_status():
    """Return configuration status of external job discovery integrations without exposing secrets."""
    settings = get_settings()
    return {
        "sources": [
            {
                "id": "adzuna",
                "name": "Adzuna Jobs API",
                "configured": settings.has_adzuna_keys,
                "requires_key": True,
                "setup_hint": "Set ADZUNA_APP_ID and ADZUNA_APP_KEY in backend/.env",
            },
            {
                "id": "remotive",
                "name": "Remotive Remote Jobs API",
                "configured": True,
                "requires_key": False,
                "setup_hint": "Public remote jobs feed (cached to respect rate limits)",
            },
            {
                "id": "arbeitnow",
                "name": "Arbeitnow Job Board API",
                "configured": True,
                "requires_key": False,
                "setup_hint": "Public tech & EU/remote jobs feed",
            },
            {
                "id": "greenhouse",
                "name": "Greenhouse Public Boards",
                "configured": bool(settings.greenhouse_boards_list),
                "requires_key": False,
                "setup_hint": "Configured via GREENHOUSE_BOARDS tokens in backend/.env",
            },
            {
                "id": "lever",
                "name": "Lever Public Postings",
                "configured": bool(settings.lever_boards_list),
                "requires_key": False,
                "setup_hint": "Configured via LEVER_BOARDS handles in backend/.env",
            },
        ],
        "categories": JOB_CATEGORIES_LIST,
    }


def _query_filtered_jobs(
    db: Session,
    query: str = "",
    country: Optional[str] = None,
    city: Optional[str] = None,
    work_mode: Optional[str] = None,
    employment_type: Optional[str] = None,
    category: Optional[str] = None,
    source_name: Optional[str] = None,
    limit: int = 40,
) -> JobDiscoveryResponse:
    """Execute filtered job query against the database without FastAPI Query objects."""
    q = db.query(Job).filter(Job.is_active == True)  # noqa: E712

    if query and query.strip():
        term = f"%{query.strip()}%"
        q = q.filter(
            or_(
                Job.title.ilike(term),
                Job.company_name.ilike(term),
                Job.description_plain.ilike(term),
                Job.category.ilike(term),
            )
        )
    if country and country.strip():
        c_term = f"%{country.strip()}%"
        q = q.filter(or_(Job.country.ilike(c_term), Job.location_raw.ilike(c_term)))
    if city and city.strip():
        city_term = f"%{city.strip()}%"
        q = q.filter(or_(Job.city.ilike(city_term), Job.location_raw.ilike(city_term)))
    if work_mode and work_mode.strip() and work_mode != "All":
        q = q.filter(Job.work_mode == work_mode.strip())
    if employment_type and employment_type.strip() and employment_type != "All":
        q = q.filter(Job.employment_type == employment_type.strip())
    if category and category.strip() and category != "All":
        q = q.filter(Job.category == category.strip())
    if source_name and source_name.strip() and source_name != "All":
        q = q.filter(Job.source_name.ilike(source_name.strip()))

    total = q.count()
    jobs = q.order_by(Job.last_verified_at.desc()).limit(limit).all()

    notice = None
    if total == 0:
        notice = (
            "No verified job listings match your filters yet. Click 'Fetch Live Jobs' to retrieve real openings "
            "from configured job sources (Remotive, Arbeitnow, Greenhouse, Lever, or Adzuna)."
        )

    return JobDiscoveryResponse(
        jobs=jobs,
        total_count=total,
        source_statuses=[],
        notice=notice,
    )


@router.get("", response_model=JobDiscoveryResponse)
def list_jobs(
    query: str = Query(default="", max_length=200),
    country: Optional[str] = Query(default=None, max_length=80),
    city: Optional[str] = Query(default=None, max_length=80),
    work_mode: Optional[str] = Query(default=None, max_length=40),
    employment_type: Optional[str] = Query(default=None, max_length=40),
    category: Optional[str] = Query(default=None, max_length=100),
    source_name: Optional[str] = Query(default=None, max_length=60),
    limit: int = Query(default=40, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Search and filter verified jobs stored in the database (publicly readable on Explore Jobs)."""
    return _query_filtered_jobs(
        db=db,
        query=query,
        country=country,
        city=city,
        work_mode=work_mode,
        employment_type=employment_type,
        category=category,
        source_name=source_name,
        limit=limit,
    )


@router.post("/discover", response_model=JobDiscoveryResponse)
async def discover_live_jobs(
    payload: JobSearchRequest,
    db: Session = Depends(get_db),
):
    """Fetch fresh real vacancies from configured external job APIs, deduplicate, and return matching results."""
    agent = JobDiscoveryAgent()
    _, statuses = await agent.discover_live_jobs(
        db=db,
        query=payload.query,
        country=payload.country,
        city=payload.city,
        employment_type=payload.employment_type,
        sources=payload.sources,
        force_refresh=payload.refresh_live,
    )

    filtered = _query_filtered_jobs(
        db=db,
        query=payload.query,
        country=payload.country,
        city=payload.city,
        work_mode=payload.work_mode,
        employment_type=payload.employment_type,
        category=payload.category,
        limit=payload.limit,
    )

    unconfigured = [s.source for s in statuses if not s.configured]
    failed = [s.source for s in statuses if s.status == "error"]
    notice_parts = []
    if unconfigured:
        notice_parts.append(
            f"Optional source(s) not configured: {', '.join(unconfigured)}."
        )
    if failed:
        notice_parts.append(
            f"Some live source(s) could not be reached right now: {', '.join(failed)}."
        )
    if filtered.total_count == 0 and not notice_parts:
        notice_parts.append("No matching live vacancies were found for this query.")

    return JobDiscoveryResponse(
        jobs=filtered.jobs,
        total_count=filtered.total_count,
        source_statuses=statuses,
        notice=" ".join(notice_parts) if notice_parts else None,
    )


@router.get("/recommended", response_model=List[RecommendedJobResponse])
def get_recommended_jobs(
    limit: int = Query(default=20, ge=1, le=50),
    employment_type: Optional[str] = Query(default=None),
    work_mode: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Score verified jobs in the DB transparently against the authenticated user's profile."""
    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user.id)
        .first()
    )

    q = db.query(Job).filter(Job.is_active == True)  # noqa: E712
    if employment_type and employment_type != "All":
        q = q.filter(Job.employment_type == employment_type)
    if work_mode and work_mode != "All":
        q = q.filter(Job.work_mode == work_mode)

    jobs = q.order_by(Job.last_verified_at.desc()).limit(100).all()
    matcher = JobMatchingAgent()
    scored = [matcher.score_job(profile, job) for job in jobs]
    scored.sort(key=lambda item: item.match_score, reverse=True)
    return scored[:limit]


@router.get("/{job_id}", response_model=JobResponse)
def get_job_detail(job_id: int, db: Session = Depends(get_db)):
    """Fetch a single verified job listing by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job listing not found.",
        )
    return job


@router.post("/{job_id}/eligibility", response_model=EligibilityAnalysisResponse)
def check_job_eligibility(
    job_id: int,
    use_ai: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Evaluate the authenticated user's eligibility for a specific job listing."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job listing not found.",
        )
    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user.id)
        .first()
    )
    agent = EligibilityAgent()
    allow_ai = use_ai and current_user.ai_processing_consent
    return agent.evaluate(profile, job, use_ai_explanation=allow_ai)
