"""Job discovery, matching, and eligibility schemas."""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class JobSearchRequest(BaseModel):
    query: str = Field(default="", max_length=200)
    country: Optional[str] = Field(default=None, max_length=80)
    city: Optional[str] = Field(default=None, max_length=80)
    work_mode: Optional[str] = Field(default=None, max_length=40)
    employment_type: Optional[str] = Field(default=None, max_length=40)
    category: Optional[str] = Field(default=None, max_length=100)
    sources: Optional[List[str]] = None
    refresh_live: bool = False
    limit: int = Field(default=30, ge=1, le=100)


class SourceStatusItem(BaseModel):
    source: str
    configured: bool
    status: str  # ok | unconfigured | error | cached
    fetched_count: int = 0
    message: str


class JobResponse(BaseModel):
    id: int
    external_id: str
    source_name: str
    title: str
    company_name: str
    description: str
    description_plain: str
    country: Optional[str] = None
    city: Optional[str] = None
    location_raw: Optional[str] = None
    work_mode: str
    employment_type: str
    category: str
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    degree_requirements: Optional[str] = None
    branch_requirements: List[str] = Field(default_factory=list)
    experience_requirements: Optional[str] = None
    salary_display: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None
    application_deadline: Optional[str] = None
    publication_date: Optional[str] = None
    original_url: str
    is_active: bool
    last_verified_at: datetime

    model_config = {"from_attributes": True}


class EligibilityAnalysisResponse(BaseModel):
    job_id: Optional[int] = None
    status: str  # Eligible | Potentially Eligible | Not Eligible | Insufficient Information
    matching_requirements: List[str] = Field(default_factory=list)
    missing_requirements: List[str] = Field(default_factory=list)
    mandatory_unmet_conditions: List[str] = Field(default_factory=list)
    preferred_skills_missing: List[str] = Field(default_factory=list)
    explanation: str
    suggested_actions: List[str] = Field(default_factory=list)
    ai_provider_used: str = "deterministic_engine"


class MatchBreakdown(BaseModel):
    technical_skills: float  # 0-100 raw category score
    educational_qualification: float
    experience: float
    job_role_relevance: float
    location_preference: float
    weights: Dict[str, float]


class RecommendedJobResponse(BaseModel):
    job: JobResponse
    match_score: float
    breakdown: MatchBreakdown
    eligibility: EligibilityAnalysisResponse
    recommendation_reasons: List[str] = Field(default_factory=list)
    disclaimer: str = (
        "A match score measures profile-to-listing alignment and is NOT a hiring probability or guarantee of selection."
    )


class JobDiscoveryResponse(BaseModel):
    jobs: List[JobResponse]
    total_count: int
    source_statuses: List[SourceStatusItem]
    notice: Optional[str] = None
